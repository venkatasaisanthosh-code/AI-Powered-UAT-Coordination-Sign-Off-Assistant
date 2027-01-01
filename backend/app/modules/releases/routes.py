import os
import hmac
import hashlib
import uuid
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query, Request, Header
from pydantic import BaseModel, Field
from sqlmodel import select
from app.models import User
from app.core.config import settings
from app.modules.organizations.service import Actor, DB, project_access, audit
from app.modules.releases.models import ReleaseCycle, ChecklistVersion, ChecklistItem, Assignment
from app.modules.releases.service import (
    ingest_deployment_event,
    publish_checklist_version,
    activate_checklist_item_rule,
    create_assignment,
    update_assignment_status,
    calculate_release_metrics
)
from app.modules.organizations.models import Project, Organization

router = APIRouter(prefix="", tags=["releases"])

class DeploymentEventInput(BaseModel):
    event_id: str = Field(min_length=3, max_length=150)
    project_key: str = Field(min_length=2, max_length=20)
    build_id: str = Field(min_length=1, max_length=100)
    commit_sha: str = Field(default="", max_length=100)
    environment: str = Field(default="staging", max_length=50)
    source: str = Field(default="github-actions", max_length=100)

class ManualRegisterInput(BaseModel):
    build_id: str = Field(min_length=1, max_length=100)
    commit_sha: str = Field(default="", max_length=100)
    environment: str = Field(default="staging", max_length=50)

class AssignmentInput(BaseModel):
    item_id: uuid.UUID
    tester_id: uuid.UUID
    is_required: bool = True

class StatusUpdateInput(BaseModel):
    status: str
    notes: Optional[str] = None

@router.post("/integrations/deployments", status_code=200)
async def webhook_deployment(
    request: Request,
    payload: DeploymentEventInput,
    db: DB,
    x_signature: Optional[str] = Header(None)
):
    project = db.exec(select(Project).where(Project.key == payload.project_key)).first()
    if not project:
        raise HTTPException(status_code=404, detail=f"Project with key '{payload.project_key}' not found")

    # Strict Webhook HMAC-SHA256 signature verification
    if not x_signature:
        raise HTTPException(status_code=401, detail="Deployment webhook requires X-Signature header")

    if not project.webhook_secret:
        raise HTTPException(
            status_code=401,
            detail=f"No deployment webhook secret configured for project '{project.key}'. Webhook ingestion requires an explicit project webhook secret."
        )

    candidate_secrets: List[str] = [s.strip() for s in project.webhook_secret.split(",") if s.strip()]
    if not candidate_secrets:
        raise HTTPException(
            status_code=401,
            detail=f"No valid webhook keys found for project '{project.key}'."
        )

    raw_body = await request.body()
    clean_sig = x_signature.strip()
    if clean_sig.startswith("sha256="):
        clean_sig = clean_sig[7:]

    is_valid = False
    for secret in candidate_secrets:
        expected = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
        if hmac.compare_digest(expected, clean_sig):
            is_valid = True
            break

    if not is_valid:
        raise HTTPException(status_code=401, detail="Deployment webhook signature verification failed")

    cycle = ingest_deployment_event(
        db=db,
        project_id=project.id,
        event_id=payload.event_id,
        build_id=payload.build_id,
        commit_sha=payload.commit_sha,
        environment=payload.environment,
        source=payload.source
    )
    audit(db, "deployment_ingested", project=project.id, object_id=cycle.id, build_id=cycle.build_id, event_id=payload.event_id)
    return cycle

@router.post("/projects/{project_id}/releases/register", status_code=201)
def manual_register_release(
    project_id: uuid.UUID,
    payload: ManualRegisterInput,
    actor: Actor,
    db: DB
):
    project = project_access(db, actor, project_id, roles={"pm", "ba"}, admin=True)
    event_id = f"manual-{uuid.uuid4().hex[:12]}"
    cycle = ingest_deployment_event(
        db=db,
        project_id=project.id,
        event_id=event_id,
        build_id=payload.build_id,
        commit_sha=payload.commit_sha,
        environment=payload.environment,
        source="manual-registration"
    )
    audit(db, "release_manually_registered", actor, project=project.id, object_id=cycle.id, build_id=cycle.build_id)
    return cycle

