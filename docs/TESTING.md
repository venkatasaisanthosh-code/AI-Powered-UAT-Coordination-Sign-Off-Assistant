# Testing

## Test layers

- Backend: pytest, FastAPI `TestClient`, and SQLModel database fixtures in `backend/tests/`.
- Frontend: Playwright browser tests in `frontend/tests/`.
- Static checks: Biome through the frontend lint script, TypeScript through the frontend production build.
- Migration checks: Alembic against a disposable database.

## Commands

Run backend tests from the repository root:

```powershell
uv run --project backend pytest -q
```

Run frontend lint and build:

```powershell
npm run lint --workspace frontend
npm run build --workspace frontend
```

The frontend `lint` script runs Biome read-only; it does not apply fixes.

Run Playwright against a local API and synthetic, seeded test accounts:

```powershell
$env:PLAYWRIGHT_BASE_URL = 'http://127.0.0.1:8000'
.\node_modules\.bin\playwright.cmd test --reporter=line
```

The authenticated suites require valid local values for `DEMO_USER_PASSWORD` or `TEST_PASSWORD`, and some expect demo accounts created by `scripts/seed_demo_workspace.py`. Do not seed a shared or production database. The config reuses an existing server when `PLAYWRIGHT_BASE_URL` is set. The package script invokes `bunx`; Bun was unavailable in the verification environment, so the installed Playwright CLI was used directly.

## Latest verification (2027-01-01)

- Backend: `uv run --project backend pytest -q` — 169 passed, 14 warnings.
- Focused anonymized requirement/AI fixtures — 23 passed, 1 warning.
- Python lint: Ruff passes on `scripts/seed_demo_workspace.py`. A full `ruff check backend` reports 656 existing diagnostics; it is not clean.
- Frontend TypeScript and production build: `npm run build --workspace frontend` — passed; Vite reports a JavaScript chunk above 500 kB.
- Frontend Biome: `npm run lint --workspace frontend` — exit 0, 31 warnings and 9 informational findings. Reviewed warnings include CSS specificity ordering and `innerText` reads in rendered ShopFlow assertions; meaningful optional-chain, `!important`, and `let` findings were corrected. Generated Playwright results are excluded from lint.
- Playwright: 50 tests discovered; the full run did not pass. Seventeen distinct failure-result contexts were recorded, predominantly authenticated flows failing to log in. Both configured local account probes returned HTTP 401. No aggregate pass count is claimed because the runner output was not captured successfully.
- PostgreSQL migrations: on a fresh PostgreSQL 17 container backed by temporary `tmpfs`, `upgrade head`, `current`, `downgrade base`, re-upgrade, and final `current` all succeeded. The temporary database container was removed.
- Dependency audit: `npm audit` found 8 vulnerabilities (1 moderate, 5 high, 2 critical) across the frontend dependency tree. No dependency changes were made.
- History/security review: current source references to the legacy customer name were generalized, and the legacy test is removed from the staged index. A hardcoded 64-character session-token fallback and customer-specific identifiers remain reachable in older Git commits; token revocation/rotation could not be verified from this workspace.

## Known gaps

- The backend test fixture forces SQLite and guards against Supabase URLs; this is useful for isolation but does not validate PostgreSQL locks, migration behavior, or provider-specific behavior.
- A disposable, fully seeded application stack is not currently automated for the authenticated Playwright suite.
- The legacy token must be revoked or rotated by its owner, and public history must be sanitized before release. History rewriting was not performed.
- Resolve the audited npm advisories and the full-backend Ruff baseline before a release can pass all gates.
