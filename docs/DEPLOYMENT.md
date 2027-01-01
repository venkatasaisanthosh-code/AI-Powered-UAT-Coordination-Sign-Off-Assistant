# Deployment guide

## Local prerequisites

- Python 3.14 and `uv`.
- Node.js and npm (or Bun, which is used in the Docker build).
- PostgreSQL for a persistent local environment.
- A private storage target for durable multi-instance evidence/document storage.

## Environment

Copy `.env.example` to `.env`. Set a unique random `SECRET_KEY` and a local PostgreSQL `DATABASE_URL`. Keep provider keys, database passwords, SMTP credentials, and project signing secrets outside version control. The checked-in values are placeholders and are not usable credentials.

Optional integrations are configured with environment variables. Review `backend/app/core/config.py` for accepted names. Do not copy a production environment into a development checkout.

## Install and run

```powershell
uv sync --project backend --group dev
npm ci
```

From `backend/`, apply the schema and start FastAPI:

```powershell
uv run alembic upgrade head
uv run fastapi dev app/main.py
```

From the repository root, start the frontend:

```powershell
npm run dev --workspace frontend
```

API docs are served at `/api/v1/docs`. If the database is SQLite for an isolated test run, use a dedicated disposable path and never point it at a production URL.

## Containers

`docker-compose.prod.yml` and `docker-compose.prod.supabase.yml` are production-oriented configurations; they are not local development Compose files. The Supabase Compose topology includes Caddy, API, worker, and a persistent local storage volume. Review and populate every required variable before use. Verify migration execution separately; the current Compose definitions do not show an automatic migration service.

## Production checks

- Use TLS and a strong, unique application secret.
- Use a restricted database runtime role and a separate migration role.
- Configure private object storage and test signed URL access and expiration.
- Configure CORS/origin and SMTP deliberately.
- Run migrations in a controlled deployment step.
- Keep worker and API configuration aligned.
- Verify `/api/v1/health/live` and `/api/v1/health/ready`.
- Confirm logs do not contain inquiry content, credentials, signed URLs, or document text.
- Verify backups, retention, restore, monitoring, and incident response before handling customer data.

## Known limitations

- No clean staging deployment was performed in this checkpoint.
- No hosting provider is selected by this guide.
- Remote object storage failures can fall back to local storage in current code; production must not depend on that behavior.
- External SMTP, AI, and Jira credentials are not part of this repository and were not verified.
- Support inquiry retention/deletion and throttling need implementation.
- The existing Git history must be remediated before publication.
