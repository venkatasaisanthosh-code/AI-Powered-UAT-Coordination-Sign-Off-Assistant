# Database overview

The application uses SQLModel models over SQLAlchemy and PostgreSQL in deployment. Alembic migrations live in `backend/app/alembic/versions/`. Tests can use SQLite, but dialect differences mean SQLite success alone does not prove PostgreSQL migration or locking behavior.

## Entity groups

```mermaid
erDiagram
  USER ||--o{ MEMBERSHIP : joins
  ORGANIZATION ||--o{ MEMBERSHIP : contains
  ORGANIZATION ||--o{ PROJECT : owns
  PROJECT ||--o{ PROJECT_ROLE : assigns
  USER ||--o{ PROJECT_ROLE : receives
  PROJECT ||--o{ DOCUMENT : contains
  DOCUMENT ||--o{ DOCUMENT_VERSION : versions
  DOCUMENT ||--o{ ACCEPTANCE_CRITERION : defines
  PROJECT ||--o{ RELEASE_CYCLE : scopes
  DOCUMENT_VERSION ||--o{ RELEASE_CYCLE : baselines
  RELEASE_CYCLE ||--o{ CHECKLIST_VERSION : has
  CHECKLIST_VERSION ||--o{ CHECKLIST_ITEM : contains
  RELEASE_CYCLE ||--o{ ASSIGNMENT : assigns
  CHECKLIST_ITEM ||--o{ ASSIGNMENT : tested_by
  USER ||--o{ ASSIGNMENT : performs
  ASSIGNMENT ||--o{ EXECUTION_SESSION : starts
  EXECUTION_SESSION ||--o{ EVIDENCE_EVENT : records
  EXECUTION_SESSION ||--o{ EVIDENCE_ARTIFACT : supports
  RELEASE_CYCLE ||--o{ ISSUE_RECORD : tracks
  RELEASE_CYCLE ||--o{ APPROVAL_RECORD : snapshots
  USER ||--o{ APPROVAL_RECORD : decides
  USER ||--o{ WEBSESSION : authenticates
  SUPPORT_INQUIRY {
    uuid id PK
    string ticket_number UK
    string name
    string email
    string topic
    text message
    string status
    datetime created_at
  }
```

The diagram captures the main workflow; some link tables and audit/outbox/cache tables are omitted for readability. Inspect model definitions for exact columns and constraints.

## Integrity and tenancy

Models use UUID identifiers, foreign keys, uniqueness constraints, and indexes. Organization membership and project roles represent tenant access. Route-level authorization must verify both the record and its parent scope. Sign-off records and evidence metadata are persisted separately from artifact bytes.

Support inquiry content is now stored in `supportinquiry`; unauthenticated callers receive an acknowledgment but cannot read the stored email or message. Detailed inquiry lookup requires a superuser. Retention and administrative deletion are not yet implemented.

## Migrations

The latest migration adds the `supportinquiry` table. Apply migrations from `backend/`:

```powershell
uv run alembic upgrade head
```

Set `MIGRATION_DATABASE_URL` to the intended database. Do not point migration commands at production without an approved change window and backup. No destructive migration is part of this checkpoint.
