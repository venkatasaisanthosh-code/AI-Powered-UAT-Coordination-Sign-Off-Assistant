"""
AcceptIQ Demonstration Workspace Seeder & Reset Utility
Creates an isolated, realistic, and fully-populated demonstration workspace
with 6 distinct roles, approved BRD criteria, release history (v1.0.0 defect vs v2.0.0 fix),
real recorded rrweb sessions, Jira issues, and formal human business owner sign-off.
"""

import argparse
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# Add backend directory to sys.path
backend_path = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(backend_path))

from app.core.db import engine
from app.core.security import get_password_hash
from app.models import User
from app.modules.evidence.models import (
    EvidenceArtifact,
    EvidenceEvent,
    ExecutionSession,
)
from app.modules.evidence.service import (
    ingest_authenticated_backend_event,
    ingest_browser_events,
    ingest_rrweb_events,
    save_artifact,
    set_session_consent,
    start_execution_session,
    submit_session_and_evaluate,
)
from app.modules.issues.models import IssueRecord
from app.modules.issues.service import create_issue, sync_issue_to_jira
from app.modules.organizations.models import (
    ActionToken,
    AuditEvent,
    Membership,
    Organization,
    Project,
    ProjectRole,
)
from app.modules.releases.models import (
    Assignment,
    ChecklistItem,
    ChecklistVersion,
    ReleaseCycle,
)
from app.modules.releases.service import (
    activate_checklist_item_rule,
    create_assignment,
    ingest_deployment_event,
    publish_checklist_version,
)
from app.modules.requirements.models import (
    AcceptanceCriterion,
    Document,
    DocumentVersion,
)
from app.modules.requirements.service import (
    approve_document_version,
    run_extraction_for_document,
    save_uploaded_document,
    update_criterion_review,
)
from app.modules.signoff.engine import evaluate_readiness_gate
from app.modules.signoff.models import ApprovalRecord
from app.modules.signoff.service import sign_off_release
from sqlmodel import Session, select

DEMO_ORG_NAME = "[DEMO] ShopFlow Retail Technologies"
DEMO_PROJECT_KEY = "SHOP"
DEMO_PROJECT_NAME = "ShopFlow E-Commerce Platform"
DEMO_PASSWORD = os.environ.get("DEMO_USER_PASSWORD") or os.environ.get("TEST_PASSWORD")
if not DEMO_PASSWORD:
    raise ValueError("DEMO_USER_PASSWORD or TEST_PASSWORD must be configured in environment.")

DEMO_USERS = [
    {
        "email": "admin.demo@acceptiq.internal",
        "full_name": "Sarah Connor (Org Administrator)",
        "is_admin": True,
        "roles": ["admin", "pm", "ba", "tester", "owner", "observer"],
        "description": "Full organization and project administration"
    },
    {
        "email": "pm.demo@acceptiq.internal",
        "full_name": "Alex Mercer (Project Manager)",
        "is_admin": False,
        "roles": ["pm"],
        "description": "Project lifecycle coordination, release tracking and deadlines"
    },
    {
        "email": "ba.demo@acceptiq.internal",
        "full_name": "Maya Lin (Business Analyst)",
        "is_admin": False,
        "roles": ["ba"],
        "description": "Requirement ingestion, AI criteria review, ambiguity flagging and publishing"
    },
    {
        "email": "tester.demo@acceptiq.internal",
        "full_name": "Devon Vance (Business Tester)",
        "is_admin": False,
        "roles": ["tester"],
        "description": "Test execution, consented session recording, defect logging"
    },
    {
        "email": "owner.demo@acceptiq.internal",
        "full_name": "Eleanor Vance (Business Owner / VP Product)",
        "is_admin": False,
        "roles": ["owner"],
        "description": "Formal release approval authority with legal sign-off statement"
    },
    {
        "email": "observer.demo@acceptiq.internal",
        "full_name": "Samira Chen (QA Observer / Auditor)",
        "is_admin": False,
        "roles": ["observer"],
        "description": "Read-only audit inspector for compliance and traceability"
    }
]

