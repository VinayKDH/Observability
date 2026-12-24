# Low-Level Design

**Status:** Proposed implementation design for the modular-monolith MVP. The PRD and roadmap are product-manager-approved as reported, but product-owner sign-off, production security/operations approvals and the exact telemetry contract remain open. No application code or test evidence exists.

This document is subordinate to [HLD](./HLD.md), [ADRs](./ADRs.md) and the [PRD](../product/PRD.md). It defines module boundaries and interfaces, not an authorization to start implementation. Implementation remains gated by the blockers in Section 12.

## 1. Design Invariants

1. FastAPI owns API and domain orchestration. Next.js is a separate web runtime.
2. PostgreSQL is authoritative for accepted telemetry, agents, rates, findings and reviews.
3. Every operation uses a server-created principal and tenant context. Object IDs do not grant access.
4. Telemetry is validated before persistence, normalization or payload logging.
5. Accepted spans commit synchronously before ingestion success is acknowledged.
6. Reads use fresh primary transactions. Redis, Celery and caches are not authoritative read sources.
7. Missing, unknown, incomplete, partial and unavailable states are distinct from measured zero.
8. The MVP contains no alert, evaluation-framework or autonomous-remediation implementation.

## 2. Backend Package Boundaries

```mermaid
flowchart LR
    ROUTES["API / OTLP transport"]
    AUTH["auth"]
    AGENT["agents"]
    INGEST["telemetry"]
    MON["monitoring"]
    ANALYTICS["analytics"]
    RECO["recommendations"]
    GOV["governance"]
    TASK["tasks"]
    PERSIST["persistence"]
    OBS["observability"]
    DB[("PostgreSQL")]

    ROUTES --> AUTH
    ROUTES --> AGENT
    ROUTES --> INGEST
    ROUTES --> MON
    ROUTES --> ANALYTICS
    ROUTES --> RECO
    ROUTES --> GOV
    INGEST --> PERSIST
    AGENT --> PERSIST
    MON --> PERSIST
    ANALYTICS --> PERSIST
    RECO --> PERSIST
    GOV --> PERSIST
    TASK --> PERSIST
    PERSIST --> DB
    ROUTES --> OBS
    INGEST --> OBS
    TASK --> OBS
```

Rules:

- Transport packages must translate domain errors and shape safe HTTP responses. They must not issue SQL or bypass services.
- Domain packages define protocols for repositories and clocks. They must not import FastAPI request types or Next.js contracts.
- Persistence implements repository protocols and owns tenant-context setup and RLS integration.
- Auth creates a trusted `AccessContext` or `IngestContext`; downstream modules consume it but never trust route-selected tenant claims.
- Telemetry never depends on monitoring or recommendations.
- Recommendations depend on monitoring evidence through repository/service interfaces, not OTLP or agent mutation APIs.

## 3. Component Design

### 3.1 Composition and Dependency Injection

**Purpose:** Build the application and worker dependency graph from validated configuration.

**Responsibilities:** Create the database pool, identity verifier, tenant membership repository, repositories, domain services, task dispatcher and optional workers; apply startup validation and shutdown disposal.

**Inputs:** Environment/runtime configuration and secret references.

**Outputs:** FastAPI application dependencies and worker entry points.

**Dependencies:** Configuration provider, secret manager adapter, database, OIDC/token verifier and optional Redis/Celery adapter.

**Interfaces:** `AppDependencies`, `RequestContextFactory`, `UnitOfWorkFactory`, `Clock`, `TokenVerifier`, `MaintenanceDispatcher`.

**Failure scenarios:** Missing required configuration prevents startup. Database, identity or Redis failures follow an explicit process policy; Redis outages must not prevent startup of ingestion or API reads unless a maintenance-only feature is invoked.

**Security:** Privilege-separated DB identities, secret injection and no browser-visible credentials.

**Test strategy:** Startup matrix tests, fake dependencies for unit tests and real PostgreSQL integration tests for transaction context and RLS.

### 3.2 Authentication and Authorization

**Purpose:** Establish immutable tenant and role context.

**Inputs:** HTTP identity/token/session or machine credential and requested tenant/object context.

**Outputs:** `AccessContext` or `IngestContext`, or typed denial.

**Responsibilities:** Verify human or ingestion identity, resolve current tenant membership/role, authorize requested operations and set tenant context for a transaction.

**Dependencies:** Identity provider adapter, membership repository and repository unit of work.

**Interfaces:**

```python
class AccessService(Protocol):
    async def authorize_user(
        self, principal: VerifiedPrincipal, tenant_id: TenantId, operation: Operation
    ) -> AccessContext: ...

class AccessService(Protocol):
    async def authenticate_ingest(
        self, credential: IngestCredential
    ) -> IngestContext: ...
```

