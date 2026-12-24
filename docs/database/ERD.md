# Database ERD

## Entities

```mermaid
erDiagram
    TENANT ||--o{ AGENT : contains
    AGENT ||--o{ SPAN : emits
    TENANT ||--o{ SPAN : owns
    TENANT ||--o{ RATE_CARD : configures
    AGENT ||--o{ FINDING : has
    FINDING ||--o{ FINDING_OCCURRENCE : has
    FINDING_OCCURRENCE o|--o| FINDING_REVIEW : may_have
```

| Entity | Purpose | Tenant ownership |
|---|---|---|
| tenants | Tenant identity scope | Root key |
| agents | Registered agent and owner | tenant_id |
| spans | Accepted normalized telemetry evidence | tenant_id plus trace/span identity |
| rate_cards | Effective model token USD rates | tenant_id plus model |
| findings | Agent/category repeated-failure identity | tenant_id and agent_id |
| finding_occurrences | Evaluation lifecycle snapshot | tenant_id and finding_id |
| finding_reviews | Authorized human review | finding and occurrence |

The span primary identity is `(tenant_id, trace_id, span_id)`. Agent IDs are UUID strings and unique within a tenant.
