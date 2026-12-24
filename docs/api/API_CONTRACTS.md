# API Contracts

**Status:** Proposed REST and ingestion contracts. The routes, field names, status mappings and OTLP profile require approval before implementation.

## 1. Transport Conventions

- Base path: `/api/v1`.
- JSON endpoints require authenticated tenant membership and role checks.
- Tenant IDs in paths are selectors and never proof of membership.
- RFC 3339 timestamps are normalized to UTC.
- Execution windows use root end time and `[start, end)`.
- `Decimal` values are decimal strings; integer token counts are nonnegative.
- Unknown/absent fields use `null` only where the contract defines unavailable/absent. Empty collections are arrays.
- Responses contain safe messages and a server correlation ID.
- No endpoint returns prompts, responses, tool arguments, secrets or free-form attributes.

## 2. REST Endpoints

| Method / path | Role | Success | Principal or validation errors |
|---|---|---|---|
| `POST /tenants/{tenant_id}/agents` | Admin | 201 `AgentView` | 401, 403, 422, 503 |
| `GET /tenants/{tenant_id}/agents` | Read | 200 `AgentList` | 401, 403, 503 |
| `GET /tenants/{tenant_id}/agents/{agent_id}/executions` | Read | 200 `ExecutionList` | 401, 403, 404, 422, 503 |
| `GET /tenants/{tenant_id}/agents/{agent_id}/executions/{trace_id}/{root_span_id}/trace` | Read | 200 `TraceView` | 401, 403, 404, 503 |
| `GET /tenants/{tenant_id}/agents/{agent_id}/analytics` | Read | 200 `AnalyticsView` | 401, 403, 404, 422, 503 |
| `GET /tenants/{tenant_id}/agents/{agent_id}/cost` | Read | 200 `CostView` | 401, 403, 404, 422, 503 |
| `POST /tenants/{tenant_id}/rates` | Admin | 201 `RateView` | 401, 403, 409, 422, 503 |
| `PUT /tenants/{tenant_id}/rates/{rate_id}` | Admin | 200 `RateView` | 401, 403, 404, 409, 422, 503 |
| `GET /tenants/{tenant_id}/rates` | Read | 200 `RateList` | 401, 403, 503 |
| `POST /tenants/{tenant_id}/recommendation-evaluations` | A/O; Viewer unresolved | 200 `EvaluationView` | 401, 403, 404, 422, 409, 503 |
| `POST /tenants/{tenant_id}/recommendations/{finding_id}/occurrences/{occurrence_id}/review` | Admin/Operator | 200 `ReviewView` | 401, 403, 404, 409, 503 |

These are proposed paths under `/api/v1`. Exact route naming and pagination require approval. Finding evidence must not be silently truncated.

## 3. Pydantic Models

```python
class ErrorResponse(BaseModel):
    code: str
    message: str
    correlation_id: str

class Freshness(BaseModel):
    latest_ingested_at: datetime | None

class Window(BaseModel):
    model_config = ConfigDict(extra="forbid")
    start: datetime
    end: datetime

class AgentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    owner: str

class AgentView(BaseModel):
    id: UUID
    name: str
    owner: str
    state: Literal["active", "archived"]

class ExecutionKey(BaseModel):
    trace_id: str
    root_span_id: str

class ExecutionView(BaseModel):
    key: ExecutionKey
    status: Literal["success", "error", "unknown"]
    started_at: datetime
    ended_at: datetime
    duration_ms: Decimal

class ExecutionList(BaseModel):
    window: Window
    items: list[ExecutionView]
    freshness: Freshness

class SpanView(BaseModel):
    span_id: str
    parent_span_id: str | None
    name: str
    started_at: datetime
    ended_at: datetime
    step_type: Literal["model", "tool", "unknown"]
    error_category: str | None

class TraceView(BaseModel):
    execution: ExecutionView
    spans: list[SpanView]
    incomplete: bool
    missing_parent_ids: list[str]
    freshness: Freshness

class AnalyticsView(BaseModel):
    window: Window
    completed_count: int
    failed_count: int
    unknown_count: int
    failure_rate_percent: Decimal | None
    p95_duration_ms: Decimal | None
    freshness: Freshness

class RateWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model_id: str
    input_usd_per_token: Decimal
    output_usd_per_token: Decimal
    effective_from: datetime
    effective_until: datetime | None

class RateView(RateWrite):
    id: UUID

class PricedStep(BaseModel):
    execution: ExecutionKey
    span_id: str
    model_id: str
    input_tokens: int
    output_tokens: int
    rate: RateView
    estimated_usd: Decimal

class UnpricedStep(BaseModel):
    execution: ExecutionKey
    span_id: str
    missing: list[Literal["model_id", "input_tokens", "output_tokens", "rate"]]

class CostView(BaseModel):
    window: Window
    currency: Literal["USD"]
    status: Literal["complete_observed", "partial", "unavailable"]
    estimated_usd: Decimal | None
    unpriced_step_count: int
    priced_steps: list[PricedStep]
    unpriced_steps: list[UnpricedStep]
    freshness: Freshness

class EvaluationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    agent_id: UUID

class ReviewView(BaseModel):
    finding_id: UUID
    occurrence_id: UUID
    reviewer_id: str
    reviewed_at: datetime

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
    action: Literal[
        "Inspect the linked failures and validate their shared cause."
    ]
    review: ReviewView | None

class EvaluationView(BaseModel):
    evaluated_at: datetime
    findings: list[FindingView]
```

Pydantic validators must:

- reject empty/whitespace names and owners;
- reject negative or non-finite rates/tokens;
- require aware UTC timestamps and `start < end`;
- reject unknown fields;
- enforce identifier formats after approval;
- enforce rate period ordering and overlap atomically at the service/persistence layer;
- prevent binary float values in monetary calculations.

## 4. Error Handling

| HTTP | Code | Meaning |
|---|---|---|
| 400 | `MALFORMED_REQUEST` | Request cannot be decoded |
| 401 | `UNAUTHENTICATED` | Missing/invalid identity |
| 403 | `FORBIDDEN` | Tenant or role denied |
| 404 | `NOT_FOUND` | Absent or inaccessible object |
| 409 | `CONFLICT` | Rate overlap, span conflict or stale/inactive occurrence |
| 422 | `VALIDATION_ERROR` | Invalid fields or window |
| 503 | `DEPENDENCY_UNAVAILABLE` | Required database or identity dependency unavailable |
| 500 | `INTERNAL_ERROR` | Unexpected server fault |

JSON error response:

```json
{
  "code": "VALIDATION_ERROR",
  "message": "The request contains invalid fields.",
  "correlation_id": "server-generated-id"
}
```

No submitted raw values, stack traces, credentials or cross-tenant object metadata are returned.

## 5. OTLP Ingestion Contract

OTLP is a separate protocol contract, not a JSON REST endpoint.

Required approval items:

- OTLP transport and encoding;
- SDK/semantic-convention versions;
- exact allowlist and required fields;
- tenant/agent mapping;
- root status and root category representation;
- unknown status behavior;
- batch limits and partial-success mapping;
- duplicate equivalence and conflict response;
- permanent/retryable rejection classification.

The receiver must authenticate the credential, derive tenant server-side, validate original records, reject disallowed records and return no success before commit.
