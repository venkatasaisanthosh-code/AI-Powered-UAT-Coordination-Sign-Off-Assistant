import uuid
from typing import Any

from fastapi import HTTPException
from sqlmodel import Session, select

from app.core.config import settings
from app.core.storage import BUCKET_DOCUMENTS, get_tenant_storage_path, storage
from app.modules.organizations.models import Project
from app.modules.requirements.ai import (
    AIAuthorizationError,
    AIQuotaExhaustedError,
    CriterionExtractionItem,
    RequirementExtractionResult,
    extract_requirements,
)
from app.modules.requirements.models import (
    AcceptanceCriterion,
    AIExtractionCache,
    Document,
    DocumentVersion,
    utc_now,
)
from app.modules.requirements.parser import parse_document_content
from app.modules.requirements.quota import (
    check_and_reserve_quota,
    commit_quota,
    get_quota_status,
    release_quota,
)


def save_uploaded_document(
    db: Session,
    project_id: uuid.UUID,
    filename: str,
    content_type: str,
    file_bytes: bytes,
) -> Document:
    parsed_info = parse_document_content(filename, file_bytes)

    doc_id = uuid.uuid4()
    proj = db.get(Project, project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    org_id = str(proj.organization_id)
    tenant_path = get_tenant_storage_path(
        org_id, str(project_id), str(doc_id), filename
    )
    storage_path = storage.upload_file(
        bucket=BUCKET_DOCUMENTS,
        path=tenant_path,
        content=file_bytes,
        content_type=content_type,
    )

    doc = Document(
        id=doc_id,
        project_id=project_id,
        filename=filename,
        content_type=content_type,
        file_size=len(file_bytes),
        sha256=parsed_info["sha256"],
        storage_path=storage_path,
        status="parsed",
        parser_version=parsed_info["parser_version"],
        page_count=parsed_info["page_count"],
        extracted_text=parsed_info["text"],
        provenance_map=parsed_info["provenance"],
        security_flags=parsed_info["security_flags"],
    )
    db.add(doc)
    try:
        db.commit()
    except Exception:
        db.rollback()
        storage.delete_file(storage_path)
        raise
    db.refresh(doc)
    return doc


def run_extraction_for_document(
    db: Session,
    document: Document,
    mode: str = "heuristic",
    provider: str | None = None,
    model: str | None = None,
    replace_drafts: bool = False,
    authorized: bool = False,
) -> tuple[list[AcceptanceCriterion], dict[str, Any]]:
    if not document.extracted_text:
        raise HTTPException(
            status_code=400, detail="Document contains no extracted text to process"
        )

    project = db.get(Project, document.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Associated project not found")

    org_id = project.organization_id
    is_authorized = authorized or getattr(project, "ai_processing_authorized", False)
    prompt_version = "v2.3-gemma4-br"
    active_provider = provider or ("cloudflare" if mode == "live" else "heuristic")
    active_model = model or (
        settings.CLOUDFLARE_AI_MODEL
        if active_provider == "cloudflare"
        else settings.LLAMACPP_MODEL
    )

    metadata: dict[str, Any] = {
        "mode": mode,
        "provider": active_provider,
        "model": active_model if mode == "live" else "nlp-rule-extractor-v1",
        "cached": False,
        "chunks_processed": 1,
        "neurons_consumed": 0,
    }

    # 1. Caching Check (Tenancy, Document SHA-256, Model, Prompt Version)
    if mode == "live":
        cached_entry = db.exec(
            select(AIExtractionCache).where(
                AIExtractionCache.organization_id == org_id,
                AIExtractionCache.document_sha256 == document.sha256,
                AIExtractionCache.model == active_model,
                AIExtractionCache.prompt_version == prompt_version,
            )
        ).first()

        if cached_entry:
            cached_criteria = [
                CriterionExtractionItem(**item) for item in cached_entry.criteria_json
            ]
            metadata.update(
                {
                    "cached": True,
                    "provider": cached_entry.provider,
                    "model": cached_entry.model,
                    "latency_ms": 0.0,
                    "neurons_consumed": 0,
                }
            )
            result = RequirementExtractionResult(
                provider=cached_entry.provider,
                model=cached_entry.model,
                mode="live",
                criteria=cached_criteria,
                cached=True,
            )
        else:
            # 2. Check and Reserve Quota (Global 10k Neurons/day, Org budget)
            estimated_neurons = 150
            try:
                check_and_reserve_quota(
                    db,
                    org_id,
                    provider=active_provider,
                    estimated_neurons=estimated_neurons,
                )
            except AIQuotaExhaustedError as qe:
                raise HTTPException(status_code=429, detail=str(qe))

            try:
                result = extract_requirements(
                    document.extracted_text,
                    mode="live",
                    provider=active_provider,
                    model=active_model,
                    authorized=is_authorized,
                )
                actual_neurons = result.neurons_consumed or 20
                commit_quota(
                    db=db,
                    org_id=org_id,
                    provider=active_provider,
                    actual_neurons=actual_neurons,
                    estimated_neurons=estimated_neurons,
                )
                # Store in cache
                cache_record = AIExtractionCache(
                    organization_id=org_id,
                    project_id=project.id,
                    document_sha256=document.sha256,
                    provider=result.provider,
                    model=result.model,
                    prompt_version=prompt_version,
                    criteria_json=[c.model_dump() for c in result.criteria],
                    chunks_processed=result.chunks_processed,
                    total_neurons=actual_neurons,
                    total_tokens=0,
                )
                db.add(cache_record)
                db.flush()

                metadata.update(
                    {
                        "chunks_processed": result.chunks_processed,
                        "latency_ms": result.latency_ms,
                        "neurons_consumed": actual_neurons,
                    }
                )
            except AIAuthorizationError as ae:
                release_quota(
                    db,
                    org_id,
                    provider=active_provider,
                    estimated_neurons=estimated_neurons,
                )
                raise HTTPException(status_code=403, detail=str(ae))
            except AIQuotaExhaustedError as qe:
                release_quota(
                    db,
                    org_id,
                    provider=active_provider,
                    estimated_neurons=estimated_neurons,
                )
                raise HTTPException(status_code=429, detail=str(qe))
            except Exception as exc:
                release_quota(
                    db,
                    org_id,
                    provider=active_provider,
                    estimated_neurons=estimated_neurons,
                )
                raise HTTPException(status_code=503, detail=str(exc))
    else:
        # Heuristic deterministic NLP mode
        result = extract_requirements(
            document.extracted_text, mode=mode, authorized=True
        )
        metadata.update(
            {
                "provider": result.provider,
                "model": result.model,
                "mode": result.mode,
                "chunks_processed": result.chunks_processed,
            }
        )

    # Persist criteria to database
    existing = db.exec(
        select(AcceptanceCriterion).where(
            AcceptanceCriterion.document_id == document.id
        )
    ).all()

    if replace_drafts or (existing and all(c.status == "draft" for c in existing)):
        for c in existing:
            db.delete(c)
        db.flush()
        existing = []

    existing_keys = {c.key for c in existing}
    criteria_objs = []

    for item in result.criteria:
        if item.key in existing_keys:
            continue
        # Deterministic Backend Guardrail: AI outputs are strictly draft!
        # AI never approves requirements, marks human tests passed, or authorizes sign-off.
        crit = AcceptanceCriterion(
            document_id=document.id,
            project_id=document.project_id,
            key=item.key,
            title=item.title,
            criterion_text=item.criterion_text,
            source_location=item.source_location,
            source_excerpt=item.source_excerpt,
            is_mandatory=item.is_mandatory,
            ambiguity=item.ambiguity,
            missing_details=item.missing_details,
            status="draft",
            version_number=1,
            reviewed_by=None,
            reviewed_at=None,
        )
        db.add(crit)
        criteria_objs.append(crit)

    db.commit()
    persisted = db.exec(
        select(AcceptanceCriterion)
        .where(AcceptanceCriterion.document_id == document.id)
        .order_by(AcceptanceCriterion.key)
    ).all()
    metadata["criteria_count"] = len(persisted)
    metadata["quota_status"] = get_quota_status(db, org_id)

    return persisted, metadata


def is_document_locked(db: Session, document_id: uuid.UUID) -> bool:
    doc = db.get(Document, document_id)
    if doc and doc.status == "approved":
        return True
    approved_ver = db.exec(
        select(DocumentVersion).where(
            DocumentVersion.document_id == document_id,
            DocumentVersion.is_approved,
        )
    ).first()
    return approved_ver is not None


def update_criterion_review(
    db: Session,
    criterion_id: uuid.UUID,
    user_id: uuid.UUID,
    update_data: dict[str, Any],
) -> AcceptanceCriterion:
    criterion = db.get(AcceptanceCriterion, criterion_id)
    if not criterion:
        raise HTTPException(status_code=404, detail="Acceptance criterion not found")

    # Baseline Immutability Guard (FUNC-005)
    if is_document_locked(db, criterion.document_id):
        raise HTTPException(
            status_code=409,
            detail="Approved requirement baseline is locked and immutable. To modify requirements, create a new document revision.",
        )

    # Ambiguity and Approval Validation (FUNC-004)
    target_ambiguity = update_data.get("ambiguity", criterion.ambiguity)
    target_status = update_data.get("status", criterion.status)

    if target_status == "approved" and target_ambiguity in (
        "ambiguous",
        "contradictory",
    ):
        raise HTTPException(
            status_code=422,
            detail=f"Cannot approve criterion with unresolved {target_ambiguity} status. Resolve ambiguity before approving.",
        )

    if (
        target_ambiguity in ("ambiguous", "contradictory")
        and criterion.status == "approved"
        and "status" not in update_data
    ):
        criterion.status = "draft"

    allowed_fields = {
        "title",
        "criterion_text",
        "is_mandatory",
        "ambiguity",
        "missing_details",
        "status",
    }
    for k, v in update_data.items():
        if k in allowed_fields and v is not None:
            setattr(criterion, k, v)

    criterion.reviewed_by = user_id
    criterion.reviewed_at = utc_now()
    criterion.version_number += 1
    criterion.updated_at = utc_now()

    db.add(criterion)
    db.commit()
    db.refresh(criterion)
    return criterion


def approve_document_version(
    db: Session, document: Document, user_id: uuid.UUID
) -> DocumentVersion:
    criteria = db.exec(
        select(AcceptanceCriterion).where(
            AcceptanceCriterion.document_id == document.id
        )
    ).all()
    if not criteria:
        raise HTTPException(
            status_code=400,
            detail="Cannot approve document version without extracted criteria",
        )

    # Check mandatory criteria review status
    unreviewed_mandatory = [
        c
        for c in criteria
        if c.is_mandatory and c.status not in {"approved", "reviewed"}
    ]
    if unreviewed_mandatory:
        keys = ", ".join(c.key for c in unreviewed_mandatory)
        raise HTTPException(
            status_code=400,
            detail=f"Cannot approve document version: mandatory criteria unreviewed ({keys})",
        )

    # Check unresolved ambiguities on mandatory criteria (FUNC-004)
    ambiguous_mandatory = [
        c
        for c in criteria
        if c.is_mandatory and c.ambiguity in ("ambiguous", "contradictory")
    ]
    if ambiguous_mandatory:
        keys = ", ".join(c.key for c in ambiguous_mandatory)
        raise HTTPException(
            status_code=400,
            detail=f"Cannot approve document baseline: mandatory criteria have unresolved ambiguities or contradictions ({keys}). All mandatory criteria must be clear before baseline approval.",
        )

    snapshot = [c.model_dump(mode="json") for c in criteria]
    version_count = len(
        db.exec(
            select(DocumentVersion).where(DocumentVersion.document_id == document.id)
        ).all()
    )

    doc_version = DocumentVersion(
        document_id=document.id,
        version_number=version_count + 1,
        sha256=document.sha256,
        is_approved=True,
        approved_by=user_id,
        approved_at=utc_now(),
        criteria_snapshot=snapshot,
    )
    document.status = "approved"
    db.add(document)
    db.add(doc_version)
    db.commit()
    db.refresh(doc_version)
    return doc_version


def calculate_requirement_coverage(
    db: Session, document_id: uuid.UUID
) -> dict[str, Any]:
    criteria = db.exec(
        select(AcceptanceCriterion).where(
            AcceptanceCriterion.document_id == document_id
        )
    ).all()
    total = len(criteria)
    mandatory = [c for c in criteria if c.is_mandatory]
    # FUNC-004: Only criteria that are BOTH approved AND clear count towards readiness
    ready_mandatory = [
        c for c in mandatory if c.status == "approved" and c.ambiguity == "clear"
    ]
    approved = [c for c in criteria if c.status == "approved"]
    clear = [c for c in criteria if c.ambiguity == "clear"]
    ambiguous = [c for c in criteria if c.ambiguity == "ambiguous"]
    contradictory = [c for c in criteria if c.ambiguity == "contradictory"]

    mandatory_pct = (len(ready_mandatory) / len(mandatory) * 100) if mandatory else 0.0
    is_ready = (
        total > 0
        and len(ready_mandatory) == len(mandatory)
        and len(ambiguous) == 0
        and len(contradictory) == 0
    )

    return {
        "total_criteria": total,
        "mandatory_count": len(mandatory),
        "approved_count": len(approved),
        "clear_count": len(clear),
        "ambiguous_count": len(ambiguous),
        "contradictory_count": len(contradictory),
        "ready_mandatory_count": len(ready_mandatory),
        "mandatory_approved_percentage": mandatory_pct,
        "is_ready_for_cycle": is_ready,
        "unresolved_ambiguous_mandatory": [
            c.key for c in mandatory if c.ambiguity in ("ambiguous", "contradictory")
        ],
    }
