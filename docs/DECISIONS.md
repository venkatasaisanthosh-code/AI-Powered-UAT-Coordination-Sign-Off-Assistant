# Engineering decisions

## ADR-001: Coherent foundation (2026-11-25)

Adopt the official Full Stack FastAPI Template after its inherited baseline passes. Preserve SQLModel/Alembic, FastAPI, React/Vite, TanStack and shadcn primitives; harden authentication and replace template-specific product flows incrementally. Do not transplant databases/services from the reference applications.

## ADR-002: Development and production boundaries

PostgreSQL is mandatory for transaction/queue/approval tests. Fixture AI, local Jira sandbox, local mail catcher and synthetic ShopFlow data are development adapters, never live-success fallbacks. Public demo remains unavailable until visitor isolation is verified. No publication authorized in this build request.

## ADR-003: Evidence is policy, not AI authority

Backend code enforces tenant scope, project roles, immutable version binding, deterministic evidence rules and approval transactions. Browser events cannot satisfy trusted backend outcomes. UAT actions and final sign-off remain explicitly human-operated.
