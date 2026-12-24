# AgentOps Intelligence: Product Requirements Document

**Status:** Approved by the product manager, as reported by the user on 2026-12-23. **Product owner:** To be assigned. **Approval date and product manager's name:** Not supplied.

This document refines the [project context](../../PROJECT_CONTEXT.md) and [initial decisions](../../DECISIONS.md). Product-manager approval is recorded; whether separate product-owner sign-off is required and obtained remains to be confirmed. Security and architecture owners must review their respective constraints. No capability, test, or release described here is implemented or verified. The [traceability matrix](../../REQUIREMENTS_TRACEABILITY.md) maps the original requirements to the acceptance criteria below.

## 1. Vision and value proposition

Give organizations a trustworthy, evidence-linked view of their AI agents from execution to outcome, so they can diagnose failures, understand cost and behavior, and make informed improvements without stitching together disconnected tools.

For AI builders and operators, AgentOps Intelligence connects agent identity, execution traces, performance, and available cost data to a concrete investigation. For platform and governance teams, it provides visibility and access controls around that evidence. Unlike an ordinary application-only dashboard, the intended product relates agent-specific signals to operational decisions; differentiation is a hypothesis, not a claim of market uniqueness.

### Differentiation hypotheses

- **Agent-centered investigation:** connect registered ownership, a run, and its observed model/tool steps in one workflow.
- **Decision-grade evidence:** make recommendation rules, contributing executions, and uncertainty visible instead of presenting an unexplained diagnosis.
- **Honest cost intelligence:** connect token usage to time-effective rates while clearly distinguishing partial estimates from complete observed-step estimates and billed costs.
- **Interoperable entry point:** start with a defined OpenTelemetry profile and custom Python instrumentation rather than requiring a single agent framework.
- **Governance in context:** connect authorized access and accountable human review to the same operational evidence.

These are intended product capabilities, not verified claims that competitors lack them. Validate differentiation with customers and market research.

### Customer segments and buyers

| Segment | Operational need | Likely stakeholder, to validate |
| --- | --- | --- |
| Enterprise AI teams | Diagnose agent behavior across applications and model/tool calls | AI engineering lead |
| AI platform engineering teams | Standardize instrumentation and onboard teams | Platform owner |
| AI operations teams | Find failing executions and assess impact | Operations or reliability lead |
| AI governance teams | Understand ownership and restrict access to sensitive evidence | Governance lead |
| AI product owners | Understand cost and reliability before deciding where to invest | Product owner |

Detailed hypotheses are in [PERSONAS.md](./PERSONAS.md). Initial customer discovery should validate who buys, who deploys, and which problems justify adoption.

### Jobs to be done

1. When onboarding an agent, register its owner and connect observable executions so its activity can be located.
2. When agent health changes, find affected executions and follow their trace to the relevant failed step.
3. When investigating performance or spending, compare available execution evidence and identify incomplete cost data.
4. When deciding what to improve, review a recommendation with reproducible supporting evidence and retain human control.
5. When reviewing governance risk, know who owns an agent and restrict evidence to authorized users.

## 2. Scope and priorities

MoSCoW defines the product-manager-approved prioritization: **Must** is a release prerequisite, **Should** is valuable but not required for MVP, **Could** is exploratory, and **Won't** means not in MVP, not permanently excluded. See [ROADMAP.md](./ROADMAP.md) for phase boundaries.

| Capability | MVP priority | Boundary | Original requirement |
| --- | --- | --- | --- |
| Agent registry and integration | Must | Register named agent and owner; ingest the defined OpenTelemetry profile, including custom Python agents | REQ-001, REQ-011 |
| Execution monitoring | Must | Find and filter completed executions; show status and timing | REQ-002 |
| Execution tracing and failure analysis | Must | Correlated parent-child spans and failure details when supplied | REQ-003 |
| Performance analytics | Must | Execution count, failure rate, and p95 duration for a selected interval | REQ-004 |
| Cost monitoring | Must | Usage-based USD estimate with explicit rates and completeness | REQ-005 |
| Behavior analysis | Must | Inspect observed ordered tool/model steps from traces; no inferred intent | REQ-006 |
| Recommendations | Must | One deterministic, evidence-linked repeated-failure finding; human review only | REQ-007 |
| Governance | Must | Tenant-scoped access, ownership, minimal data capture, and auditable recommendation decisions | REQ-010 |
| Alerting | Should | Proposed for V1; no MVP alert delivery | REQ-008 |
| Evaluations | Should | Proposed for V1; no MVP scoring framework | REQ-009 |
| Additional native integrations | Could | Assess Microsoft Copilot Studio, Azure AI Foundry, LangGraph, CrewAI, AutoGen, and OpenAI Agents SDK individually; no committed phase | REQ-012 |
| Autonomous remediation or agent changes | Won't | Human actions only; not in MVP | REQ-007 |
| Universal compatibility, compliance certification, and advanced behavioral inference | Won't | Not claimed or committed for MVP | REQ-006, REQ-010, REQ-011 |

