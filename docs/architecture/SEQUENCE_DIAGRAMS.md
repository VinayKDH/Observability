# Low-Level Sequence Diagrams

**Status:** Proposed flows for the MVP. They describe no implemented behavior.

## Agent Registration

```mermaid
sequenceDiagram
    actor Admin
    participant Web as Next.js
    participant API as FastAPI route
    participant Auth as AccessService
    participant Agent as AgentService
    participant DB as PostgreSQL

    Admin->>Web: Enter agent name and owner
    Web->>API: POST /api/v1/tenants/{tenant_id}/agents
    API->>Auth: Verify identity and resolve membership/role
    Auth-->>API: Admin AccessContext
    API->>Agent: register(context, name, owner)
    Agent->>DB: Begin tenant transaction
    Agent->>DB: Insert tenant-scoped agent
    DB-->>Agent: Commit and agent ID
    Agent-->>API: AgentView
    API-->>Web: 201 AgentView
    Web-->>Admin: Display ID
```

Invalid input or role denial occurs before successful state. Duplicate names remain distinguishable by ID.

## Telemetry Ingestion

```mermaid
sequenceDiagram
    participant Producer as Agent or exporter
    participant API as OTLP receiver
    participant Auth as AccessService
    participant Norm as Validator and normalizer
    participant DB as PostgreSQL

    Producer->>API: Authenticated OTLP batch
    API->>Auth: Authenticate credential
    Auth-->>API: Trusted IngestContext
    loop Each original record
        API->>Norm: Validate original record
        Norm-->>API: Valid normalized span or rejection
    end
    API->>DB: Begin transaction
    API->>DB: Verify agent and insert/compare spans
    alt Commit succeeds
        DB-->>API: Accepted, duplicate or conflict outcomes
        API-->>Producer: Protocol response after commit
    else Commit fails or outcome unknown
        DB-->>API: Failure or unknown
        API-->>Producer: Retryable protocol error; no success
    end
```

There is no broker in this path. Rejected records are not stored or logged. The exact OTLP batch and partial-success contract remains open.

## Trace Retrieval

```mermaid
sequenceDiagram
    actor User
    participant Web as Next.js
    participant API as Trace route
    participant Auth as AccessService
    participant Mon as MonitoringService
    participant DB as PostgreSQL

    User->>Web: Open execution trace
    Web->>API: GET agent/execution trace
    API->>Auth: Verify user, tenant membership and read role
    Auth-->>API: Authorized AccessContext
    API->>Mon: get_trace(context, agent, execution key)
    Mon->>DB: Begin fresh tenant-scoped primary read
    DB-->>Mon: Root and associated spans
    Mon->>Mon: Reconstruct parent/child links
    Mon-->>API: TraceView, incomplete/missing state and freshness
    API-->>Web: 200 TraceView or safe error
    Web-->>User: Render trace
```

A read beginning after accepted late-span commit includes the span. No ambiguous orphan is assigned to an arbitrary root.

## Recommendation Generation

```mermaid
sequenceDiagram
    actor User
    participant Web as Next.js
    participant API as Recommendation route
    participant Auth as AccessService
    participant Rec as RecommendationService
    participant Rule as RepeatedFailureRule
    participant DB as PostgreSQL

    User->>Web: Open recommendations
    Web->>API: POST recommendation-evaluation
    API->>Auth: Verify tenant and role/policy
    Note over API,Auth: Viewer evaluation permission unresolved
    Auth-->>API: Authorized AccessContext
    API->>Rec: evaluate_for_view(context, agent)
    Rec->>DB: Begin serialized transaction
    Rec->>DB: Read distinct failed completed roots
    DB-->>Rec: Evidence snapshot
    Rec->>Rule: Evaluate category and 24-hour threshold
    Rule-->>Rec: Finding candidates and all execution keys
    Rec->>DB: Reconcile occurrences and active review
    DB-->>Rec: Commit
    Rec-->>API: EvaluationView
    API-->>Web: 200 EvaluationView
    Web-->>User: Render rule and evidence links

    opt Admin or Operator reviews
        User->>Web: Mark active finding reviewed
        Web->>API: POST occurrence review
        API->>Rec: review(context, finding, occurrence)
        Rec->>DB: Serialize and recheck active state
        Rec->>DB: Commit reviewer and timestamp
        DB-->>Rec: Review committed
        Rec-->>API: ReviewView
        API-->>Web: 200 ReviewView
    end
```

The evaluation is request-time and may persist occurrence state. It must not be retried as an implicit background action or trigger remediation.
