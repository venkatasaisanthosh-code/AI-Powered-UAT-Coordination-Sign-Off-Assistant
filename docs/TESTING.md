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

The current frontend `lint` script uses Biome `--write --unsafe` and may change files. For a read-only check, run `npm exec --workspace frontend -- biome check ./` from the `frontend/` directory (without write flags).

Run Playwright after starting a local API and ensure its test data is synthetic:

```powershell
$env:PLAYWRIGHT_BASE_URL = 'http://127.0.0.1:8000'
npm run test --workspace frontend
```

Some suites expect specific demo accounts or state. Review each test before running it against a non-disposable environment. The Playwright config loads `.env` and reuses an existing server unless `CI` is set.

## Results for this checkpoint

- Backend: `uv run --project backend pytest -q` — 169 passed, 14 warnings.
- Ruff: changed backend files passed `ruff check`.
- Frontend production build: `npm.cmd run build` — passed; Vite reported a JavaScript chunk above 500 kB.
- Playwright public navigation: 2 passed (desktop and 360 px mobile) using local API/Vite and installed system Chrome. The public demo/contact copy changes made after this run still need a rerun.
- Read-only Biome check: 116 errors, 36 warnings, 14 informational findings across the frontend. No auto-fix was run.
- Alembic: PostgreSQL offline SQL generation reached the latest migration. No PostgreSQL server was available for a live upgrade. SQLite full-chain upgrade fails in a pre-existing migration that uses `ALTER COLUMN ... TYPE`, unsupported by SQLite.

## Known gaps

- The backend test fixture forces SQLite and guards against Supabase URLs; this is useful for isolation but does not validate PostgreSQL locks, migration behavior, or provider-specific behavior.
- Browser tests include public flows and authenticated journeys; a clean synthetic end-to-end setup is not fully automated in this repository.
- No dedicated security scanner was found in the available command environment during initial inspection.
- The checked browser suite is not a full authenticated UAT or production-like integration run.
