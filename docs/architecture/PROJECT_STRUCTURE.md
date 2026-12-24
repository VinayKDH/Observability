# Proposed Package and Folder Structure

**Status:** Target structure for the MVP modular monolith. It is not implemented. The existing Next.js presentation foundation remains separate from product workflows.

```text
backend/
  app/
    main.py
    config.py
    dependencies.py
    api/
      routes/
      schemas/
      errors.py
    auth/
      policies/
      identity.py
      tenants.py
    agents/
      service.py
      ports.py
      models.py
    telemetry/
      otlp/
      validator.py
      normalizer.py
      models.py
      ports.py
    monitoring/
      service.py
      repositories.py
      models.py
    analytics/
      performance.py
      behavior.py
      cost.py
      rates.py
      models.py
    recommendations/
      rules.py
      service.py
      models.py
      repositories.py
    governance/
      service.py
    persistence/
      unit_of_work.py
      repositories/
      models/
      migrations/
      rls/
    tasks/
      dispatcher.py
      worker.py
      reconciler.py
    observability/
      logging.py
      metrics.py
      tracing.py
      redaction.py
  tests/
    unit/
    integration/
    contract/

frontend/
  app/
  components/
    agents/
    executions/
    traces/
    analytics/
    recommendations/
    shared/
  lib/
    api/
    auth/
    formatting/
  tests/
    components/
    flows/

integrations/
  python/
    instrumentation_example/
    tests/
  README.md

docs/
  api/
  architecture/
  product/
  requirements/
```

## Dependency Direction

- Transport routes depend on application services and never use persistence directly.
- Domain packages depend on domain models and repository/clock protocols.
- Persistence implements repository protocols and owns SQL/RLS/migration details.
- Worker entry points use application services with trusted durable tenant context.
- Frontend feature components depend on the typed API client and presentation helpers.
- No domain package depends on OTLP transport, FastAPI or Next.js.

## Responsibility Checklist

| Path | Responsibility |
|---|---|
| `app/main.py` | composition root and FastAPI startup |
| `app/config.py` | validated configuration |
| `app/dependencies.py` | request and unit-of-work dependencies |
| `app/api/` | HTTP/OTLP transport mapping |
| `app/auth/` | identity, membership, role and tenant context |
| `app/agents/` | registry domain |
| `app/telemetry/` | profile validation and normalization |
| `app/monitoring/` | execution and trace reads |
| `app/analytics/` | performance, behavior and cost |
| `app/recommendations/` | repeated-failure rule and review lifecycle |
| `app/persistence/` | SQL, transactions, migrations and RLS |
| `app/tasks/` | optional maintenance dispatch and reconciliation |
| `app/observability/` | redacted structured telemetry |

## Testing Layout

- Unit tests use injected clocks, repositories and pure calculators.
- Integration tests use PostgreSQL for RLS, uniqueness races, rate overlap and finding/review locking.
- Contract tests cover JSON Pydantic schemas and approved OTel profiles.
- Frontend tests cover loading, empty, partial, unavailable, denied and error states.
- Privacy tests prove prohibited payloads never enter storage, logs or task brokers.
