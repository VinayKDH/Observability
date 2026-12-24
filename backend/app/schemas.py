from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AgentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    owner: str = Field(min_length=1)

    @field_validator("name", "owner")
    @classmethod
    def no_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class AgentView(BaseModel):
    id: UUID
    name: str
    owner: str
    state: Literal["active", "archived"]


class AgentList(BaseModel):
    items: list[AgentView]


class SpanIngest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    trace_id: str
    span_id: str
    agent_id: str
    parent_span_id: str | None = None
    name: str
    started_at: datetime
    ended_at: datetime
    is_root: bool = False
    status: Literal["success", "error", "unknown"] = "unknown"
    error_category: str | None = None
    step_type: Literal["model", "tool", "unknown"] | None = None
    model_id: str | None = None
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)

    @field_validator("trace_id", "span_id", "agent_id", "name")
    @classmethod
    def nonempty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be blank")
        return value


class TelemetryResult(BaseModel):
    accepted: int
    duplicate: int
    conflict: int
    rejected: int


class ExecutionKey(BaseModel):
    trace_id: str
    root_span_id: str


class ExecutionView(BaseModel):
    key: ExecutionKey
    status: Literal["success", "error", "unknown"]
    started_at: datetime
    ended_at: datetime
    duration_ms: Decimal


class Freshness(BaseModel):
    latest_ingested_at: datetime | None


class Window(BaseModel):
    model_config = ConfigDict(extra="forbid")
    start: datetime
    end: datetime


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
    effective_until: datetime | None = None

    @field_validator("input_usd_per_token", "output_usd_per_token")
    @classmethod
    def finite_nonnegative(cls, value: Decimal) -> Decimal:
        if not value.is_finite() or value < 0:
            raise ValueError("must be finite and nonnegative")
        return value


class RateView(RateWrite):
    id: UUID


class RateList(BaseModel):
    items: list[RateView]


class PricedStep(BaseModel):
    execution: ExecutionKey
    span_id: str
    model_id: str
    input_tokens: int
    output_tokens: int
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
    action: str
    review: ReviewView | None


class EvaluationView(BaseModel):
    evaluated_at: datetime
    findings: list[FindingView]
