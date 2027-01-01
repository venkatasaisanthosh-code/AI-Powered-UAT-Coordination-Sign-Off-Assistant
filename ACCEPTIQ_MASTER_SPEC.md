# ACCEPTIQ — MASTER PRODUCT & ENGINEERING SPECIFICATION

**Problem statement:** PS-07 — AI-Powered UAT Coordination & Sign-Off Assistant  
**Product:** AcceptIQ  
**Tagline:** From requirements to release confidence.  
**Goal:** A publishable, company-facing, evidence-backed UAT coordination platform, implemented using Google Antigravity using proven components, with complete public and authenticated experiences. This is an implementation contract, not a claim that software has already been built.

## 1. Operating instructions

Act as the lead product engineer, enterprise designer, QA engineer and security reviewer. Read this entire document; inspect current files and Git status; establish a baseline and execute the phases in order. Choose stable compatible versions and pin them. Do not stop after generating a plan. Complete locally testable features, run real tests, fix root causes, inspect actual browser screenshots, maintain checkpoint records, and continue until the release gates pass or an actual external blocker remains. Never report a feature as verified without executing an appropriate test. Do not publish, push to a public repository, spend money, create live external issues, send real email, or use production data without explicit authorization. Build deployable artifacts and configuration; perform live staging deployment only with authorized credentials and target. Preserve prior work; do not use destructive reset/clean commands. If the starter conflicts with existing functional code, preserve it and document the smallest safe integration approach rather than overwrite it.

## 2. Product charter and boundaries

When a successful deployment reaches UAT/staging, create a build-bound cycle and generate a business-readable checklist from the approved BRD/acceptance criteria (never from QA functional tests). Assign business users, track execution and verification per person, remind outstanding users, route business issues to Jira with a distinct origin, reconcile issue status, and prepare an auditable sign-off summary after all mandatory items and issues are resolved. The authorized business owner alone approves or rejects. Keep original requirements linked throughout.

Extension: evidence-backed verification distinguishes self-report, artifact support, recorded session and trusted outcome. Verification is not a guarantee of the identity, intent or honesty of the physical person. Subjective criteria require human judgment. No universal application understanding is claimed. Support instrumented browser applications and manual evidence in v1; native/mobile apps and generic browser extensions are deferred. Actual testing remains human-operated. Do not implement automatic testing, fixing, triggering retest or deployment of target applications as product features. Playwright tests of the product and its demo fixture are development QA, not an autonomous UAT product feature.

### Users and jobs

- Organization admin: invite people, manage projects, roles, connections, retention, and audit visibility. Cannot automatically approve by virtue of being admin.
- Business analyst (BA): ingest and review requirements, resolve ambiguities, approve checklist content, define expected outcomes and evidence policy.
- Project manager (PM): configure release/deadline, assign work, monitor risks, request follow-up and view integration health.
- Business tester: see assigned scenarios, explicitly start/stop a session, manually exercise staging, provide results/evidence, flag issues. Cannot approve or alter a required policy.
- Business owner: review readiness, exceptions and actual evidence, approve or reject a specific release snapshot. Must be assigned as owner/approver for the project.
- QA observer: read scoped data and associated issues; cannot impersonate business testers or approve.

Allow one person multiple explicit project roles where configured; enforce on the backend. Enforce organization and project membership on every query, object and action. Users only see appropriate projects and records. Public visitors never see company data.

## 3. Reuse strategy — fixed decision

Use the official MIT-licensed Full Stack FastAPI Template as the primary starting point if repository is empty. The goal is reuse, not codebase aggregation. Clone/download references into a separate ignored scratch directory or sibling research workspace; record exact commits and license paths; do not ship full reference clones. Inspect implementation/tests and run a minimal baseline for any component adopted. Verify license terms including dependencies, models and assets. Maintain `THIRD_PARTY_NOTICES.md`, `docs/REUSE_REGISTER.md` with upstream URL, commit/version, file path, license, modifications, intended use, validation and owner. No reuse if competition/company rules disallow it; reimplement from public behavior/specifications instead. Preserve applicable notices and attribution in distributions. Never present inherited work as original.

| Upstream | Decision | Practical use |
|---|---|---|
| https://github.com/fastapi/full-stack-fastapi-template | Adopt coherent foundation, MIT | Authentication baseline, account recovery, PostgreSQL, SQLModel/Alembic, React/Vite, Tailwind/shadcn, generated client, Docker, tests/CI. Harden auth and add project permissions. |
| https://github.com/docling-project/docling | Dependency, MIT codebase | Parse PDF/DOCX; retain page/section provenance; verify model terms and OCR availability. TXT/MD use simple native parsing. |
| https://github.com/rrweb-io/rrweb | Dependency, MIT | Consented, masked DOM recording and replay of the instrumented demo/staging app. Use open-source library locally, not hosted rrweb Cloud by default. |
| https://github.com/QAbleHQ/Tesbo-Test-Manager | Selective reuse only after source/license check; Apache-2.0 per repo | Study cycle/execution table patterns, suitable frontend components only if compatible. Do not import NestJS service/database wholesale. Preserve NOTICE if applicable. |
| https://github.com/adlerqa/wardeniq | Inspect license and source, selectively adapt compatible code/patterns | Document pipeline, structured AI generation, requirement coverage/versioning. No MongoDB/Ollama infrastructure transplant. |
| https://github.com/ecamuto/thorotest | Architecture reference only | Jira sync, audit, execution model. MIT plus Commons Clause; do not embed its code in publishable product under this plan. |
| https://github.com/rameshlakmal/TestPilot-AI | Reference; reuse only with explicit compatible license and source evidence | Generation schemas, review workflow, prompt patterns. |
| https://github.com/lobehub/acceptance | Reference or development-only QA helper, after license check | Evidence report and approval UX. Do not integrate autonomous execution into product. |
| https://github.com/kiwitcms/kiwi and https://github.com/testplanit/testplanit | Reference only | Test management UX and integrations. Avoid copyleft code incorporation in this architecture. |

Commercial workflow references (no copying proprietary code, screenshots, brand assets or UI): https://uat.studio/ , https://www.panaya.com/test-management/ , https://testpad.com/user-acceptance-testing/ .

