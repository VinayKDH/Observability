# Database Schema

PostgreSQL is the production target. SQLAlchemy models are the source for local SQLite development and migration generation.

## Constraints

- Agent `tenant_id + id` uniqueness.
- Span `(tenant_id, trace_id, span_id)` uniqueness.
- Finding `(tenant_id, agent_id, error_category)` uniqueness.
- Rate periods must reject negative values and overlapping periods at the API and database migration as approved.
- Finding review is keyed by finding and occurrence.
- UTC timestamps are stored timezone-aware in PostgreSQL and normalized from API inputs.

## Migration strategy

Alembic revisions are stored under `backend/migrations/versions`. Every schema change requires a forward migration and an explicit rollback/rehearsal plan.
