# Architecture

## System shape

AcceptIQ is implemented as a modular monolith: one FastAPI API, one React SPA, a separate worker process, PostgreSQL persistence, an object-storage adapter, and a separate synthetic ShopFlow target.

```mermaid
flowchart TD
  Web[React and TypeScript] -->|REST /api/v1| API[FastAPI]
  API --> Auth[Auth and project authorization]
  API --> Req[Requirements and extraction]
  API --> Rel[Release and checklist workflows]
  API --> Ev[Evidence and verification]
  API --> Issues[Issue tracking and Jira adapter]
  API --> Sign[Readiness and sign-off]
  Auth --> DB[(SQLModel / PostgreSQL)]
  Req --> DB
  Rel --> DB
  Ev --> DB
  Issues --> DB
  Sign --> DB
  API --> Store[Private storage adapter]
  API --> Outbox[PostgreSQL job outbox]
  Worker[Background worker] --> Outbox
  Worker --> Providers[Configured email / integration providers]
  ShopFlow[Synthetic ShopFlow target] -->|HMAC outcome event| API
```

## Request flow

The SPA calls versioned API routes. Backend dependencies establish a database session and current identity; module routes perform validation and policy checks, then call module services and commit state. Alembic owns schema evolution. Long-running extraction and delivery operations use job records and a worker where implemented.

## Trust boundaries

- Browser input and uploaded documents are untrusted.
- Browser events are not equivalent to authenticated backend outcome events.
- AI output is a draft and does not authorize state transitions.
- Release readiness is calculated by backend rules; the business owner performs sign-off.
- Jira sandbox output is simulated. Live Jira use requires explicit configuration and is not proven by the local sandbox.
- Object storage is private by deployment configuration; service credentials stay on the backend.

## Runtime configuration

Settings are defined in `backend/app/core/config.py` and loaded from environment. `backend/app/core/db.py` creates the SQLAlchemy engine and configures TLS when the configured host is a Supabase host. The API has liveness/readiness endpoints and mounts a built frontend when available. Production Compose currently uses Caddy, backend, worker, and a persistent storage volume.

## Known architecture gaps

Storage provider failure can silently fall back to local disk; the application should fail closed in configured production mode. Jira destination validation needs an SSRF policy. There is no separate local development Compose file. More details are in [the audit](PROJECT_AUDIT.md).
