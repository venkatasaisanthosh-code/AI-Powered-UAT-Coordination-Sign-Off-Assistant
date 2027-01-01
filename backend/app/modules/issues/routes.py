import uuid
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel, Field
from sqlmodel import select

from app.models import User
from app.modules.organizations.service import Actor, DB, project_access, audit
from app.modules.releases.models import ReleaseCycle
from app.modules.issues.models import IssueRecord, ReminderDispatch, utc_now
from app.modules.issues.service import (
    create_issue,
    sync_issue_to_jira,
    process_jira_outbox,
    check_and_dispatch_reminders
)

router = APIRouter(prefix="", tags=["issues"])

class CreateIssueInput(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(default="")
    severity: str = Field(default="major")
    item_id: Optional[uuid.UUID] = None
    assignment_id: Optional[uuid.UUID] = None
    session_id: Optional[uuid.UUID] = None

@router.post("/releases/{release_id}/issues", status_code=201)
def report_issue(
    release_id: uuid.UUID,
    payload: CreateIssueInput,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id, roles={"tester", "pm", "owner"}, admin=True)

    issue = create_issue(
        db=db,
        release_id=release_id,
        reporter_id=actor.id,
        title=payload.title,
        description=payload.description,
        severity=payload.severity,
        item_id=payload.item_id,
        assignment_id=payload.assignment_id,
        session_id=payload.session_id
    )
    audit(db, "issue_reported", actor, project=cycle.project_id, object_id=issue.id, release_id=release_id)
    return issue

@router.get("/releases/{release_id}/issues")
def list_release_issues(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id)

    return db.exec(
        select(IssueRecord)
        .where(IssueRecord.release_id == release_id)
        .order_by(IssueRecord.created_at.desc())
    ).all()

class UpdateIssueInput(BaseModel):
    status: Optional[str] = None
    severity: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None

@router.get("/issues/{issue_id}")
def get_issue(
    issue_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    issue = db.get(IssueRecord, issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    cycle = db.get(ReleaseCycle, issue.release_id)
    if cycle:
        project_access(db, actor, cycle.project_id)

    return issue

@router.patch("/issues/{issue_id}")
def update_issue_route(
    issue_id: uuid.UUID,
    payload: UpdateIssueInput,
    actor: Actor,
    db: DB
):
    issue = db.get(IssueRecord, issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    cycle = db.exec(
        select(ReleaseCycle)
        .where(ReleaseCycle.id == issue.release_id)
        .with_for_update()
    ).first()
    if cycle:
        if cycle.status == "approved" or (cycle.status == "superseded" and payload.status not in ("resolved", "closed")):
            raise HTTPException(
                status_code=409,
                detail=f"Cannot update issues on a {cycle.status} release cycle."
            )
        project_access(db, actor, cycle.project_id, roles={"tester", "pm", "owner"}, admin=True)

    if payload.status:
        issue.status = payload.status
    if payload.severity:
        issue.severity = payload.severity
    if payload.title:
        issue.title = payload.title
    if payload.description is not None:
        issue.description = payload.description
    issue.updated_at = utc_now()
    db.add(issue)
    db.commit()
    db.refresh(issue)
    audit(db, "issue_updated", actor, project=cycle.project_id if cycle else None, object_id=issue.id, status=issue.status)
    return issue

@router.post("/issues/{issue_id}/sync")
def trigger_issue_sync(
    issue_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    issue = db.get(IssueRecord, issue_id)
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    cycle = db.get(ReleaseCycle, issue.release_id)
    if cycle:
        project_access(db, actor, cycle.project_id, roles={"tester", "pm", "owner"}, admin=True)

    issue = sync_issue_to_jira(db, issue_id)
    audit(db, "issue_synced_jira", actor, project=cycle.project_id if cycle else None, object_id=issue.id, external_key=issue.external_key)
    return issue

@router.post("/releases/{release_id}/reminders/trigger")
def trigger_reminders(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id, roles={"pm", "owner"}, admin=True)

    dispatched = check_and_dispatch_reminders(db, release_id=release_id)
    audit(db, "reminders_evaluated", actor, project=cycle.project_id, release_id=release_id, count=len(dispatched))
    return {"status": "ok", "dispatched_count": len(dispatched), "dispatched": dispatched}

@router.get("/releases/{release_id}/reminders")
def list_reminders(
    release_id: uuid.UUID,
    actor: Actor,
    db: DB
):
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Release cycle not found")

    project_access(db, actor, cycle.project_id)

    return db.exec(
        select(ReminderDispatch)
        .where(ReminderDispatch.release_id == release_id)
        .order_by(ReminderDispatch.dispatched_at.desc())
    ).all()