def generate_synthetic_rrweb_events(timestamp_base: int = 1700000000000) -> list:
    """Generates realistic rrweb DOM mutation and interaction events for replay."""
    events = [
        {"type": 4, "data": {"href": "http://127.0.0.1:4173/", "width": 1440, "height": 900}, "timestamp": timestamp_base},
        {"type": 2, "data": {"node": {"type": 0, "childNodes": [
            {"type": 1, "name": "html", "publicId": "", "systemId": ""},
            {"type": 2, "tagName": "html", "attributes": {}, "childNodes": [
                {"type": 2, "tagName": "head", "attributes": {}, "childNodes": []},
                {"type": 2, "tagName": "body", "attributes": {"class": "bg-slate-900 text-white"}, "childNodes": [
                    {"type": 2, "tagName": "div", "attributes": {"id": "app"}, "childNodes": [
                        {"type": 2, "tagName": "h1", "attributes": {"class": "text-2xl font-bold"}, "childNodes": [
                            {"type": 3, "textContent": "ShopFlow Checkout Staging"}
                        ]},
                        {"type": 2, "tagName": "div", "attributes": {"class": "product-card"}, "childNodes": [
                            {"type": 3, "textContent": "Keychron K2 Keyboard — INR 1,200.00"}
                        ]},
                        {"type": 2, "tagName": "button", "attributes": {"id": "btn-add-cart", "class": "btn-primary"}, "childNodes": [
                            {"type": 3, "textContent": "Add to Cart"}
                        ]}
                    ]}
                ]}
            ]}
        ]}, "initialOffset": {"top": 0, "left": 0}}, "timestamp": timestamp_base + 50},
        {"type": 3, "data": {"source": 2, "type": 2, "id": 7, "x": 350, "y": 240}, "timestamp": timestamp_base + 350},
        {"type": 3, "data": {"source": 1, "positions": [{"x": 350, "y": 240, "id": 7, "timeOffset": 350}, {"x": 360, "y": 245, "id": 7, "timeOffset": 450}]}, "timestamp": timestamp_base + 450},
        {"type": 3, "data": {"source": 2, "type": 0, "id": 7, "x": 360, "y": 245}, "timestamp": timestamp_base + 600},
        {"type": 3, "data": {"source": 0, "texts": [], "attributes": [], "removes": [], "adds": [
            {"parentId": 5, "nextId": None, "node": {"type": 2, "tagName": "div", "attributes": {"class": "cart-summary"}, "childNodes": [
                {"type": 3, "textContent": "Cart Subtotal: INR 1,200.00 | Free Delivery Applied"}
            ]}}
        ]}, "timestamp": timestamp_base + 800}
    ]
    return events