Use existing packages for primitives: Pydantic validation, HTTPX, standard SMTP, official AI client SDKs, shadcn components, TanStack Router/Query/Table, Recharts, Lucide, Motion, Playwright, pytest, Vitest. Prefer built-in starter tools and avoid replacement of stable components. Reuse reduces work but does not eliminate integration/security/debugging obligations.

Source documentation: https://github.com/fastapi/full-stack-fastapi-template ; https://docling-project.github.io/docling/ ; https://rrweb.com/docs/guide ; https://developer.atlassian.com/cloud/jira/platform/rest/v3/ ; https://developer.atlassian.com/cloud/jira/platform/webhooks/ . Public documentation was checked while drafting; source execution, pinned versions and specific compatibility are implementation tasks.

## 4. Final architecture

Modular monolith with one FastAPI application, one React/Vite web app, PostgreSQL, one durable worker process, object storage adapter, and a separate synthetic demonstration target application. No Kubernetes, vector database, autonomous agent framework, Redis/Celery, or additional microservices unless a measured need is documented. Use generated typed API client from OpenAPI. Frontend: TypeScript strict, React, Vite, TanStack Router/Query, Tailwind, shadcn/ui, Recharts, Lucide and restrained Motion. Backend: Python compatible with selected starter, FastAPI, SQLModel/SQLAlchemy, Alembic, Pydantic, HTTPX. AI provider: GPT or Claude configured via environment, with explicit fixture mode; do not require both providers to be configured. Auth: starter password hashing/recovery primitives, harden token/session lifecycle; prefer same-origin HttpOnly Secure SameSite cookies and CSRF protection for mutations, with expiring sessions and revocation; if retaining bearer auth, document threat model and avoid persistent JS-readable production tokens. Use invite-only company workspace registration; no self-assigned privileges. SMTP and local Mailpit or starter mailcatcher; optional Slack/Teams later. Evidence storage: private local volume for development, S3-compatible private storage for deployment; no public bucket. Background jobs: durable PostgreSQL queue using transactions and worker claims with SKIP LOCKED, lease recovery, idempotent handlers and backoff. Live UI: polling with TanStack Query by default (e.g. 5–15 seconds active and on focus); SSE only if justified and tested. All times stored UTC and displayed in user's timezone. Docker Compose one-command startup; same-origin proxy for web/API. CI GitHub Actions. Use stable upstream versions and lockfiles (uv/npm as used by starter).

### System flow

```mermaid
flowchart TD
  A[BRD and acceptance criteria] --> B[Document parser and AI draft]
  B --> C[BA reviews requirements]
  D[Authenticated deployment event] --> E[Release cycle]
  C --> E
  E --> F[AI checklist draft and BA review]
  F --> G[Business tester workspace]
  G --> H[Explicit session on staging app]
  H --> I[Browser recording and authenticated backend events]
  I --> J[Deterministic evidence verification]
  G --> K[Business issue intake]
  K --> L[Jira adapter and reconciliation]
  J --> M[Readiness gate]
  L --> M
  F --> N[Durable reminder worker]
  N --> G
  M --> O[Grounded sign-off draft]
  O --> P[Human business owner approval]
  P --> Q[Versioned snapshot and audit record]
```

### Repository layout (adapt to starter conventions, do not gratuitously restructure)

```
backend/app/{api,core,models,modules}/
  modules/{organizations,requirements,releases,checklists,evidence,issues,notifications,approvals,audit,integrations,jobs,ai}/
backend/alembic/
backend/tests/
frontend/src/{routes,components,features,lib,client}/
frontend/tests/
packages/evidence-sdk/
demo-app/                     # independently runnable synthetic target
fixtures/                     # sample BRD and synthetic test data
infra/                        # compose/proxy/deploy config as appropriate
docs/
AGENTS.md
ACCEPTIQ_MASTER_SPEC.md
BUILD_PROGRESS.md
THIRD_PARTY_NOTICES.md
README.md
```

Use service boundaries for policy and transactions; thin routes, typed request/response schemas, separate provider adapters, centralized permission checks. No direct database mutations from UI. Store secrets encrypted with a deployment-managed key or secret manager, never return them to frontend. Redact logs.

## 5. Public website and identity

Brand: AcceptIQ, a precise wordmark plus original simple shield/check + linked-node motif, SVG logo and favicon. Avoid copying logos or names of reference products; verify name/domain/trademark availability before external branding launch. No fake partner logos, fake metrics, reviews, compliance badges, fabricated testimonials or unsupported claims. Original product copy. Homepage should feel like a credible B2B product, not a college dashboard or generic AI landing page.

Public routes:
- `/` — top nav (Product, How it works, Security, Docs, Sign in), prominent `Explore live demo` and `Sign in`/`Get started` CTA. Hero headline: **Know what was tested. Know what's ready.** Supporting copy: Turn business requirements into evidence-backed UAT and accountable human sign-off. Hero has a working product preview or an explicitly labeled illustrative preview, with a realistic readiness gate and requirement-to-evidence chain. Explain four stages (requirements, human testing, evidence, approval), feature cards, evidence assurance comparison, security boundaries, FAQ, footer with real links. No autoplay motion or fake counters.
- `/product` or homepage product section — overview and roles, screenshots generated from actual build, feature explanations. `/how-it-works` — actual lifecycle, integration setup and evidence limitations. `/security` — implemented controls and limitations only, no certification claims. `/docs` — user guide, SDK quickstart, Jira setup, API link when appropriate. `/privacy` and `/terms` — accurate draft policies reflecting actual data handling; label legal review pending before company production use. `/contact` — configurable real contact or honest contact availability, no dead form.
- `/login` — professional split layout: branded proof/readiness panel and accessible form, email/password, show password, recovery, validation and safe error messages. `/forgot-password`, `/reset-password`, `/invite/:token`, `/verify-email` if applicable; each real flow. `/get-started` — organization onboarding via admin-created invitation or explicitly configured self-service org registration; no role escalation. `/demo` — isolated synthetic demo only, clearly marked, rate-limited, with role selector that never operates in production data. Public anonymous demo must be isolated per visitor or disabled until isolation verified.
- 404, forbidden and service-unavailable states with working navigation.

