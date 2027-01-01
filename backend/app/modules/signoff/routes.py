import uuid
from typing import Optional, Dict, Any
from pathlib import Path
from fastapi import APIRouter, HTTPException, Depends, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlmodel import select

from app.models import User
from app.modules.organizations.service import Actor, DB, project_access, audit
from app.modules.releases.models import ReleaseCycle
from app.modules.signoff.models import ApprovalRecord
from app.modules.signoff.engine import evaluate_readiness_gate
from app.modules.signoff.service import sign_off_release, reject_release, REPORTS_DIR

router = APIRouter(prefix="", tags=["signoff"])

class SignOffInput(BaseModel):
    statement: str = Field(min_length=5, max_length=1000)

class RejectInput(BaseModel):
    reason: str = Field(min_length=5, max_length=1000)

@router.get("/releases/{release_id}/readiness")
def get_readiness_gate(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id)

    is_ready, blockers, metrics = evaluate_readiness_gate(db, release_id)
    return {
        "is_ready": is_ready,
        "blockers": blockers,
        "metrics": metrics
    }

@router.post("/releases/{release_id}/sign-off")
def submit_sign_off(
    release_id: uuid.UUID,
    payload: SignOffInput,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    # Authorize project membership
    project_access(db, actor, cycle.project_id)

    approval = sign_off_release(
        db=db,
        release_id=release_id,
        user_id=actor.id,
        statement=payload.statement
    )
    audit(db, "release_approved", actor, project=cycle.project_id, object_id=release_id, digest=approval.canonical_digest)
    return approval

@router.post("/releases/{release_id}/reject")
def submit_rejection(
    release_id: uuid.UUID,
    payload: RejectInput,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id)

    approval = reject_release(
        db=db,
        release_id=release_id,
        user_id=actor.id,
        reason=payload.reason
    )
    audit(db, "release_rejected", actor, project=cycle.project_id, object_id=release_id, reason=payload.reason)
    return approval

@router.get("/releases/{release_id}/approval")
def get_approval_status(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id)

    approval = db.exec(
        select(ApprovalRecord)
        .where(ApprovalRecord.release_id == release_id)
        .order_by(ApprovalRecord.version.desc())
    ).first()
    return approval

@router.get("/releases/{release_id}/audit-report.json")
def download_audit_json(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id)

    json_path = REPORTS_DIR / f"release_{release_id}_audit.json"
    if not json_path.is_file():
        raise HTTPException(status_code=404, detail="Audit report JSON not found for this release.")
    return FileResponse(
        path=str(json_path),
        media_type="application/json",
        filename=f"acceptiq_release_{release_id}_audit.json"
    )

@router.get("/releases/{release_id}/audit-report.pdf")
def download_audit_pdf(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id)

    pdf_path = REPORTS_DIR / f"release_{release_id}_certificate.pdf"
    if not pdf_path.is_file():
        raise HTTPException(status_code=404, detail="Audit report PDF certificate not found for this release.")
    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename=f"acceptiq_release_{release_id}_certificate.pdf"
    )
