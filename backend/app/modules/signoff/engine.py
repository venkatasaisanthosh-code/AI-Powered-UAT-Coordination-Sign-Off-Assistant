import uuid
from typing import Dict, Any, List, Tuple
from sqlmodel import Session, select
from sqlalchemy import text

from app.modules.releases.models import ReleaseCycle, ChecklistVersion, ChecklistItem, Assignment
from app.modules.requirements.models import Document, DocumentVersion, AcceptanceCriterion
from app.modules.evidence.models import ExecutionSession, EvidenceArtifact
from app.modules.issues.models import IssueRecord

ASSURANCE_TIER_RANK = {
    "none": 0,
    "L1": 1,
    "L2": 2,
    "L3": 3,
    "L4": 4
}

def evaluate_readiness_gate(
    db: Session,
    release_id: uuid.UUID
) -> Tuple[bool, List[str], Dict[str, Any]]:
    """
    Deterministically evaluates whether a release cycle satisfies all gates to proceed
    to human business owner sign-off.
    Must be called inside an active transaction.
    """
    cycle = db.get(ReleaseCycle, release_id)
    if not cycle:
        return False, ["Release cycle not found."], {}

    if cycle.status == "superseded":
        return False, ["Release cycle has been superseded by a newer deployment and cannot proceed to sign-off."], {}

    if cycle.status == "rejected":
        return False, ["Release cycle has been marked as rejected."], {}

    # 1. Fetch latest published checklist version
    checklist_ver = db.exec(
        select(ChecklistVersion)
        .where(ChecklistVersion.release_id == cycle.id)
        .where(ChecklistVersion.is_published == True)
        .order_by(ChecklistVersion.version_number.desc())
    ).first()

    if not checklist_ver:
        return False, ["No published checklist exists for this release cycle."], {}

    items = db.exec(
        select(ChecklistItem)
        .where(ChecklistItem.checklist_version_id == checklist_ver.id)
    ).all()

    assignments = db.exec(
        select(Assignment)
        .where(Assignment.release_id == cycle.id)
    ).all()

    # Group assignments by item_id to properly handle multi-tester assignments
    item_assignments_map: Dict[uuid.UUID, List[Assignment]] = {}
    for a in assignments:
        item_assignments_map.setdefault(a.item_id, []).append(a)

    issues = db.exec(
        select(IssueRecord)
        .where(IssueRecord.release_id == cycle.id)
    ).all()

    blockers: List[str] = []
    
    total_items = len(items)
    mandatory_items = [item for item in items if item.is_mandatory]
    
    # Check: Empty mandatory scope or empty checklist
    if total_items == 0:
        blockers.append("Release checklist contains zero criteria. Checklist cannot be empty.")
    if len(mandatory_items) == 0:
        blockers.append("Empty mandatory scope: Release checklist must contain at least one mandatory requirement.")

    # Check: Mandatory requirements coverage against the active approved DocumentVersion
    doc_ver = None
    if cycle.document_version_id:
        doc_ver = db.get(DocumentVersion, cycle.document_version_id)
    if not doc_ver:
        doc_ver = db.exec(
            select(DocumentVersion)
            .join(Document, Document.id == DocumentVersion.document_id)
            .where(Document.project_id == cycle.project_id, DocumentVersion.is_approved == True)
            .order_by(DocumentVersion.created_at.desc())
        ).first()

    has_project_docs = db.exec(select(Document).where(Document.project_id == cycle.project_id)).first()

    if doc_ver:
        doc_mandatory_keys = set()
        if doc_ver.criteria_snapshot and isinstance(doc_ver.criteria_snapshot, list):
            for c in doc_ver.criteria_snapshot:
                if isinstance(c, dict) and c.get("is_mandatory", True):
                    k = c.get("key")
                    if k:
                        doc_mandatory_keys.add(k)

        # Also always query AcceptanceCriterion table directly for the document
        crits = db.exec(
            select(AcceptanceCriterion)
            .where(AcceptanceCriterion.document_id == doc_ver.document_id)
        ).all()
        for c in crits:
            if c.is_mandatory and c.key:
                doc_mandatory_keys.add(c.key)

        checklist_keys = {item.criterion_key for item in items if item.criterion_key}
        missing_keys = doc_mandatory_keys - checklist_keys
        if missing_keys:
            missing_sorted = ", ".join(sorted(list(missing_keys)))
            blockers.append(
                f"Mandatory requirements coverage gap: Approved document version defines mandatory criteria ({missing_sorted}) that are missing from the published checklist."
            )
    elif cycle.status == "awaiting_requirements" or cycle.document_version_id or has_project_docs:
        blockers.append("Missing approved requirement scope: Release cycle is not linked to an approved requirement document version.")

    passed_mandatory_count = 0
    passed_total_count = 0

    # Check 1: Multi-Tester Assignment Evaluation & Assurance Verification
    for item in items:
        # Check rule activation: Heuristic rules requiring BA review must be activated by a BA before release approval
        if item.verification_rule and isinstance(item.verification_rule, dict):
            if item.verification_rule.get("requires_ba_review", False) and not item.verification_rule.get("activated", False):
                blockers.append(
                    f"Heuristic verification rule for scenario [{item.criterion_key}] requires Business Analyst review and activation before release approval."
                )

        assigns = item_assignments_map.get(item.id, [])
        required_assigns = [a for a in assigns if a.is_required]
        # If no assignments are explicitly marked required, all assignments for mandatory items are required
        if not required_assigns and item.is_mandatory:
            required_assigns = assigns

        # Check if all required assignments for this item have passed
        if required_assigns:
            all_req_passed = all(a.status == "passed" for a in required_assigns)
        else:
            all_req_passed = False

        if all_req_passed:
            passed_total_count += 1
            if item.is_mandatory:
                passed_mandatory_count += 1

        if item.is_mandatory and not assigns:
            blockers.append(f"Mandatory item [{item.criterion_key}] '{item.title}' has no assigned testers.")

        # Check assurance and evidence across all assigned sessions for this item
        required_rank = ASSURANCE_TIER_RANK.get(item.min_assurance_level, 1)
        for a in assigns:
            sessions = db.exec(
                select(ExecutionSession)
                .where(ExecutionSession.assignment_id == a.id)
                .order_by(ExecutionSession.started_at.desc())
            ).all()

            # Contradictory outcome defect check across all sessions
            for s in sessions:
                if s.verification_status == "inconsistent":
                    blockers.append(
                        f"Contradictory outcome / defect detected in session {str(s.id)[:8]} for [{item.criterion_key}]: {s.verification_reason or 'rule violation'}"
                    )

                # Check unreviewed artifacts claiming compliance
                if s.achieved_assurance_level in ("L2", "L3", "L4"):
                    sess_artifacts = db.exec(select(EvidenceArtifact).where(EvidenceArtifact.session_id == s.id)).all()
                    if sess_artifacts and not any(art.is_reviewed for art in sess_artifacts) and s.achieved_assurance_level == "L2":
                        blockers.append(
                            f"Unreviewed artifact in session {str(s.id)[:8]} for [{item.criterion_key}]: Artifacts must be reviewed by QA/lead before sign-off."
                        )

            # Comprehensive verification gate across EVERY required assignment (mandatory or optional)
            if a in required_assigns:
                if a.status != "passed":
                    blockers.append(
                        f"Required assignment on [{item.criterion_key}] for tester ({str(a.tester_id)[:8]}) is not passed (status: {a.status})."
                    )

                latest_session = sessions[0] if sessions else None
                if not latest_session:
                    if item.is_mandatory:
                        blockers.append(
                            f"Mandatory item [{item.criterion_key}] assignment for tester ({str(a.tester_id)[:8]}) has no execution session."
                        )
                    continue

                # 1. Require submitted session
                if latest_session.status != "submitted":
                    blockers.append(
                        f"Required assignment on [{item.criterion_key}] session ({str(latest_session.id)[:8]}) is {latest_session.status}, not submitted."
                    )

                # 2. Require matching build ID
                if latest_session.build_id != cycle.build_id:
                    blockers.append(
                        f"Required assignment on [{item.criterion_key}] session build ({latest_session.build_id}) does not match cycle build ({cycle.build_id})."
                    )

                # 3. Require matching cycle ID
                if latest_session.release_id != cycle.id:
                    blockers.append(
                        f"Required assignment on [{item.criterion_key}] session release ({str(latest_session.release_id)[:8]}) does not match cycle ({str(cycle.id)[:8]})."
                    )

                # 4. Synthetic fixture isolation: demo fixture evidence cannot qualify genuine non-demo releases
                if not cycle.is_demo_fixture and latest_session.is_demo_fixture:
                    blockers.append(
                        f"Synthetic fixture isolation violation: Required assignment on [{item.criterion_key}] session ({str(latest_session.id)[:8]}) is synthetic demo fixture evidence on a non-demo release."
                    )

                # 5. Require valid result and applicable verification status (must be verified; insufficient L4/L3/L2 must never satisfy)
                if latest_session.verification_status != "verified":
                    blockers.append(
                        f"Required assignment on [{item.criterion_key}] session ({str(latest_session.id)[:8]}) verification status is '{latest_session.verification_status}' (reason: {latest_session.verification_reason or 'unverified'}). Insufficient evidence cannot satisfy readiness."
                    )

                # 6. Check assurance level against policy required tier
                achieved_level = latest_session.achieved_assurance_level
                achieved_rank = ASSURANCE_TIER_RANK.get(achieved_level, 0)
                if achieved_rank < required_rank:
                    blockers.append(
                        f"Required assignment on [{item.criterion_key}] requires assurance {item.min_assurance_level}, but only {achieved_level} was achieved in session {str(latest_session.id)[:8]}."
                    )

    # Check 2: All Unresolved or Unsynced/Stale UAT Issues
    unresolved_issues = [
        iss for iss in issues
        if iss.status.lower() not in ("resolved", "closed")
    ]
    for iss in unresolved_issues:
        ref = iss.external_key or f"ID-{str(iss.id)[:8]}"
        blockers.append(f"Unresolved {iss.severity.upper()} defect [{ref}]: '{iss.title}' (status: {iss.status}). All UAT issues must be resolved before sign-off.")

    unsynced_issues = [
        iss for iss in issues
        if (not iss.external_key) or iss.status == "sync_failed" or iss.last_sync_error is not None or (isinstance(iss.sync_metadata, dict) and iss.sync_metadata.get("stale", False))
    ]
    for iss in unsynced_issues:
        ref = iss.external_key or f"ID-{str(iss.id)[:8]}"
        blockers.append(f"Unsynchronized defect [{ref}]: '{iss.title}' has not completed Jira synchronization (status: {iss.status}).")

    is_ready = len(blockers) == 0

    all_required_assigns = [a for a in assignments if a.is_required]
    passed_required_assigns = [a for a in all_required_assigns if a.status == "passed"]

    metrics = {
        "is_ready": is_ready,
        "total_items": total_items,
        "mandatory_count": len(mandatory_items),
        "passed_mandatory": passed_mandatory_count,
        "passed_total": passed_total_count,
        "total_required_assignments": len(all_required_assigns),
        "passed_required_assignments": len(passed_required_assigns),
        "open_defects_count": len(unresolved_issues),
        "critical_major_open": len([i for i in unresolved_issues if i.severity.lower() in ("critical", "major")]),
        "unsynced_count": len(unsynced_issues),
        "blockers_count": len(blockers)
    }

    return is_ready, blockers, metrics
