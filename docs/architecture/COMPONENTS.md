# Container and Component Architecture

**Status:** Logical architecture only. The modular monolith is the proposed MVP implementation style; it is not evidence of a deployed system or passing tests.

## C4 Level 2: Containers

```mermaid
flowchart LR
    US["Human users"]
    PR["Telemetry producers"]
    IDP["Identity provider"]

    subgraph AO["AgentOps Intelligence"]
        WEB["Next.js web application<br/>TypeScript / server-rendered UI"]
        API["FastAPI modular monolith<br/>HTTP API and OTLP receiver"]
        WORK["Celery worker<br/>optional maintenance processes"]
        DB[("PostgreSQL<br/>authoritative state")]
        REDIS[("Redis<br/>broker only")]
    end

    US -->|"HTTPS"| WEB
    US -->|"OIDC login"| IDP
    WEB -->|"Authenticated API"| API
    PR -->|"Authenticated profile-conformant OTLP"| API
    API -->|"SQL transactions"| DB
    API -. "Enqueue job ID" .-> REDIS
    REDIS -. "Deliver job" .-> WORK
    WORK -->|"Durable job state / tenant SQL"| DB
```

The web container is a presentation and session boundary; it does not perform authorization as an authority and must call the API for protected operations.

## Container Responsibilities

| Container | Technology choice | Responsibilities | Exclusions |
|---|---|---|---|
| Web application | Next.js, TypeScript, Tailwind CSS | Login orchestration, safe rendering, user flows, server-side session management | Direct database access and ingestion acceptance |
| API/modular monolith | Python/FastAPI | Profile validation, authentication, authorization, registry, traces, analytics, costs, findings, and APIs | Independent domain network services |
| PostgreSQL | Managed or controlled PostgreSQL | Authoritative telemetry, registries, rates, findings, reviews and tenant identity references | Brokered or cache-only source of truth |
| Redis | Managed Redis | Celery broker and short-lived coordination | Accepted-span storage, source of truth or exactly-once guarantee |
| Celery worker | Python/Celery | Optional idempotent maintenance jobs and approved reconciler work | Ingestion acknowledgment or MVP result correctness |

Docker Compose is used for local integration only; production orchestration, HA, provider and network details require a separate deployment design and sign-off.

## C4 Level 3: API Components

```mermaid
flowchart LR
    subgraph API["FastAPI Modular Monolith"]
        EDGE["Request / auth context"]
        ING["Ingestion gateway"]
        VALID["Profile validator"]
        REG["Agent registry"]
        MON["Execution and trace service"]
        ANA["Performance analytics"]
        COST["Cost and behavior analytics"]
        REC["Recommendation service"]
        GOV["Governance and review"]
        JOB["Maintenance job boundary"]
    end

    PG[("PostgreSQL")]

    EDGE --> ING
    EDGE --> REG
    EDGE --> MON
    EDGE --> ANA
    EDGE --> COST
    EDGE --> REC
    EDGE --> GOV
    ING --> VALID
    ING --> REG
    VALID --> PG
    REG --> PG
    MON --> PG
    ANA --> PG
    COST --> PG
    REC --> PG
    GOV --> PG
    JOB -. "Job state / dispatch" .-> PG
```

## Component Contracts

| Component | Primary interface | Data owned or used | Key invariants |
|---|---|---|---|
| Request/auth context | Authenticate human or machine credentials; expose immutable tenant and principal context | Identity-provider tokens/session; credential mapping; membership and role references | Never trust browser/producer tenant claims; fail closed |
| Ingestion gateway | Tenant-scoped accepted profile request | Temporary original record; normalized tenant/trace/span record | Validate and commit or reject; no broker-first acceptance |
| Profile validator | Versioned profile functions and typed validation errors | Allowed field schema and semantic rules | Reject disallowed fields/events; do not silently redact |
| Agent registry | Create/list tenant agents | Name, owner, ID, active/archived state | Unique ID within tenant; owner is not authorization |
| Execution/trace service | List completed roots; get trace | Root/child span fields and ingestion metadata | Root end time defines window; missing parents remain incomplete |
| Performance analytics | Count, failure and p95 request | Completed roots | Unknown status remains in denominator; no runs means unavailable |
| Cost/behavior analytics | Cost and explicit step request | Model/tool spans, usage, rate cards | Nearest relevant effective rate; missing usage/rate is partial or unavailable |
| Recommendation service | Evaluate request; review active finding | Qualified roots, finding occurrences and reviews | Minimum 3 distinct failed roots; no cause/savings claim |
| Governance/review | Read owner/reviewer evidence; constrained writes | Agent ownership and review records | Viewer is read-only; owner has no access by label |
| Maintenance boundary | Create/dispatch/status of optional jobs | Durable job state in PostgreSQL | Idempotent, tenant-scoped, no sensitive queue payload |