@router.get("/projects/{project_id}/releases")
def list_releases(
    project_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    project = project_access(db, actor, project_id)
    return db.exec(select(ReleaseCycle).where(ReleaseCycle.project_id == project.id).order_by(ReleaseCycle.created_at.desc())).all()

@router.get("/releases/{release_id}")
def get_release(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")
    project_access(db, actor, cycle.project_id)
    return cycle

@router.get("/releases/{release_id}/checklist")
def get_release_checklist(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")
    project_access(db, actor, cycle.project_id)

    cl_version = db.exec(
        select(ChecklistVersion).where(ChecklistVersion.release_id == release_id).order_by(ChecklistVersion.version_number.desc())
    ).first()
    if not cl_version:
        return {"version": None, "items": []}

    items = db.exec(select(ChecklistItem).where(ChecklistItem.checklist_version_id == cl_version.id).order_by(ChecklistItem.criterion_key)).all()
    return {"version": cl_version, "items": items}

@router.post("/releases/{release_id}/checklist/publish")
def publish_checklist(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")
    project_access(db, actor, cycle.project_id, roles={"ba"}, admin=True)

    version = publish_checklist_version(db, release_id, actor.id)
    audit(db, "checklist_published", actor, project=cycle.project_id, object_id=version.id, release_id=cycle.id)
    return version

@router.post("/releases/{release_id}/checklist/items/{item_id}/activate-rule")
def activate_rule_route(
    release_id: uuid.UUID,
    item_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")
    project_access(db, actor, cycle.project_id, roles={"ba"}, admin=True)
    item = activate_checklist_item_rule(db, release_id, item_id, actor.id)
    audit(db, "verification_rule_activated", actor, project=cycle.project_id, object_id=item.id, release_id=cycle.id)
    return item

@router.post("/releases/{release_id}/assignments", status_code=201)
def assign_tester_route(
    release_id: uuid.UUID,
    payload: AssignmentInput,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")
    project_access(db, actor, cycle.project_id, roles={"pm", "ba"}, admin=True)

    assignment = create_assignment(db, release_id, payload.item_id, payload.tester_id, payload.is_required)
    audit(db, "tester_assigned", actor, project=cycle.project_id, object_id=assignment.id, tester_id=payload.tester_id)
    return assignment

@router.get("/projects/{project_id}/testers")
def list_project_testers(
    project_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    from app.modules.organizations.models import ProjectRole
    from app.models import User
    project = project_access(db, actor, project_id)

    tester_roles = db.exec(
        select(ProjectRole).where(
            ProjectRole.project_id == project.id,
            ProjectRole.role == "tester"
        )
    ).all()
    user_ids = [r.user_id for r in tester_roles]
    if not user_ids:
        return []

    users = db.exec(select(User).where(User.id.in_(user_ids))).all()
    return [{"id": str(u.id), "email": u.email, "full_name": u.full_name, "role": "tester"} for u in users]

@router.delete("/releases/{release_id}/assignments/{assignment_id}", status_code=204)
def remove_assignment(
    release_id: uuid.UUID,
    assignment_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")
    project_access(db, actor, cycle.project_id, roles={"pm", "ba"}, admin=True)

    assignment = db.get(Assignment, assignment_id)
    if not assignment or assignment.release_id != cycle.id:
        raise HTTPException(status_code=404, detail="Assignment not found")

    if cycle.status in ("approved", "superseded"):
        raise HTTPException(status_code=409, detail=f"Cannot remove assignments on a {cycle.status} release cycle.")

    tester_id = assignment.tester_id
    item_id = assignment.item_id
    db.delete(assignment)
    db.commit()
    audit(db, "tester.unassigned", actor, project=cycle.project_id, object_id=assignment_id, release_id=cycle.id, tester_id=tester_id, item_id=item_id)

@router.patch("/releases/{release_id}/assignments/{assignment_id}")
def reassign_tester(
    release_id: uuid.UUID,
    assignment_id: uuid.UUID,
    payload: AssignmentInput,
    actor: Actor,
    db: DB
):
    from app.modules.organizations.models import ProjectRole
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")
    project_access(db, actor, cycle.project_id, roles={"pm", "ba"}, admin=True)

    assignment = db.get(Assignment, assignment_id)
    if not assignment or assignment.release_id != cycle.id:
        raise HTTPException(status_code=404, detail="Assignment not found")

    if cycle.status in ("approved", "superseded"):
        raise HTTPException(status_code=409, detail=f"Cannot modify assignments on a {cycle.status} release cycle.")

    tester_role = db.exec(
        select(ProjectRole).where(
            ProjectRole.project_id == cycle.project_id,
            ProjectRole.user_id == payload.tester_id,
            ProjectRole.role == "tester"
        )
    ).first()
    if not tester_role:
        raise HTTPException(status_code=403, detail="New assignee does not have the 'tester' role on this project.")

    old_tester = assignment.tester_id
    assignment.tester_id = payload.tester_id
    assignment.is_required = payload.is_required
    assignment.updated_at = utc_now()
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    audit(db, "tester.reassigned", actor, project=cycle.project_id, object_id=assignment.id, old_tester_id=old_tester, new_tester_id=payload.tester_id)
    return assignment

@router.get("/releases/{release_id}/assignments")
def list_release_assignments(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")
    project_access(db, actor, cycle.project_id)

    assignments = db.exec(select(Assignment).where(Assignment.release_id == release_id)).all()
    return assignments

@router.get("/my-tests")
def get_my_assigned_tests(
    actor: Actor,
    db: DB,
    organization_id: uuid.UUID | None = None
):
    assignments = db.exec(select(Assignment).where(Assignment.tester_id == actor.id)).all()
    results = []
    for a in assignments:
        item = db.get(ChecklistItem, a.item_id)
        cycle = db.get(ReleaseCycle, a.release_id)
        project = db.get(Project, cycle.project_id) if cycle else None
        if organization_id and project and project.organization_id != organization_id:
            continue
        org = db.get(Organization, project.organization_id) if project else None
        results.append({
            "assignment": a,
            "item": item,
            "release": cycle,
            "project": project,
            "organization": org
        })
    return results

@router.put("/assignments/{assignment_id}/status")
def update_my_assignment_status(
    assignment_id: uuid.UUID,
    payload: StatusUpdateInput,
    actor: Actor,
    db: DB
):
    assignment = db.get(Assignment, assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    cycle = db.get(ReleaseCycle, assignment.release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    # Scoped tester check & PM bypass prevention:
    # PMs cannot mark another tester's execution as passed
    if assignment.tester_id != actor.id:
        if payload.status == "passed":
            raise HTTPException(
                status_code=403,
                detail="Project managers and administrators cannot mark another tester's execution as passed. Passing status requires genuine tester execution and evidence submission."
            )
        project_access(db, actor, cycle.project_id, roles={"pm"}, admin=True)
    else:
        project_access(db, actor, cycle.project_id, roles={"tester", "pm", "owner"}, admin=True)

    updated = update_assignment_status(db, assignment.id, actor.id, payload.status, payload.notes)
    audit(db, "assignment_status_updated", actor, project=cycle.project_id, object_id=assignment.id, status=payload.status)
    return updated

@router.get("/releases/{release_id}/metrics")
def get_release_metrics_route(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")
    project_access(db, actor, cycle.project_id)
    return calculate_release_metrics(db, release_id)
