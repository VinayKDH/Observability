# Data Flow Architecture

**Status:** Proposed flows for the MVP. Transport, profile, authentication, batch semantics, conflict reconciliation, retention and exact retry behavior require approval before implementation.

## Data Classes

| Data class | Examples | Handling |
|---|---|---|
| Tenant-regulated application evidence | Agent identity, spans, usage, findings/reviews | PostgreSQL only; tenant scoped; encrypted at rest and in transit |
| Authentication data | Session, token assertion, credential mapping | Provider/session infrastructure; secrets and credentials in secret manager |
| Operational telemetry | Accepted/rejected/duplicate/conflict counts and freshness | Aggregated, access-controlled, no payload or credential values |
| Prohibited telemetry | Prompts, responses, tool arguments, secrets, free-form attributes/events | Reject before storage; never include in logs or broker |
| Broker maintenance metadata | Opaque job ID, tenant ID and job type | Durable job state remains in PostgreSQL; no sensitive payload |

## Authentication and Authorization Flow

```mermaid
sequenceDiagram
    actor User
    participant Web as Next.js
    participant IdP as Identity Provider
    participant API as FastAPI
    participant PG as PostgreSQL

    User->>Web: Open protected resource
    Web->>IdP: OIDC authorization flow
    IdP-->>Web: Signed authentication response
    Web->>Web: Validate state, nonce and session policy
    User->>Web: Tenant/resource request
    Web->>API: Server-side principal and requested tenant
    API->>PG: Resolve tenant membership and role
    API->>API: Enforce tenant and operation authorization
    API->>PG: Begin tenant-scoped transaction
    PG-->>API: Authorized result or zero matching rows
    API-->>Web: Result or safe error
```

For machine ingestion:

```mermaid
sequenceDiagram
    participant Producer as Agent / exporter
    participant API as Ingestion receiver
    participant PG as PostgreSQL

    Producer->>API: Credential and profile record
    API->>API: Authenticate credential
    API->>API: Resolve fixed tenant and allowed agent scope
    API->>API: Validate mandatory fields and reject disallowed fields
    API->>PG: Verify agent association and commit accepted spans
    PG-->>API: Committed / duplicate / conflict
    API-->>Producer: Documented acknowledgement or rejection
```

The API must never interpret a producer-supplied tenant as authority. Ingestion credentials are tenant-scoped and preferably agent scoped; credential issuance and revocation are security approvals.

PostgreSQL RLS is proposed as defense in depth. The application sets an immutable tenant context before SQL and executes data operations with a non-owner, non-bypass application role. Connection pools must reset context after every transaction. Migration and administration identities are excluded from normal row policies and require controlled access.

## Agent Registration and Telemetry Ingestion Flow

```mermaid
sequenceDiagram
    actor Admin
    participant API as Registry / Receiver
    participant PG as PostgreSQL
    participant Agent as Agent / exporter

    Admin->>API: Create agent name and owner
    API->>API: Authorize Admin and tenant
    API->>PG: Insert tenant-unique agent
    PG-->>API: Commit and agent ID
    API-->>Admin: Agent identity

    Agent->>API: Authenticated profile record
    API->>API: Decode and validate original record
    alt Invalid, unknown tenant/agent or prohibited field
        API-->>Agent: Rejection; no storage
    else Valid
        API->>PG: Verify tenant/agent; compare span identity
        alt Equivalent duplicate
            PG-->>API: Idempotent acknowledgement
        else Conflicting payload
            PG-->>API: Conflict outcome
        else New or late span
            PG-->>API: Commit accepted normalized span
        end
        API-->>Agent: Outcome after commit
    end
```

### Ingestion Rules

1. Validate the original decoded record before normalizing or storing it.
2. Reject unknown agents, mismatched tenant credentials, mandatory-field errors, prohibited field names, free-form attributes/events, and invalid timestamps or usage.
3. A valid duplicate with identical normalized content is idempotent. A conflict is reported and evidence is not silently overwritten.
4. Commit accepted spans before acknowledging success.
5. If the response is lost, a retry reaches the duplicate/conflict path.
6. Out-of-order spans are accepted and incorporated into the next primary read.
7. Missing roots or parents remain incomplete; the receiver does not infer the relationship.
8. Batch semantics remain to be approved. If partial batch success is used, return an OTLP-compatible partial outcome and per-record safe error classification without raw payloads.

## Monitoring and Trace Flow

```mermaid
flowchart LR
    UI["Authenticated API request"]
    AUTH["Tenant / role authorization"]
    MON["Monitoring query"]
    PG[("PostgreSQL primary")]
    TRACE["Trace reconstruction"]
    STEPS["Explicit model/tool ordering"]
    RESP["View with freshness"]

    UI --> AUTH --> MON --> PG
    PG --> TRACE
    PG --> STEPS
    TRACE --> RESP
    STEPS --> RESP
```

