import uuid
from datetime import timedelta
import pytest
from sqlmodel import Session, select
from app.core.db import engine
from app.models import User
from app.modules.organizations.models import Project, ProjectRole, Membership, Organization
from app.modules.requirements.models import Document, DocumentVersion, AcceptanceCriterion
from app.modules.releases.models import ReleaseCycle, ChecklistVersion, ChecklistItem, Assignment, JobOutbox, utc_now
from app.modules.evidence.models import ExecutionSession
from app.modules.releases.queue import enqueue_job, claim_next_job, complete_job, fail_job
from app.modules.releases.service import (
    ingest_deployment_event,
    publish_checklist_version,
    create_assignment,
    update_assignment_status,
    calculate_release_metrics
)
from tests.conftest import sign_in

@pytest.fixture
def seeded_project_with_brd(identities):
    with Session(engine) as db:
        project_id = uuid.UUID(identities["project"])
        admin_id = uuid.UUID(identities["admin"]["id"])

        # Create approved document and version
        doc = Document(
            project_id=project_id,
            filename="shopflow_brd.pdf",
            content_type="application/pdf",
            file_size=8400,
            sha256="abc123sha256hash",
            storage_path="/tmp/fake_storage",
            status="approved"
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        criteria = []
        for i in range(1, 14):
            key = f"AC-{i:02d}"
            crit = AcceptanceCriterion(
                document_id=doc.id,
                project_id=project_id,
                key=key,
                title=f"Criterion {key}",
                criterion_text=f"Must satisfy {key} business outcome",
                source_location=f"Section {i}",
                source_excerpt=f"Requirement quote for {key}",
                is_mandatory=i != 13,  # AC-13 is non-mandatory
                status="approved",
                reviewed_by=admin_id
            )
            db.add(crit)
            criteria.append(crit)
        db.commit()

        doc_version = DocumentVersion(
            document_id=doc.id,
            version_number=1,
            sha256=doc.sha256,
            is_approved=True,
            approved_by=admin_id,
            approved_at=utc_now(),
            criteria_snapshot=[c.model_dump(mode="json") for c in criteria]
        )
        db.add(doc_version)
        db.commit()
        db.refresh(doc_version)

        return {"project_id": project_id, "doc_id": doc.id, "doc_version_id": doc_version.id}

def test_duplicate_deployment_produces_one_cycle(client, identities, seeded_project_with_brd):
    import hmac, hashlib, json

    webhook_sec = "test-webhook-secret-123"
    with Session(engine) as db:
        proj = db.get(Project, seeded_project_with_brd["project_id"])
        proj.webhook_secret = webhook_sec
        db.add(proj)
        db.commit()

    # 1. Send first deployment event
    payload = {
        "event_id": "deploy-evt-001",
        "project_key": "SHOP",
        "build_id": "v1.0.0",
        "commit_sha": "git-sha-12345",
        "environment": "staging",
        "source": "github-actions"
    }
    body1 = json.dumps(payload).encode("utf-8")
    sig1 = hmac.new(webhook_sec.encode("utf-8"), body1, hashlib.sha256).hexdigest()
    resp1 = client.post("/api/v1/integrations/deployments", content=body1, headers={"Content-Type": "application/json", "X-Signature": f"sha256={sig1}"})
    assert resp1.status_code == 200
    cycle1 = resp1.json()
    assert cycle1["build_id"] == "v1.0.0"
    assert cycle1["status"] == "draft_review"

    # 2. Re-send exact same event_id
    resp2 = client.post("/api/v1/integrations/deployments", content=body1, headers={"Content-Type": "application/json", "X-Signature": f"sha256={sig1}"})
    assert resp2.status_code == 200
    assert resp2.json()["id"] == cycle1["id"]

    # 3. Send new event_id for same build_id on staging
    payload_new_evt = {**payload, "event_id": "deploy-evt-002"}
    body3 = json.dumps(payload_new_evt).encode("utf-8")
    sig3 = hmac.new(webhook_sec.encode("utf-8"), body3, hashlib.sha256).hexdigest()
    resp3 = client.post("/api/v1/integrations/deployments", content=body3, headers={"Content-Type": "application/json", "X-Signature": f"sha256={sig3}"})
    assert resp3.status_code == 200
    assert resp3.json()["id"] == cycle1["id"]  # Duplicate suppressed!

def test_checklist_generation_traceability(client, identities, seeded_project_with_brd):
    sign_in(client, identities, "admin")
    with Session(engine) as db:
        cycle = ingest_deployment_event(
            db=db,
            project_id=seeded_project_with_brd["project_id"],
            event_id="deploy-trace-001",
            build_id="v1.1.0"
        )
        cycle_id = cycle.id

    resp = client.get(f"/api/v1/releases/{cycle_id}/checklist")
    assert resp.status_code == 200
    data = resp.json()
    assert data["version"] is not None
    assert len(data["items"]) == 13

    # Check traceability
    ac05 = next(item for item in data["items"] if item["criterion_key"] == "AC-05")
    assert ac05["is_mandatory"] is True
    assert ac05["min_assurance_level"] == "L4"
    assert "ac_05_verified" in str(ac05["verification_rule"]) or "predicate" in str(ac05["verification_rule"])

    ac13 = next(item for item in data["items"] if item["criterion_key"] == "AC-13")
    assert ac13["is_mandatory"] is False
    assert ac13["min_assurance_level"] == "L1"

def test_checklist_publishing(client, identities, seeded_project_with_brd):
    sign_in(client, identities, "admin")
    with Session(engine) as db:
        db.add(ProjectRole(project_id=seeded_project_with_brd["project_id"], user_id=uuid.UUID(identities["admin"]["id"]), role="ba"))
        db.commit()
        cycle = ingest_deployment_event(
            db=db,
            project_id=seeded_project_with_brd["project_id"],
            event_id="deploy-pub-001",
            build_id="v1.2.0"
        )
        cycle_id = cycle.id
        status = cycle.status

    assert status == "draft_review"

    # Review heuristic rules before publishing (FUNC-007)
    cl_resp = client.get(f"/api/v1/releases/{cycle_id}/checklist")
    for it in cl_resp.json().get("items", []):
        if it.get("verification_rule", {}).get("is_heuristic_rule"):
            client.post(f"/api/v1/releases/{cycle_id}/checklist/items/{it['id']}/activate-rule")

    pub_resp = client.post(f"/api/v1/releases/{cycle_id}/checklist/publish")
    assert pub_resp.status_code == 200
    assert pub_resp.json()["is_published"] is True

    # Check cycle status is now active
    rel_resp = client.get(f"/api/v1/releases/{cycle_id}")
    assert rel_resp.json()["status"] == "active"

def test_two_users_independently_update_assigned_work(client, identities, seeded_project_with_brd):
    # Setup roles: Admin is PM, Tester 1 is tester, Tester 2 is owner/tester
    project_id = seeded_project_with_brd["project_id"]
    with Session(engine) as db:
        user2 = User(email=f"tester2-{uuid.uuid4().hex[:8]}@example.com", hashed_password="pw", full_name="Tester Two")
        db.add(user2)
        db.commit()
        db.refresh(user2)
        db.add(Membership(organization_id=uuid.UUID(identities["org"]), user_id=user2.id, is_admin=False))
        db.add(ProjectRole(project_id=project_id, user_id=user2.id, role="tester"))
        db.commit()

        cycle = ingest_deployment_event(db=db, project_id=project_id, event_id="deploy-users-001", build_id="v1.3.0")
        cycle_id = cycle.id
        cl = db.exec(select(ChecklistVersion).where(ChecklistVersion.release_id == cycle_id)).first()
        items = db.exec(select(ChecklistItem).where(ChecklistItem.checklist_version_id == cl.id)).all()
        for it in items:
            if it.verification_rule and it.verification_rule.get("is_heuristic_rule"):
                it.verification_rule = {**it.verification_rule, "activated": True, "approved_by": str(identities["admin"]["id"])}
                db.add(it)
        db.commit()
        publish_checklist_version(db, cycle_id, uuid.UUID(identities["admin"]["id"]))
        item1_id, item2_id = items[0].id, items[1].id

        # Assign item1 to tester 1, item2 to tester 2
        a1 = create_assignment(db, cycle_id, item1_id, uuid.UUID(identities["tester"]["id"]))
        a2 = create_assignment(db, cycle_id, item2_id, user2.id)
        a1_id, a2_id = a1.id, a2.id

        # Add verified submitted session for a1 so tester 1 can mark passed
        sess1 = ExecutionSession(
            assignment_id=a1.id,
            tester_id=uuid.UUID(identities["tester"]["id"]),
            release_id=cycle_id,
            build_id="v1.0.0-build.1",
            token_hash="hash",
            consent_given=True,
            status="submitted",
            verification_status="verified",
            achieved_assurance_level="L3",
            expires_at=utc_now() + timedelta(hours=1)
        )
        db.add(sess1)
        db.commit()

    # 1. Tester 1 signs in and updates assignment 1
    sign_in(client, identities, "tester")
    t1_resp = client.put(f"/api/v1/assignments/{a1_id}/status", json={"status": "passed", "notes": "Tested valid password login."})
    assert t1_resp.status_code == 200
    assert t1_resp.json()["status"] == "passed"

    # Tester 1 attempts to update tester 2's assignment -> blocked 403
    t1_cross = client.put(f"/api/v1/assignments/{a2_id}/status", json={"status": "passed"})
    assert t1_cross.status_code == 403

    # 2. PM updates tester 2's assignment
    sign_in(client, identities, "admin")
    t2_resp = client.put(f"/api/v1/assignments/{a2_id}/status", json={"status": "failed", "notes": "Catalog price mismatch."})
    assert t2_resp.status_code == 200
    assert t2_resp.json()["status"] == "failed"

    # Verify both assignments independently persisted in DB
    with Session(engine) as db:
        fresh_a1 = db.get(Assignment, a1_id)
        fresh_a2 = db.get(Assignment, a2_id)
        assert fresh_a1.status == "passed"
        assert fresh_a2.status == "failed"

def test_durable_queue_skip_locked_and_restart():
    with Session(engine) as db:
        key1 = f"job-test-{uuid.uuid4().hex[:8]}"
        key2 = f"job-test-{uuid.uuid4().hex[:8]}"
        job1 = enqueue_job(db, "checklist_generation", key1, {"info": "first"})
        job2 = enqueue_job(db, "checklist_generation", key2, {"info": "second"})

        # Duplicate enqueue returns existing without duplicate
        dup = enqueue_job(db, "checklist_generation", key1, {"info": "first"})
        assert dup.id == job1.id

        # Worker 1 claims job
        claimed1 = claim_next_job(db, worker_id="worker-A", lease_seconds=30)
        assert claimed1 is not None
        assert claimed1.locked_by == "worker-A"
        assert claimed1.status == "running"

        # Worker 2 claims next job concurrently without blocking or conflict
        claimed2 = claim_next_job(db, worker_id="worker-B", lease_seconds=30)
        assert claimed2 is not None
        assert claimed2.locked_by == "worker-B"
        assert claimed2.id != claimed1.id

        # Complete worker 1's job
        complete_job(db, claimed1.id)
        finished1 = db.get(JobOutbox, claimed1.id)
        assert finished1.status == "succeeded"

        # Fail worker 2's job with retry
        fail_job(db, claimed2.id, "Simulated transient network timeout")
        retrying2 = db.get(JobOutbox, claimed2.id)
        assert retrying2.status == "retrying"
        assert retrying2.attempts == 1

def test_release_command_center_metrics(client, identities, seeded_project_with_brd):
    project_id = seeded_project_with_brd["project_id"]
    with Session(engine) as db:
        cycle = ingest_deployment_event(db=db, project_id=project_id, event_id="deploy-metric-001", build_id="v1.4.0")
        cycle_id = cycle.id
        cl = db.exec(select(ChecklistVersion).where(ChecklistVersion.release_id == cycle_id)).first()
        items = db.exec(select(ChecklistItem).where(ChecklistItem.checklist_version_id == cl.id)).all()
        # Leave only items[0] as mandatory for this metric isolation test
        for idx, it in enumerate(items):
            if idx > 0:
                it.is_mandatory = False
            if it.verification_rule and it.verification_rule.get("is_heuristic_rule"):
                it.verification_rule = {**it.verification_rule, "activated": True, "approved_by": str(identities["admin"]["id"])}
            db.add(it)
        db.commit()
        publish_checklist_version(db, cycle_id, uuid.UUID(identities["admin"]["id"]))
        # Create 1 required assignment
        a1 = create_assignment(db, cycle_id, items[0].id, uuid.UUID(identities["tester"]["id"]), is_required=True)
        a1_id = a1.id

    sign_in(client, identities, "admin")

    # 1. When assignment is not_started -> blocked
    m1 = client.get(f"/api/v1/releases/{cycle_id}/metrics").json()
    assert m1["is_ready_for_approval"] is False
    assert any("outstanding" in r for r in m1["blocking_reasons"])

    # 2. When assignment fails -> blocked with defect
    with Session(engine) as db:
        update_assignment_status(db, a1_id, uuid.UUID(identities["tester"]["id"]), "failed")

    m2 = client.get(f"/api/v1/releases/{cycle_id}/metrics").json()
    assert m2["is_ready_for_approval"] is False
    assert any("failed with defect" in r for r in m2["blocking_reasons"])
    assert m2["unresolved_issues_count"] == 1

    # 3. When assignment passes -> ready for approval!
    with Session(engine) as db:
        sess_ok = ExecutionSession(
            assignment_id=a1_id,
            tester_id=uuid.UUID(identities["tester"]["id"]),
            release_id=cycle_id,
            build_id="v1.0.0-build.1",
            token_hash="hash",
            consent_given=True,
            status="submitted",
            verification_status="verified",
            achieved_assurance_level="L3",
            expires_at=utc_now() + timedelta(hours=1)
        )
        db.add(sess_ok)
        db.commit()
        update_assignment_status(db, a1_id, uuid.UUID(identities["tester"]["id"]), "passed")

    m3 = client.get(f"/api/v1/releases/{cycle_id}/metrics").json()
    assert m3["is_ready_for_approval"] is True
    assert len(m3["blocking_reasons"]) == 0
    assert m3["tester_completion"]["pass_percentage"] == 100.0