**Errors:** `UnauthenticatedError`, `ForbiddenError`, `MembershipUnavailableError`, `CredentialRevokedError`.

**Security:** Tenant and role are server-derived; owner identifiers are metadata only. RLS is defense in depth. Fail closed on verifier or membership outage.

**Test strategy:** unauthenticated and expired identities; revoked credentials; role matrix; direct-ID cross-tenant reads/writes; stale membership; RLS pool reset.

### 3.3 Agent Registry

**Purpose:** Create and list tenant-scoped agents.

**Inputs:** Trusted context, nonempty name and owner; tenant and agent list/read selectors.

**Outputs:** Committed `AgentView` or tenant agent list.

**Responsibilities:** Admin-only create; tenant uniqueness for agent ID; duplicate display names remain distinct; owner and active/archived state representation.

**Dependencies:** Agent repository and unit of work.

**Interfaces:** `register(context, name, owner)`, `list(context)`, `get(context, agent_id)`.

**Errors:** validation, forbidden, conflict, database unavailable and not-found.

**Security:** Admin check, tenant predicates and safe not-found responses.

**Test strategy:** AC-01; missing name/owner; Operator/Viewer denial; duplicate names; rollback; direct-ID cross-tenant access.

### 3.4 Telemetry Ingestion

**Purpose:** Validate, normalize and durably accept a versioned OTLP profile.

**Inputs:** `IngestContext`, decoded transport batch and original record fields.

**Outputs:** committed accepted/duplicate/conflict/rejected outcomes; protocol-specific response.

**Responsibilities:** decode transport; validate original records; verify tenant/agent; normalize allowed fields; insert or compare span identity atomically; map post-commit outcomes.

**Dependencies:** OTLP decoder, profile validator, span normalizer, agent lookup, span repository and unit of work.

**Interfaces:** See [INTERFACES.md](./INTERFACES.md).

**Error scenarios:** unknown/disallowed field; invalid required field; unknown agent; mismatched tenant; duplicate; conflict; commit loss/failure; batch rollback; body/size limit; exporter retry ambiguity.

**Security:** no payload, secret or prohibited field in database/log/broker/error. Credential maps tenant server-side.

**Test strategy:** AC-02/11/12; compatible OTel and custom Python producers; disallowed-field fixtures; duplicate races; lost response retry; conflict preservation; late child; batch rollback.

### 3.5 Monitoring and Tracing

**Purpose:** Return completed executions and correlated traces.

**Inputs:** trusted context, agent ID, root status, UTC interval or execution key.

**Outputs:** execution list, trace view, incomplete/missing-parent indicators and freshness.

**Responsibilities:** filter completed roots by end-time interval; reconstruct trace by trace/parent IDs; preserve orphan/missing-parent state; never infer.

**Dependencies:** span repository, execution repository and primary unit of work.

**Errors:** invalid interval; inaccessible agent/root; database unavailable; ambiguous orphan/multi-root (safe explicit unresolved state).

**Security:** tenant predicates and safe not-found.

**Test strategy:** AC-03/04/12; empty list; late child; missing parent; unknown status; out-of-order spans; direct-ID cross tenant.

### 3.6 Performance, Behavior and Cost Analytics

**Purpose:** Provide on-demand performance and observed cost calculations.

**Inputs:** trusted context, agent ID and UTC window.

**Outputs:** count, failed/unknown count, nearest-rank p95, failure rate, ordered explicit steps, cost status and freshness.

**Responsibilities:** use one primary snapshot; preserve missing states; apply span-effective USD rates; identify unpriced steps and contributing executions.

**Dependencies:** root/span repository, rate repository and pure calculators.

**Interfaces:** `calculate_performance`, `ordered_observed_steps`, `calculate_cost`.

**Errors:** invalid window, missing source, database unavailable, invalid/rate-overlap state and decimal overflow.

**Security:** tenant scope and read authorization.

**Test strategy:** AC-05/06/07/13/14; 100/200/300/400 fixture; unknown status; no runs; zero-token step; missing usage/rate; overlapping effective periods; all step ties.

### 3.7 Recommendation Engine

**Purpose:** Evaluate the deterministic repeated-failure rule and manage active findings/reviews.

**Inputs:** trusted context, agent ID and injected server UTC clock.

**Outputs:** active findings with all evidence and review data, or review result/conflict.

**Responsibilities:** group distinct failed completed roots by nonempty root category; require at least three in the preceding 24 hours; reconcile occurrences; serialize review/evaluation; preserve active review.

