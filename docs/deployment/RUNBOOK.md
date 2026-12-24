# Operations Runbook

## Health

- backend `/health`
- Docker service health checks
- database readiness

## Common failures

- Backend unavailable: verify PostgreSQL and environment variables.
- Frontend backend error: verify `NEXT_PUBLIC_API_URL` and CORS.
- Ingestion rejected: verify ingestion key and tenant/agent association.
- Cross-tenant response: verify tenant header and role.

## Restart

Stop and restart Compose services; local SQLite data may be ephemeral or file-based. Production backup and restore procedures are not implemented.