## 6. Design system and premium UI specification

Visual identity: modern, editorial enterprise software; precision and clarity, restrained accent, high density when useful. No glassmorphism everywhere, giant gradient cards, excessive glowing borders, decorative random charts, unreadable low-contrast text, endless animation, or generic AI chatbot-first design. Use one font family (Inter or system fallback) and monospace for IDs/timestamps. If bundling font assets, check license. Build design tokens in CSS variables.

| Token | Light | Dark |
|---|---|---|
| App background | #F5F7FA | #0B111B |
| Main surface | #FFFFFF | #101A29 |
| Secondary surface | #EEF2F6 | #152235 |
| Primary text | #142236 | #EDF3FC |
| Muted text | #4B5C70 | #A6B6C9 |
| Border | #DCE3EB | #2C3A4E |
| Accent | #2357CC | #83A9FF |
| Verified/positive | #087A55 | #60D9AD |
| Warning | #9A5700 | #F3BE6A |
| Danger | #B42335 | #FF929E |

Verify actual WCAG AA contrast for text/buttons and adjust combinations if needed. Brand accent blue, positive green used for verified/pass, amber for risk, red for failure, neutral gray for pending. Never encode state by color alone: label and icon. Use 4/8 spacing scale, radii 8/12/16, subtle borders/shadows, 14px body/12px secondary minimum where readable, 24–32px page heading, 44–56px marketing hero. Focus rings, keyboard shortcuts only with discoverability, 44px mobile targets. Respect prefers-reduced-motion. Animate 120–200ms transitions for drawers, filters, progress, and meaningful state changes. No animated background behind data. Charts always show actual data and provide textual equivalent. All pages responsive at 360, 390, 768, 1024, 1440 and 1920px; no horizontal document overflow. Tables may scroll locally, mobile cards for key tasks.

App shell: 248px collapsible sidebar; top bar with breadcrumbs, project/release switcher, notifications, search (only if implemented), help, user menu, theme toggle. Main layout maximum comfortable width; persistent release scope and deadline. Mobile: drawer nav, stacked metrics, action bar; no tiny desktop replica. Use URL-based filters and deep links where practical. Empty, loading, stale data, offline, errors, permission denied and first-use states must be designed, not default blank pages.

### Signature screen: Release Command Center

A release readiness hero with `Ready for approval` or `Blocked` and concrete blocking causes, current build/BRD versions, deadline and last synchronization. Below: four primary metrics (coverage, tester completion, verification, unresolved issues), each with numerator and denominator; no conflation of passed vs verified. Lifecycle strip from BRD to human approval. Middle: requirement coverage matrix + outstanding testers/deadlines. Right panel: deterministic risk explanations and activity. A persistent `View sign-off` button shows blockers even when approval unavailable. PM/owner views prioritize blockers; tester view prioritizes next assigned scenario.

### Signature screen: Evidence Inspector

Split layout: requirement/source and expected outcome; replay with consent and availability label; timestamped event timeline; expected vs observed comparison; assurance level with plain-language explanation; missing/conflicting evidence. Toggle browser events vs authenticated backend events. Display build/session/user binding and artifact hashes without exposing secrets. Replay uses safe sandboxing and masked data; no executing captured page scripts. Manual review and audit reasons visible.

### Signature screen: Sign-Off Center

Report-like layout with release snapshot, coverage table, evidence assurance distribution, Jira issues, limitations, and source links. Sticky readiness panel lists exact blockers. Human owner reviews summary and explicitly confirms approve/reject with a reason, optionally reauthenticate before final approval. No fabricated e-signature or legal compliance claim. Approved view immutable by normal application actions; export PDF/JSON, report hash and verification metadata. New builds show old approvals as historical, not current.

### Required authenticated routes

| Route | Functional requirements |
|---|---|
| `/app` | Role-tailored command center, actual metrics, project/release switch, actionable blockers |
| `/app/projects` and `/:id` | Create/edit, membership, environment settings, project overview |
| `/app/projects/:id/requirements` | Upload, parse status, source viewer, extracted criteria, ambiguity queue, edit/approve/version history, coverage |
| `/app/projects/:id/releases` and `/:releaseId` | Build/deployment history, cycle generation status, deadline, assignment, stale evidence |
| `/app/releases/:id/checklist` | Draft/review/publish, scenario editor, required evidence policy, assignments and filters |
| `/app/my-tests` and `/:assignmentId` | Tester queue, plain instructions, expected results, session start/open staging/stop, evidence, pass/fail/blocked, issue submission |
| `/app/evidence` and `/:sessionId` | Evidence search/filters, session timeline, replay, expected vs observed, review status and rationale |
| `/app/issues` and `/:id` | Issue detail, Jira deep link, sync state, impact, linked tests, retries, reconciliation |
| `/app/notifications` | Inbox, read/unread, preferences, delivery status for authorized roles |
| `/app/releases/:id/sign-off` | Readiness, summary, approval/rejection, versioned reports and export |
| `/app/activity` | Audit, agent jobs, event timeline, filter by release/user/action; export if implemented |
| `/app/settings/profile` | Account, theme, timezone, password/session management |
| `/app/settings/team` | Invitations, memberships and roles, scoped access |
| `/app/settings/integrations` | Jira and AI connection status, SMTP, SDK keys/rotation, webhook setup, connection tests |
| `/app/settings/policies` | Evidence policy defaults, retention, reminder rules, audit access |

Route guards and direct API access tests are mandatory. Hide irrelevant navigation by role without replacing server authorization. Use confirmation dialogs for consequential operations and toasts for actual results only. No dead controls. Settings never reveal secret values after saving. Provide deep links in reports and notifications.

## 7. Data model and invariants

Use UUIDs, UTC timestamps, database foreign keys, uniqueness and check constraints, appropriate indexes and explicit transactions. Store binary evidence in object storage and metadata in PostgreSQL. Use organization_id/project_id for scope; validate child-parent scope, not only existence. Prefer versioned records over destructive editing. Migrations must support clean install and upgrade from each verified checkpoint.