```mermaid
sequenceDiagram
    actor Operator
    participant API as Monitoring / Analytics
    participant PG as PostgreSQL primary

    Operator->>API: Agent, status, UTC interval
    API->>API: Authorize tenant and role
    API->>PG: Fresh transaction for roots/spans/rates
    PG-->>API: Committed evidence snapshot
    API->>API: Reconstruct parent/child relationships
    API->>API: Calculate count, unknown, failure, p95 and cost
    API-->>Operator: Results plus latest represented ingestion time
```

The execution window applies UTC `[start, end)` to completed root end time. Performance and trace views read the primary, not stale caches or replicas. A view starting after an ingestion commit can include it; an overlapping view is allowed to have an earlier snapshot but must not claim later freshness.

## Analytics and Cost Flow

```mermaid
flowchart TB
    EX["Completed roots"]
    SP["Accepted spans"]
    RT["Tenant/model rate cards"]
    PERF["Performance calculation"]
    BEH["Observed step calculation"]
    COST["Cost calculation"]
    STATE["Empty / complete / partial / unavailable"]

    EX --> PERF
    EX --> STATE
    SP --> BEH
    SP --> COST
    RT --> COST
    PERF --> STATE
    BEH --> STATE
    COST --> STATE
```

Cost calculation rules:

- Match the tenant/model rate effective at the observed span start time.
- Calculate input tokens × input rate + output tokens × output rate.
- Sum only priced observed model spans.
- If a model step lacks usage or an effective rate, mark one unpriced step and return partial.
- If no observed model step exists or none can be priced, return unavailable.
- A valid zero-token priced step is `$0.00`.
- The result is an estimate for observed steps, not a billed total.

Analytics must distinguish missing data from measured zero. Missing telemetry, unknown status, missing category and missing usage are separate states.

## Recommendation Evaluation Flow

```mermaid
sequenceDiagram
    actor User
    participant API as Recommendation module
    participant PG as PostgreSQL

    User->>API: View recommendations
    API->>PG: Fresh tenant/agent completed root snapshot
    PG-->>API: Failed roots with category and timestamp
    API->>API: Group distinct executions by root category
    API->>API: Qualify groups with at least 3 runs in 24 hours
    API->>PG: Serialize finding/occurrence transaction
    PG-->>API: Active or inactive finding state
    API-->>User: Rule, category, count, window, evidence links

    actor AdminOrOperator
    AdminOrOperator->>API: Mark active finding reviewed
    API->>PG: Verify active state and authorize role
    API->>PG: Transactional reviewer/timestamp update
    PG-->>API: Committed review
    API-->>AdminOrOperator: Review result
```

Evaluation occurs on recommendations view and may also be triggered by an explicit future maintenance operation if approved. The MVP rule does not infer cause, savings or remediation. The stable finding identity is `(tenant, agent, category)`; occurrence state is separate. Concurrent evaluation/review uses serializable or row-level locking.

The exact 24-hour endpoint inclusivity and simultaneous evaluation/review conflict semantics are open approvals.

## Synchronous and Asynchronous Communication

| Flow | Mode | Source of truth | Error behavior |
|---|---|---|---|
| Human UI/API | Synchronous | PostgreSQL | Return safe, typed errors; retry only documented transient failures |
| OTLP ingestion/acknowledgment | Synchronous | PostgreSQL commit | No success until commit; producer retries are identity-safe |
| Read/calculation | Synchronous | Fresh PostgreSQL primary transaction | Fail or return unavailable state; never substitute stale cache |
| Finding evaluation/review | Synchronous | PostgreSQL transaction | Conflict or below-threshold state; no automatic action |
| Celery maintenance | Asynchronous | Durable job row in PostgreSQL | Broker failure is operational failure, not evidence loss |
| Reconciler | Scheduled/on-demand asynchronous | PostgreSQL job state | Re-dispatch/retry bounded jobs; make failures visible |

## Failure and Recovery Flows

| Failure | Required behavior |
|---|---|
| Invalid/disallowed telemetry | Rejected response; no persistence, raw log or broker copy |
| Database commit failure | Return retryable service error; do not claim acceptance |
| Lost ingestion response | Producer retries; duplicate comparison prevents double-counting |
| Identity provider unavailable | Fail closed for human operations; ingestion credentials may use a separate approved mechanism |
| PostgreSQL unavailable | Ingestion unavailable and no fake success; reads fail safely; do not use stale projections |
| Redis/Celery unavailable | No effect on accepted telemetry or finding evaluation; maintenance state is visible |
| Late span | Include on the next fresh read; duplicate not added |
| Conflicting span | Report conflict and preserve existing evidence |
| Missing parent | Mark trace incomplete |
| Missing usage/rate | Cost partial or unavailable |
| Data deletion/restore | Follow approved tenant-aware policy; unresolved until retention/RPO/RTO are approved |
