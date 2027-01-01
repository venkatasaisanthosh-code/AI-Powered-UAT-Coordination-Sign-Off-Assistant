import secrets
import uuid
from datetime import UTC
from typing import Any

from fastapi import (
    APIRouter,
    File,
    Header,
    HTTPException,
    Request,
    UploadFile,
)
from pydantic import BaseModel, Field
from sqlmodel import select

from app.modules.evidence.models import (
    EvidenceArtifact,
    EvidenceEvent,
    ExecutionSession,
    utc_now,
)
from app.modules.evidence.service import (
    exchange_launch_token,
    get_rrweb_events,
    hash_token,
    ingest_authenticated_backend_event,
    ingest_browser_events,
    ingest_rrweb_events,
    save_artifact,
    set_session_consent,
    start_execution_session,
    submit_session_and_evaluate,
)
from app.modules.evidence.signing import verify_backend_signature
from app.modules.organizations.models import Project
from app.modules.organizations.service import (
    DB,
    Actor,
    audit,
    current_user,
    project_access,
)
from app.modules.releases.models import Assignment, ChecklistItem, ReleaseCycle

router = APIRouter(prefix="", tags=["evidence"])
MAX_ARTIFACT_SIZE = 10 * 1024 * 1024


class ConsentInput(BaseModel):
    consent: bool = True


class BrowserEventItem(BaseModel):
    event_id: str | None = None
    event_type: str
    payload: dict[str, Any]


class BrowserEventsBatch(BaseModel):
    events: list[BrowserEventItem]


class BackendOutcomeInput(BaseModel):
    session_id: uuid.UUID
    event_id: str = Field(min_length=3, max_length=150)
    event_type: str
    build_id: str
    operation_id: str = Field(default="")
    attributes: dict[str, Any]


class ExchangeLaunchTokenInput(BaseModel):
    token: str


class SubmitSessionInput(BaseModel):
    tester_attestation: str = "passed"
    tester_notes: str | None = None


class ReviewArtifactInput(BaseModel):
    is_reviewed: bool = True
    review_notes: str | None = None