The MVP does not remove any original target capability or integration; it defines sequencing only. The project brief's OpenTelemetry and custom Python priority remains unchanged. Alerts and evaluations are outside the MVP; their V1 details remain candidates.

## 3. MVP product contract

### 3.1 Operational model and definitions

- **Tenant:** an isolated customer workspace. A user has access only to tenants explicitly assigned to them. Tenant provisioning and identity-provider choice are unresolved.
- **Agent:** a tenant-scoped registered identity with a unique ID, display name, owner, and active/archived state. Owner is an assigned user or team identifier; it is not an authorization grant.
- **Execution:** one completed agent run identified by a root span's trace ID and span ID. It belongs to one tenant and registered agent. Duration is root end timestamp minus start timestamp, measured in milliseconds. Failed means root status is error; an explicit success status means successful, and an unset or unknown status remains unknown. In-progress roots are not counted in completed-run metrics. Failure rate includes completed roots with unknown status in its denominator and displays their count.
- **Trace:** the execution's root and linked descendant spans using trace ID and parent span IDs. Display incomplete traces as incomplete when a referenced parent is absent; do not infer missing span contents.
- **Analysis window:** selected UTC start inclusive and end exclusive, applied to root end time. A late-arriving or corrected span updates the next calculation; dashboards are not historical snapshots.
- **Status of data:** distinguish no matching executions, missing telemetry, and estimated data from measured zero. Use UTC for storage and show timezone with displayed times.

### 3.2 Telemetry and cost profile

The MVP supports **the following profile**, not every OpenTelemetry producer or semantic-convention version. Engineering must publish the exact OTLP transport, supported SDK/semantic-convention versions, authentication, required field names, limits, and error responses before implementation; compatibility is conditional on that published contract. The profile requires tenant and registered agent association, trace and span IDs, parent span ID for children, span name, start/end timestamps, and root status. Child spans may include an explicit step type (`model` or `tool`), an error category, and usage. Missing optional fields remain unknown. Unknown agent IDs or invalid required fields are rejected and reported to the sender, not silently attributed.

Custom Python agents must be able to emit this same profile through a documented instrumentation example; no framework-specific SDK is promised. Repeated delivery of the same tenant/trace/span identity must not double-count. Conflicting updates, out-of-order spans, rejected records, and partial traces require explicit handling in the ingestion contract; do not overwrite evidence silently.

For an MVP cost estimate, each model step must provide model identifier, nonnegative input and output token counts, and a matching tenant-configured USD rate card effective at the span start time. The estimate is `(input tokens × input USD rate per token) + (output tokens × output USD rate per token)` per step. A cost is **complete for observed steps** only if every observed model step in the aggregation has all required usage and rates; otherwise show the sum of priced steps as a **partial estimate**, the number of unpriced steps, and no fabricated cost for missing inputs. Completeness does not establish that all model calls were instrumented. If no model step can be priced, show unavailable, not zero. An execution with no observed model steps shows cost unavailable, not zero; an agent/window with no observed model steps also shows unavailable. Reject overlapping effective periods for the same model and tenant; rate changes recalculate estimates using span start time. Other currencies, credits, tool charges, taxes, and billed-invoice reconciliation are out of MVP; label estimates as such.

### 3.3 Access, privacy, and recommendation behavior