| Entity | Essential fields/invariants |
|---|---|
| Organization, user, membership, project role | Unique membership, invite token hash/expiry/single use, active flags, roles scoped to project |
| Project, environment | Name/key, authorized staging origin, integration config references, business owner assignment |
| Document, document version | File hash, private object key, parser version/status, source page map, approved status |
| Acceptance criterion version | Stable criterion key, text, source page/section and excerpt, mandatory flag, ambiguity, reviewer, version |
| Deployment, release, UAT cycle | Environment, build ID, commit, event ID unique per source, approved document version, deadline, lifecycle state |
| Checklist version, item, mapping | Published snapshot, source criterion versions, plain steps, expected outcome, mandatory flag, min assurance, versioned verification rule |
| Assignment | Item, tester, required/optional, unique assignment, status, latest active result; all required assignments count |
| Execution session | Assignment, tester, release/build, checklist/policy versions, opaque token hash, nonce, consent record, expiry, state |
| Evidence artifact, event | Session, source, timestamp, type, schema, event ID, private storage reference/hash, trust tier, retention, ingestion result |
| Verification result | Session, rule version, achieved level, pass/fail/unknown/conflict, supporting event IDs, missing evidence, reason, reviewer if relevant |
| UAT issue and Jira mapping | Assignment/session/criterion, expected/actual, impact, status, external ID/key, origin, sync state, correlation ID |
| Job/outbox, delivery | Kind, payload refs, unique idempotency key, attempts, next run, lease, state, last safe error, provider acknowledgment |
| Approval snapshot and decision | Release/build/checklist/criterion versions, gate inputs/hash, summary, actor, decision time, reason, report object reference |
| Audit event | Actor/service, scoped action, object refs, server timestamp, request correlation, safe structured before/after metadata |
| AI run and integration config | Provider/model, purpose, schema version, input refs, run state, usage/latency, redacted error; encrypted secrets separately |

Use append-only-by-application audit/approval records with database permissions preventing ordinary app users from modifying them; do not claim immunity to privileged DB administrators. Retention and legal deletion policies may require deleting evidence bytes while preserving authorized minimal metadata and explicit missing-evidence indication. No raw sensitive data in audit diffs.

## 8. Lifecycle, generation and AI

### State machines

Release cycle: awaiting_requirements → generating → draft_review → active → ready → approved/rejected; allow canceled/superseded with reasons. Readiness is recalculated, not manually set. Approved is historical snapshot, not a mutable readiness flag. A duplicate deployment cannot generate another cycle. A new build creates new scope; never silently inherit prior results/approval. Simplest v1: re-confirm every required item for a new build; affected-item carry-forward deferred unless separately designed with explicit owner acceptance. Document version changes invalidate unapproved draft generation; published cycles retain frozen version and require new reviewed version/cycle to change scope.

Assignment: not_started, in_progress, passed, failed, blocked. Verification independent: no_evidence, pending_review, verified, insufficient, inconsistent, superseded. Session: active, submitted, expired, canceled. Issue: open, in_progress, resolved, reopened; sync: queued, synced, retrying, attention_required. Job: queued, running, succeeded, retrying, dead_letter. Only valid transitions, authorized actors and audit events. A verified failure is still failure; closed Jira issue alone does not turn a failed item into pass.

### Document workflow

Accept PDF/DOCX/TXT/MD with size, page/time limits, MIME/signature checks and quarantined private storage. Parse through Docling worker with resource bounds, no external fetching/unsafe active content; use native text parsing for TXT/MD. Preserve provenance and excerpt/page or section. If scan/OCR unavailable or source extraction failed, show actionable error and allow manual entry, not pretend extracted text. Do not upload documents to external AI without tenant configuration and data authorization. Treat all document content as untrusted, including embedded prompt instructions. Version source and store hashes. BA reviews criterion IDs, exact text, mandatory scope and ambiguity. Vague requirements require clarification or explicit reviewed decision, not invented assumptions.

### AI contract

Use provider adapters for GPT and Claude with validated Pydantic schemas, model configurable, output limits, retries/timeouts, trace IDs and versioned prompts. No tools with write access; no autonomous approval. Structured result for requirement extraction: `source_id, source_location, excerpt, criterion_text, title, ambiguity, missing_details`. Checklist generation: `criterion_version_ids, title, purpose, preconditions, steps[], expected_outcome, boundary_case, evidence_suggestion, unresolved_questions`. Validate all cited IDs exist, source excerpts match available text or flag, no unsupported mandatory criterion, every mandatory criterion has reviewed coverage. BA approves and publishes. AI may suggest evidence rules but cannot activate unreviewed rules. Ground sign-off generation solely in persisted snapshot fields; reject invented issue IDs, names, dates and counts; deterministic report fallback if AI unavailable. AI may draft issue summaries and analyze redacted screenshot evidence with observations/contradictions/uncertainties; it cannot assign trusted outcome status.

Modes: `live` calls configured provider and reports provider success/failure. `fixture` uses explicitly labeled deterministic fixture output only for demo/test. No silent fallback from live to fake output. Manual authoring available on provider failure. Display generation status, review and retry; record model/version, prompt template version, source hashes, latency and usage where provided. No arbitrary AI confidence percentages. Evaluate with sample BRDs containing clear, ambiguous, contradictory and malicious embedded instructions; measure coverage and unsupported additions with reviewed ground truth.

### Deployment trigger

Provide authenticated `POST /api/v1/integrations/deployments` with a documented event schema: event_id, project/environment identifier, build_id, commit_sha, deployed_at, status, source. Validate signature/credential, freshness and replay; only successful staging events create UAT cycles. Require mapped environment and approved BRD or visibly mark awaiting requirements. Queue checklist generation in same transaction as creation. Document GitHub Actions example that sends a signed event after successful deployment; no target provisioning. Manual authorized `Register deployment` action supports demo and non-CI organizations, explicitly labeled. Duplicate events return existing cycle. Audit all accepted/rejected relevant events safely.

## 9. Evidence engine — core original feature

### Session and trust model

