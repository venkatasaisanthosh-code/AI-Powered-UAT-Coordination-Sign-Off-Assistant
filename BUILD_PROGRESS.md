# AcceptIQ engineering checkpoint

## Current checkpoint — 2027-01-01

The repository was audited in place. Existing uncommitted changes in `scripts/execute_genuine_uat.py` and `scripts/seed_demo_workspace.py` were preserved.

### Completed in this checkpoint

- Mapped the existing FastAPI, SQLModel/Alembic, React/TypeScript, PostgreSQL, worker, evidence SDK, and ShopFlow components.
- Found that support inquiry records were written to a tracked JSONL file containing contact details and client IPs. Removed the data file and changed inquiry persistence to a database model. Detailed lookup is now superuser-only and logs no contact values.
- Added an Alembic migration and support endpoint tests.
- Made configured remote storage fail closed, removed provider exception bodies from logs, validated tenant object paths, and stored adapter-returned paths for requirements/evidence.
- Added 10 MiB bounded reads for document and evidence uploads.
- Added Jira HTTPS and host checks; disabled redirect following and environment proxy inheritance.
- Replaced the environment example's reusable-looking demo passwords with explicit setup placeholders and reserved `.invalid` addresses.
- Removed old cloud/customer acceptance records, production-specific walkthroughs, and authenticated screenshots whose content could not be safely verified for public release.
- Replaced obsolete claims with source-based audit, architecture, database, security, deployment, testing, and quality documents.

### Preservation and history

- No remote was changed and no push was attempted.
- The original `main` branch and its one existing commit remain intact for recovery. That commit still contains prior sensitive versions. A clean local public-preparation history must be built from the sanitized tree before any publication. The old history must not be pushed to a public repository.
- The user's two pre-existing script edits remain in the working tree.

### Verification completed for this checkpoint

- Backend suite: 169 passed, 14 warnings. Ruff passed on changed backend files.
- Frontend production build passed with a chunk-size warning. Biome reported existing formatting/lint findings; see `docs/TESTING.md`.
- Public desktop and mobile Playwright passed before the final demo/copy edits; a rerun is still needed and local test servers could not be reached during this final pass.
- PostgreSQL offline migration SQL generated through the latest migration; no live PostgreSQL upgrade was run. SQLite full-chain migration is blocked by an older PostgreSQL-specific migration.
- A one-commit orphan `public-prep` branch now contains the sanitized current tree. It has no parent and does not include the original `main` commit.

### Open release blockers

- Publish only the sanitized `public-prep` history after review. The original local `main`/remote history remains unchanged and must not be merged or pushed to a public destination.
- Review remaining screenshots and text files, then generate authenticated screenshots from synthetic fixtures.
- Select a project license.
- Verify deployment, database connectivity, external Jira/email/AI integrations, and end-to-end lifecycle in a clean environment.
- Confirm whether the credential-like value found in the old root commit was active; rotate it if valid before any public release.
