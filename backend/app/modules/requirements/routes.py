import uuid
from typing import Any

from fastapi import APIRouter, File, HTTPException, Query, Response, UploadFile
from pydantic import BaseModel, Field
from sqlmodel import select

from app.core.config import settings
from app.modules.organizations.service import DB, Actor, audit, project_access
from app.modules.releases.queue import enqueue_job
from app.modules.requirements.models import (
    AcceptanceCriterion,
    Document,
)
from app.modules.requirements.parser import MAX_FILE_SIZE
from app.modules.requirements.quota import get_quota_status
from app.modules.requirements.service import (
    approve_document_version,
    calculate_requirement_coverage,
    is_document_locked,
    run_extraction_for_document,
    save_uploaded_document,
    update_criterion_review,
)

router = APIRouter(prefix="", tags=["requirements"])


class CriterionUpdateInput(BaseModel):
    title: str | None = None
    criterion_text: str | None = None
    is_mandatory: bool | None = None
    ambiguity: str | None = None
    missing_details: str | None = None
    status: str | None = None


class CriterionCreateInput(BaseModel):
    key: str = Field(min_length=2, max_length=50)
    title: str = Field(min_length=2, max_length=255)
    criterion_text: str = Field(min_length=5)
    source_location: str = Field(default="Manual entry")
    source_excerpt: str = Field(default="")
    is_mandatory: bool = True
    ambiguity: str = "clear"
    missing_details: str | None = None


@router.post("/projects/{project_id}/documents/upload", status_code=201)
async def upload_document(
    project_id: uuid.UUID,
    actor: Actor,
    db: DB,
    file: UploadFile = File(...),
):
    project = project_access(db, actor, project_id, roles={"ba", "pm"}, admin=True)
    content = await file.read(MAX_FILE_SIZE + 1)
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413, detail="Uploaded document exceeds the 10 MiB limit"
        )
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    doc = save_uploaded_document(
        db=db,
        project_id=project.id,
        filename=file.filename or "uploaded_document",
        content_type=file.content_type or "application/octet-stream",
        file_bytes=content,
    )
    audit(
        db,
        "document_uploaded",
        actor,
        project=project.id,
        object_id=doc.id,
        filename=doc.filename,
        sha256=doc.sha256,
    )
    return doc


@router.get("/projects/{project_id}/documents")
def list_documents(project_id: uuid.UUID, actor: Actor, db: DB):
    project = project_access(db, actor, project_id, hide_if_unauthorized=True)
    return db.exec(
        select(Document)
        .where(Document.project_id == project.id)
        .order_by(Document.created_at.desc())
    ).all()


@router.get("/projects/{project_id}/documents/{document_id}")
def get_document(project_id: uuid.UUID, document_id: uuid.UUID, actor: Actor, db: DB):
    project = project_access(db, actor, project_id)
    doc = db.get(Document, document_id)
    if not doc or doc.project_id != project.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


class AuthorizeAIInput(BaseModel):
    authorized: bool = True


@router.post("/projects/{project_id}/documents/{document_id}/extract")
def extract_document_criteria(
    project_id: uuid.UUID,
    document_id: uuid.UUID,
    actor: Actor,
    db: DB,
    response: Response,
    mode: str = Query(default="heuristic", pattern="^(fixture|live|heuristic)$"),
    provider: str | None = Query(default=None),
    model: str | None = Query(default=None),
    authorize_external_ai: bool = Query(default=False),
    replace_drafts: bool = Query(default=False),
):
    project = project_access(db, actor, project_id, roles={"ba", "pm"}, admin=True)
    doc = db.get(Document, document_id)
    if not doc or doc.project_id != project.id:
        raise HTTPException(status_code=404, detail="Document not found")

    # Baseline Immutability Guard (FUNC-005)
    if is_document_locked(db, doc.id):
        raise HTTPException(
            status_code=409,
            detail="Approved requirement baseline is locked and immutable. Re-extraction is prohibited on approved document versions.",
        )

    # External AI Authorization Guard (FUNC-003)
    if mode == "live" and not (
        getattr(project, "ai_processing_authorized", False) or authorize_external_ai
    ):
        raise HTTPException(
            status_code=403,
            detail="External AI processing is not authorized for this project. An authorized Project Manager or Business Analyst must enable AI authorization in Requirement Studio.",
        )

    criteria, meta = run_extraction_for_document(
        db=db,
        document=doc,
        mode=mode,
        provider=provider,
        model=model,
        replace_drafts=replace_drafts,
        authorized=authorize_external_ai,
    )

    # Telemetry and provenance metadata in response headers
    response.headers["X-AI-Provider"] = str(meta.get("provider", "heuristic"))
    response.headers["X-AI-Model"] = str(meta.get("model", ""))
    response.headers["X-AI-Mode"] = str(meta.get("mode", mode))
    response.headers["X-AI-Cached"] = str(meta.get("cached", False)).lower()
    response.headers["X-AI-Neurons-Consumed"] = str(meta.get("neurons_consumed", 0))
    response.headers["X-AI-Chunks-Processed"] = str(meta.get("chunks_processed", 1))

    audit(
        db,
        "criteria_extracted",
        actor,
        project=project.id,
        object_id=doc.id,
        mode=mode,
        provider=meta.get("provider"),
        model=meta.get("model"),
        cached=meta.get("cached", False),
        count=len(criteria),
    )
    return criteria