When an assigned tester starts a test, create an authenticated execution session with server time, expiry (configurable), user, assignment, expected staging origin, build ID and frozen rule/version references. Issue short-lived opaque one-time launch exchange token; avoid persistent tokens in query strings, logs or referrers. Demo target exchanges token with backend, binds to authenticated target identity, and uses session-scoped credential. Link tester identity via explicit project-authorized mapping; without binding, do not claim identity verified. Consent screen explains exactly what is collected, scope, retention and replay visibility. Start/stop visible indicator; no recording outside active authorized target and no background device surveillance. Decline recording allows alternative policy-supported manual evidence or shows blocker. Expire/cancel sessions and reject late/replayed events as appropriate; server ingestion times authoritative for ordering/freshness, client timestamps only contextual.

### Four levels (separate from observed pass/fail)

- L1 Self-reported: tester attestation; no independent verification. Allowed only if BA policy allows. Display as self-reported, never verified execution.
- L2 Artifact-supported: screenshot/document + expected outcome review; may flag inconsistencies. A hash proves integrity after capture, not authenticity. Human reviewer required where policy specifies; no universal automatic proof.
- L3 Session-supported: authenticated session + required contextual browser events + masked rrweb replay or approved equivalent. Indicates recorded activity, not backend result or physical human identity. Replay alone cannot satisfy an objective backend rule.
- L4 Outcome-supported: authenticated server-to-server event, build/identity/session correlation, and a reviewed deterministic rule matching actual business outcome. Highest technical assurance but dependent on trust in instrumented backend and rule correctness. Must not be granted by browser events, screenshots, LLM judgment or presence of any generic success event.

Policies are versioned per scenario. Set appropriate level by criterion, not force backend telemetry for subjective assessments. For objective claims define expected event type and typed predicate; only explicit allowlisted comparison operators (eq, ne, gte, lte, in, exists, bounded time interval); no eval, arbitrary Python or SQL. Example delivery fee rule: `order.checkout_calculated` from trusted backend, `subtotal_minor > 100000 AND delivery_fee_minor == 0`, same build, session, tester and operation_id. Money uses integer minor units, currency. For failure, store verified contradictory outcome; do not reward a false pass. Multiple events may be required, correlate operation IDs; if ambiguous or asynchronous outcome not received, mark unknown/pending and wait for human follow-up. No automated retest. Distinguish evidence adequacy, observed result and tester attestation; readiness requires all policy checks and passed result with no unresolved contradictions. Require reason for review decisions; reviewer cannot manufacture trusted evidence. Approved policy changes create new versions, not retroactive bypass.

### SDK and ingestion contract

Build `packages/evidence-sdk` TypeScript integration with `startSession`, `track`, `stopSession`; implement backend integration helper and demo usage. Browser sends allowed named events and masked rrweb chunks. Backend outcomes sent from server with HMAC signature or equivalent authenticated service credential, timestamp, nonce/event ID, key ID and canonical body; compare constant time, rotate keys, enforce allowed project and environment; use TLS. Example envelope: `event_id, session_id, build_id, target_user_ref, operation_id, event_type, occurred_at, schema_version, attributes`. Validate schema/type/range, session/build/project/identity mapping, expiry, replay and payload limits. Duplicate event ID must not double-count; same ID with changed content rejected and audited. Wrong build/session cannot verify. Browser never receives server signing key. Distinguish browser vs backend trust based on authenticated route, not caller-provided field. Persist event metadata and hash, evaluation reason and source references. Authenticated event demonstrates reported backend outcome, not an independent cryptographic proof the business software itself is correct.

### rrweb and artifact privacy

Use recording only on explicitly instrumented approved origin, scoped session. Mask all input values by default, block sensitive DOM subtrees, mask sensitive text, disable collection of canvas/console/network payloads unless justified and explicitly safe; synthetic fixture only for demo. Do not record credentials, OTP, cookies, auth headers, payment details, raw keystrokes or unrelated activity. Test actual replay for leakage including dynamic elements, text nodes, error messages and URLs. Bound event chunk sizes and recording duration, handle interruptions and missing chunks; show `incomplete recording` if applicable. Replayer isolated/sandboxed; sanitize links, prevent script execution and network leakage. Private evidence download authorization, short-lived URLs, content type/disposition, upload limits, image metadata removal as appropriate. Never treat screenshots or timestamps as proof of honesty. Hash duplicate screenshots and suspicious timing are review signals only; not accusations. Retention worker deletes expired evidence safely and records metadata/limitations. Do not collect arbitrary screenshots of unrelated tabs or OS. No browser extension in v1.

## 10. Jira, notifications and risk

Jira Cloud REST v3 adapter using configured authorized service account/token or OAuth where appropriate. Discover project metadata and issue type, required fields, status mapping and priority. Use ADF where required. Scope base URL to authorized Jira host, protect SSRF (no loopback/private/link-local/metadata access and no unsafe redirects; explicit isolated local sandbox adapter separate). Issue creation is initiated by business user confirmation; AI drafts title, expected vs actual, business impact and steps, with editable fields. Persist internal issue before enqueue; add labels `uat-origin`, `business-reported` and safe project/release identifiers. Link original requirement, test, session and sanitized evidence link; no secret or private attachment sent without permission. Use correlation ID/custom field or searchable marker and reconciliation for uncertain creation; do not assume Jira supports arbitrary idempotency keys. On timeout search/verify before retry; uncertain duplicate risk becomes manual review, not blind duplicate creation. Handle 429 Retry-After, 401/403 reconfiguration, 5xx backoff, safe logging and dead-letter retries. Use supported webhook authentication configuration if available, otherwise polling; always periodically reconcile authoritative Jira state. Out-of-order events do not regress state. Local unresolved or unsynced issues block approval; Jira closure only updates issue state. Reopened issue before approval blocks readiness; after approval show historical approval and new alert, never silently rewrite approval. Production live integration requires credentials and explicit permission. `sandbox` mode visibly labeled with local issue IDs (e.g., SIM-001), separate state, never present as real Jira. In public demo sandbox gate is explicitly demo-only; in live mode unsynced issues cannot be waived.

Reminder worker: assignment notification, 72h/24h/4h before deadline, due time, overdue escalation, evidence pending, issue follow-up, ready-for-approval, decision. Configurable defaults, UTC scheduling, recipient timezone, quiet hours if configured, no duplicates. Job keys include release, recipient, event kind, schedule window/version. Re-read current state before sending; suppress completed items or obsolete schedule. Use SMTP and local development mail catcher; distinguish queued, provider accepted, failed and delivered only if provider supports actual delivery confirmation. In-app notification persists even if email unavailable. Backoff and retry, audit metadata. Reminders do not automatically run tests or fix defects.

