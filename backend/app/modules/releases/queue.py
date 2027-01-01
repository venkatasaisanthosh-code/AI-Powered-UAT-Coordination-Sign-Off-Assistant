import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
from sqlalchemy import text
from sqlmodel import Session, select
from app.modules.releases.models import JobOutbox, utc_now

def enqueue_job(
    db: Session,
    kind: str,
    idempotency_key: str,
    payload: Dict[str, Any]
) -> JobOutbox:
    existing = db.exec(select(JobOutbox).where(JobOutbox.idempotency_key == idempotency_key)).first()
    if existing:
        return existing

    job = JobOutbox(
        kind=kind,
        idempotency_key=idempotency_key,
        payload=payload,
        status="queued",
        attempts=0,
        max_attempts=5,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

def claim_next_job(
    db: Session,
    worker_id: str,
    lease_seconds: int = 60
) -> Optional[JobOutbox]:
    now = utc_now()
    lease_deadline = now + timedelta(seconds=lease_seconds)

    # Postgres SKIP LOCKED claim
    is_sqlite = db.bind.dialect.name == "sqlite" if db.bind else False
    for_update_clause = "" if is_sqlite else "FOR UPDATE SKIP LOCKED"
    query = text(f"""
        SELECT id FROM joboutbox
        WHERE (status = 'queued' OR (status IN ('running', 'retrying') AND (lease_until IS NULL OR lease_until < :now)))
          AND attempts < max_attempts
        ORDER BY created_at ASC
        {for_update_clause}
        LIMIT 1
    """)
    result = db.execute(query, {"now": now}).fetchone()
    if not result:
        return None

    job_id = result[0]
    if isinstance(job_id, str):
        job_id = uuid.UUID(job_id)
    job = db.get(JobOutbox, job_id)
    if not job:
        return None

    job.status = "running"
    job.locked_by = worker_id
    job.lease_until = lease_deadline
    job.attempts += 1
    job.updated_at = now
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

def complete_job(db: Session, job_id: uuid.UUID) -> None:
    job = db.get(JobOutbox, job_id)
    if job:
        job.status = "succeeded"
        job.lease_until = None
        job.locked_by = None
        job.updated_at = utc_now()
        db.add(job)
        db.commit()

def fail_job(db: Session, job_id: uuid.UUID, error_message: str, backoff_seconds: int = 15) -> None:
    job = db.get(JobOutbox, job_id)
    if job:
        now = utc_now()
        job.last_error = str(error_message)[:1000]
        if job.attempts >= job.max_attempts:
            job.status = "dead_letter"
            job.lease_until = None
        else:
            job.status = "retrying"
            job.lease_until = now + timedelta(seconds=backoff_seconds)
        job.locked_by = None
        job.updated_at = now
        db.add(job)
        db.commit()