@router.post(
    "/projects/{project_id}/documents/{document_id}/extract-async", status_code=202
)
def extract_document_criteria_async(
    project_id: uuid.UUID,
    document_id: uuid.UUID,
    actor: Actor,
    db: DB,
    mode: str = Query(default="heuristic", pattern="^(fixture|live|heuristic)$"),
    provider: str | None = Query(default=None),
    model: str | None = Query(default=None),
    authorize_external_ai: bool = Query(default=False),
):
    project = project_access(db, actor, project_id, roles={"ba", "pm"}, admin=True)
    doc = db.get(Document, document_id)
    if not doc or doc.project_id != project.id:
        raise HTTPException(status_code=404, detail="Document not found")

    # Baseline Immutability Guard (FUNC-005)
    if is_document_locked(db, doc.id):
        raise HTTPException(
            status_code=409,
            detail="Approved requirement baseline is locked and immutable. Re-extraction is prohibited on approved document versions.",
        )

    # External AI Authorization Guard (FUNC-003)
    if mode == "live" and not (
        getattr(project, "ai_processing_authorized", False) or authorize_external_ai
    ):
        raise HTTPException(
            status_code=403,
            detail="External AI processing is not authorized for this project. An authorized Project Manager or Business Analyst must enable AI authorization in Requirement Studio.",
        )

    job = enqueue_job(
        db=db,
        kind="ai.extraction",
        idempotency_key=f"extract:{doc.id}:{mode}:{provider or 'default'}",
        payload={
            "document_id": str(doc.id),
            "project_id": str(project.id),
            "mode": mode,
            "provider": provider,
            "model": model,
            "authorized": authorize_external_ai
            or getattr(project, "ai_processing_authorized", False),
        },
    )
    audit(
        db,
        "ai.extraction_enqueued",
        actor,
        project=project.id,
        object_id=doc.id,
        job_id=str(job.id),
    )
    return {
        "message": "AI extraction enqueued for background worker processing",
        "job_id": str(job.id),
        "status": "queued",
    }


@router.get("/projects/{project_id}/ai-quota")
def get_project_ai_quota(project_id: uuid.UUID, actor: Actor, db: DB) -> dict[str, Any]:
    project = project_access(db, actor, project_id)
    quota_info = get_quota_status(db, project.organization_id)
    is_authorized = getattr(project, "ai_processing_authorized", False)
    is_cf_configured = bool(
        settings.CLOUDFLARE_ACCOUNT_ID and settings.CLOUDFLARE_API_TOKEN
    )
    return {
        "project_id": str(project.id),
        "organization_id": str(project.organization_id),
        "project_ai_authorized": is_authorized,
        "ai_processing_authorized": is_authorized,
        "primary_provider": {
            "name": "cloudflare",
            "model": settings.CLOUDFLARE_AI_MODEL,
            "configured": is_cf_configured,
        },
        "primary_model": settings.CLOUDFLARE_AI_MODEL,
        "alternative_model": settings.CLOUDFLARE_ALTERNATIVE_MODEL,
        "self_hosted_provider": "llamacpp"
        if settings.LLAMACPP_BASE_URL
        else "unconfigured",
        "organization": {
            "neurons_consumed": quota_info["org_neurons_used"],
            "neurons_limit": quota_info["org_neurons_limit"],
            "requests_completed": quota_info["org_requests_used"],
            "requests_limit": quota_info["org_requests_limit"],
        },
        "global": {
            "neurons_consumed": quota_info["global_neurons_used"],
            "neurons_limit": quota_info["global_neurons_limit"],
        },
        **quota_info,
    }


@router.post("/projects/{project_id}/authorize-ai")
def set_project_ai_authorization(
    project_id: uuid.UUID, body: AuthorizeAIInput, actor: Actor, db: DB
) -> dict[str, Any]:
    project = project_access(db, actor, project_id, roles={"ba", "pm"}, admin=True)
    project.ai_processing_authorized = body.authorized
    db.add(project)
    db.commit()
    db.refresh(project)
    action = "ai_processing_authorized" if body.authorized else "ai_processing_revoked"
    audit(
        db, f"project.{action}", actor, project=project.id, authorized=body.authorized
    )
    return {
        "message": f"External AI processing {'authorized' if body.authorized else 'revoked'} for project",
        "project_id": str(project.id),
        "ai_processing_authorized": project.ai_processing_authorized,
    }


