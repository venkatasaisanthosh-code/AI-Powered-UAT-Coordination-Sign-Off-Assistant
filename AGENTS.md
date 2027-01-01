# AcceptIQ — repository instructions for coding agents

Read `ACCEPTIQ_MASTER_SPEC.md` in full before changing code. It is the authoritative product specification for PS-07. Read `BUILD_PROGRESS.md` and existing decisions on every subsequent session. If they do not exist, create them using the specification.

- Inspect the current repository, Git status, environment and upstream starter before edits. Preserve existing user work. Never use destructive Git commands or overwrite uncommitted work.
- Prefer the official FastAPI full-stack starter and approved upstream libraries; do not merge unrelated projects. Verify exact license, version, dependencies and actual source before reuse. Track provenance and preserve notices.
- Implement one tested vertical slice at a time. Proceed through all phases in the master spec; do not stop at a plan or a UI shell. Keep the application runnable at every checkpoint.
- Human testers perform UAT; no automated UAT execution, defect fixing, retest triggering, or automatic sign-off in the product. Automated tests of AcceptIQ itself are required.
- Evidence claims must be grounded in persisted records. Browser evidence is not trusted backend proof. No fabricated AI responses, delivery confirmations, Jira IDs, test counts or deployment claims.
- Authorization, verification, readiness, job dispatch and approvals are deterministic backend responsibilities. AI suggests and drafts, never authorizes state changes.
- Never commit secrets or send real customer data to external AI services. Demo credentials/data are development-only and isolated from production. No live external writes without explicit integration configuration and authorization.
- After each phase, run relevant tests and update progress with exact commands, results, unresolved issues, decisions and next steps. Only mark work done when verified. If credentials are absent, use clearly labeled fixture/sandbox adapters and document what remains unverified.
- Use the design system and route specification; inspect real browser screenshots at mobile and desktop widths. All visible controls must work, or be removed or explicitly unavailable with reason.
- If a task spans sessions, resume from the last verified checkpoint. Do not ask the user to re-specify choices already made. Ask only for genuinely necessary credentials/permissions or irreversible production operations.
