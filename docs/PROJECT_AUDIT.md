# AcceptIQ project audit

## Scope and method

This audit is based on source files, route declarations, models, migrations, package manifests, Git status, and deployment files in the checkout. Historical reports were not treated as evidence of current behavior. The audit is local and static; provider-backed operations are not claimed as verified.

## Overview and stack

AcceptIQ is a modular monolith with a FastAPI API, SQLModel/SQLAlchemy persistence, Alembic migrations, a React/TypeScript SPA, a separate worker, a small TypeScript evidence SDK, and a synthetic ShopFlow application. Root package manifests show React 19, Vite 8, TanStack Query/Router, Playwright, and Biome. Python dependencies include FastAPI, Pydantic, SQLModel, Alembic, HTTPX, `pypdf`, `python-docx`, ReportLab, and Docling core. The project pins Python 3.14 in `.python-version`; lockfiles are present.

## Architecture and feature inventory

Backend modules are organized under `backend/app/modules/`:

- `organizations`: signup/login/session lifecycle, organizations, projects, memberships, invitations, roles, and activity.
- `requirements`: document upload/parsing, extraction modes, criteria review, document approval, coverage, quota, and asynchronous extraction.
- `releases`: deployment registration, release cycles, checklist publication/rule activation, assignments, tester queue, and metrics.
- `evidence`: sessions, consent, browser and rrweb events, artifacts, backend outcome ingestion, review, and submission.
- `issues`: issue records, reminder dispatch, and sync routes.
- `signoff`: readiness, approve/reject, JSON/PDF reports.
- `support`: public inquiry creation with database persistence and superuser-only detail lookup (implemented in this checkpoint).

The API router is mounted at `/api/v1`; health endpoints are `/api/v1/health/live` and `/api/v1/health/ready`. OpenAPI is exposed at `/api/v1/openapi.json` and the interactive docs at `/api/v1/docs`.

The frontend feature modules cover authentication, public pages, workspace/project operations, requirement review, releases, evidence, issues, and sign-off. Route and API behavior is implemented in `frontend/src/router.tsx`, feature modules, and the generated client. ShopFlow is a separate local demo target, not a general browser integration.

## Database

Models are SQLModel tables. Core groups include users/items; organizations, memberships, projects, project roles, sessions, action tokens, audit events and rate buckets; documents, versions, criteria, AI cache/quota; release cycles, checklist versions/items, assignments, jobs; evidence sessions/events/artifacts; issue/reminder records; approvals; and support inquiries. Alembic migrations are under `backend/app/alembic/versions/`. See [Database](DATABASE.md) for the entity map and migration status.

## AI and document processing

Requirement extraction has explicit `fixture`, `live`, and heuristic/NLP modes and Pydantic result schemas. The parser supports PDF, DOCX, TXT, and Markdown with a 10 MiB file limit and source provenance. Prompt-injection pattern detection exists, but it is a warning/filter layer rather than a general guarantee that document instructions cannot influence a model. Actual external provider calls, provider privacy terms, timeouts, and tenant authorization must be verified per deployment. Fixture output must remain labeled as fixture output.

## Authentication and security assessment

The repository contains password hashing, session/token handling, CSRF checks, project roles, tenant scoping, rate-limit code, security headers, request validation, and non-detailed 500 responses. The support inquiry route now uses a database table and protects details with superuser authorization.

**Addressed in this checkpoint:** remote storage failures now fail closed, provider exception bodies are not logged, object paths reject traversal, and document/evidence records store the adapter-returned path. Upload routes read at most 10 MiB plus one byte before rejecting oversized content. Signed reports still retain local download paths while uploading remote copies; that dual path needs consolidation.

**Addressed in this checkpoint:** the Jira adapter requires HTTPS, rejects credentials/custom ports/private IP literals, accepts Atlassian project hosts by default, and requires an explicit `JIRA_ALLOWED_HOSTS` entry for Jira Data Center. Redirect following and environment proxy inheritance are disabled. DNS-level validation and real Jira reconciliation remain unverified.

**High:** the repository's existing `main` history contains old sensitive artifacts even though they have been removed from the current tree. Do not publish that history.

**Medium:** the public support endpoint has no application-level rate limiting in its route. Add edge or application throttling before exposing it to untrusted traffic.

**Medium:** upload and parsing resource limits need runtime tests, not only source review. Private storage bucket policies, signed URL lifetime, and production IAM are environment-specific.

## Dependency and quality assessment

Root and backend manifests plus Bun/npm and uv lockfiles exist. Dependency versions include broad compatible ranges in manifests, with lockfiles intended to reproduce concrete installs. No fresh vulnerability database or license scan was available during static review. Third-party notices are present. No root `LICENSE` exists.

Backend pytest tests and frontend Playwright tests are present. There is no dedicated backend support test before this checkpoint; three were added. Current pass counts are intentionally omitted until execution. Frontend package scripts include lint and production build. No claim of full end-to-end completion is made.

## Performance and technical debt

- Several modules combine endpoint policy, persistence, and provider logic; the current module layout is a useful boundary but not consistently split into repositories/services/schemas.
- The Jira adapter is compact and needs SSRF, 429/retry, uncertain-create, and reconciliation behavior verified.
- Support retention/deletion, inquiry administration UX, and submission throttling need a policy.
- Storage's silent fallback can create split-brain behavior across replicas.
- The frontend `lint` script invokes Biome with `--write --unsafe`, so it can modify files; use a read-only check command for verification.
- Existing frontend browser suites mix public smoke coverage and journeys that expect seeded authentication or a live backend.

## Deployment readiness

Production Compose files define backend, worker, Caddy, health checks, resource caps, and persistent file volume. Environment templates exist. There is no local development Compose file at the repository root. Production connectivity, migration execution, TLS, external storage, provider integration, and current cloud health were not independently verified in this audit. Classification: **not production-ready**.

## Prioritized recommendations

1. Keep sensitive history off any public remote; create a sanitized root history and perform an independent history scan before publishing.
2. Consolidate sign-off report storage and verify remote artifact retrieval/retention.
3. Add support abuse throttling, retention/deletion, and an authorized administration workflow.
4. Run backend tests, migration upgrade/downgrade on disposable PostgreSQL, frontend checks, and browser tests in a clean environment.
5. Generate verified synthetic authenticated screenshots and select an explicit project license.
6. Verify deployment and live integrations in an authorized isolated staging environment.
