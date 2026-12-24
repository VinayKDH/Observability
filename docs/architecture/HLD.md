# High-Level Solution Architecture

**Status:** Proposed architecture for the product-manager-approved MVP scope. The approver identity and some architecture/security sign-offs remain unconfirmed. No implementation or test evidence is claimed.

## 1. Design Goals

The architecture is designed to:

1. Monitor framework-agnostic AI-agent executions through a versioned OpenTelemetry-compatible profile.
2. Support extensible producer-side adapters without weakening the receiver contract.
3. Maintain tenant isolation for every human, ingestion, analytics and recommendation operation.
4. Scale telemetry ingestion and reads with stateless application instances.
5. Use PostgreSQL as the authoritative trace and analytics state for MVP correctness.
6. Separate registry, monitoring, analytics, recommendations, evaluation and governance boundaries.
7. Run locally with Docker Compose and in a cloud environment with private networking and managed dependencies.
8. Provide honest empty, partial, incomplete, unavailable and conflict states.

## 2. Architectural Style

AgentOps Intelligence will use a **modular monolith** for the MVP:

- One Next.js web container.
- One FastAPI/Python application container organized around explicit domain modules.
- One or more stateless API instances behind TLS ingress.
- PostgreSQL as the authoritative system of record.
- Optional Redis/Celery workers for non-critical maintenance.

Microservices are deferred. They introduce independent deployments, network failure, distributed transactions, duplicated authorization and cross-service observability before the MVP has measured a need.

The module boundary is logical, with explicit contracts and repository interfaces. The codebase must not allow web, ingestion or integration concerns to become authorization shortcuts or bypass domain invariants.

## 3. C4 Container Architecture

```mermaid
flowchart TB
    U["Admin / Operator / Viewer"]
    P["OTel-compatible or Python producer"]
    IDP["External OIDC provider"]

    subgraph Cloud["Cloud-ready environment"]
        IN["TLS ingress / reverse proxy"]
        subgraph App["Application network"]
            WEB["Next.js web"]
            API["FastAPI modular monolith"]
            WORK["Celery maintenance worker"]
        end
        subgraph Data["Restricted data network"]
            PG[("PostgreSQL primary")]
            REDIS[("Redis broker")]
        end
        SEC["Secret manager"]
        OBS["Access-controlled operational telemetry"]
    end

    U -->|"HTTPS"| IN
    P -->|"Authenticated profile OTLP"| IN
    IN --> WEB
    IN --> API
    WEB -->|"Authenticated API"| API
    WEB <-->|"OIDC"| IDP
    API -->|"SQL"| PG
    API -. "Job ID"| REDIS
    REDIS -. "Delivery"| WORK
    WORK -->|"Tenant-scoped SQL"| PG
    API --> SEC
    WEB --> SEC
    API --> OBS
    WORK --> OBS
```

## 4. Container Responsibilities

| Container | Responsibility | Consistency model |
|---|---|---|
| Next.js web | Render authenticated workflows and sessions; call APIs | Synchronous requests; browser state never authoritative |
| FastAPI modular monolith | Authentication context, registry, ingestion, monitoring, analytics, costs and findings | SQL transactions and typed module contracts |
| PostgreSQL | Tenant identity references, agents, accepted spans, rates, findings and reviews | ACID transactions; primary reads for current evidence |
| Redis/Celery | Optional maintenance transport and worker scheduling | At-least-once job attempts; PostgreSQL durable state |
| Ingress | TLS termination, routing and approved traffic protection | No payload acceptance or persistence |
| Identity provider | Human authentication and identity assertions | Proposed external dependency |

## 5. Logical Component Architecture

```mermaid
flowchart LR
    REQ["Authenticated request context"]
    subgraph Monolith["FastAPI modular monolith"]
        AUTH["Identity / tenant / authorization"]
        ING["Profile ingestion"]
        REG["Agent registry"]
        MON["Monitoring / trace"]
        ANA["Performance analytics"]
        COST["Cost / behavior analytics"]
        REC["Recommendation engine"]
        GOV["Governance / review"]
        JOB["Maintenance boundary"]
    end
    PG[("PostgreSQL")]

    REQ --> AUTH
    AUTH --> ING
    AUTH --> REG
    AUTH --> MON
    AUTH --> ANA
    AUTH --> COST
    AUTH --> REC
    AUTH --> GOV
    ING --> PG
    REG --> PG
    MON --> PG
    ANA --> PG
    COST --> PG
    REC --> PG
    GOV --> PG
    JOB -. "No MVP business dependency" .-> PG
```

Domain responsibilities are detailed in [COMPONENTS.md](./COMPONENTS.md). The evaluation and alert boundaries remain absent from the MVP and are documented only as future interfaces.

## 6. Telemetry Ingestion Architecture

