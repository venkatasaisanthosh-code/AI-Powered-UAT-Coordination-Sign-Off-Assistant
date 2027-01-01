# AcceptIQ

**AI-assisted UAT coordination and evidence intelligence**

AcceptIQ connects approved business requirements to human acceptance testing, evidence review, release readiness, and accountable sign-off. Its backend evaluates release gates deterministically; AI extraction is an optional draft that requires business review.

## What is implemented

- Requirement document upload, parsing, criterion extraction, review, approval, and coverage.
- Project and organization workflows with scoped roles and access checks.
- Release cycles, versioned checklists, tester assignments, execution sessions, and progress metrics.
- Evidence ingestion and assurance evaluation for uploaded artifacts, browser sessions, and authenticated backend outcomes.
- Issue tracking, a clearly labeled local Jira sandbox, and an optional live Jira adapter.
- Deterministic readiness evaluation, owner sign-off, audit JSON, and PDF reports.
- A synthetic ShopFlow target and Playwright product checks.

The status and limits of each area are recorded in [the project audit](docs/PROJECT_AUDIT.md) and [known limitations](docs/DEPLOYMENT.md#known-limitations). This repository is not classified as production-ready.

## Architecture

```mermaid
flowchart LR
  Browser[React + TypeScript SPA] --> API[FastAPI modular monolith]
  API --> DB[(PostgreSQL)]
  API --> Files[Private object storage adapter]
  API --> AI[Optional requirement extraction provider]
  API --> Queue[PostgreSQL job outbox]
  Worker[Background worker] --> Queue
  Worker --> Mail[Configured email provider]
  API --> Jira[Sandbox or configured Jira adapter]
  Browser --> Demo[Synthetic ShopFlow app]
  Demo -->|signed outcome events| API
```

The backend is under `backend/app/modules/`; the web client is under `frontend/src/features/`; the synthetic target is under `demo-app/`; and the evidence SDK is under `packages/evidence-sdk/`.

## Local setup

Requirements: Python 3.14, `uv`, Node.js, npm, and a PostgreSQL instance for workflows that need a persistent database. Playwright browser binaries are needed for browser tests.

1. Copy `.env.example` to `.env` and set a unique random `SECRET_KEY`, a local database URL, and any optional provider settings. Do not use the example placeholders as credentials.
2. Install backend dependencies from the repository root:

   ```powershell
   uv sync --project backend --group dev
   ```

3. Install frontend dependencies and build:

   ```powershell
   npm ci
   npm run build --workspace frontend
   ```

4. Apply migrations from `backend/` after setting `DATABASE_URL` and `MIGRATION_DATABASE_URL` to the intended development database:

   ```powershell
   uv run alembic upgrade head
   ```

5. Run the API from `backend/` and the frontend from the repository root:

   ```powershell
   uv run fastapi dev app/main.py
   npm run dev --workspace frontend
   ```

The API OpenAPI UI is at `/api/v1/docs`. The frontend development server proxies API requests according to `frontend/vite.config.ts`.

## Verification

Backend tests:

```powershell
uv run --project backend pytest -q
```

Frontend lint and build:

```powershell
npm run lint --workspace frontend
npm run build --workspace frontend
```

Playwright tests target the local application by default. Some older journeys require an authenticated fixture and running API; see [testing notes](docs/TESTING.md) before running them. Results are reported only after execution.

## Security and data

Never commit `.env`, production values, customer requirements, execution evidence, inquiry contents, or generated local records. `.gitignore` excludes environment files and runtime storage. The support form stores submissions in PostgreSQL; detailed ticket retrieval requires a superuser. Use synthetic fixtures for demonstrations.

See [Security](docs/SECURITY.md), [Database](docs/DATABASE.md), [Deployment](docs/DEPLOYMENT.md), and [Testing](docs/TESTING.md).

## License and contribution status

No project license is present at this checkpoint. Do not assume that the repository grants permission to redistribute or reuse the code until a license is selected and reviewed. Third-party notices are listed in `THIRD_PARTY_NOTICES.md`.

## Screenshots

Only public-site and ShopFlow screenshots remain in this checkout. Previously captured authenticated workspace images were removed from the working tree because their data could not be independently cleared. Fresh authenticated screenshots using synthetic fixtures are still needed before a public showcase.