Risk is transparent and rule-based: Critical when overdue with blockers or severe open issue; At risk when near deadline with outstanding required work or integration failures; On track when active without configured risk conditions; Ready only when all gate rules pass. Display reason, last calculation and counts. Use coverage denominator of mandatory criterion versions, completion denominator of required assignments, verification denominator of required assignments that meet policy. Distinguish executed and passed. Zero assignments cannot imply ready; empty scope is blocker. AI explanation optional, no invented probabilities.

## 11. Sign-off and audit

Readiness gate in backend, all mandatory criteria approved and covered by published items, all required assignments passed, required evidence policy satisfied, no missing/currently contradictory/stale evidence, zero open or unsynced associated UAT issues, correct active build/document/checklist versions, authorized owner available. Require at least one mandatory criterion and required assignment; pending generation/review blocks. Subjective policy-approved L1 attestation is allowed but explicitly disclosed as self-report; never relabel it as independently verified. No hidden bypass. Optional scope changes require BA review, versioning and audit; do not silently drop required items. Use transaction/row locks or serializable strategy so approval competes safely with new issue/result/deployment updates; same scoped lock discipline for all gate-changing mutations. Recompute inside transaction; idempotent approval command with snapshot version. Jira freshness policy: verify required reconciliation recent enough, fail closed when live integration stale/unavailable as configured; external system races cannot be fully eliminated, disclose that approval is an as-of snapshot. Human owner approves/rejects after reading current report; actor identity, time, reason, build and input hash captured. Rejection returns workflow to review, preserving decision history. Never allow AI or admin-only privilege to impersonate owner.

Generate deterministic report from stored data (AI narrative optional) with cover, project, release, build, requirement and checklist versions, dates, tester assignments, coverage, passes/fails/blocked, verification levels, explicit unresolved limitations, issue list and sync freshness, readiness blockers, owner decision, timestamp, report ID, SHA-256 digest of canonical snapshot, audit references. Export JSON and a readable PDF via stable server-side PDF library such as ReportLab. PDF header/footer, page numbers, page breaks, no clipping, links to authorized source records, no secrets. Download authorization and historical report consistency. Audit all key actions, approval and export, provider failure and permission events with safe metadata. Support filtered activity timeline; avoid claiming legal electronic signature/compliance without review.

## 12. Demonstration target — ShopFlow staging

Separate functional synthetic e-commerce web app, with its own auth and persisted business logic, intentionally instrumented for AcceptIQ. No real payment/customer data. Use simple React UI or starter-compatible frontend and isolated backend/module/database schema; build/run documented. Catalog, cart, coupon, checkout, order confirmation/history, cancellation/refund state. Role-bound test identity mapping and build version configured server-side. Two fixture builds: buggy v1 and corrected v2 with independently documented code behavior/config; switching build is an authorized demo control, not AcceptIQ fixing the defect. Prefer separate release snapshots; old results remain historical. Test app emits authenticated outcome events from real operations, not UI click success stubs. All fixture controls disabled in production by default.

Create sample BRD with clear source IDs, mandatory flags, expected results and boundaries:
1. AC-01 active synthetic customer signs in; invalid password denied (do not record credentials).
2. AC-02 catalog shows available product and correct price from data.
3. AC-03 cart quantity changes update line total.
4. AC-04 remove item updates cart subtotal.
5. AC-05 free delivery only when subtotal strictly above INR 1,000; test below, equal, above; otherwise configured fee INR 80.
6. AC-06 valid SAVE10 coupon reduces eligible subtotal by 10%, rounding rule documented.
7. AC-07 invalid coupon rejected without discount.
8. AC-08 checkout creates unique order, total matches confirmed calculation, synthetic payment only.
9. AC-09 successful order confirmation shows order reference.
10. AC-10 order history shows current customer's orders, not other customers'.
11. AC-11 eligible unshipped order cancellation changes status.
12. AC-12 cancellation produces synthetic refund record/status according to stated rules; no real money.
13. AC-13 optional subjective checkout clarity assessment, explicit human review.

Define exact monetary calculation precedence (discount, threshold basis, rounding) in fixture BRD before writing checks; do not leave implicit. Provide a deliberately ambiguous criterion in a separate negative test fixture. Sample BRD PDF or DOCX + Markdown, reviewed expected checklist/coverage, synthetic seed data. Intentional defect: v1 charges fee on an eligible order; v2 corrects. Show false pass attempt, actual failed outcome, local/real Jira issue, blocked gate, manual new build retest, issue resolution, all required assignments confirmed, owner approval. For v2 re-confirm all mandatory items to respect strict build policy. Provide short demo cycle with a subset of requirements only if explicitly marked a separate scoped cycle; never silently skip others to get a green badge.

## 13. API contract (adapt route names consistently)

Version `/api/v1`. OpenAPI typed client; consistent validation errors with code, message and request ID; no internal stack trace. Pagination, filters and stable sorting. Authentication and scope required unless explicitly public/ingestion. Use idempotency for create/approval commands and conflict responses for stale versions.

- Auth: login, logout, me, recovery, reset, invite acceptance, session revocation (reuse starter appropriately).
- Organizations/projects/members: scoped CRUD, invitation, role changes; project environments and owner assignment.
- Documents: upload, list, parse status, version detail, criteria list/review/approve, source access.
- Releases: signed deployment ingestion, manual registration, release list/detail, deadline, generation job, status, readiness.
- Checklist: generate draft, item edit, source mappings, publish, assignment create/list, required policy update via version.
- Sessions: start, one-time exchange, stop/cancel, evidence upload, browser batch ingestion, authenticated backend event ingestion, session detail, verification review, submit result.
- Issues: create draft/confirm, list/detail, retry, sync reconciliation, webhook if configured.
- Notifications: list/read, preferences, authorized delivery status and retry.
- Approvals: summary draft, readiness, approve/reject with snapshot version, historical report, PDF/JSON download.
- Audit/jobs/integrations: scoped timeline, job state, connection test, encrypted config updates, SDK key rotate.
- Health: liveness and readiness; production health details restricted, no secrets.