**Dependencies:** repeated-failure rule, monitoring repository, finding repository and unit of work.

**Interfaces:** `evaluate_for_view`, `review`.

**Errors:** inactive/stale occurrence, forbidden Viewer review, concurrent conflict, database unavailable and invalid state transition.

**Security:** no cross-tenant evidence, no agent action and no cause/savings claim.

**Test strategy:** AC-08/09; category/agent/window qualification; active review preservation; inactive/requalification new occurrence; concurrent review/evaluation; Viewer denial.

### 3.8 Governance

**Purpose:** Provide authorized owner and finding-review evidence.

**Inputs:** trusted context and tenant/agent/finding identity.

**Outputs:** owner, reviewer and review timestamp as applicable.

**Responsibilities:** reuse registry and finding records and enforce read roles.

**Dependencies:** agent/finding repositories and access service.

**Security:** owner identity is not a grant; no extra broad audit claims.

**Test strategy:** AC-01/09/10/15; owner without membership; Viewer read; cross-tenant direct ID.

### 3.9 Background Maintenance

**Purpose:** Execute approved non-authoritative optional jobs.

**Inputs:** opaque job ID and durable PostgreSQL job record.

**Outputs:** durable job state, visible success/failure and bounded retry state.

**Responsibilities:** enqueue identifier-only work, lease, execute idempotently, reconcile missing dispatches and expose status.

**Dependencies:** PostgreSQL job repository, Redis/Celery and reconciler.

**Security:** derive tenant from durable row; do not put customer payload or credentials on queue.

**Test strategy:** broker outage, worker crash, duplicate delivery, retry exhaustion, expired lease and tenant isolation.

## 4. Pydantic Model Boundary

Proposed Pydantic models use strict request validation, timezone-aware UTC values, `Decimal` serialized as decimal strings and no arbitrary attributes. They are design contracts, not executable code.

```python
class AgentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    owner: str

class Window(BaseModel):
    start: datetime
    end: datetime

class ExecutionKey(BaseModel):
    trace_id: str
    root_span_id: str

class ExecutionView(BaseModel):
    key: ExecutionKey
    status: Literal["success", "error", "unknown"]
    started_at: datetime
    ended_at: datetime
    duration_ms: Decimal

class AnalyticsView(BaseModel):
    completed_count: int
    failed_count: int
    unknown_count: int
    failure_rate_percent: Decimal | None
    p95_duration_ms: Decimal | None
    freshness: Freshness

class CostView(BaseModel):
    currency: Literal["USD"]
    status: Literal["complete_observed", "partial", "unavailable"]
    estimated_usd: Decimal | None
    unpriced_step_count: int
    priced_steps: list[PricedStep]
    unpriced_steps: list[UnpricedStep]
    freshness: Freshness

class FindingView(BaseModel):
    finding_id: UUID
    occurrence_id: UUID
    agent_id: UUID
    error_category: str
    rule: Literal["repeated_failure"]
    window_start: datetime
    window_end: datetime
    execution_count: int
    executions: list[ExecutionKey]
    action: str
    review: ReviewView | None
```

Implementations must add field constraints, identifier formats and `Decimal` precision after the contract is approved. `None` means unavailable or absent, never a zero.

## 5. Telemetry Normalization Pipeline

```mermaid
flowchart LR
    D["OTLP decode"]
    V["Original-record validation"]
    A["Trusted agent lookup"]
    N["Allowlisted normalization"]
    C["Identity compare"]
    W["PostgreSQL commit"]
    R["Safe outcome mapping"]
    D --> V --> A --> N --> C --> W --> R
```

`NormalizedSpan` design fields: trusted tenant ID, registered agent ID, trace ID, span ID, optional parent span ID, name, start/end, root status, optional step type/category/model usage and server ingestion timestamp. It excludes payload attributes/events and all prohibited fields.

The normalizer must not accept a prohibited or invalid original record and then redact it into an accepted record. Conflict equivalence and corrections require the published contract.

## 6. Transactions and Concurrency

- Start a fresh primary transaction for authoritative reads.
- Use database uniqueness and transaction-local comparisons for `(tenant_id, trace_id, span_id)`.
- Ingest duplicate/conflict races atomically; do not rely on an application-only set.
- Use a consistent snapshot for execution, traces, performance and cost.
- Serialize finding evaluation and review for the same finding/agent lock scope.
- Reject overlapping rate periods in a transaction and lock/compare under a consistent order.
- If commit outcome is unknown, do not report success and let the producer retry.
- Unit-of-work rollback must clear tenant context before returning pooled connections.

## 7. Error Convention

All domain errors have stable machine codes and safe client messages.

