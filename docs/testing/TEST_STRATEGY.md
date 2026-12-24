# Test Strategy

## Executed

- Frontend Vitest component suite.
- Frontend TypeScript check.
- Frontend Next.js production build.
- Backend FastAPI integration tests using SQLite.
- Alembic migration upgrade on SQLite.
- Local HTTP health and API smoke flows.

## Required Before Production

- PostgreSQL integration and migration tests.
- Cross-tenant and role matrix tests.
- OTel and custom-Python contract tests.
- Duplicate/conflict race tests.
- Retention, backup and restore tests.
- End-to-end browser workflow tests.
- Load tests against approved NFR targets.
- Dependency and container security scans.