Roles are **Admin** (manage agents and rates; view evidence; review recommendations), **Operator** (view evidence; review recommendations), and **Viewer** (read-only). All operations, including ingestion, require authenticated tenant-scoped identity; ingestion credentials must be scoped to a tenant. Reject unauthorized reads and writes. Do not ingest or display raw prompts, responses, tool arguments, or secrets in the MVP profile; reject records containing fields designated for these values according to the published contract. Free-form attributes and events are not accepted in the MVP profile. Show only explicitly allowlisted metadata; names, categories, and IDs remain customer-provided and must not contain sensitive content. Field allowlisting alone cannot guarantee that allowed values contain no secrets; security and privacy owners must define controls for this residual risk before production. Retention period, deletion procedures, identity implementation, and any production compliance claims require separate approval.

The MVP recommendation is a deterministic **repeated failure** finding: for an agent, group failed completed root executions by a nonempty error category supplied on the root span over the preceding rolling 24 hours, evaluated when the recommendations view is requested. Create or update one finding per agent/category when at least three distinct executions qualify. Show the exact category, window, count, links to all qualifying executions, and the action text “Inspect the linked failures and validate their shared cause.” No cause or savings is asserted. If fewer than three qualify at evaluation, the finding is inactive and no longer appears in the active list. A finding's stable identity is tenant + agent + category. An authorized reviewer can mark an active finding reviewed; record reviewer and timestamp. Review remains visible when the evidence count changes, but a finding evaluated as inactive and later evaluated as qualifying again is a new occurrence and is unreviewed. Threshold transitions between evaluations are not detected. Viewers cannot review. Recommendations never change agents or trigger remediation.

## 4. User journeys

| Journey | Entry and action | Expected outcome and exceptions |
| --- | --- | --- |
| Register an agent | Admin signs in, selects a tenant, enters name and owner, and registers the agent. | Unique agent ID is shown for instrumentation. Missing name or owner is rejected; duplicate display names remain distinguishable by ID. |
| Monitor executions | Operator selects an agent and UTC interval, then filters by status. | Completed runs and summary metrics appear with data freshness; no matches are shown explicitly. |
| Investigate a failure | Operator opens a failed run and its trace, then selects an error span. | Parent-child steps, supplied error category, and timestamps are visible; absent spans or categories are labeled missing rather than inferred. |
| Analyze costs | Product owner selects an agent and interval and inspects the cost summary and contributing runs. | USD estimate, rate basis, and complete/partial/unavailable status are visible; unpriced steps are identified. |
| Review recommendations | Operator opens active findings, follows execution evidence, then marks a finding reviewed. | Finding shows its rule and evidence; reviewer and timestamp persist. Viewer review attempts are denied. |

## 5. MVP acceptance criteria

These product-manager-approved conditions are not test results or evidence of delivery acceptance. Unless otherwise stated, use a selected tenant and interval; acceptance tests must include both an OpenTelemetry-compatible producer and the documented custom Python example emitting the supported profile. All timestamps, fixtures, and expected results are specified by the eventual test suite.