| HTTP | Code | Meaning |
|---|---|---|
| 400 | `MALFORMED_REQUEST` | Decode failure |
| 401 | `UNAUTHENTICATED` | Missing or invalid identity |
| 403 | `FORBIDDEN` | Tenant membership or role denied |
| 404 | `NOT_FOUND` | Safe absence or inaccessible object |
| 409 | `CONFLICT` | Rate overlap, span conflict or stale occurrence |
| 422 | `VALIDATION_ERROR` | Invalid profile or request |
| 503 | `DEPENDENCY_UNAVAILABLE` | Database or required identity dependency unavailable |
| 500 | `INTERNAL_ERROR` | Unexpected fault |

OTLP has protocol-specific response semantics and must not reuse JSON REST codes. Error logs include correlation ID and safe code only; raw values, stack values and request bodies are excluded.

## 8. Configuration

Configuration packages must distinguish required, optional and secret values:

- database URL/TLS/pool limits;
- identity issuer/audience and trusted JWKS/session policy;
- allowed web origins and session security;
- telemetry contract version, size limits and approved transport;
- optional Redis broker URL;
- log level and redaction policy;
- observability exporter endpoint;
- application timezone and server clock source.

Startup must validate required values and fail explicitly. No secrets, credential payloads or data-plane payloads are stored in environment templates or source.

## 9. Frontend Component Architecture

The existing Next.js foundation may evolve into these feature components:

- `SessionTenantShell`: session, selected tenant and safe navigation.
- `AgentRegistry`: list/register agent forms.
- `ExecutionExplorer`: status/window filters and list.
- `TraceViewer`: associated spans and explicit missing-parent state.
- `AnalyticsPanel`: count/failure/p95 and freshness.
- `CostPanel`: complete/partial/unavailable and priced/unpriced evidence.
- `RecommendationPanel`: evaluation request, evidence links and review.
- `SharedDataState`: loading, empty, incomplete, partial, unavailable, denied and error.
- `ApiClient`: typed request/error mapping.

The browser is not authorization. Hide actions for usability only; API still enforces role and tenant rules. Customer-provided strings must be escaped/rendered as text. Stale or cached data cannot be presented as current.

## 10. Module Test Requirements

| Area | Minimum tests |
|---|---|
| Auth | missing/expired/revoked identity, direct-ID cross tenant, role matrix, RLS context reset |
| Registry | AC-01, duplicate names, rollback and unauthorized write |
| Ingestion | AC-02/11/12, OTel and Python fixtures, duplicate race, conflict, lost response and batch rollback |
| Monitoring | AC-03/04/12, missing parent, empty list, late span and snapshot semantics |
| Analytics | AC-05/06/07/14, unknown status, p95, zero tokens, missing usage/rate and tie ordering |
| Cost/rates | AC-13, overlap, effective-at-span-start, negative and concurrent writes |
| Recommendations | AC-08/09, threshold, category, active/inactive lifecycle, concurrency and no remediation |
| Privacy | prohibited content absent from DB/log/broker and safe operational counts |
| Frontend | loading/empty/incomplete/partial/unavailable/denied states and safe evidence links |

No test suite is claimed to pass until it is run and the NFR measurement environment is approved.

## 11. Background Workflow

No critical MVP workflow is asynchronous. If an approved maintenance job is needed:

1. Commit a durable tenant-scoped job row.
2. Dispatch only opaque job ID.
3. Worker loads trusted row and acquires/validates a lease.
4. Execute an idempotent operation.
5. Commit result, retry state or failure.
6. Reconciler finds un-dispatched/expired work and re-dispatches within approved limits.

Redis loss cannot erase accepted telemetry or prove job completion.

## 12. Design Blockers and Approval Gates

| ID | Blocker | Owner |
|---|---|---|
| LLD-01 | Viewer evaluation persistence versus read-only role | Product/security |
| LLD-02 | Exact OTLP transport, profile, status/category mapping and conflict contract | Architecture/integration/product/security |
| LLD-03 | Batch partial-success and exporter retry behavior | Architecture/integration |
| LLD-04 | Finding 24-hour endpoint and concurrent review/evaluation semantics | Product/architecture |
| LLD-05 | Rate precision, rounding and effective-period endpoints | Product/finance |
| LLD-06 | OIDC, credential lifecycle, RLS and tenant provisioning | Security/platform |
| LLD-07 | Retention, deletion, legal hold, RPO/RTO and backup restore | Product/security/platform |
| LLD-08 | NFR workloads and exact SLO measurement environment | Product/platform |

Do not begin application implementation until these blockers are resolved or explicitly accepted as implementation assumptions in a documented, approved change.
