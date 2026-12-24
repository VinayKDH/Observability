# Database Indexing

Initial indexes:

- `agents(tenant_id)`
- `spans(tenant_id, agent_id, is_root, ended_at)`
- `spans(tenant_id, trace_id, span_id)`
- `spans(tenant_id, trace_id, parent_span_id)`
- `rate_cards(tenant_id, model_id, effective_from, effective_until)`
- `findings(tenant_id, agent_id, error_category)`
- `finding_occurrences(finding_id, active)`
- `finding_reviews(finding_id, occurrence_id)`

PostgreSQL query plans and representative workloads must validate these indexes before production capacity is claimed.
