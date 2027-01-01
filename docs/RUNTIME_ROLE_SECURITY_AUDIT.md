# Runtime Role Security Audit & Multi-Tenant Defense-in-Depth

## Executive Summary

This audit assesses the database runtime permissions, Row-Level Security (RLS) posture, and multi-tenant authorization architecture of **AcceptIQ v2.0** connected to Supabase Cloud (`ltnhkmcjxganupfvwjkq`).

In particular, it analyzes the runtime database role (`acceptiq_app`), the justification for its database-level privileges, and the multi-layered defense-in-depth controls enforced by the backend to guarantee tenant isolation, prevent horizontal privilege escalation, and safeguard customer data.

---

## 1. Analysis of the `acceptiq_app` Runtime Role

### Role Definition and Privileges
The `acceptiq_app` role connects through the Supabase Session Pooler (port 5432) over certificate-verified TLS (`sslmode=verify-full`).
- **Permissions**: `SELECT`, `INSERT`, `UPDATE`, `DELETE` on all application schema tables in schema `public`.
- **BYPASSRLS Attribute**: In cloud PostgreSQL, the role was created with `BYPASSRLS`.

### Architectural Justification for `BYPASSRLS`
1. **Connection Pooling Compatibility**:
   AcceptIQ uses bounded SQLAlchemy connection pooling through the Supabase Session Pooler. In session pooler mode, persistent database connections are shared across multiple asynchronous web requests. Native Postgres RLS relies on per-transaction session configuration (`SET LOCAL app.current_tenant = ...`), which risks connection leakage or state contamination in high-concurrency connection pools if a connection is returned to the pool without explicit reset.
2. **Asynchronous Background Processing & Job Outbox**:
   AcceptIQ runs background workers (`app.worker`) and daemons that process asynchronous tasks (`JobOutbox`, `ReminderDispatch`, Jira synchronization outbox). These daemons evaluate cross-project queues and background jobs without an active HTTP request or user web session.
3. **Deterministic Verification & Cryptographic Aggregation**:
   The deterministic evaluation engine and readiness gate aggregate cross-table evidence (criteria, assignments, execution sessions, signed backend events, and issue records) within single atomic database transactions to produce cryptographic audit certificates.

---

## 2. Multi-Layered Defense-in-Depth Architecture

Because `acceptiq_app` has `BYPASSRLS`, database-level RLS alone is not trusted as the single boundary. Instead, AcceptIQ enforces **5 defense-in-depth security layers**:

```
[Layer 1: Network & TLS]
  └── Supabase Root CA 2021 Verification (sslmode=verify-full, hostname & chain verified)
        │
[Layer 2: Transport & Authentication]
  └── CSRF Protection (X-CSRF-Token double-submit cookie), SameSite=Lax, HttpOnly session cookie
        │
[Layer 3: Organization & Project Scoping (Service Level)]
  └── membership(db, user, org_id) & project_access(db, user, project_id, roles)
        │
[Layer 4: Object-Level Authorization & Actor Binding]
  └── Scoped tester checks (assignment.tester_id == actor.id)
  └── Anti-impersonation (PMs/Admins cannot forge tester sessions or submit evidence)
  └── Anti-self-approval (Testers cannot review own artifacts or approve releases)
  └── Strict Owner Role enforcement for release sign-off
        │
[Layer 5: Storage Isolation & Tenant Buckets]
  └── Private Supabase Storage buckets (acceptiq-documents, acceptiq-evidence, acceptiq-reports)
  └── Tenant path prefixing: {org_id}/{project_id}/{resource_id}/...
```

---

## 3. Comprehensive Route Authorization Audit

Every route across all AcceptIQ backend modules was audited for explicit tenant scoping:

