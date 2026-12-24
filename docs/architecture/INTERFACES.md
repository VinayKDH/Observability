# Service, Telemetry and Adapter Interfaces

**Status:** Proposed internal interfaces. They are not implementations and require architecture and security approval.

## 1. Shared Types

```python
class AccessContext:
    principal_id: str
    tenant_id: TenantId
    role: Literal["admin", "operator", "viewer"]

class IngestContext:
    credential_id: str
    tenant_id: TenantId
    allowed_agent_ids: frozenset[AgentId] | None

class UnitOfWork(Protocol):
    async def commit(self) -> None: ...
    async def rollback(self) -> None: ...

class Clock(Protocol):
    def utc_now(self) -> datetime: ...

class DomainError(Exception):
    code: str
```

Operations are synchronous domain calls. Transport and database adapters may implement I/O asynchronously.

## 2. Application Services

```python
class AgentService(Protocol):
    async def register(
        self, context: AccessContext, name: str, owner: str
    ) -> AgentView: ...
    async def list(self, context: AccessContext) -> list[AgentView]: ...

class IngestService(Protocol):
    async def accept_batch(
        self, context: IngestContext, original_records: list[DecodedRecord]
    ) -> IngestOutcome: ...

class MonitoringService(Protocol):
    async def list_executions(
        self, context: AccessContext, agent_id: AgentId,
        window: Window, status: ExecutionStatus | None
    ) -> ExecutionList: ...
    async def get_trace(
        self, context: AccessContext, agent_id: AgentId, key: ExecutionKey
    ) -> TraceView: ...

class AnalyticsService(Protocol):
    async def calculate(
        self, context: AccessContext, agent_id: AgentId, window: Window
    ) -> AnalyticsView: ...
    async def observed_steps(
        self, context: AccessContext, agent_id: AgentId, key: ExecutionKey
    ) -> list[ObservedStep]: ...
    async def calculate_cost(
        self, context: AccessContext, agent_id: AgentId, window: Window
    ) -> CostView: ...

class RateService(Protocol):
    async def create(
        self, context: AccessContext, rate: RateWrite
    ) -> RateView: ...
    async def replace(
        self, context: AccessContext, rate_id: RateId, rate: RateWrite
    ) -> RateView: ...

class RecommendationService(Protocol):
    async def evaluate_for_view(
        self, context: AccessContext, agent_id: AgentId
    ) -> EvaluationView: ...
    async def review(
        self, context: AccessContext, finding_id: FindingId,
        occurrence_id: FindingOccurrenceId
    ) -> ReviewView: ...
```

## 3. Telemetry Normalization

```python
class ProfileValidator(Protocol):
    def validate_original(
        self, context: IngestContext, record: DecodedRecord
    ) -> ValidationResult: ...

class SpanNormalizer(Protocol):
    def normalize(
        self, context: IngestContext, validated_record: ValidatedRecord
    ) -> NormalizedSpan: ...

class SpanRepository(Protocol):
    async def insert_or_compare(
        self, uow: UnitOfWork, span: NormalizedSpan
    ) -> Literal["inserted", "duplicate", "conflict"]: ...

class OtlpResponseMapper(Protocol):
    def map_outcome(
        self, outcome: IngestOutcome
    ) -> OtlpTransportResponse: ...
```

`NormalizedSpan` must contain:

- trusted tenant and registered agent ID;
- trace, span and optional parent span ID;
- name and aware UTC start/end;
- completed root status or explicit unknown representation;
- optional explicit step type, root/child error category and model usage;
- server-assigned ingestion timestamp.

It must not contain raw attributes/events, payload text or prohibited fields.

The receiver validates original content before normalization. It must never convert an invalid record into a valid one by redaction.

## 4. Repository Contracts

Repositories receive trusted tenant context and unit-of-work instances. They must add tenant predicates even if RLS is enabled.

```python
class AgentRepository(Protocol):
    async def create(self, uow, tenant_id, name, owner) -> AgentView: ...
    async def get(self, uow, tenant_id, agent_id) -> AgentView | None: ...

class SpanRepository(Protocol):
    async def roots_in_window(
        self, uow, tenant_id, agent_id, window
    ) -> list[ExecutionSpan]: ...
    async def trace(
        self, uow, tenant_id, agent_id, key
    ) -> list[NormalizedSpan]: ...

class RateRepository(Protocol):
    async def effective_at(
        self, uow, tenant_id, model_id, span_start
    ) -> RateView | None: ...
    async def create_if_no_overlap(
        self, uow, tenant_id, rate
    ) -> RateView: ...

class FindingRepository(Protocol):
    async def reconcile(
        self, uow, tenant_id, agent_id, candidates, evaluated_at
    ) -> list[FindingView]: ...
    async def review(
        self, uow, tenant_id, reviewer_id, finding_id, occurrence_id
    ) -> ReviewView: ...
```

## 5. Recommendation Rule Interfaces

```python
class RuleContext:
    tenant_id: TenantId
    agent_id: AgentId
    evaluated_at: datetime
    window_start: datetime
    window_end: datetime

class RecommendationRule(Protocol):
    def evaluate(
        self, context: RuleContext,
        roots: list[CompletedRoot]
    ) -> list[FindingCandidate]: ...

class RepeatedFailureRule:
    def evaluate(...):
        # group failed completed roots by nonempty root category
        # require at least three distinct executions
        # preserve all execution keys
        ...
```

New rules require separate approval. The interface must not call an agent, LLM or remediation system.

## 6. Adapter Interface

```python
class AgentAdapter(Protocol):
    def instrument(self, config: AdapterConfig) -> InstrumentationHandle: ...
    def emit_profile_record(
        self, event: FrameworkEvent
    ) -> ExportOutcome: ...
    def shutdown(self) -> None: ...
```

Adapters are producer-side, untrusted clients. They may translate framework events to the profile but must preserve trace/parent identity and required agent/tenant scope. They must not:

- send prohibited fields;
- claim delivery when the exporter fails;
- trust framework-generated tenant as backend authority;
- suppress validation or rejection;
- infer hidden intent or add invented category/status.

The custom Python adapter is the MVP priority. Named native integrations remain future candidates.

## 7. Background Ports

```python
class MaintenanceDispatcher(Protocol):
    async def enqueue(self, job_id: JobId) -> None: ...

class MaintenanceWorker(Protocol):
    async def run(self, job_id: JobId) -> JobOutcome: ...

class MaintenanceReconciler(Protocol):
    async def reconcile(self) -> list[JobId]: ...
```

The durable row is authoritative for tenant, job type and state. Queue payload contains only opaque job ID. Redis loss cannot erase accepted telemetry or prove job completion.
