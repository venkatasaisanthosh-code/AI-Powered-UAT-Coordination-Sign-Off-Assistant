# AcceptIQ Release Checklist — PS-07

- **Document Version:** 1.1.0 — Verification Checkpoint
- **Status:** **BLOCKED — NOT RELEASE-READY**
- **Latest Verification:** 2027-01-01; see `docs/TESTING.md` for command-level results.

---

## 1. Upstream Audit & Provenance Verification
- [x] Official FastAPI Starter adopted and verified (`fastapi/full-stack-fastapi-template`).
- [x] All 10 audited upstream packages logged in `docs/REUSE_REGISTER.md`.
- [x] License compatibility verified: all components are MIT, Apache-2.0, or BSD-3-Clause.
- [x] `THIRD_PARTY_NOTICES.md` contains notices, copyrights, and original authors.
- [x] No merging of unrelated or incompatible upstream projects.

## 2. Core Functional Contract
- [x] **Requirement Studio (`/app/projects/:id/requirements`):**
  - [x] Ingests and parses Markdown, PDF, and DOCX requirement documents using Docling canonical models with page/section provenance.
  - [x] Extracts Acceptance Criteria (AC-01 through AC-13) with deterministic rules and boundary cases.
  - [x] Arbitrary BRD AI extraction supporting live LLMs (Gemini/OpenAI) and heuristic NLP fallback.
  - [x] Live AI mode strictly errors (`AIProviderError`, HTTP 503) without credentials (never falls back to silent synthetic output).
  - [x] Identifies ambiguity and security prompt injection attempts (`[SYSTEM INSTRUCTION: ...]`).
  - [x] Business Analyst review queue with approval snapshot versioning and SHA-256 digest locking.
- [x] **Release Command Center (`/app/releases/:id`):**
  - [x] Deployment webhook ingestion (`/api/v1/integrations/deployments`) with event deduplication.
  - [x] Automated checklist item generation linked directly to approved requirements.
  - [x] Checklist publishing transitions release from `draft_review` to `active`.
  - [x] Independent assignment of checklist items across business testers without lock collisions.
- [x] **Evidence Engine & ShopFlow Integration (`/app/evidence/:id`):**
  - [x] Execution sessions with one-time exchange tokens and explicit user consent.
  - [x] Full `rrweb` DOM mutation recording with sensitive data scrubbing (passwords, credit cards redacted).
  - [x] Interactive `RRWebPlayerView` session replay with speed control, timeline scrubbing, and event log inspection.
  - [x] L1 to L4 assurance tier evaluation hierarchy with AST-based safe predicate evaluation.
  - [x] ShopFlow staging target on `http://127.0.0.1:4173` with SQLite persistent database (`demo-app/data/shopflow.db`), order history, and cancellation.
  - [x] Contradictory outcome detection flags defects when backend attributes violate rule predicates (build v1.0.0 fee defect vs v2.0.0 fix).
  - [x] Evidence from old builds strictly rejected when evaluated against newer builds.
- [x] **Jira Issue Center & Background Worker (`/app/releases/:id/issues`):**
  - [x] Defect filing linked to checklist items, test assignments, and session evidence.
  - [x] Jira REST v3 integration with durable `JobOutbox` queue using `SKIP LOCKED`.
  - [x] Zero-credential `SandboxJiraAdapter` (`SIM-xxx`) for local development without live external keys.
  - [x] Standalone background worker daemon (`backend/app/worker.py`) with lease auto-recovery and retry backoff.
  - [x] Deadline reminder background worker (72h, 24h, 4h, overdue) with deduplicated Mailpit dispatch.
- [x] **Sign-Off Center (`/app/releases/:id/sign-off`):**
  - [x] Hardened deterministic readiness gate checking 100% mandatory items, assurance thresholds, and blocking on ALL unresolved/unsynced defects (critical, major, and minor).
  - [x] Human business owner authorization boundary (AI never signs off).
  - [x] Canonical JSON audit package with sorted keys and SHA-256 digest.
  - [x] Formal PDF release audit certificate generated with ReportLab.

## 3. Security & Privacy Assurance
- [x] SameSite=Lax, HttpOnly session cookies; CSRF comparison headers on mutating requests.
- [x] Server-side session revocation on logout, password change, and single-use action tokens.
- [x] Origin validation against `FRONTEND_HOST` prevents unauthorized cross-origin requests.
- [x] Multi-tenant and project-scoped isolation prevents unauthorized data visibility.
- [x] Client evidence SDK redacts credit card numbers, passwords, and tokens before ingestion.
- [x] Prompt injection defense scans and sanitizes adversarial instructions before AI processing.
- [x] Brute force rate limiting enforced on authentication routes with `Retry-After` headers.
- [ ] A hardcoded session-token fallback was removed from the staged legacy test, but remains in reachable Git history; rotation/revocation is unverified.
- [x] Full STRIDE threat model and mitigation documented in `SECURITY_AUDIT.md`.

## 4. UI/UX Quality & Responsiveness
- [x] Master specification Section 6 design tokens implemented in `frontend/src/index.css`.
- [x] Light and dark modes supported via clean semantic CSS custom properties.
- [x] No dead buttons, placeholder filler, or generic decorative AI layouts.
- [x] Linear-grade enterprise UI design across all public and authenticated routes.
- [x] Multi-viewport visual inspection verified across 6 resolutions: 360px, 390px, 768px, 1024px, 1440px, and 1920px.
- [x] 24 real browser screenshots captured and persisted in `docs/screenshots/`.
- [x] Full UI/UX audit documented in `UI_UX_AUDIT.md`.

## 5. Automated Testing Gate
- [x] Backend pytest: 169 passed, 14 warnings; focused anonymized fixture tests: 23 passed, 1 warning.
- [x] Frontend TypeScript check and production build passed; Vite reports one chunk above 500 kB.
- [x] Frontend Biome lint exited 0 with 31 warnings and 9 informational findings; remaining warnings were reviewed.
- [x] PostgreSQL 17 disposable migration verification passed for upgrade, downgrade to base, and re-upgrade to head.
- [ ] Full Playwright run is not green: 50 tests discovered and 17 failure-result contexts recorded, mainly authenticated login/setup failures (local login probes returned HTTP 401). No total pass count is asserted.
- [ ] Full backend Ruff check is not clean (656 diagnostics); the focused demo seeder Ruff check passes.
- [ ] Frontend dependency audit reports 8 vulnerabilities: 1 moderate, 5 high, and 2 critical.
- [ ] Historical token revocation and sanitized Git history remain unverified/unresolved.

## 6. Packaging & Deployment
- [x] Production Docker Compose stack configured in `docker-compose.prod.yml` (backend, worker, postgres, mailpit).
- [x] Clean release package generated: `dist/acceptiq-v1.0.0.zip` (268 files, 2.13 MB, SHA-256 `607e15a0ac59f8c88634e1f825feb19c7b0e9f8d99f61b61ca009500a920c106`).
- [x] Verified package excludes `.git`, `__pycache__`, `.venv`, `node_modules`, and local runtime data.
- [x] End-to-end 8-minute demonstration walk-through script published in `docs/DEMO_SCRIPT.md`.
- [x] Startup scripts created: `scripts/start_worker.ps1`, `scripts/start_all.ps1`.
- [x] Known limitations and external integration guidance published in `docs/KNOWN_LIMITATIONS.md`.
