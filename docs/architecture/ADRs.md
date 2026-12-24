# Architecture Decision Records

**Status:** Proposed decisions for an MVP. General architecture approval was reported on 2026-12-23, but approver identities, roles and specific sign-offs remain unconfirmed. Existing baseline decisions are in [DECISIONS.md](../../DECISIONS.md).

Decision status meanings:

- **Proposed:** selected as the implementation baseline but not yet approved for production.
- **Approved scope:** product scope, not technical implementation evidence.
- **Superseded:** retained for decision history.

## ADR-001: Initial Technology Baseline

- **Status:** Specified by the project brief; implementation choices pending.
- **Decision:** Use Next.js/TypeScript/Tailwind, FastAPI/Python, PostgreSQL, OpenTelemetry, Redis/Celery and Docker Compose.
- **Requirements:** REQ-011; PRD product context.
- **Rationale:** Align web, API, telemetry and local integration tooling.
- **Approval required:** Versions, provider services and production configuration.

## ADR-002: Integration Priority

- **Status:** Specified by the project brief.
- **Decision:** Prioritize OpenTelemetry-compatible telemetry and a documented custom Python example for MVP.
- **Requirements:** REQ-011; PRD AC-02 and AC-11.
- **Rationale:** Establish a framework-agnostic receiver profile without claiming universal compatibility.
- **Deferred:** Copilot Studio, Azure AI Foundry, LangGraph, CrewAI, AutoGen and OpenAI Agents SDK adapters.

## ADR-003: Modular Monolith for MVP

- **Status:** Proposed.
- **Context:** The MVP has registry, ingestion, monitoring, analytics and recommendation domains but lacks measured independent-scaling needs.
- **Decision:** Build one FastAPI modular monolith with explicit module contracts and one Next.js web container. Use separate runtime processes for web, API and optional Celery maintenance.
- **Alternatives:** Domain microservices increase independent scale and deployment flexibility but add network calls, distributed authorization, consistency and operational burden. A monolithic unstructured application is cheaper initially but weakens maintainability and future extraction.
- **Consequences:** Shared transactions simplify correctness and can preserve the next-view requirement. API/module boundaries must be enforced. Split a domain only after measured bottlenecks and a migration ADR.
- **Approvers:** Architecture, engineering and product owners.
- **Links:** REQ-001–007, REQ-010.

## ADR-004: PostgreSQL as Authoritative MVP Store

- **Status:** Proposed.
- **Context:** The MVP requires trace reconstruction, late evidence, effective rates, findings and transactional reviews.
- **Decision:** Store normalized accepted spans and product state in PostgreSQL. Current views and analytics read fresh primary transactions.
- **Alternatives:** Dedicated trace database may scale independently but adds dual-write, lag and consistency complexity. Precomputed analytics can improve read latency but risks stale answers.
- **Consequences:** Database write/query volume is the likely scale limit. Add indexes and connection controls. Partition or add specialized stores only after measurement and tenant/deduplication migration planning.
- **Approvers:** Architecture, data/platform and product owners.
- **Links:** REQ-002–006; PRD AC-03–07, AC-12–14.

## ADR-005: Synchronous Validation and Durable Acceptance

- **Status:** Proposed.
- **Context:** Telemetry may include rejected fields, duplicates, conflicts and late spans. The next view must reflect accepted late evidence.
- **Decision:** Validate original decoded records at the receiver, atomically commit valid records to PostgreSQL and acknowledge success only after commit. Redis/Celery are not in the ingestion acknowledgment path.
- **Alternatives:** Broker-first ingestion improves producer decoupling and queue buffering but creates duplicate state machines and does not guarantee immediate next-view visibility.
- **Consequences:** PostgreSQL write throughput and TLS/HTTP ingress are throughput limits. No exactly-once claim is made. Define OTLP transport, partial batch success, content equivalence and retry behavior before implementation.
- **Approvers:** Architecture, platform, security and product owners.
- **Links:** REQ-002–003, REQ-011; PRD AC-02, AC-11–12.

## ADR-006: Span Identity and Conflict Handling

- **Status:** Proposed; exact equivalence contract pending.
- **Context:** Repeated delivery and conflicting payloads must not double-count or silently overwrite evidence.
- **Decision:** Define uniqueness as `(tenant_id, trace_id, span_id)`. Compare equivalent normalized content for duplicates. Report conflicts and preserve existing accepted evidence.
- **Alternatives:** Last-write-wins loses auditability and can hide contradictory evidence. Always append records prevents loss but complicates execution/span identity and metrics. Separate conflict records are more transparent but require an approved reconciliation model.
- **Consequences:** Database uniqueness and transactional compare are required. The contract must define correction and equivalent-field rules.
- **Approvers:** Architecture, product and integration owners.
- **Links:** PRD AC-02, AC-12; BAC-003–004.

## ADR-007: Tenant Isolation and Authentication

- **Status:** Proposed.
- **Context:** Human and ingestion operations require tenant-scoped authorization.
- **Decision:** Use proposed external OIDC for humans and separate tenant-scoped ingestion credentials. Resolve membership and roles in the API. Use PostgreSQL RLS as defense in depth.
- **Alternatives:** Per-tenant databases improve physical isolation but increase operational complexity. Application-only authorization is simpler but weaker against SQL or worker defects. Local account management reduces provider dependency but adds lifecycle and federation burden.
- **Consequences:** Identity provider, role mapping, credential lifecycle, RLS context and pool safety are required. RLS cannot protect against an application credential that can arbitrarily set tenant context.
- **Approvers:** Security, privacy, architecture and platform owners.
- **Links:** REQ-010–011; PRD AC-10–11.