def get_session_project(db: DB, session: ExecutionSession) -> Project:
    cycle = db.get(ReleaseCycle, session.release_id)
    if not cycle:
        raise HTTPException(
            status_code=404, detail="Release cycle not found for session"
        )
    project = db.get(Project, cycle.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found for session")
    return project


def authenticate_browser_or_user(
    session_id: uuid.UUID, db: DB, request: Request, require_consent: bool = False
) -> ExecutionSession:
    """
    Authenticates caller via either:
    1) Scoped Bearer browser token exchanged via one-time launch token
    2) Active authenticated WebSession user with project access
    """
    session = db.get(ExecutionSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Execution session not found")

    if session.status != "active":
        raise HTTPException(
            status_code=409, detail=f"Execution session is {session.status}, not active"
        )

    if session.expires_at.replace(tzinfo=UTC) < utc_now():
        raise HTTPException(status_code=400, detail="Execution session has expired")

    auth_header = request.headers.get("authorization", "")
    is_authorized = False

    if auth_header.startswith("Bearer "):
        token = auth_header[7:].strip()
        if session.browser_token_hash and secrets.compare_digest(
            hash_token(token), session.browser_token_hash
        ):
            is_authorized = True

    if not is_authorized:
        try:
            user = current_user(request, db)
            project = get_session_project(db, session)
            project_access(db, user, project.id)
            if user.id != session.tester_id:
                raise HTTPException(
                    status_code=403,
                    detail="Only the assigned tester may record or consent to this execution session",
                )
            is_authorized = True
        except HTTPException as he:
            if he.status_code == 403:
                raise he
            pass

    if not is_authorized:
        raise HTTPException(
            status_code=401, detail="Valid browser token or user session required"
        )

    if require_consent and not session.consent_given:
        raise HTTPException(
            status_code=403,
            detail="Tester recording consent has not been granted. Recording events before consent is strictly prohibited.",
        )

    return session


@router.post("/assignments/{assignment_id}/sessions/start", status_code=201)
def start_session(assignment_id: uuid.UUID, actor: Actor, db: DB):
    assignment = db.get(Assignment, assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    cycle = db.get(ReleaseCycle, assignment.release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project = db.get(Project, cycle.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Verify actor has access to project
    project_access(db, actor, project.id, roles={"tester", "pm", "owner"}, admin=True)

    # Scoped tester check: ONLY the assigned tester may start an execution session (prevent impersonation by PM/owner/admin)
    if assignment.tester_id != actor.id:
        raise HTTPException(
            status_code=403,
            detail="Only the assigned tester may start an execution session for this assignment",
        )

    staging_origin = (
        project.staging_origin if project.staging_origin else "http://localhost:4173"
    )
    session, token = start_execution_session(db, assignment_id, actor.id)
    launch_url = f"{staging_origin}/?acceptiq_session={session.id}&token={token}"

    audit(db, "session_started", actor, project=project.id, object_id=session.id)
    return {
        "session": session,
        "token": token,
        "launch_url": launch_url,
    }


@router.post("/sessions/{session_id}/exchange-launch-token", status_code=200)
def exchange_launch_token_endpoint(
    session_id: uuid.UUID, payload: ExchangeLaunchTokenInput, db: DB
):
    """
    Exchanges a single-use launch token for a scoped browser ingestion session token.
    Once consumed, subsequent attempts are rejected.
    """
    browser_token, expires_at = exchange_launch_token(db, session_id, payload.token)
    return {
        "status": "exchanged",
        "session_id": str(session_id),
        "browser_token": browser_token,
        "expires_at": expires_at.isoformat(),
    }


@router.post("/sessions/{session_id}/consent")
def give_consent(
    session_id: uuid.UUID, payload: ConsentInput, request: Request, db: DB
):
    session = authenticate_browser_or_user(
        session_id, db, request, require_consent=False
    )
    session = set_session_consent(db, session.id, payload.consent)
    return session


@router.post("/sessions/{session_id}/browser-events", status_code=200)
def record_browser_events(
    session_id: uuid.UUID, batch: BrowserEventsBatch, request: Request, db: DB
):
    session = authenticate_browser_or_user(
        session_id, db, request, require_consent=True
    )
    raw_events = [e.model_dump() for e in batch.events]
    count = ingest_browser_events(db, session.id, raw_events)
    return {"status": "ok", "ingested_count": count}


class RRWebBatchInput(BaseModel):
    events: list[dict[str, Any]]


@router.post("/sessions/{session_id}/rrweb-events", status_code=200)
def record_rrweb_events(
    session_id: uuid.UUID, batch: RRWebBatchInput, request: Request, db: DB
):
    session = authenticate_browser_or_user(
        session_id, db, request, require_consent=True
    )
    count = ingest_rrweb_events(db, session.id, batch.events)
    return {"status": "ok", "ingested_count": count}


@router.get("/sessions/{session_id}/rrweb-events")
def fetch_rrweb_events(session_id: uuid.UUID, actor: Actor, db: DB):
    session = db.get(ExecutionSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Execution session not found")

    project = get_session_project(db, session)
    project_access(db, actor, project.id)

    events = get_rrweb_events(session_id)
    return {"session_id": session_id, "events": events, "count": len(events)}


@router.post("/sessions/{session_id}/artifacts", status_code=201)
async def upload_artifact(
    session_id: uuid.UUID, request: Request, db: DB, file: UploadFile = File(...)
):
    session = authenticate_browser_or_user(
        session_id, db, request, require_consent=False
    )

    content = await file.read(MAX_ARTIFACT_SIZE + 1)
    if len(content) > MAX_ARTIFACT_SIZE:
        raise HTTPException(
            status_code=413, detail="Evidence artifact exceeds the 10 MiB limit"
        )
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Cannot upload empty artifact")

    artifact = save_artifact(
        db,
        session.id,
        file.filename or "artifact.png",
        file.content_type or "image/png",
        content,
    )

    # Audit event if user actor is present
    try:
        user = current_user(request, db)
        project = get_session_project(db, session)
        audit(
            db,
            "artifact_uploaded",
            user,
            project=project.id,
            object_id=artifact.id,
            session_id=session.id,
            sha256=artifact.sha256,
        )
    except Exception:
        pass

    return artifact


@router.post("/integrations/evidence/outcome", status_code=200)
async def record_backend_outcome(
    request: Request,
    payload: BackendOutcomeInput,
    db: DB,
    x_backend_signature: str | None = Header(None),
    x_backend_timestamp: str | None = Header(None),
):
    """
    Authenticated Server-to-Server outcome ingestion.
    Validates canonical HMAC-SHA256 signature, timestamp freshness, active session state,
    matching build correlation, and duplicate idempotency.
    """
    session = db.get(ExecutionSession, payload.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Execution session not found")

    project = get_session_project(db, session)

    # Gather configured signing secrets for project
    if not project.backend_signing_secret:
        raise HTTPException(
            status_code=401,
            detail=f"No backend signing secret configured for project '{project.key}'. Server-to-server evidence requires an explicit project signing secret.",
        )

    candidate_secrets: list[str] = [
        s.strip() for s in project.backend_signing_secret.split(",") if s.strip()
    ]
    if not candidate_secrets:
        raise HTTPException(
            status_code=401,
            detail=f"No valid signing keys found for project '{project.key}'.",
        )

    # Read raw body bytes and verify canonical HMAC signature
    raw_body = await request.body()
    is_valid, err_msg = verify_backend_signature(
        raw_body=raw_body,
        signature_header=x_backend_signature,
        timestamp_header=x_backend_timestamp,
        secrets=candidate_secrets,
    )
    if not is_valid:
        raise HTTPException(
            status_code=401,
            detail=f"Backend outcome signature verification failed: {err_msg}",
        )

    event = ingest_authenticated_backend_event(
        db=db,
        session_id=payload.session_id,
        event_id=payload.event_id,
        event_type=payload.event_type,
        build_id=payload.build_id,
        operation_id=payload.operation_id,
        attributes=payload.attributes,
    )
    return {"status": "accepted", "event_id": event.event_id, "hash": event.hash}


@router.post("/artifacts/{artifact_id}/review", status_code=200)
def review_artifact(
    artifact_id: uuid.UUID, payload: ReviewArtifactInput, actor: Actor, db: DB
):
    artifact = db.get(EvidenceArtifact, artifact_id)
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")

    session = db.get(ExecutionSession, artifact.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Execution session not found")

    # Anti-self-approval rule: testers cannot independently approve their own evidence artifacts
    if session.tester_id == actor.id:
        raise HTTPException(
            status_code=403,
            detail="Testers cannot review or approve their own evidence artifacts. Independent review by QA lead, PM, BA, or Owner is required.",
        )

    project = get_session_project(db, session)
    # Restrict reviewer policy to PM, BA, Owner, or Admin (normal testers without elevated role cannot review)
    project_access(db, actor, project.id, roles={"pm", "owner", "ba"}, admin=True)

    # Concurrency transaction locking on the release cycle
    cycle = db.exec(
        select(ReleaseCycle)
        .where(ReleaseCycle.id == session.release_id)
        .with_for_update()
    ).first()
    if cycle and cycle.status in ("approved", "superseded"):
        raise HTTPException(
            status_code=409,
            detail=f"Cannot review artifacts on a {cycle.status} release cycle.",
        )

    artifact.is_reviewed = payload.is_reviewed
    artifact.reviewed_at = utc_now()
    artifact.reviewed_by = actor.id
    artifact.review_notes = payload.review_notes

    db.add(artifact)
    db.commit()
    db.refresh(artifact)

    audit(
        db,
        "artifact_reviewed",
        actor,
        project=project.id,
        object_id=artifact.id,
        is_reviewed=artifact.is_reviewed,
    )
    return artifact


@router.post("/sessions/{session_id}/submit")
def submit_session(
    session_id: uuid.UUID,
    actor: Actor,
    db: DB,
    payload: SubmitSessionInput | None = None,
):
    session = db.get(ExecutionSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Execution session not found")

    project = get_session_project(db, session)
    project_access(db, actor, project.id, roles={"tester", "pm", "owner"}, admin=True)

    # Scoped tester check: ONLY the assigned tester may submit this execution session (no PM/owner/admin impersonation)
    if session.tester_id != actor.id:
        raise HTTPException(
            status_code=403,
            detail="Only the assigned tester may submit this execution session",
        )

    # Reject attempt to resubmit already submitted/cancelled session
    if session.status != "active":
        raise HTTPException(
            status_code=409,
            detail=f"Execution session is {session.status}, cannot be submitted again",
        )

    # Reject attempt to submit expired session
    if session.expires_at.replace(tzinfo=UTC) < utc_now():
        raise HTTPException(status_code=400, detail="Execution session has expired")

    attestation = payload.tester_attestation if payload else "passed"
    notes = payload.tester_notes if payload else None

    session, reason = submit_session_and_evaluate(
        db, session_id, tester_attestation=attestation, tester_notes=notes
    )
    audit(
        db,
        "session_submitted",
        actor,
        project=project.id,
        object_id=session.id,
        status=session.verification_status,
        level=session.achieved_assurance_level,
    )
    return {
        "session": session,
        "verification_status": session.verification_status,
        "achieved_assurance_level": session.achieved_assurance_level,
        "reason": reason,
    }


@router.get("/sessions/{session_id}")
def get_session_detail(session_id: uuid.UUID, actor: Actor, db: DB):
    session = db.get(ExecutionSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Execution session not found")

    project = get_session_project(db, session)
    project_access(db, actor, project.id)

    assignment = db.get(Assignment, session.assignment_id)
    item = db.get(ChecklistItem, assignment.item_id) if assignment else None
    events = db.exec(
        select(EvidenceEvent)
        .where(EvidenceEvent.session_id == session.id)
        .order_by(EvidenceEvent.created_at)
    ).all()
    artifacts = db.exec(
        select(EvidenceArtifact).where(EvidenceArtifact.session_id == session.id)
    ).all()

    return {
        "session": session,
        "assignment": assignment,
        "item": item,
        "events": events,
        "artifacts": artifacts,
    }


@router.get("/assignments/{assignment_id}/sessions")
def list_assignment_sessions(assignment_id: uuid.UUID, actor: Actor, db: DB):
    assignment = db.get(Assignment, assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    cycle = db.get(ReleaseCycle, assignment.release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id)

    return db.exec(
        select(ExecutionSession)
        .where(ExecutionSession.assignment_id == assignment_id)
        .order_by(ExecutionSession.started_at.desc())
    ).all()
