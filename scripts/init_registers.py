import csv
from pathlib import Path

base = Path("complete test")

# 1. 04_TEST_EXECUTION_REGISTER.csv
exec_headers = [
    "test_id", "run_id", "phase", "feature", "user_role",
    "organization_fixture", "project_fixture", "build", "git_commit",
    "browser", "viewport", "action", "expected_result", "actual_result",
    "status", "before_screenshot", "after_screenshot", "settled_screenshot",
    "trace_path", "api_evidence_path", "database_evidence_path", "defect_id",
    "duration_ms", "executed_at"
]
with open(base / "04_TEST_EXECUTION_REGISTER.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(exec_headers)

# 2. 06_REQUIREMENTS_TRACEABILITY_MATRIX.csv
rtm_headers = [
    "req_id", "category", "description", "source_spec_section",
    "affected_module", "verification_method", "test_case_id",
    "evidence_assurance_level", "mandatory", "status", "defect_id"
]
with open(base / "06_REQUIREMENTS_TRACEABILITY_MATRIX.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(rtm_headers)
    # Populate with the 12 Functional requirements and Journeys A-O
    journeys = [
        ("REQ-AUTH-01", "Authentication", "Secure invitation email delivery with resend and expiration", "SPEC Sec 7 FUNC-001", "organizations/auth", "Browser & API", "TC-FUNC-001", "L1", "Yes", "INVESTIGATING", "FUNC-001"),
        ("REQ-AI-01", "AI Extraction", "Dynamic source-grounded criteria extraction with zero domain contamination", "SPEC Sec 7 FUNC-002", "requirements/ai", "Browser & Unit", "TC-FUNC-002", "L1", "Yes", "FIXED_PENDING_RETEST", "FUNC-002"),
        ("REQ-AI-02", "AI Governance", "Project-level informed consent & persistent authorization toggle", "SPEC Sec 7 FUNC-003", "requirements/organizations", "Browser & API", "TC-FUNC-003", "L1", "Yes", "INVESTIGATING", "FUNC-003"),
        ("REQ-GOV-01", "Readiness Gate", "Ambiguous mandatory requirements blocked from approved baseline & readiness", "SPEC Sec 7 FUNC-004", "requirements/governance", "Browser & API", "TC-FUNC-004", "L1", "Yes", "INVESTIGATING", "FUNC-004"),
        ("REQ-GOV-02", "Baseline Immutability", "Approved requirement baseline is strictly frozen and immutable", "SPEC Sec 7 FUNC-005", "requirements/baseline", "Browser & API", "TC-FUNC-005", "L1", "Yes", "INVESTIGATING", "FUNC-005"),
        ("REQ-RULE-01", "Verification Rules", "Transparent rule review modal with predicates, boundaries, and events", "SPEC Sec 7 FUNC-006", "releases/rules", "Browser", "TC-FUNC-006", "L4", "Yes", "INVESTIGATING", "FUNC-006"),
        ("REQ-PUB-01", "Checklist Publication", "Checklist publication blocked until all mandatory rules are reviewed", "SPEC Sec 7 FUNC-007", "releases/checklist", "Browser & API", "TC-FUNC-007", "L1", "Yes", "INVESTIGATING", "FUNC-007"),
        ("REQ-ASSIGN-01", "Tester Assignment", "Strict project membership and tester role validation on assignment", "SPEC Sec 7 FUNC-008", "releases/assignments", "Browser & API", "TC-FUNC-008", "L1", "Yes", "INVESTIGATING", "FUNC-008"),
        ("REQ-TESTER-01", "Tester Workspace", "Complete tester journey with staging launch, telemetry, and evidence verification", "SPEC Sec 7 FUNC-009", "evidence/workspace", "Browser & Staging", "TC-FUNC-009", "L4", "Yes", "INVESTIGATING", "FUNC-009"),
        ("REQ-SIGN-01", "Sign-Off Gate", "Release readiness derives strictly from frozen mandatory criteria completeness", "SPEC Sec 7 FUNC-010", "releases/signoff", "Browser & API", "TC-FUNC-010", "L4", "Yes", "INVESTIGATING", "FUNC-010"),
        ("REQ-AUDIT-01", "Audit Trail", "Comprehensive append-only audit event logging for all UAT transitions", "SPEC Sec 7 FUNC-011", "organizations/audit", "Database & API", "TC-FUNC-011", "L1", "Yes", "INVESTIGATING", "FUNC-011"),
        ("REQ-INTEG-01", "Integrations", "Accurate runtime status, health pings, and telemetry for integrations", "SPEC Sec 7 FUNC-012", "integrations", "Browser & API", "TC-FUNC-012", "L1", "Yes", "INVESTIGATING", "FUNC-012"),
    ]
    for j in journeys:
        writer.writerow(j)

# 3. 09_EVIDENCE_MANIFEST.csv
manifest_headers = [
    "evidence_path", "test_id", "defect_id", "capture_timestamp",
    "file_size_bytes", "sha256_digest", "build_id", "evidence_type",
    "description"
]
with open(base / "09_EVIDENCE_MANIFEST.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(manifest_headers)

print("Initialized registers: 04, 06, 09 successfully!")
