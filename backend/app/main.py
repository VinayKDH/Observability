import json
import math
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.auth import AccessContext, get_access, require_admin, require_review_role
from app.config import get_settings
from app.database import Base, engine, get_db
from app.models import (
    Agent,
    Finding,
    FindingOccurrence,
    FindingReview,
    RateCard,
    Span,
)
from app.schemas import (
    AgentCreate,
    AgentList,
    AgentView,
    AnalyticsView,
    CostView,
    ExecutionKey,
    ExecutionList,
    ExecutionView,
    EvaluationView,
    FindingView,
    Freshness,
    PricedStep,
    RateList,
    RateView,
    RateWrite,
    ReviewView,
    SpanIngest,
    SpanView,
    TelemetryResult,
    TraceView,
    UnpricedStep,
    Window,
)


app = FastAPI(title="AgentOps Intelligence API", version="0.1.0")
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def ensure_tenant(db: Session, tenant_id: str) -> None:
    from app.models import Tenant

    tenant = db.get(Tenant, tenant_id)
    if tenant is None:
        tenant = Tenant(id=tenant_id)
        db.add(tenant)
        db.commit()


def tenant_match(context: AccessContext, tenant_id: str) -> None:
    if context.tenant_id != tenant_id:
        raise HTTPException(status_code=403, detail="Tenant access denied")


def agent_view(agent: Agent) -> AgentView:
    return AgentView(id=UUID(agent.id), name=agent.name, owner=agent.owner, state=agent.state)