## Module Dependency Rules

1. Every protected operation starts from a validated request principal and tenant context.
2. Domain modules may depend on repositories and shared authorization contracts, but not on web transport or framework-specific adapters.
3. The recommendation module depends on an explicit rule interface and monitoring evidence; it must not call an agent or mutation API.
4. The ingestion module validates and normalizes data before persistence. It does not depend on the web UI or recommendation module.
5. The evaluation boundary exists as a future interface only. It is not a module in the MVP execution path.
6. PostgreSQL RLS and application authorization are defense in depth. RLS is not a replacement for authorized API operations.

## Technology Choices

- **Next.js/TypeScript:** aligned with the project baseline and suitable for server-rendered enterprise UI.
- **FastAPI/Python:** aligned with OTel/Python ecosystem and concise typed APIs.
- **PostgreSQL:** correct for transactional tenant state, trace identity, effective rate cards and finding/review invariants.
- **OpenTelemetry:** profile-based interoperability, with an explicitly constrained MVP profile rather than universal attribute support.
- **Redis/Celery:** retained for optional maintenance work; not accepted telemetry transport.
- **Docker Compose:** local development and integration only.

## Communication Patterns

| Flow | Pattern | Rationale | Consistency/failure |
|---|---|---|---|
| Browser to web/API | Synchronous HTTPS | Simple user operations and visible errors | Authorization each request; cookie/session hardening required |
| Producer to receiver | Synchronous OTLP profile over approved transport | Durable acknowledgment after validation/commit | Retry after commit can repeat; compare normalized payload |
| Module calls | In-process synchronous interface | Minimal MVP complexity and transactional consistency | Propagate typed application errors; no cross-service timeout |
| API to PostgreSQL | Synchronous SQL transactions | Authoritative reads and atomic writes | Fresh primary transaction for authoritative views |
| API to Redis/Celery | Asynchronous job dispatch | Isolation of optional work | Job state is durable only in PostgreSQL |
| Worker to PostgreSQL | Synchronous tenant-scoped transaction | Idempotent maintenance and reconciliation | No cross-tenant context; visible failures |

## Alternatives Considered

| Alternative | Benefits | Rejected/Deferred Reason |
|---|---|---|
| Domain microservices | Independent deploy/scale | More network, security, data consistency and operations burden than MVP volume justifies |
| Broker-first ingestion | Independent ingestion scaling | Delays direct next-view freshness and adds redelivery/retention complexity |
| Dedicated trace database | Trace-oriented scaling | Cross-store consistency and migration complexity are unjustified before measured need |
| Asynchronous precomputed analytics | Fast dashboards | Stale windows can violate next-view behavior; use fresh primary reads in MVP |
| LLM recommendation engine | Flexible explanations | Not approved and conflicts with deterministic evidence-only scope |
| Per-tenant database | Strong physical isolation | Higher provisioning and migration cost; row/tenant controls plus RLS are proposed for MVP |

## Scalability and Isolation Assumptions

The proposed NFR workload is 100 agents, 10 completed executions per agent per minute, and 5 spans per execution for 60 minutes, or 5,000 spans/minute averaged. This is a benchmark hypothesis, not a capacity commitment. Scale stateless web/API instances horizontally; partition database write volume only after PostgreSQL indexes, connections and query plans are measured.

Tenant isolation is logical in the MVP. A future service or database split must retain:

- Tenant-scoped span identity and uniqueness.
- Transaction-local tenant context.
- RLS or equivalent isolation.
- Tenant-aware backup/restore and deletion.
- Fresh-data behavior after ingestion.