```mermaid
sequenceDiagram
    participant Producer as Authenticated producer
    participant Receiver as Receiver / validator
    participant PG as PostgreSQL primary

    Producer->>Receiver: Tenant credential + profile data
    Receiver->>Receiver: Authenticate; derive tenant; validate original record
    alt Invalid or disallowed
        Receiver-->>Producer: Documented rejection
    else Valid
        Receiver->>PG: Verify agent; compare identity; commit accepted span
        PG-->>Receiver: Accepted / duplicate / conflict
        Receiver-->>Producer: Outcome after commit
    end
```

The ingestion contract must publish transport, OTLP version, semantic-convention subset, field names, limits, status/category representation, duplicate equivalence, batch behavior and errors.

Accepted data must be committed before acknowledgment. A broker-first design is not acceptable as the acknowledgement path because it would weaken next-view correctness and could accept a record that storage later rejects. Redis/Celery are excluded from the critical ingestion and result paths.

The write identity is `(tenant_id, trace_id, span_id)`. Equivalent repeats are idempotent; conflicts are reported and not overwritten. Late valid spans are incorporated on the next fresh primary read. Missing parents are incomplete, not attached to arbitrary roots.

## 7. Data Architecture

```mermaid
erDiagram
    TENANT ||--o{ AGENT : contains
    TENANT ||--o{ INGESTION_CREDENTIAL : issues
    AGENT ||--o{ EXECUTION : has
    EXECUTION ||--o{ SPAN : contains
    TENANT ||--o{ RATE_CARD : configures
    SPAN }o--o| RATE_CARD : uses_at_span_start
    AGENT ||--o{ FINDING : has
    FINDING ||--o{ FINDING_OCCURRENCE : has
    FINDING_OCCURRENCE o|--|| FINDING_REVIEW : may_have
```

Conceptual ownership:

- Tenant and identity references: tenant, membership, role and ingestion credential mapping.
- Registry: tenant-unique agent ID, name, owner and state.
- Monitoring: root and descendant spans, explicit step type/category/usage and ingestion metadata.
- Analytics: calculated from committed evidence and effective rates, not independently trusted snapshots.
- Cost: tenant/model USD rate periods and per-span calculations.
- Recommendations: tenant/agent/category identity, occurrence state and human review.

No SQL, indexing or migration design is asserted in this document. Cross-tenant direct-ID reads are denied and should be covered by RLS plus application authorization.

## 8. Analytics Architecture

Performance, behavior and cost calculations are domain services over PostgreSQL evidence:

- Execution list: filter by agent, root status and `[start, end)` UTC interval on root end time.
- Performance: count completed roots, failed count, unknown count, nearest-rank p95, and failure rate.
- Trace: parent/child/grandchild reconstruction from trace and parent IDs.
- Behavior: explicitly typed model/tool spans ordered by `(start_time, span_id)`.
- Cost: effective tenant/model rate at span start; observed-step completeness and unpriced count.

No precomputed aggregate is authoritative for MVP. Secondary caches or projections may be introduced only for bounded read optimization, never as the sole answer. Fresh primary reads preserve late-span, corrected-evidence and rate-update behavior.

## 9. Recommendation Architecture

```mermaid
flowchart LR
    E["Fresh completed roots"]
    R["Repeated-failure rule"]
    G["Group by agent + nonempty root category"]
    T["At least 3 distinct failed roots in 24 hours"]
    F["Finding / occurrence"]
    V["Human review"]

    E --> R --> G --> T --> F
    F --> V
```

The recommendation engine evaluates on the recommendations view request. It reads fresh committed evidence and persists one occurrence for a tenant/agent/category. An active finding preserves a review across evidence-count changes. Evaluated inactivity closes the occurrence; later requalification creates a new unreviewed occurrence.

The engine is a module with a rule interface, not an LLM or autonomous action system. No remediation, cause assertion or savings claim is part of MVP.

## 10. Authentication Architecture

### Human Access

- Proposed external OIDC provider.
- Server-side Next.js session or secure equivalent.
- API resolves tenant membership and role server-side.
- CSRF protection is required for cookie-authenticated writes.
- Browser-selected tenant and object IDs never grant access.

### Machine Ingestion

- Separate tenant-scoped ingestion identity or credential.
- Credential maps to tenant and permitted agent scope.
- The API rejects mismatched credential/payload tenant or unknown agents.
- Credential issuance, revocation, rotation and key storage require security approval.

### Authorization Matrix

| Operation | Admin | Operator | Viewer |
|---|---:|---:|---:|
| Register agent | Allow | Deny | Deny |
| Manage rates | Allow | Deny | Deny |
| View registry/evidence | Allow | Allow | Allow |
| Review finding | Allow | Allow | Deny |
| Ingest telemetry | Credential scoped | Credential scoped | Credential scoped |

Roles and tenant membership are resolved by the API, not embedded solely in client-provided claims.

## 11. Deployment Architecture

```mermaid
flowchart TB
    PUB["Internet / approved customer networks"]
    IN["TLS ingress"]
    subgraph Private["Private application network"]
        W["Next.js replicas"]
        A["FastAPI replicas"]
        C["Celery replicas, optional"]
    end
    subgraph Restricted["Restricted data/ops network"]
        P[("Managed PostgreSQL")]
        R[("Managed Redis")]
        S["Secret manager"]
        O["Metrics / logs"]
    end
    PUB --> IN
    IN --> W
    IN --> A
    W --> A
    A --> P
    A --> R
    R --> C
    C --> P
    W --> S
    A --> S
    C --> S
    A --> O
    C --> O
```

