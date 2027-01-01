"""
AcceptIQ Durable Background Worker
Pulls jobs from JobOutbox with FOR UPDATE SKIP LOCKED concurrency control.
Handles jira.sync, reminders.dispatch, lease heartbeats, and exponential retry backoff.
"""

import sys
import time
import signal
import uuid
import logging
from typing import Optional
from sqlmodel import Session

from app.core.db import engine
# Ensure all models are registered in SQLModel metadata before worker accesses ORM
import app.modules.organizations.models  # noqa: F401
import app.modules.requirements.models  # noqa: F401
import app.modules.releases.models  # noqa: F401
import app.modules.evidence.models  # noqa: F401
import app.modules.issues.models  # noqa: F401
import app.modules.signoff.models  # noqa: F401

from app.modules.releases.queue import claim_next_job, complete_job, fail_job
from app.modules.issues.service import sync_issue_to_jira, check_and_dispatch_reminders

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [AcceptIQ-Worker] %(message)s"
)
logger = logging.getLogger("worker")

_SHUTDOWN = False

def handle_signal(sig, frame):
    global _SHUTDOWN
    logger.info(f"Received signal {sig}. Gracefully shutting down worker...")
    _SHUTDOWN = True

def process_single_job(db: Session, job) -> bool:
    """
    Executes a claimed outbox job based on its kind.
    Returns True if successfully processed, False otherwise.
    """
    logger.info(f"Processing job {job.id} (kind: {job.kind}, attempt {job.attempts}/{job.max_attempts})")
    
    if job.kind == "jira.sync":
        issue_id_str = job.payload.get("issue_id")
        if not issue_id_str:
            raise ValueError(f"Job {job.id} payload missing 'issue_id'")
        issue_id = uuid.UUID(issue_id_str)
        sync_issue_to_jira(db, issue_id)
        return True

    elif job.kind == "reminders.dispatch":
        release_id_str = job.payload.get("release_id")
        release_id = uuid.UUID(release_id_str) if release_id_str else None
        check_and_dispatch_reminders(db, release_id=release_id)
        return True

    elif job.kind in ("email.invitation", "email.dispatch"):
        email = job.payload.get("email")
        subject = job.payload.get("subject", "Join your AcceptIQ workspace")
        path = job.payload.get("path", "invite/accept")
        token = job.payload.get("token")
        if not email or not token:
            raise ValueError(f"Job {job.id} payload missing required 'email' or 'token'")
        from app.modules.organizations.service import send_action_email
        send_action_email(email, subject, path, token)
        return True

    elif job.kind == "ai.extraction":
        doc_id_str = job.payload.get("document_id")
        if not doc_id_str:
            raise ValueError(f"Job {job.id} payload missing required 'document_id'")
        from app.modules.requirements.models import Document
        from app.modules.requirements.service import run_extraction_for_document
        doc_id = uuid.UUID(doc_id_str)
        doc = db.get(Document, doc_id)
        if not doc:
            raise ValueError(f"Document {doc_id} not found")
        mode = job.payload.get("mode", "heuristic")
        provider = job.payload.get("provider")
        model = job.payload.get("model")
        authorized = job.payload.get("authorized", False)
        criteria, meta = run_extraction_for_document(
            db=db,
            document=doc,
            mode=mode,
            provider=provider,
            model=model,
            authorized=authorized
        )
        logger.info(f"Worker AI extraction completed for doc {doc_id}: {len(criteria)} criteria (provider: {meta.get('provider')})")
        return True

    else:
        logger.warning(f"Unrecognized job kind '{job.kind}' for job {job.id}")
        return True

def run_worker_iteration(db: Session, worker_id: str, lease_seconds: int = 60) -> Optional[uuid.UUID]:
    """
    Attempts to claim and process one job from the outbox.
    Returns the job_id if a job was processed, or None if the queue was empty.
    """
    job = claim_next_job(db, worker_id=worker_id, lease_seconds=lease_seconds)
    if not job:
        return None

    try:
        process_single_job(db, job)
        complete_job(db, job.id)
        logger.info(f"Job {job.id} ({job.kind}) completed successfully.")
        return job.id
    except Exception as e:
        logger.error(f"Job {job.id} failed with error: {e}", exc_info=True)
        fail_job(db, job.id, str(e), backoff_seconds=15)
        return job.id

def run_loop(poll_interval: float = 2.0, max_iterations: Optional[int] = None):
    worker_id = f"worker-{uuid.uuid4().hex[:8]}"
    logger.info(f"Starting AcceptIQ background worker (ID: {worker_id})")

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    iterations = 0
    while not _SHUTDOWN:
        if max_iterations is not None and iterations >= max_iterations:
            break

        try:
            with Session(engine) as db:
                processed_id = run_worker_iteration(db, worker_id=worker_id)
                if not processed_id:
                    time.sleep(poll_interval)
        except Exception as e:
            logger.error(f"Worker iteration encountered unexpected error: {e}", exc_info=True)
            time.sleep(poll_interval)

        iterations += 1

    logger.info("Worker process terminated gracefully.")

if __name__ == "__main__":
    run_loop()