| ID | Acceptance criterion |
| --- | --- |
| AC-01 | Given an Admin supplies a nonempty agent name and owner, registration returns a tenant-unique ID and the agent appears in that tenant's registry. Missing fields are rejected; an Operator or Viewer cannot create an agent. |
| AC-02 | Given authenticated profile-conformant telemetry for a registered agent, a completed root and its children appear under the correct tenant and agent. Unknown agents and invalid mandatory fields receive a documented rejection; repeated delivery does not duplicate the run or span. A custom Python example demonstrates the same contract. |
| AC-03 | Given completed executions across agents, statuses, and end times, the execution list filters by agent, root status, and `[start, end)` UTC interval; each row shows identity, status, start, end, and duration. No matches show an explicit empty state. |
| AC-04 | Given root A with child B and grandchild C, the execution trace displays A → B → C with span names and timestamps. A missing referenced parent is labeled incomplete; a supplied error category appears on its span, while an absent category is labeled unavailable. |
| AC-05 | Given completed run durations of 100, 200, 300, and 400 ms in the interval, analytics show count 4 and p95 400 ms using the nearest-rank method (`ceil(0.95 × N)`, sorted ascending). With one failed root, failure rate is 25% (`failed / completed × 100`); with zero completed roots, p95 and failure rate are unavailable, not zero. |
| AC-06 | Given one model step with 100 input tokens at $0.01/token and 50 output tokens at $0.02/token, display a complete $2.00 estimate and its rate basis. If a second model step lacks usage or a matching rate, display $2.00 as partial and one unpriced step. If no step is priceable or no model step is observed, display unavailable; a priceable zero-token step is $0.00, not unavailable. |
| AC-07 | Given spans explicitly tagged model or tool, show their observed order by start timestamp, breaking ties by span ID, with each linked to its trace span. Missing step types are unknown; the product does not infer intent or hidden steps. |
| AC-08 | Given three distinct failed completed runs in the rolling 24-hour window for one agent with the same supplied category, show one active finding with the rule, exact count, window, all execution links, and prescribed action text. Two qualifying runs, a missing category, another agent, or a run outside the window do not satisfy that group. |
| AC-09 | An Admin or Operator can mark an active finding reviewed and see reviewer and timestamp on reload; a Viewer cannot. Evidence changes while active preserve review status; an evaluation below threshold followed by an evaluation at or above threshold creates an unreviewed occurrence. No recommendation causes an automatic action. |
| AC-10 | A user or ingestion credential scoped only to tenant A cannot read or write tenant B's agents, telemetry, costs, or recommendations, including by direct object ID. An unauthenticated request is rejected. |
| AC-11 | A record containing a field designated for a prompt, response, tool argument, or secret, or containing a free-form attribute or event, is rejected according to the published profile; the rejected record is not persisted or displayed. Accepted views display only the allowlisted metadata. |
| AC-12 | For a delayed valid child span, the next view and calculation incorporate it without duplicate counts; for an absent parent, the trace remains visibly incomplete. Conflicting span updates are reported per the published ingestion contract rather than silently overwritten. |
| AC-13 | Rate-card creation requires Admin access and rejects negative rates and overlapping effective periods for the same tenant/model. Estimates use the rate effective at each span's start, and rate updates are reflected on recalculation. |
| AC-14 | Every execution and analytics view indicates the latest ingestion time represented; when a required source is missing, display the applicable unavailable, incomplete, or partial state rather than a zero or an inferred value. |

## 6. Product risks, dependencies, and decisions

| Risk or dependency | Product impact and mitigation | Decision owner |
| --- | --- | --- |
| Telemetry profile/version diversity; SDK and OTLP support | Missing or incompatible evidence; publish and test a narrow versioned profile and Python example | Architecture lead |
| Missing tokens, model identity, prices, or delayed data | Misleading spend; show partial/unavailable and rate basis, never assume unknown is zero | Product owner and finance stakeholder |
| Sensitive data in metadata or events | Privacy or security incident; allowlist fields, reject disallowed payloads, validate retention and deletion before production | Security and privacy owners |
| Identity, tenant provisioning, authorization, audit storage | Enterprise rollout blocked without operational foundations; define owners and deployment model | Security and platform leads |
| Insufficient evidence or overconfident findings | Misleading actions; deterministic threshold, trace links, explicit missing data, human review | Product owner |
| Volume, retention, freshness, and reliability not agreed | Cannot size infrastructure or certify production readiness; establish measurable limits and SLOs | Platform lead and product owner |
| Native integration access and vendor changes | Later coverage may be delayed; validate access and supported contracts before scheduling | Integration owner |
| User and buying assumptions unvalidated | Low adoption; validate with customer interviews and pilot usage | Product owner |

### Approval and open decisions

The user reported product-manager approval of this PRD and the roadmap on 2026-12-23; the approver's name and actual approval date were not supplied. The previous draft called for product-owner approval of the MVP/V1 boundaries, priorities, rule and metric targets, cost model, roles, data minimization, and acceptance criteria. Confirm whether the product manager is the product owner or whether separate product-owner sign-off is required and obtained. Product-manager approval does not constitute delivery acceptance or resolve independently outstanding security/privacy, architecture, and operations decisions. Security/privacy approval is needed for production data handling; architecture and operations must specify telemetry transport, rejection and conflict behavior, storage, identity, retention, deployment, scale, availability, latency, and support requirements. The MVP is not production-ready until these decisions are made.

No contradictions with the current project brief have been identified: timing for alerts, evaluations, and non-priority integrations was previously undecided. Any later conflict must be recorded and resolved through the applicable change process before changing approved requirements.
