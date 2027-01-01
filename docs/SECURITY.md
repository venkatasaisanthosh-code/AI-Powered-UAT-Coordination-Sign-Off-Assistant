# Security notes

## Controls visible in source

- Environment-based settings with non-default production secret checks.
- Password hashing through `pwdlib` and Argon2/bcrypt hashers.
- Session/token and CSRF mechanisms in organization/auth routes.
- Project roles and organization scoping in backend routes.
- Request schema validation, security headers, generic internal error responses, and liveness/readiness routes.
- Private storage adapter and signed URL support.
- Deterministic readiness and human owner approval.
- Support inquiry details restricted to superusers; inquiry content is persisted in the database, not a tracked file.

These are source observations, not a penetration-test result or certification.

## Public repository handling

- `.env` and local runtime files are ignored. `.env.example` contains non-credential placeholders.
- Do not commit customer documents, inquiries, evidence, database dumps, service keys, or provider credentials.
- The current `main` history still contains old sensitive material. It is retained locally for recovery. Do not publish or push it. A clean root history and independent full-history scan are required first.
- Existing authentication screenshots and cloud/customer test artifacts were removed from the current checkout because they could not be safely cleared for publication.

## Findings requiring follow-up

1. **Medium — report storage:** sign-off reports keep local download paths while also uploading remote copies; make the adapter the source of truth and verify retrieval/retention.
2. **Medium — support abuse and retention:** the public contact endpoint needs rate limiting, retention policy, and an authorized support administration flow.
3. **Medium — file ingestion:** bounded reads and path checks were added; verify MIME/signature checks, processing limits, and private downloads with PostgreSQL-backed tests.
4. **High — history remediation:** a credential-like test account password and identifying artifacts existed in the prior tracked commit. The current tree no longer includes the known literal/artifacts, but old `main` history remains. Rotate any credential that was valid, scan every reachable ref, and do not publish old history.

## Incident response guidance

If a committed credential was valid, revoke or rotate it with its provider and inspect access logs before publication. Then ensure every pushed branch/tag/ref excludes the sensitive blob. Do not rely on file deletion or a rewritten branch alone. No credential rotation, remote history rewrite, or push was performed during this checkpoint.