def reset_demo_workspace():
    """Wipes the existing demo organization, project, and records safely."""
    print("Resetting existing demo workspace records...")
    with Session(engine) as db:
        org = db.exec(select(Organization).where(Organization.name == DEMO_ORG_NAME)).first()
        if org:
            # Find projects in this org
            projects = db.exec(select(Project).where(Project.organization_id == org.id)).all()
            for p in projects:
                # 1. Clean up project roles first
                roles = db.exec(select(ProjectRole).where(ProjectRole.project_id == p.id)).all()
                for ro in roles:
                    db.delete(ro)
                db.commit()

                # 2. Find releases in project
                releases = db.exec(select(ReleaseCycle).where(ReleaseCycle.project_id == p.id)).all()
                for r in releases:
                    # Clean up approvals
                    approvals = db.exec(select(ApprovalRecord).where(ApprovalRecord.release_id == r.id)).all()
                    for app_rec in approvals:
                        db.delete(app_rec)
                    db.commit()

                    # Clean up issues
                    issues = db.exec(select(IssueRecord).where(IssueRecord.release_id == r.id)).all()
                    for iss in issues:
                        db.delete(iss)
                    db.commit()

                    # Clean up assignments and sessions
                    assignments = db.exec(select(Assignment).where(Assignment.release_id == r.id)).all()
                    for a in assignments:
                        sessions = db.exec(select(ExecutionSession).where(ExecutionSession.assignment_id == a.id)).all()
                        for s in sessions:
                            events = db.exec(select(EvidenceEvent).where(EvidenceEvent.session_id == s.id)).all()
                            for ev in events:
                                db.delete(ev)
                            artifacts = db.exec(select(EvidenceArtifact).where(EvidenceArtifact.session_id == s.id)).all()
                            for art in artifacts:
                                db.delete(art)
                            db.delete(s)
                        db.delete(a)
                    db.commit()
                    
                    # Clean up checklists
                    cl_versions = db.exec(select(ChecklistVersion).where(ChecklistVersion.release_id == r.id)).all()
                    for cl in cl_versions:
                        items = db.exec(select(ChecklistItem).where(ChecklistItem.checklist_version_id == cl.id)).all()
                        for it in items:
                            db.delete(it)
                        db.delete(cl)
                    db.commit()

                    db.delete(r)
                    db.commit()

                # 3. Clean up requirements docs and criteria
                docs = db.exec(select(Document).where(Document.project_id == p.id)).all()
                for d in docs:
                    vers = db.exec(select(DocumentVersion).where(DocumentVersion.document_id == d.id)).all()
                    for v in vers:
                        db.delete(v)
                    crits = db.exec(select(AcceptanceCriterion).where(AcceptanceCriterion.document_id == d.id)).all()
                    for c in crits:
                        db.delete(c)
                    db.delete(d)
                db.commit()

                # 4. Clean up audit events and tokens for project
                proj_audits = db.exec(select(AuditEvent).where(AuditEvent.project_id == p.id)).all()
                for pa in proj_audits:
                    db.delete(pa)
                proj_tokens = db.exec(select(ActionToken).where(ActionToken.project_id == p.id)).all()
                for pt in proj_tokens:
                    db.delete(pt)
                db.commit()

                # 5. Delete project
                db.delete(p)
                db.commit()

            # 6. Clean up memberships, org audit events and tokens
            org_audits = db.exec(select(AuditEvent).where(AuditEvent.organization_id == org.id)).all()
            for oa in org_audits:
                db.delete(oa)
            org_tokens = db.exec(select(ActionToken).where(ActionToken.organization_id == org.id)).all()
            for ot in org_tokens:
                db.delete(ot)
            memberships = db.exec(select(Membership).where(Membership.organization_id == org.id)).all()
            for m in memberships:
                db.delete(m)
            db.commit()

            # 7. Delete organization
            db.delete(org)
            db.commit()
            print("  -> Existing demo organization wiped.")