## ADR-008: Data Minimization and Profile Allowlisting

- **Status:** Proposed.
- **Context:** The MVP excludes raw prompts, responses, tool arguments, secrets, free-form attributes and events.
- **Decision:** Validate and accept only the versioned allowlisted profile. Reject a record containing prohibited names or forms; do not strip prohibited fields and accept the remainder.
- **Alternatives:** Arbitrary OTLP collection maximizes compatibility but is incompatible with the MVP privacy profile. Sanitizing values in transport can create loss and false confidence.
- **Consequences:** Field allowlisting does not detect secrets in otherwise allowed values. Residual sensitive-value controls, logging and privacy review remain production gates.
- **Approvers:** Security, privacy and architecture owners.
- **Links:** PRD AC-11; FR-015; BAC-014.

## ADR-009: On-Demand Analytics

- **Status:** Proposed.
- **Context:** MVP analyses are bounded by selected tenants, agents and UTC intervals.
- **Decision:** Calculate performance, trace and cost on fresh primary data. Use nearest-rank p95 and effective-rate lookup at span start.
- **Alternatives:** Materialized aggregates improve repeated-dashboard performance but add stale-state and maintenance complexity. A dedicated analytical store enables high volume but is not justified before workload evidence.
- **Consequences:** SQL indexing and query limits require measurement. Missing sources remain empty/incomplete/partial/unavailable rather than zero.
- **Approvers:** Architecture, product, finance and platform owners.
- **Links:** REQ-004–006; PRD AC-05–07, AC-13–14.

## ADR-010: Deterministic Evidence-Linked Recommendation

- **Status:** Proposed.
- **Context:** MVP requires repeated-failure evidence and human review without autonomous remediation.
- **Decision:** Evaluate on recommendations view using distinct failed completed roots grouped by tenant/agent/nonempty root category in the preceding 24 hours. Require at least three. Persist occurrence and review state transactionally.
- **Alternatives:** Scheduled or streaming evaluation can improve freshness but can miss the on-view rule and adds job semantics. LLM recommendations add nondeterminism and governance risk and are excluded.
- **Consequences:** Threshold crossings between evaluations are not detected. Exact window endpoints and concurrent evaluation/review behavior require approval.
- **Approvers:** Product, architecture and governance owners.
- **Links:** REQ-007, REQ-010; PRD AC-08–09.

## ADR-011: Cloud-Ready Deployment and Operational Separation

- **Status:** Proposed.
- **Context:** Docker Compose is the project baseline, while production environment, HA and recovery are undecided.
- **Decision:** Use local Compose for development and a private-network cloud topology for production: stateless web/API replicas, managed PostgreSQL and optional managed Redis/Celery, TLS ingress, secret manager and operational telemetry.
- **Alternatives:** Direct Compose in production lacks orchestration and HA guarantees. A Kubernetes-first deployment adds operational tooling not justified before scale evidence.
- **Consequences:** Cloud provider and orchestration remain open. Approved RPO/RTO, HA, backups, retention, availability and support ownership are release gates.
- **Approvers:** Platform, operations, security, architecture and product owners.
- **Links:** draft NFR-001–008.

## ADR-012: Framework Adapter Boundary

- **Status:** Proposed.
- **Context:** Named frameworks and SDKs differ, and universal compatibility is outside MVP.
- **Decision:** Treat future framework adapters as untrusted producer-side translators to the one versioned profile. The receiver applies independent validation and never trusts adapter annotations.
- **Alternatives:** Backend-native integrations can expose framework-specific details but multiply contracts and security boundaries. Universal OTLP acceptance risks data minimization and inconsistent semantics.
- **Consequences:** No named framework is supported until contract, privacy, trace semantics and acceptance tests are approved. Adapter maintenance and version compatibility remain owned by integration teams.
- **Approvers:** Architecture, integration, security and product owners.
- **Links:** REQ-012; PRD scope and FR-019.

## ADR-013: Redis/Celery Deferred for Optional Maintenance

- **Status:** Proposed.
- **Context:** The MVP does not require queues for telemetry acceptance or finding evaluation.
- **Decision:** Permit Redis/Celery only for explicitly approved non-critical maintenance. Store durable job state in PostgreSQL and dispatch opaque job IDs. Workers must be idempotent and tenant scoped.
- **Alternatives:** Broker-only state risks loss and cannot serve as an evidence store. Synchronous maintenance only is simpler but can block application requests.
- **Consequences:** Job types, retry limits, reconciler behavior and user-visible failures require approval. Redis outage must not affect accepted telemetry or current reads.
- **Approvers:** Architecture, platform and operations owners.
- **Links:** NFR-006; draft maintenance dependencies.

## ADR-014: Future Alert and Evaluation Separation

- **Status:** Proposed boundary; no implementation commitment.
- **Context:** Alerts and evaluations are V1 candidates; no scoring or delivery semantics are approved.
- **Decision:** Keep alert and evaluation domains outside the MVP component and data models. If later approved, introduce interfaces and migration plans without coupling them to the deterministic recommendation or ingestion acknowledgment paths.
- **Alternatives:** Implement placeholders in the MVP would create implied features and unapproved policies. Directly embedding alert/evaluation logic in monitoring domains would weaken modularity.
- **Consequences:** No alert/evaluation API, UI, data model or test evidence exists.
- **Approvers:** Product, architecture and operations owners.
- **Links:** REQ-008–009; FR-017–018; BAC-017.