Add API contract tests for 401, 403/404 cross-scope, 409 version conflict, 422 validation, 429 limits, and integration failure. Avoid exposing sequential IDs as authorization. Rate-limit auth, invitation, upload, AI and ingestion routes. CORS narrow; CSRF defenses for cookie auth. SSRF protection for configurable external URLs, staging origin allowlists, no open redirects. Upload quarantine, safe content disposition, size/time limits; dependency scanning and secret scanning; production defaults fail closed. TLS via reverse proxy, secure headers and CSP, private database/storage, backups and restore drill. Do not send real data to LLM without configured authorization. Demonstration passwords randomized/configured and only in isolated dev. Audit security-relevant actions. Document threat model and residual risks.

## 14. Phased execution plan with exit gates

Do not start all phases concurrently. Each phase produces functioning code, tests, migration changes if needed, screenshots where UI changes, and progress notes. Run inherited baseline before modifying. If blocked by a missing credential, implement adapter plus test fixture and continue other work; do not fake live success. Commit locally only if authorized by working context, preserve user changes. No blanket skip of tests. Suggested phase IDs are tracking identifiers, not time promises.

| Phase | Build scope | Exit gate |
|---|---|---|
| 0 — Audit & reuse | Inspect repo/environment, verify exact upstream commits/licenses, competition reuse policy, pin compatible starter, source-based reuse plan, architecture decision records | Starter boots, DB migration works, baseline tests executed, notices/register exist, no incompatible source transplanted |
| 1 — Foundation & design | Brand/design tokens, public routes, app shell, hardened login/recovery/invites, roles, organizations/projects, demo isolation strategy | Real login/logout/recovery via mail catcher, role/project boundary tests, responsive homepage/auth screenshots, clean DB startup |
| 2 — Requirement intelligence | Private upload, Docling parser, AI schemas/provider/fixture, BA review, criterion versions, source viewer and coverage | Real sample BRD parses, source mappings reviewed, malicious/vague input tests, live generation tested if configured, fixture clearly labeled |
| 3 — UAT lifecycle | Signed deployment hook, durable queue, build cycle, checklist drafts/publish, assignments, tester workspace, progress metrics | Duplicate deployment produces one cycle, generated checklist traceable, two users independently update assigned work, restart persistence |
| 4 — Evidence vertical slice | Sessions, consent, trusted ingestion, rule engine, SDK, ShopFlow real checkout, replay and artifact inspector | Human/browser-driven checkout evidence appears, fake pass/wrong build/replayed event fail gate, verified failure distinct, privacy masking tests |
| 5 — Issues & reminders | Jira v3 adapter/sandbox, durable outbox, sync, retry/reconciliation, in-app/SMTP notification and escalation | Local sandbox full flow, network failure recovers, duplicate protections, mail catcher confirms actual message, live Jira verification separately reported |
| 6 — Sign-off & risk | Readiness engine, deterministic risk, owner approval transaction, audit, PDF/JSON export, version changes | Open issue/unverified result/unauthorized owner/concurrent mutation block, real human-role approval path, report consistency and new build invalidation |
| 7 — Full product polish | Complete route functionality, landing/docs/settings, role-tailored views, accessible interactions, mobile and dark mode, real screenshots | No dead links/placeholder controls, actual populated and empty views, keyboard/contrast/layout review on all key widths |
| 8 — Hardening & QA | Security threat model, negative tests, load smoke, recovery, dependency audit, code review, fresh install/upgrade | CI green or exact documented blockers, no unresolved release-critical defects, full end-to-end tests run, backup/restore smoke verified |
| 9 — Release & handoff | Docker production config, deployment guides, environment checks, demo script, screenshots, license notices, versioned package | Fresh-machine startup documented/tested as far as available; production secrets required, demo data isolated, release artifacts built, live deployment only if authorized |

Maintain `BUILD_PROGRESS.md` with phase status (not started/in progress/verified/blocked), commands, actual outcomes, file changes, decisions, issues and next action. Maintain `docs/DECISIONS.md`, `docs/REUSE_REGISTER.md`, `docs/KNOWN_LIMITATIONS.md`. Every new session reads these. If tests fail, fix root cause or report exact blocking failure. Do not mark entire phase verified if its exit gate fails. Prefer small vertical slices over broad placeholder scaffolding.

## 15. Mandatory verification matrix

Unit/integration tests (real PostgreSQL where semantics matter): parser limits/provenance, AI schema and invalid references, ambiguous criteria, coverage, role policy, tenant isolation, signed webhook/replay, duplicate cycle, job leasing and restart, evidence ingestion authentication and wrong build, browser trust downgrade, rule matching boundaries and contradictions, expired/reused session, duplicate file/event, state transitions, stale Jira mapping, rate limits, uncertain create reconciliation, notification deduplication, timezone/deadline, risk, readiness and approval transaction races, report snapshot consistency. Test no secrets in logs/client, safe upload and scope, consent/recording stop, replay sanitization, masked dynamic sensitive content, expired evidence policy, rejected malicious document instructions. Test realistic boundary subtotal below/equal/above threshold and coupon rounding. Use controlled clocks and network mocks for contract tests; label mocks.

Playwright end-to-end with actual running services and synthetic data:
1. Public homepage links work; sign in/out, recovery and invite flows; mobile nav.
2. Admin creates project, invites BA/tester/owner; wrong role and cross-project access blocked at API.
3. Upload BRD, parse, review original source, handle ambiguity, approve and generate checklist after deployment.
4. Repeat same deployment event; one cycle only. Publish/assign to two testers.
5. Tester attempts pass without sufficient evidence; status explicitly unverified, sign-off blocked.
6. Start consented test, navigate ShopFlow, exercise actual cart/checkout; observe real browser/backend events and replay, no secrets captured.
7. Intentional delivery fee defect produces failure/contradiction; report issue; Jira sandbox route or authorized live issue creation, origin label visible.
8. Simulate failed provider request and restart worker; recover pending issue without silently duplicating; stale/unsynced issue blocks readiness.
9. Reminder scheduling with controlled clock sends real message to dev mail catcher exactly once; completed assignment suppresses reminder.
10. Wrong build/session/identity, tampered signature, expired token and replay event cannot satisfy L4.
11. New corrected build registered separately; prior approval/evidence cannot authorize it. Human tester confirms corrected workflow manually in product; automated test harness may simulate human steps solely for QA.
12. Resolve issue in authorized Jira/sandbox workflow, reconcile; failed item does not magically pass. Confirm all required v2 tests with policy evidence.
13. Unauthorized user cannot approve; owner sees exact blockers, then approves once all satisfied. Test duplicate request and concurrent mutation.
14. Download PDF/JSON and validate data, IDs, digest and access. Reopen issue after approval: historical snapshot preserved and alert visible.
15. Review desktop/mobile screenshots at 360/390/768/1024/1440/1920, keyboard-only paths, light/dark contrast, reduced motion; inspect errors/console/network. Fix overflow, clipping and inaccessible controls.