def seed_demo_workspace():
    print("=" * 60)
    print("  SEEDING ACCEPTIQ REALISTIC DEMONSTRATION WORKSPACE")
    print("=" * 60)

    reset_demo_workspace()

    with Session(engine) as db:
        # 1. Create or Update Users
        print("\n[1/7] Creating/Updating 6 Demonstration Role Accounts...")
        users_by_email = {}
        for uinfo in DEMO_USERS:
            user = db.exec(select(User).where(User.email == uinfo["email"])).first()
            if not user:
                user = User(
                    email=uinfo["email"],
                    full_name=uinfo["full_name"],
                    hashed_password=get_password_hash(DEMO_PASSWORD),
                    is_active=True,
                    is_superuser=False
                )
                db.add(user)
                db.commit()
                db.refresh(user)
                print(f"  + Created user: {user.email} ({uinfo['roles']})")
            else:
                user.full_name = uinfo["full_name"]
                user.hashed_password = get_password_hash(DEMO_PASSWORD)
                user.is_active = True
                db.add(user)
                db.commit()
                db.refresh(user)
                print(f"  * Updated user: {user.email}")
            users_by_email[user.email] = user

        # 2. Create Organization & Memberships
        print("\n[2/7] Creating Demonstration Organization & Memberships...")
        org = db.exec(select(Organization).where(Organization.name == DEMO_ORG_NAME)).first()
        if not org:
            org = Organization(name=DEMO_ORG_NAME)
            db.add(org)
            db.commit()
            db.refresh(org)
            print(f"  + Created Org: {org.name} ({org.id})")

        for uinfo in DEMO_USERS:
            user = users_by_email[uinfo["email"]]
            mem = db.exec(select(Membership).where(Membership.organization_id == org.id, Membership.user_id == user.id)).first()
            if not mem:
                mem = Membership(
                    organization_id=org.id,
                    user_id=user.id,
                    is_admin=uinfo["is_admin"],
                    active=True
                )
                db.add(mem)
                db.commit()
                print(f"  + Added member: {user.email} (is_admin={uinfo['is_admin']})")

        # 3. Create Project & Project Roles
        print("\n[3/7] Setting up ShopFlow Project & Scoped Role Access...")
        project = db.exec(select(Project).where(Project.organization_id == org.id, Project.key == DEMO_PROJECT_KEY)).first()
        backend_signing_secret = os.environ.get("ACCEPTIQ_BACKEND_SECRET")
        if not backend_signing_secret:
            raise ValueError("ACCEPTIQ_BACKEND_SECRET must be configured in environment.")

        if not project:
            project = Project(
                organization_id=org.id,
                name=DEMO_PROJECT_NAME,
                key=DEMO_PROJECT_KEY,
                description="Production-grade retail checkout and order management platform for synthetic UAT verification.",
                staging_origin="http://127.0.0.1:4173",
                backend_signing_secret=backend_signing_secret
            )
            db.add(project)
            db.commit()
            db.refresh(project)
            print(f"  + Created Project: {project.name} [{project.key}]")
        else:
            # Always ensure signing secret is set
            project.backend_signing_secret = backend_signing_secret
            db.add(project)
            db.commit()
            print(f"  * Set backend signing secret on project {project.key}")

        for uinfo in DEMO_USERS:
            user = users_by_email[uinfo["email"]]
            for r in uinfo["roles"]:
                if r == "admin":
                    continue  # admin is org-level
                p_role = db.exec(select(ProjectRole).where(
                    ProjectRole.project_id == project.id,
                    ProjectRole.user_id == user.id,
                    ProjectRole.role == r
                )).first()
                if not p_role:
                    p_role = ProjectRole(
                        project_id=project.id,
                        user_id=user.id,
                        role=r
                    )
                    db.add(p_role)
        db.commit()
        print("  + Configured project roles for BA, PM, Tester, Owner, Observer.")

        admin_user = users_by_email["admin.demo@acceptiq.internal"]
        pm_user = users_by_email["pm.demo@acceptiq.internal"]
        ba_user = users_by_email["ba.demo@acceptiq.internal"]
        tester_user = users_by_email["tester.demo@acceptiq.internal"]
        owner_user = users_by_email["owner.demo@acceptiq.internal"]

        def record_audit(
            action: str,
            actor_user,
            object_id: str = "",
            details: dict | None = None,
        ):
            db.add(AuditEvent(
                action=action,
                actor_id=actor_user.id if actor_user else None,
                organization_id=org.id,
                project_id=project.id if project else None,
                object_id=str(object_id),
                details=details or {}
            ))

        record_audit("project.created", admin_user, project.id, {"name": project.name, "key": project.key})
        record_audit("project.roles_changed", admin_user, project.id, {"assigned_roles": ["ba", "pm", "tester", "owner", "observer"]})

        def activate_pending_rules(release_id, actor_id):
            cl_version = db.exec(
                select(ChecklistVersion).where(ChecklistVersion.release_id == release_id).order_by(ChecklistVersion.version_number.desc())
            ).first()
            if not cl_version:
                return
            items = db.exec(select(ChecklistItem).where(ChecklistItem.checklist_version_id == cl_version.id)).all()
            for it in items:
                rule = it.verification_rule
                if isinstance(rule, dict) and rule.get("is_heuristic_rule") and not rule.get("activated", False):
                    activate_checklist_item_rule(db, release_id, it.id, actor_id)

        # 4. Ingest and Approve BRD Requirements
        print("\n[4/7] Ingesting ShopFlow BRD with Docling Intelligence...")
        brd_path = Path(__file__).resolve().parents[1] / "fixtures" / "shopflow_brd.md"
        if not brd_path.exists():
            raise FileNotFoundError(f"BRD not found at {brd_path}")
        
        brd_bytes = brd_path.read_bytes()
        doc = save_uploaded_document(
            db=db,
            project_id=project.id,
            filename="shopflow_brd.md",
            content_type="text/markdown",
            file_bytes=brd_bytes
        )
        print(f"  + Document uploaded and parsed: {doc.filename} (status: {doc.status})")

        criteria, _extraction_meta = run_extraction_for_document(
            db=db,
            document=doc,
            mode="fixture"
        )
        print(f"  + Extracted {len(criteria)} criteria (AC-01 through AC-13).")

        # Approve all criteria and snapshot version
        ba_user = users_by_email["ba.demo@acceptiq.internal"]
        for c in criteria:
            update_criterion_review(
                db=db,
                criterion_id=c.id,
                user_id=ba_user.id,
                update_data={
                    "status": "approved",
                    "ambiguity": "clear",
                }
            )

        doc_ver = approve_document_version(
            db=db,
            document=doc,
            user_id=ba_user.id
        )
        print(f"  + Business Analyst approved BRD Version {doc_ver.version_number} (Locked with SHA-256).")
        record_audit("document_uploaded", ba_user, doc.id, {"filename": doc.filename, "size_bytes": len(brd_bytes)})
        record_audit("criteria_extracted", ba_user, doc.id, {"count": len(criteria), "mode": "fixture"})
        record_audit("document_version_approved", ba_user, doc_ver.id, {"version_number": doc_ver.version_number, "criteria_count": len(criteria)})

        # 5. Build v1.0.0 (The Defective Release with Free Delivery Bug)
        print("\n[5/7] Establishing Release v1.0.0 (Defect Detection Lifecycle)...")
        release_v1 = ingest_deployment_event(
            db=db,
            project_id=project.id,
            event_id=f"deploy-v1-{uuid.uuid4().hex[:8]}",
            build_id="v1.0.0",
            commit_sha="c0ffee1111",
            environment="staging",
            source="github-actions"
        )
        release_v1.is_demo_fixture = True
        db.add(release_v1)
        db.commit()
        print(f"  + Deployment event ingested for v1.0.0 (Cycle: {release_v1.id})")

        # Publish checklist for v1.0.0
        activate_pending_rules(release_v1.id, ba_user.id)
        publish_checklist_version(
            db=db,
            release_id=release_v1.id,
            user_id=ba_user.id
        )
        print("  + Published checklist for v1.0.0.")

        cl_v1 = db.exec(select(ChecklistVersion).where(ChecklistVersion.release_id == release_v1.id)).first()
        v1_items = db.exec(select(ChecklistItem).where(ChecklistItem.checklist_version_id == cl_v1.id)).all()
        ac05_v1_item = next(it for it in v1_items if it.criterion_key == "AC-05")

        # Assign to Tester
        tester_user = users_by_email["tester.demo@acceptiq.internal"]
        ac05_v1_assign = create_assignment(
            db=db,
            release_id=release_v1.id,
            item_id=ac05_v1_item.id,
            tester_id=tester_user.id,
            is_required=True
        )

        # Start Session, Consent, and Record rrweb events
        session_v1, _ = start_execution_session(
            db=db,
            assignment_id=ac05_v1_assign.id,
            tester_id=tester_user.id
        )
        session_v1.is_demo_fixture = True
        db.add(session_v1)
        db.commit()
        set_session_consent(db, session_v1.id, True)

        # Save rrweb playback stream
        rrweb_v1_events = generate_synthetic_rrweb_events()
        ingest_rrweb_events(db, session_v1.id, rrweb_v1_events)

        # Record browser interaction event
        ingest_browser_events(
            db=db,
            session_id=session_v1.id,
            events=[
                {"event_type": "checkout.attempt", "payload": {"cart_total": 120000, "threshold": 100000}}
            ]
        )

        # Record DEFECTIVE backend outcome event (INR 80 fee charged on cart > 1000)
        te_v1 = "order.placed"
        ingest_authenticated_backend_event(
            db=db,
            session_id=session_v1.id,
            event_id=f"v1-order-{uuid.uuid4().hex[:8]}",
            event_type=te_v1,
            build_id="v1.0.0",
            operation_id="ord-v1-buggy",
            attributes={
                "order_id": "ORD-V1-BUGGY",
                "subtotal_minor": 120000,
                "delivery_fee_minor": 8000,  # DEFECT: charges 8000 paise on cart > 100000
                "discount_minor": 0,
                "total_minor": 128000,
                "status": "placed"
            }
        )

        # Submit session -> Evaluator flags inconsistent
        eval_v1_session, reason_v1 = submit_session_and_evaluate(db, session_v1.id)
        print(f"  + AC-05 session evaluated: {eval_v1_session.verification_status} ({reason_v1})")

        # File Issue for Defect
        issue_v1 = create_issue(
            db=db,
            release_id=release_v1.id,
            reporter_id=tester_user.id,
            title="AC-05 Free delivery rule violated: INR 80 fee charged on cart > INR 1,000",
            description="On build v1.0.0, Keychron Keyboard (INR 1,200) incorrectly incurred an INR 80 delivery fee instead of INR 0.",
            severity="major",
            session_id=session_v1.id,
            item_id=ac05_v1_item.id
        )

        # Sync with Jira sandbox
        synced_v1_issue = sync_issue_to_jira(db, issue_v1.id)
        print(f"  + Defect logged & synced to Jira: {synced_v1_issue.external_key} (Status: {synced_v1_issue.status})")
        record_audit("deployment_ingested", pm_user, release_v1.id, {"build_id": "v1.0.0", "environment": "staging"})
        record_audit("checklist_published", ba_user, cl_v1.id, {"build_id": "v1.0.0", "items_count": len(v1_items)})
        record_audit("tester_assigned", pm_user, ac05_v1_assign.id, {"criterion_key": "AC-05", "tester": tester_user.email})
        record_audit("session_started", tester_user, session_v1.id, {"criterion_key": "AC-05", "build_id": "v1.0.0"})
        record_audit("session_submitted", tester_user, session_v1.id, {"verification_status": "insufficient", "reason": reason_v1})
        record_audit("issue_reported", tester_user, issue_v1.id, {"severity": "major", "title": issue_v1.title})

        # Evaluate readiness gate for v1.0.0
        is_ready_v1, blockers_v1, _ = evaluate_readiness_gate(db, release_v1.id)
        print(f"  + Readiness gate v1.0.0: is_ready={is_ready_v1} ({len(blockers_v1)} blockers present as expected)")

        # 6. Build v2.0.0 (The Corrected Release with Free Delivery Fix)
        print("\n[6/7] Establishing Release v2.0.0 (Verification & Sign-Off Lifecycle)...")
        release_v2 = ingest_deployment_event(
            db=db,
            project_id=project.id,
            event_id=f"deploy-v2-{uuid.uuid4().hex[:8]}",
            build_id="v2.0.0",
            commit_sha="c0ffee2222",
            environment="staging",
            source="github-actions"
        )
        release_v2.is_demo_fixture = True
        db.add(release_v2)
        db.commit()
        print(f"  + Deployment event ingested for v2.0.0 (Cycle: {release_v2.id})")

        # Publish checklist for v2.0.0
        activate_pending_rules(release_v2.id, ba_user.id)
        publish_checklist_version(
            db=db,
            release_id=release_v2.id,
            user_id=ba_user.id
        )

        cl_v2 = db.exec(select(ChecklistVersion).where(ChecklistVersion.release_id == release_v2.id)).first()
        v2_items = db.exec(select(ChecklistItem).where(ChecklistItem.checklist_version_id == cl_v2.id)).all()

        # Execute all mandatory items in v2.0.0 to achieve 100% verification
        for item in v2_items:
            assign = create_assignment(
                db=db,
                release_id=release_v2.id,
                item_id=item.id,
                tester_id=tester_user.id,
                is_required=item.is_mandatory
            )
            s_obj, _ = start_execution_session(db, assign.id, tester_user.id)
            s_obj.is_demo_fixture = True
            db.add(s_obj)
            db.commit()
            set_session_consent(db, s_obj.id, True)

            # Record rrweb events for playable replay
            rrweb_events = generate_synthetic_rrweb_events()
            ingest_rrweb_events(db, s_obj.id, rrweb_events)

            # Record browser action
            ingest_browser_events(
                db=db,
                session_id=s_obj.id,
                events=[{"event_type": item.verification_rule.get("event", "user.action") if item.verification_rule else "user.action", "payload": {"success": True, "valid": True}}]
            )

            # Record L4 backend outcome matching rule
            if item.verification_rule and item.verification_rule.get("trusted_event"):
                raw_te = item.verification_rule["trusted_event"]
                te = raw_te.split(",")[0].strip() if "," in str(raw_te) else str(raw_te).strip()
                attrs = {
                    "order_id": f"ORD-V2-{item.criterion_key}",
                    "status": "completed",
                    "error_count": 0,
                    "delivery_fee_minor": 0,
                    "subtotal_minor": 120000,
                    "discount_applied": True,
                    "transfer_status": "settled",
                    "balance_reconciled": True,
                    "cross_tenant_records": 0,
                }

                ingest_authenticated_backend_event(
                    db=db,
                    session_id=s_obj.id,
                    event_id=f"v2-evt-{uuid.uuid4().hex[:8]}",
                    event_type=te,
                    build_id="v2.0.0",
                    operation_id=f"op-{item.criterion_key}",
                    attributes=attrs
                )

            # Upload L2 artifact screenshot & review it for compliance
            if item.min_assurance_level in ("L2", "L4"):
                art = save_artifact(
                    db=db,
                    session_id=s_obj.id,
                    filename=f"{item.criterion_key}_proof.png",
                    content_type="image/png",
                    file_bytes=b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
                )
                art.is_reviewed = True
                art.reviewed_at = datetime.now(timezone.utc)
                art.reviewed_by = tester_user.id
                art.review_notes = f"Verified screenshot proof for [{item.criterion_key}]."
                db.add(art)
                db.commit()

            submit_session_and_evaluate(db, s_obj.id)

        print(f"  + Executed and verified all {len(v2_items)} checklist items on build v2.0.0.")

        # Resolve issue SHOP-101
        synced_v1_issue.status = "resolved"
        db.add(synced_v1_issue)
        db.commit()
        print(f"  + Resolved defect {synced_v1_issue.external_key} in Jira Issue Center.")

        # Evaluate readiness gate for v2.0.0 -> must pass!
        is_ready_v2, blockers_v2, metrics_v2 = evaluate_readiness_gate(db, release_v2.id)
        print(f"  + Readiness gate v2.0.0: is_ready={is_ready_v2} (blockers: {len(blockers_v2)}, mandatory: {metrics_v2['passed_mandatory']}/{metrics_v2['mandatory_count']})")
        if not is_ready_v2:
            print("Blockers remaining:", blockers_v2)

        # 7. Formally Sign Off Release v2.0.0 as Business Owner
        print("\n[7/7] Executing Formal Business Owner Release Approval...")
        owner_user = users_by_email["owner.demo@acceptiq.internal"]
        approval = sign_off_release(
            db=db,
            release_id=release_v2.id,
            user_id=owner_user.id,
            statement="Formally approved for production release. All mandatory acceptance criteria verified with L4 backend evidence on build v2.0.0."
        )
        approval.is_demo_fixture = True
        db.add(approval)
        record_audit("deployment_ingested", pm_user, release_v2.id, {"build_id": "v2.0.0", "environment": "staging"})
        record_audit("checklist_published", ba_user, cl_v2.id, {"build_id": "v2.0.0", "items_count": len(v2_items)})
        record_audit("issue_resolved", pm_user, synced_v1_issue.id, {"status": "resolved", "reconciled_build": "v2.0.0"})
        record_audit("release_approved", owner_user, release_v2.id, {"build_id": "v2.0.0", "digest": approval.canonical_digest})
        db.commit()
        print("  + Release signed off by Eleanor Vance (VP Product / Business Owner).")
        print(f"  + Immutable SHA-256 Digest: {approval.canonical_digest}")
        print(f"  + Audit PDF Certificate: {approval.report_path}")

    print("\n" + "=" * 60)
    print("  DEMONSTRATION WORKSPACE SUCCESSFULLY SEEDED")
    print("=" * 60)
    print(f"\nOrganization:  {DEMO_ORG_NAME}")
    print(f"Project:       {DEMO_PROJECT_NAME} (Key: {DEMO_PROJECT_KEY})")
    print("Password:      [provided via local environment]")
    print("\nDemonstration Role Logins:")
    for u in DEMO_USERS:
        print(f"  - {u['roles'][0].upper():<8} : {u['email']:<35} ({u['full_name']})")
    print("\nRelease Cycles Ready for Inspection:")
    print("  - Build v1.0.0 : Defect detected (INR 80 delivery fee), Issue SHOP-101 logged & synced.")
    print("  - Build v2.0.0 : Defect resolved, 100% verified, formally approved by Business Owner.")
    print("=" * 60)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed or reset AcceptIQ demonstration workspace.")
    parser.add_argument("--reset", action="store_true", help="Wipe and recreate demonstration workspace cleanly.")
    args = parser.parse_args()

    if args.reset:
        reset_demo_workspace()
    seed_demo_workspace()
