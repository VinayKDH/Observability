# Threat Model

## Protected assets

- Tenant telemetry and agent identifiers.
- Agent ownership and finding evidence.
- Ingestion credentials and human sessions.
- Rate cards and review history.
- Database backups and operational logs.

## Primary threats

- Cross-tenant direct-ID access.
- Prompt or secret leakage through telemetry.
- Credential replay or privilege escalation.
- Duplicate/conflicting span overwrite.
- Sensitive values in customer-provided allowed fields.
- Recommendation evidence or review lifecycle corruption.
- Broker payload exposure.
- Stale or cache-only operational views.

## MVP controls

- Server-derived tenant context.
- Role checks on every protected API.
- Strict Pydantic extra-field rejection.
- No raw telemetry payload persistence in the current normalized demo.
- Ingestion credential separate from human authorization.
- Fresh primary reads.
- Conflict reporting instead of overwrite.

Production OIDC, RLS, secret management and residual secret scanning require approval.