@app.post("/api/v1/tenants/{tenant_id}/agents", status_code=201)
def register_agent(
    tenant_id: str,
    payload: AgentCreate,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> AgentView:
    tenant_match(context, tenant_id)
    require_admin(context)
    ensure_tenant(db, tenant_id)
    agent = Agent(tenant_id=tenant_id, name=payload.name, owner=payload.owner)
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent_view(agent)


@app.get("/api/v1/tenants/{tenant_id}/agents")
def list_agents(
    tenant_id: str,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> AgentList:
    tenant_match(context, tenant_id)
    agents = db.query(Agent).filter(Agent.tenant_id == tenant_id).order_by(Agent.created_at).all()
    return AgentList(items=[agent_view(agent) for agent in agents])


@app.post("/api/v1/tenants/{tenant_id}/telemetry/spans")
def ingest_spans(
    tenant_id: str,
    records: list[SpanIngest],
    x_ingest_key: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> TelemetryResult:
    if x_ingest_key != settings.ingest_api_key:
        raise HTTPException(status_code=401, detail="Invalid ingestion credential")
    ensure_tenant(db, tenant_id)
    accepted = duplicate = conflict = rejected = 0
    for record in records:
        agent = db.query(Agent).filter(
            Agent.tenant_id == tenant_id,
            Agent.id == record.agent_id,
        ).first()
        if agent is None:
            rejected += 1
            continue
        if record.ended_at < record.started_at:
            rejected += 1
            continue
        existing = db.query(Span).filter(
            Span.tenant_id == tenant_id,
            Span.trace_id == record.trace_id,
            Span.span_id == record.span_id,
        ).first()
        if existing:
            incoming = record.model_dump_json(exclude={"agent_id"})
            if existing.normalized_payload_json == incoming:
                duplicate += 1
            else:
                conflict += 1
            continue
        normalized = Span(
            tenant_id=tenant_id,
            trace_id=record.trace_id,
            span_id=record.span_id,
            agent_id=record.agent_id,
            parent_span_id=record.parent_span_id,
            name=record.name,
            started_at=record.started_at,
            ended_at=record.ended_at,
            is_root=record.is_root,
            status=record.status,
            error_category=record.error_category,
            step_type=record.step_type,
            model_id=record.model_id,
            input_tokens=record.input_tokens,
            output_tokens=record.output_tokens,
            normalized_payload_json=record.model_dump_json(exclude={"agent_id"}),
        )
        db.add(normalized)
        accepted += 1
    db.commit()
    return TelemetryResult(
        accepted=accepted,
        duplicate=duplicate,
        conflict=conflict,
        rejected=rejected,
    )


def latest_ingestion(db: Session, tenant_id: str, agent_id: str) -> Freshness:
    span = db.query(Span).filter(
        Span.tenant_id == tenant_id,
        Span.agent_id == agent_id,
    ).order_by(Span.ingested_at.desc()).first()
    return Freshness(latest_ingested_at=span.ingested_at if span else None)


@app.get("/api/v1/tenants/{tenant_id}/agents/{agent_id}/executions")
def list_executions(
    tenant_id: str,
    agent_id: str,
    start: datetime,
    end: datetime,
    status_filter: str | None = None,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> ExecutionList:
    tenant_match(context, tenant_id)
    if end <= start:
        raise HTTPException(status_code=422, detail="Invalid execution window")
    roots = db.query(Span).filter(
        Span.tenant_id == tenant_id,
        Span.agent_id == agent_id,
        Span.is_root.is_(True),
        Span.ended_at >= start,
        Span.ended_at < end,
    ).all()
    if status_filter:
        roots = [root for root in roots if root.status == status_filter]
    items = [
        ExecutionView(
            key=ExecutionKey(trace_id=root.trace_id, root_span_id=root.span_id),
            status=root.status,
            started_at=root.started_at,
            ended_at=root.ended_at,
            duration_ms=Decimal(str(max(0, int((root.ended_at - root.started_at).total_seconds() * 1000)))),
        )
        for root in sorted(roots, key=lambda root: (root.ended_at, root.trace_id, root.span_id))
    ]
    return ExecutionList(
        window=Window(start=start, end=end),
        items=items,
        freshness=latest_ingestion(db, tenant_id, agent_id),
    )


@app.get("/api/v1/tenants/{tenant_id}/agents/{agent_id}/executions/{trace_id}/{root_span_id}/trace")
def get_trace(
    tenant_id: str,
    agent_id: str,
    trace_id: str,
    root_span_id: str,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> TraceView:
    tenant_match(context, tenant_id)
    root = db.query(Span).filter(
        Span.tenant_id == tenant_id,
        Span.agent_id == agent_id,
        Span.trace_id == trace_id,
        Span.span_id == root_span_id,
        Span.is_root.is_(True),
    ).first()
    if root is None:
        raise HTTPException(status_code=404, detail="Execution not found")
    spans = db.query(Span).filter(
        Span.tenant_id == tenant_id,
        Span.agent_id == agent_id,
        Span.trace_id == trace_id,
    ).order_by(Span.started_at, Span.span_id).all()
    span_ids = {span.span_id for span in spans}
    missing = sorted({
        span.parent_span_id
        for span in spans
        if span.parent_span_id and span.parent_span_id not in span_ids
    })
    return TraceView(
        execution=ExecutionView(
            key=ExecutionKey(trace_id=trace_id, root_span_id=root_span_id),
            status=root.status,
            started_at=root.started_at,
            ended_at=root.ended_at,
            duration_ms=Decimal(str(max(0, int((root.ended_at - root.started_at).total_seconds() * 1000)))),
        ),
        spans=[
            SpanView(
                span_id=span.span_id,
                parent_span_id=span.parent_span_id,
                name=span.name,
                started_at=span.started_at,
                ended_at=span.ended_at,
                step_type=span.step_type or "unknown",
                error_category=span.error_category,
            )
            for span in spans
        ],
        incomplete=bool(missing),
        missing_parent_ids=missing,
        freshness=latest_ingestion(db, tenant_id, agent_id),
    )


@app.get("/api/v1/tenants/{tenant_id}/agents/{agent_id}/analytics")
def analytics(
    tenant_id: str,
    agent_id: str,
    start: datetime,
    end: datetime,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> AnalyticsView:
    tenant_match(context, tenant_id)
    if end <= start:
        raise HTTPException(status_code=422, detail="Invalid analytics window")
    roots = db.query(Span).filter(
        Span.tenant_id == tenant_id,
        Span.agent_id == agent_id,
        Span.is_root.is_(True),
        Span.ended_at >= start,
        Span.ended_at < end,
    ).all()
    durations = sorted(
        max(0, int((root.ended_at - root.started_at).total_seconds() * 1000))
        for root in roots
    )
    completed_count = len(durations)
    failed_count = sum(root.status == "error" for root in roots)
    unknown_count = sum(root.status == "unknown" for root in roots)
    if completed_count == 0:
        failure_rate = None
        p95 = None
    else:
        rank = math.ceil(0.95 * completed_count)
        p95 = Decimal(durations[rank - 1])
        failure_rate = Decimal(failed_count * 100) / Decimal(completed_count)
    return AnalyticsView(
        window=Window(start=start, end=end),
        completed_count=completed_count,
        failed_count=failed_count,
        unknown_count=unknown_count,
        failure_rate_percent=failure_rate,
        p95_duration_ms=p95,
        freshness=latest_ingestion(db, tenant_id, agent_id),
    )


@app.post("/api/v1/tenants/{tenant_id}/rates", status_code=201)
def create_rate(
    tenant_id: str,
    payload: RateWrite,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> RateView:
    tenant_match(context, tenant_id)
    require_admin(context)
    if payload.effective_until is not None and payload.effective_until <= payload.effective_from:
        raise HTTPException(status_code=422, detail="Invalid effective period")
    overlapping = db.query(RateCard).filter(
        RateCard.tenant_id == tenant_id,
        RateCard.model_id == payload.model_id,
        or_(
            RateCard.effective_until.is_(None),
            RateCard.effective_until > payload.effective_from,
        ),
        or_(payload.effective_until is None, RateCard.effective_from < payload.effective_until),
    ).first()
    if overlapping:
        raise HTTPException(status_code=409, detail="Overlapping rate period")
    ensure_tenant(db, tenant_id)
    rate = RateCard(
        tenant_id=tenant_id,
        model_id=payload.model_id,
        input_usd_per_token=payload.input_usd_per_token,
        output_usd_per_token=payload.output_usd_per_token,
        effective_from=payload.effective_from,
        effective_until=payload.effective_until,
    )
    db.add(rate)
    db.commit()
    db.refresh(rate)
    return RateView(id=UUID(rate.id), **payload.model_dump())


@app.get("/api/v1/tenants/{tenant_id}/rates")
def list_rates(
    tenant_id: str,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> RateList:
    tenant_match(context, tenant_id)
    rates = db.query(RateCard).filter(RateCard.tenant_id == tenant_id).all()
    return RateList(items=[
        RateView(
            id=UUID(rate.id),
            model_id=rate.model_id,
            input_usd_per_token=rate.input_usd_per_token,
            output_usd_per_token=rate.output_usd_per_token,
            effective_from=rate.effective_from,
            effective_until=rate.effective_until,
        )
        for rate in rates
    ])


@app.get("/api/v1/tenants/{tenant_id}/agents/{agent_id}/cost")
def cost(
    tenant_id: str,
    agent_id: str,
    start: datetime,
    end: datetime,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> CostView:
    tenant_match(context, tenant_id)
    if end <= start:
        raise HTTPException(status_code=422, detail="Invalid cost window")
    model_spans = db.query(Span).filter(
        Span.tenant_id == tenant_id,
        Span.agent_id == agent_id,
        Span.step_type == "model",
        Span.started_at >= start,
        Span.started_at < end,
    ).all()
    priced: list[PricedStep] = []
    unpriced: list[UnpricedStep] = []
    total = Decimal("0")
    for span in model_spans:
        missing: list[str] = []
        if not span.model_id:
            missing.append("model_id")
        if span.input_tokens is None:
            missing.append("input_tokens")
        if span.output_tokens is None:
            missing.append("output_tokens")
        rate = None
        if span.model_id:
            rate = db.query(RateCard).filter(
                RateCard.tenant_id == tenant_id,
                RateCard.model_id == span.model_id,
                RateCard.effective_from <= span.started_at,
                or_(RateCard.effective_until.is_(None), RateCard.effective_until > span.started_at),
            ).order_by(RateCard.effective_from.desc()).first()
        if rate is None:
            missing.append("rate")
        if missing:
            root_span = db.query(Span).filter(
                Span.tenant_id == tenant_id,
                Span.agent_id == agent_id,
                Span.trace_id == span.trace_id,
                Span.is_root.is_(True),
            ).first()
            unpriced.append(UnpricedStep(
                execution=ExecutionKey(trace_id=span.trace_id, root_span_id=root_span.span_id if root_span else ""),
                span_id=span.span_id,
                missing=missing,
            ))
            continue
        estimated = (
            Decimal(span.input_tokens) * rate.input_usd_per_token
            + Decimal(span.output_tokens) * rate.output_usd_per_token
        )
        total += estimated
        root_span = db.query(Span).filter(
            Span.tenant_id == tenant_id,
            Span.agent_id == agent_id,
            Span.trace_id == span.trace_id,
            Span.is_root.is_(True),
        ).first()
        priced.append(PricedStep(
            execution=ExecutionKey(trace_id=span.trace_id, root_span_id=root_span.span_id if root_span else ""),
            span_id=span.span_id,
            model_id=span.model_id,
            input_tokens=span.input_tokens,
            output_tokens=span.output_tokens,
            estimated_usd=estimated,
        ))
    if not model_spans:
        cost_status = "unavailable"
        estimated = None
    elif unpriced:
        cost_status = "partial"
        estimated = total
    else:
        cost_status = "complete_observed"
        estimated = total
    return CostView(
        window=Window(start=start, end=end),
        currency="USD",
        status=cost_status,
        estimated_usd=estimated,
        unpriced_step_count=len(unpriced),
        priced_steps=priced,
        unpriced_steps=unpriced,
        freshness=latest_ingestion(db, tenant_id, agent_id),
    )


@app.post("/api/v1/tenants/{tenant_id}/recommendation-evaluations")
def evaluate_recommendations(
    tenant_id: str,
    agent_id: str,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> EvaluationView:
    tenant_match(context, tenant_id)
    if context.role not in {"admin", "operator"}:
        raise HTTPException(status_code=403, detail="Viewer read-only policy unresolved")
    agent = db.query(Agent).filter(
        Agent.tenant_id == tenant_id,
        Agent.id == agent_id,
    ).first()
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    evaluated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    window_start = evaluated_at - __import__("datetime").timedelta(hours=24)
    roots = db.query(Span).filter(
        Span.tenant_id == tenant_id,
        Span.agent_id == agent_id,
        Span.is_root.is_(True),
        Span.status == "error",
        Span.error_category.is_not(None),
        Span.ended_at >= window_start,
        Span.ended_at <= evaluated_at,
    ).all()
    groups: dict[str, list[Span]] = {}
    for root in roots:
        if root.error_category:
            groups.setdefault(root.error_category, []).append(root)
    findings: list[FindingView] = []
    for category, category_roots in groups.items():
        distinct = {
            (root.trace_id, root.span_id): root
            for root in category_roots
        }
        if len(distinct) < 3:
            existing = db.query(Finding).filter(
                Finding.tenant_id == tenant_id,
                Finding.agent_id == agent_id,
                Finding.error_category == category,
            ).first()
            if existing:
                existing.active = False
                active_occurrence = db.query(FindingOccurrence).filter(
                    FindingOccurrence.finding_id == existing.id,
                    FindingOccurrence.active.is_(True),
                ).first()
                if active_occurrence:
                    active_occurrence.active = False
            continue
        finding = db.query(Finding).filter(
            Finding.tenant_id == tenant_id,
            Finding.agent_id == agent_id,
            Finding.error_category == category,
        ).first()
        if finding is None:
            finding = Finding(
                tenant_id=tenant_id,
                agent_id=agent_id,
                error_category=category,
                active=True,
            )
            db.add(finding)
            db.flush()
            create_occurrence = True
        else:
            active_occurrence = db.query(FindingOccurrence).filter(
                FindingOccurrence.finding_id == finding.id,
                FindingOccurrence.active.is_(True),
            ).first()
            create_occurrence = active_occurrence is None
            finding.active = True
        execution_keys = [
            ExecutionKey(trace_id=root.trace_id, root_span_id=root.span_id)
            for root in sorted(distinct.values(), key=lambda root: (root.ended_at, root.trace_id))
        ]
        if create_occurrence:
            occurrence = FindingOccurrence(
                finding_id=finding.id,
                tenant_id=tenant_id,
                window_start=window_start,
                window_end=evaluated_at,
                execution_count=len(execution_keys),
                execution_keys_json=json.dumps([key.model_dump() for key in execution_keys]),
                active=True,
            )
            db.add(occurrence)
            db.flush()
        else:
            occurrence = active_occurrence
            occurrence.execution_count = len(execution_keys)
            occurrence.execution_keys_json = json.dumps([key.model_dump() for key in execution_keys])
            occurrence.window_start = window_start
            occurrence.window_end = evaluated_at
        review = db.query(FindingReview).filter(
            FindingReview.finding_id == finding.id,
            FindingReview.occurrence_id == occurrence.id,
        ).first()
        findings.append(FindingView(
            finding_id=UUID(finding.id),
            occurrence_id=UUID(occurrence.id),
            agent_id=UUID(agent_id),
            error_category=category,
            rule="repeated_failure",
            window_start=window_start,
            window_end=evaluated_at,
            execution_count=len(execution_keys),
            executions=execution_keys,
            action="Inspect the linked failures and validate their shared cause.",
            review=ReviewView(
                finding_id=UUID(finding.id),
                occurrence_id=UUID(occurrence.id),
                reviewer_id=review.reviewer_id,
                reviewed_at=review.reviewed_at,
            ) if review else None,
        ))
    db.commit()
    return EvaluationView(evaluated_at=evaluated_at, findings=findings)


@app.post("/api/v1/tenants/{tenant_id}/recommendations/{finding_id}/occurrences/{occurrence_id}/review")
def review_finding(
    tenant_id: str,
    finding_id: str,
    occurrence_id: str,
    context: AccessContext = Depends(get_access),
    db: Session = Depends(get_db),
) -> ReviewView:
    tenant_match(context, tenant_id)
    require_review_role(context)
    finding = db.query(Finding).filter(
        Finding.id == finding_id,
        Finding.tenant_id == tenant_id,
    ).first()
    occurrence = db.query(FindingOccurrence).filter(
        FindingOccurrence.id == occurrence_id,
        FindingOccurrence.finding_id == finding_id,
        FindingOccurrence.tenant_id == tenant_id,
        FindingOccurrence.active.is_(True),
    ).first()
    if finding is None or occurrence is None:
        raise HTTPException(status_code=409, detail="Finding occurrence is inactive or unavailable")
    existing = db.query(FindingReview).filter(
        FindingReview.finding_id == finding_id,
        FindingReview.occurrence_id == occurrence_id,
    ).first()
    if existing is None:
        existing = FindingReview(
            finding_id=finding_id,
            occurrence_id=occurrence_id,
            reviewer_id=context.principal_id,
            reviewed_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )
        db.add(existing)
        db.commit()
        db.refresh(existing)
    return ReviewView(
        finding_id=UUID(finding_id),
        occurrence_id=UUID(occurrence_id),
        reviewer_id=existing.reviewer_id,
        reviewed_at=existing.reviewed_at,
    )