@router.get("/projects/{project_id}/documents/{document_id}/criteria")
def list_document_criteria(
    project_id: uuid.UUID, document_id: uuid.UUID, actor: Actor, db: DB
):
    project = project_access(db, actor, project_id)
    doc = db.get(Document, document_id)
    if not doc or doc.project_id != project.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return db.exec(
        select(AcceptanceCriterion)
        .where(AcceptanceCriterion.document_id == doc.id)
        .order_by(AcceptanceCriterion.key)
    ).all()


@router.post("/projects/{project_id}/documents/{document_id}/criteria", status_code=201)
def create_manual_criterion(
    project_id: uuid.UUID,
    document_id: uuid.UUID,
    payload: CriterionCreateInput,
    actor: Actor,
    db: DB,
):
    project = project_access(db, actor, project_id, roles={"ba", "pm"}, admin=True)
    doc = db.get(Document, document_id)
    if not doc or doc.project_id != project.id:
        raise HTTPException(status_code=404, detail="Document not found")

    # Baseline Immutability Guard (FUNC-005)
    if is_document_locked(db, doc.id):
        raise HTTPException(
            status_code=409,
            detail="Approved requirement baseline is locked and immutable. Adding criteria to an approved document version is prohibited.",
        )

    crit = AcceptanceCriterion(
        document_id=doc.id,
        project_id=project.id,
        key=payload.key,
        title=payload.title,
        criterion_text=payload.criterion_text,
        source_location=payload.source_location,
        source_excerpt=payload.source_excerpt or payload.criterion_text,
        is_mandatory=payload.is_mandatory,
        ambiguity=payload.ambiguity,
        missing_details=payload.missing_details,
        status="reviewed",
        reviewed_by=actor.id,
    )
    db.add(crit)
    db.commit()
    db.refresh(crit)
    audit(
        db,
        "criterion_created",
        actor,
        project=project.id,
        object_id=crit.id,
        key=crit.key,
    )
    return crit


@router.put("/projects/{project_id}/criteria/{criterion_id}")
def update_criterion(
    project_id: uuid.UUID,
    criterion_id: uuid.UUID,
    payload: CriterionUpdateInput,
    actor: Actor,
    db: DB,
):
    project = project_access(db, actor, project_id, roles={"ba", "pm"}, admin=True)
    crit = db.get(AcceptanceCriterion, criterion_id)
    if not crit or crit.project_id != project.id:
        raise HTTPException(status_code=404, detail="Acceptance criterion not found")

    updated = update_criterion_review(
        db, crit.id, actor.id, payload.model_dump(exclude_unset=True)
    )
    audit(
        db,
        "criterion_updated",
        actor,
        project=project.id,
        object_id=crit.id,
        key=crit.key,
        status=crit.status,
    )
    return updated


@router.delete("/projects/{project_id}/criteria/{criterion_id}", status_code=204)
def delete_criterion(
    project_id: uuid.UUID, criterion_id: uuid.UUID, actor: Actor, db: DB
):
    project = project_access(db, actor, project_id, roles={"ba", "pm"}, admin=True)
    crit = db.get(AcceptanceCriterion, criterion_id)
    if not crit or crit.project_id != project.id:
        raise HTTPException(status_code=404, detail="Acceptance criterion not found")

    if is_document_locked(db, crit.document_id):
        raise HTTPException(
            status_code=409,
            detail="Approved requirement baseline is locked and immutable. Deleting criteria from an approved document version is prohibited.",
        )

    key = crit.key
    db.delete(crit)
    db.commit()
    audit(
        db,
        "criterion_deleted",
        actor,
        project=project.id,
        object_id=criterion_id,
        key=key,
    )


@router.post("/projects/{project_id}/documents/{document_id}/approve")
def approve_document(
    project_id: uuid.UUID, document_id: uuid.UUID, actor: Actor, db: DB
):
    # Only BA or Admin can approve requirements
    project = project_access(db, actor, project_id, roles={"ba"}, admin=True)
    doc = db.get(Document, document_id)
    if not doc or doc.project_id != project.id:
        raise HTTPException(status_code=404, detail="Document not found")

    version = approve_document_version(db, doc, actor.id)
    audit(
        db,
        "document_version_approved",
        actor,
        project=project.id,
        object_id=version.id,
        version_number=version.version_number,
    )
    return version


@router.get("/projects/{project_id}/documents/{document_id}/coverage")
def get_coverage(project_id: uuid.UUID, document_id: uuid.UUID, actor: Actor, db: DB):
    project = project_access(db, actor, project_id)
    doc = db.get(Document, document_id)
    if not doc or doc.project_id != project.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return calculate_requirement_coverage(db, doc.id)