Production uses private service and database networks, TLS, managed secrets and least-privilege identities. Docker Compose is the local integration topology, not a HA or cloud production topology.

The deployment must support horizontal web/API replicas and safe database connection limits. Worker replicas are optional and must not receive accepted telemetry or sensitive payload fields. A future provider selection, regions, HA mode and orchestration implementation require an architecture/operations decision.

## 12. Scalability and Capacity

### Proposed Baseline

The NFR draft proposes 100 agents × 10 completed executions per agent per minute × 5 spans per execution = 5,000 spans/minute, approximately 83.3 spans/second average. It does not define bursts or payload size.

### MVP Scaling Strategy

- Horizontal scale of stateless web/API processes.
- Backpressure and admission control before PostgreSQL or ingress overload.
- Indexes for tenant/agent/root-window, trace parent reconstruction and span identity.
- Connection pooling and bounded per-instance database concurrency.
- Batch ingestion only after exact transaction and partial-success semantics are approved.
- Partitioning or a separate trace store only after PostgreSQL measurement and a migration ADR.
- Retention or archival only after tenant-aware policy and deletion semantics are approved.

### Read Optimization

Execution and analytics views read current primary data. A cache may assist non-authoritative UI display, but every answer must retain its freshness and completeness state and support a fresh primary fallback.

## 13. Security Boundaries

- Tenant isolation is enforced in authentication, API authorization, SQL and proposed RLS.
- Disallowed fields and free-form attributes/events are rejected before storage.
- Raw prompts, responses, tool arguments and secrets are not ingested or logged.
- Allowed values may still contain residual sensitive content; privacy/security controls must address this.
- TLS, encrypted storage/backups, key management and secret rotation are required production controls.
- CSRF and secure cookie policy protect human write operations.
- Operational logs/metrics contain identifiers and bounded event counts, not payloads or credentials.
- Direct-ID, cross-tenant and role authorization tests are release prerequisites.

## 14. Failure Handling

| Failure | Architecture behavior |
|---|---|
| Telemetry validation failure | Documented rejection; no payload persistence or silent redaction |
| Database commit failure | No accepted acknowledgment; return retryable/error status |
| Lost response after commit | Idempotent producer retry; duplicate/conflict comparison |
| Late span | Next fresh read includes valid evidence |
| Missing parent/category/usage/rate | Explicit incomplete/unavailable/unknown/partial state |
| Identity provider outage | Protected human operations fail closed |
| PostgreSQL outage | Ingestion unavailable and reads fail safely; no cache as false authority |
| Redis/Celery outage | Accepted evidence and current reads continue; maintenance is delayed/visible |
| Conflict | Preserve current evidence and report conflict per contract |
| Restore/deletion | Tenant-safe and approved by RPO/RTO/retention policy; not assumed |

## 15. Operational Dependencies

Required for production design:

- Identity-provider/federation and role mapping.
- DNS, TLS certificates and ingress.
- PostgreSQL HA, backup/restore, storage and connection management.
- Secret management and workload identity.
- Metrics, logs and alert routing for platform operations.
- Redis availability only if maintenance jobs are enabled.
- Contract and SDK release process.
- Incident, support and data deletion procedures.

None of the proposed NFR numeric targets or operational controls is evidence of an implemented or passing state.

## 16. Tradeoff Summary

| Concern | MVP choice | Tradeoff |
|---|---|---|
| Correctness | PostgreSQL-authoritative, synchronous ingestion | Database write throughput can limit large bursts |
| Speed | Stateless API and fresh primary reads | Simpler consistency, higher query cost |
| Scalability | Modular monolith and horizontal API replicas | Vertical data-store scaling may become a limit |
| Adaptability | One versioned profile and producer adapters | Not universal framework compatibility |
| Tenant isolation | Application authorization plus RLS | Policy operations and pool context require discipline |
| Processing | Redis/Celery only for optional maintenance | No independent ingestion scaling |
| Recommendations | Deterministic request-time rule | Threshold crossings between evaluations are not detected |
| Cost | Span-effective rate recalculation | Missing usage/rates can make values partial/unavailable |

## 17. Approval and Decision Gates

Before implementation of application code, resolve:

- Product owner sign-off and delivery acceptance.
- OTLP transport/profile/SDK/status/category/version and batch/error contracts.
- Identity provider, tenant provisioning, role mapping and credential lifecycle.
- PostgreSQL schema, RLS and migration approach.
- Cost precision, rounding and effective-period boundaries.
- Finding window endpoint and concurrent review/evaluation behavior.
- Retention, deletion, backup, legal hold and RPO/RTO.
- NFR workload, burst, latency, availability and test environment.
- Security residual-risk controls for sensitive values in allowed fields.
- Operational ownership and support.