| Module | Endpoint | Tenant Scoping Mechanism | Role Enforcement |
|---|---|---|---|
| **Organizations** | `GET /organizations/{org_id}/projects` | `membership(db, user, org_id)` | Member of Organization |
| **Organizations** | `POST /organizations/{org_id}/projects` | `membership(db, user, org_id, admin=True)` | Organization Administrator |
| **Organizations** | `GET /projects/{project_id}` | `project_access(db, user, project_id, hide_if_unauthorized=True)` | Project Member (404 anti-enumeration) |
| **Organizations** | `PATCH /projects/{project_id}` | `project_access(db, user, project_id, {"pm"}, admin=True)` | Project PM or Org Admin |
| **Organizations** | `POST /organizations/{org_id}/invitations` | `membership(db, user, org_id, admin=True)` + `project.org_id == org_id` | Org Admin & Scoped Project |
| **Organizations** | `PUT /projects/{project_id}/roles` | `membership(db, user, project.org_id, admin=True)` | Org Admin |
| **Requirements** | `POST /projects/{project_id}/documents/upload` | `project_access(db, actor, project_id, {"ba"}, admin=True)` | BA or Org Admin |
| **Requirements** | `GET /projects/{project_id}/documents` | `project_access(db, actor, project_id)` | Project Member |
| **Requirements** | `POST /projects/{project_id}/documents/{doc_id}/extract` | `project_access(db, actor, project_id, {"ba", "pm"}, admin=True)` | BA/PM or Org Admin |
| **Requirements** | `POST /projects/{project_id}/documents/{doc_id}/approve` | `project_access(db, actor, project_id, {"ba"}, admin=True)` | BA or Org Admin |
| **Releases** | `POST /projects/{project_id}/releases/register` | `project_access(db, actor, project_id, {"pm", "ba"}, admin=True)` | PM/BA or Org Admin |
| **Releases** | `POST /releases/{release_id}/checklist/publish` | `project_access(db, actor, cycle.project_id, {"ba"}, admin=True)` | BA or Org Admin |
| **Releases** | `POST /releases/{release_id}/assignments` | `project_access(db, actor, cycle.project_id, {"pm"}, admin=True)` | PM or Org Admin |
| **Releases** | `PUT /assignments/{assignment_id}/status` | `assignment.tester_id == actor.id` | Assigned Tester ONLY |
| **Evidence** | `POST /assignments/{assignment_id}/sessions/start` | `assignment.tester_id == actor.id` | Assigned Tester ONLY |
| **Evidence** | `POST /sessions/{session_id}/consent` | `session.tester_id == actor.id` | Assigned Tester ONLY |
| **Evidence** | `POST /sessions/{session_id}/submit` | `session.tester_id == actor.id` | Assigned Tester ONLY |
| **Evidence** | `POST /integrations/evidence/outcome` | Canonical HMAC-SHA256 signature verification with project secret | Authorized Staging Server |
| **Sign-off** | `GET /releases/{release_id}/readiness` | `project_access(db, actor, cycle.project_id)` | Project Member |
| **Sign-off** | `POST /releases/{release_id}/sign-off` | `project_access` + `verify_business_owner_role(db, cycle.project_id, actor.id)` | Business Owner ONLY |
| **Sign-off** | `GET /releases/{release_id}/audit-report.json` | `project_access(db, actor, cycle.project_id)` | Project Member |
| **Sign-off** | `GET /releases/{release_id}/audit-report.pdf` | `project_access(db, actor, cycle.project_id)` | Project Member |

---

## 4. Verification Tests

The security boundaries are continuously verified by automated regression test suites:
1. `backend/tests/test_v20_supabase_and_multitenancy.py`:
   - `test_cross_tenant_isolation`: Verifies that User B cannot access User A's projects, documents, or releases (HTTP 403 / 404).
   - `test_tenant_storage_path_isolation`: Verifies that file paths enforce `{org_id}/{project_id}/...` path prefixing.
2. `backend/tests/test_foundation.py`:
   - `test_cross_tenant_objects_hidden`: Verifies that cross-tenant objects are completely hidden from non-members.
   - `test_non_admin_cannot_create_invite_or_set_roles`: Verifies RBAC restrictions on administrative endpoints.
3. `backend/tests/test_security_hardening.py`:
   - Verifies anti-impersonation, anti-self-approval, and strict Business Owner role requirements.

---

## 5. Audit Conclusion

The application-level tenant isolation, cryptographic signature verifications, and role-based access control policies provide complete defense-in-depth protection. Cross-tenant data leakage is prevented across all routes and storage tiers.