Use explicit tests for each required route's loading, empty, error, populated and permission states where applicable. No skipping failures to claim a green release. CI lint/typecheck, backend tests, frontend tests, browser suite and dependency checks. Capture commands, actual test counts/failures and environment; do not estimate counts. Track p95 for representative seeded dashboard/API with hardware/data size disclosed, no unmeasured performance claims. Baseline target for dashboard: avoid unnecessary queries, paginated lists, reasonable loading, no blocking AI in interactive request path. Verify fresh install, migrations, restart recovery, backup/restore smoke and build output. Distinguish development fixture success from live provider verification. An agentic acceptance tool may assist development QA only, but do not delegate release claims to it.

## 16. Deployment, operational readiness and handoff

Development: provide `.env.example` without credentials; `docker compose up --build` or documented starter equivalent; one startup script for Windows PowerShell and documented Unix command; health checks and migration ordering; documented reset for synthetic demo requiring confirmation. Example local ports choose conflict-free defaults (web 5173 or proxy 8080, API 8000, mail catcher UI 8025, demo 4173) and report actual ports after launch. Use local dev volumes and isolated fixture mode. Provide sample BRD and safe credentials generation procedure, no production default password. Configure AI_PROVIDER/AI_MODEL/API key, database, session secret, encryption key, allowed origins, public URL, Jira connection, SMTP, storage, demo mode; exact env names in final README. Test without paid services via labeled fixture and mail catcher. Do not require Redis or multiple providers.

Production candidate: single Docker Compose deployment on an authorized Linux host with reverse proxy/TLS and managed or private PostgreSQL/object storage, separate worker. Build frontend static assets, same-origin API proxy, private internal network, resource limits, health/restart policies, secrets injected outside repo, migrations as release job, backup retention and restore procedure, structured logs with redaction. Disable fixture mode/public demo or deploy isolated demo environment with limits. Fail startup if default secrets, insecure cookies/URL or sandbox-only configuration marked live. Define monitoring/health and rollback steps; schema rollback or restore plan with backups. Configure real domain/TLS, SMTP, Jira, AI and staging instrumentation only with authorized credentials. Vercel-only deployment insufficient for worker/database; use compatible backend host. No claim of external deployment without actual access and observed health. Security/privacy and legal/company review pending before handling sensitive production data.

Deliverables:
- Running source code (frontend/backend/worker/SDK/ShopFlow), migrations, pinned dependencies, Docker config, CI, startup scripts.
- README with exact startup, URLs, sample data, auth, fixture vs live, provider setup, troubleshooting and screenshots captured from real build.
- `docs/ARCHITECTURE.md` (system/data/event diagrams), `docs/API.md`, `docs/SDK_INTEGRATION.md`, `docs/JIRA_SETUP.md`, `docs/SECURITY.md`, `docs/THREAT_MODEL.md`, `docs/DEPLOYMENT.md`, `docs/USER_GUIDE.md`, `docs/DEMO_SCRIPT.md`, `docs/REUSE_REGISTER.md`, `docs/DECISIONS.md`, `docs/KNOWN_LIMITATIONS.md`, `THIRD_PARTY_NOTICES.md` and license notices.
- Sample BRD and reviewed expected outcomes; isolated synthetic demo seeds and two fixture builds.
- `TEST_REPORT.md` with actual commands, results, browser screenshots and known failures; `RELEASE_CHECKLIST.md` with pass/fail/not verified; `BUILD_PROGRESS.md` with phase gates.
- Deployable versioned source archive or release package excluding `.env`, secrets, private evidence, reference clones, dependencies/cache and user data. Include required license files. Verify archive content and fresh install. Only publish with explicit permission.

### Definition of done

A product is not complete because the UI looks good or tests were written. All original PS-07 functions work end-to-end in locally verified configuration. All evidence policies enforced server-side. Home/login/docs/settings/app routes functional and accessible. Accurate actual data, no hidden mocks. New builds do not inherit approval. Jira/AI/SMTP live verification clearly separated from sandbox. No known release-critical security or functional issue unresolved. Company-specific credentials, permissions, legal review, external deployment and any missing source license clearance reported as blockers, not fabricated success.

### Company demonstration narrative

Start at polished homepage, enter role-scoped isolated demo, show a BRD source and published requirement mapping, receive a deployment event. Show tester's unsupported pass attempt and blocked readiness. Start human test on ShopFlow, show wrong fee and evidence inspector with trusted backend value, report issue with UAT label. Show reminder and open issue blocking sign-off. Register corrected v2, confirm required items and resolve issue through actual authorized flow, then show owner approval and exported report. Close by explaining evidence levels and limits, and what is live vs sandbox. Prepare a quick path using a separate small explicitly scoped release with genuine seeded historical records only if needed; never claim prerecorded fixture data was just performed. Demonstrate core behavior, not slides alone.

### Final instructions to the Antigravity coding agent

Begin Phase 0 now. Create checkpoint/progress documents and inspect actual upstream source. Execute all phases in order, test and fix as you go. Keep a running local application available when environment permits. If context runs low, write handoff with exact unfinished work and resume from it next turn. At the end report implemented features, upstream reuse provenance, exact tests executed, screenshots, real/sandbox integrations, startup commands, URLs, blockers and honest release readiness. Do not mark the project fully production-ready unless the required external checks and review have actually been completed.
