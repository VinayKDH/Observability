# Functional Requirements Document

**Status:** Draft; not independently approved. The source PRD and roadmap are approved by the product manager; any separate product-owner sign-off remains to be confirmed. FR-017–019 are future-scope proposals, not MVP commitments. Acceptance scenarios and source links are in the [matrix](../../REQUIREMENTS_TRACEABILITY.md#business-analysis-traceability); no implementation or test results are claimed.

## Scope and roles

MVP scope and terms follow the [PRD operational model](../product/PRD.md#31-operational-model-and-definitions). An Admin manages agents and rates and can review findings; an Operator views evidence and reviews findings; a Viewer is read-only. Ingestion uses an authenticated tenant-scoped identity. Tenant provisioning, the exact identity method, and management of roles are unresolved.

## Requirements

| ID | Requirement and observable behavior | Source / scope |
| --- | --- | --- |
| FR-001 | The system shall allow an Admin to register an agent with nonempty name and owner, return a tenant-unique ID, and list the agent in that tenant. Reject missing fields and unauthorized registration; allow duplicate display names with distinct IDs. Owner is an identifier, not an access grant. | BR-001; PRD AC-01; MVP |
| FR-002 | The system shall accept authenticated telemetry conforming to a published, versioned MVP profile from compatible OpenTelemetry producers, including a documented custom Python example. Publish supported transport, SDK/convention versions, field names, limits, authentication and errors before implementation. | BR-002; PRD AC-02; MVP |
| FR-003 | The system shall validate tenant/registered-agent association and required profile fields, reject invalid or unknown-agent records with documented responses, and prevent repeated delivery of the same tenant/trace/span identity from double-counting. | BR-002; PRD AC-02; MVP |
| FR-004 | The system shall support out-of-order valid spans, include late evidence in the next view/calculation, label a referenced missing parent incomplete, and report conflicting updates per the published contract without silently overwriting evidence. | BR-002; PRD AC-04, AC-12; MVP |
| FR-005 | The system shall list completed executions for an agent filtered by root status and `[start, end)` UTC interval on root end time, showing ID, status, start, end and duration, or an explicit no-match state. | BR-003; PRD AC-03; MVP |
| FR-006 | The system shall calculate completed-run count, root-error failure rate, unknown-status count and nearest-rank p95 duration. Unknown statuses remain in the failure-rate denominator; when there are no completed runs, rate and p95 are unavailable. | BR-003; PRD AC-05; MVP |
| FR-007 | The system shall display root/child/grandchild relationships using trace and parent span IDs, span names and timestamps; a missing parent is incomplete and an absent error category unavailable. | BR-002–003; PRD AC-04; MVP |
| FR-008 | The system shall show explicitly typed model/tool steps ordered by start time and then span ID and link each step to its span; missing step types are unknown and no intent or hidden step is inferred. | BR-003; PRD AC-07; MVP |
| FR-009 | The system shall permit an Admin to manage tenant/model USD input/output per-token rates, reject negative rates and overlapping effective periods for the same tenant/model, and apply the rate effective at span start when recalculating. | BR-004; PRD AC-13; MVP |
| FR-010 | The system shall calculate the PRD's usage-based cost for priceable observed model spans, identify the rate basis and contributing runs, and display complete-for-observed-steps, partial with unpriced count, or unavailable as applicable. Never equate missing usage, rates, or observed steps with zero. | BR-004; PRD AC-06; MVP |
| FR-011 | Execution and analytics views shall show the latest ingestion time represented and distinguish empty, incomplete, partial and unavailable states from actual zero. | BR-003–004; PRD AC-14; MVP |
| FR-012 | On a recommendations-view request, the system shall evaluate the PRD repeated-failure rule by tenant, agent and nonempty root error category using distinct failed completed executions in the preceding 24 hours. An active finding requires at least three runs and shows the rule, exact count, window, all execution links and prescribed action text; it asserts no cause or savings. | BR-005; PRD AC-08; MVP |
| FR-013 | The system shall allow an Admin or Operator to mark an active finding reviewed and persist reviewer and time; deny Viewer writes. Preserve review while the finding stays active across evaluations; after an evaluated inactive state, later requalification creates an unreviewed occurrence. Never automatically remediate. | BR-005–006; PRD AC-09; MVP |
| FR-014 | The system shall authenticate users and ingestion identities, enforce tenant scope for reads and writes including direct IDs, and apply the proposed role permissions. Reject unauthenticated and unauthorized requests. | BR-006; PRD AC-10; MVP |
| FR-015 | The system shall reject profile records with fields designated for prompts, responses, tool arguments or secrets, or with free-form attributes or events; rejected records are not persisted or displayed. Accepted views display only allowlisted metadata. | BR-006; PRD AC-11; MVP |
| FR-016 | The system shall expose the agent owner and the reviewer and timestamp of a recorded finding review to authorized users; an owner identifier alone shall not grant access. Broader governance review, export and audit coverage are unspecified. | BR-006; PRD AC-01, AC-09–10; MVP |
| FR-017 | **Proposed addition, approval required:** support alert configuration, ownership, routing, condition evaluation, notification delivery and review of delivery outcome. Thresholds, permissions, channels, failure/retry behavior, deduplication and lifecycle are undecided; do not infer or implement a specific policy from this draft. | BR-007; V1 candidate, not MVP |
| FR-018 | Record evaluation definitions and execution-linked results only after evaluation semantics, data policy and acceptance criteria are approved. No scoring method is specified. | BR-008; V1 candidate, not MVP |
| FR-019 | Assess Microsoft Copilot Studio, Azure AI Foundry, LangGraph, CrewAI, AutoGen and OpenAI Agents SDK individually for integration support; define compatibility and acceptance criteria before any commitment. | BR-009; future candidates |

## Data requirements

Fields below describe the conceptual data needed by the PRD; exact names, allowed values, schemas, API shapes and handling of invalid combinations require the published contract and approval. Do not collect free-form payloads to fill gaps.

| Entity | Minimum conceptual data and relationships | Constraints / unresolved decisions |
| --- | --- | --- |
| Tenant and identity | Tenant ID; user or ingestion identity; tenant assignment; user role. | Authenticated and tenant-scoped; provisioning, identity provider and role administration are open. |
| Agent | Tenant ID, agent ID, display name, owner user/team identifier, active/archived state. | Agent ID unique within tenant; owner is not an access grant. Archive transitions and effects are unspecified. |
| Execution and span | Tenant/agent association; trace ID, span ID, parent span ID for children; name, start/end timestamps, root status; optional type and category. Execution identified by root trace ID plus root span ID. | Unique delivery identity is tenant/trace/span; root end time selects window. Exact representation of root category and unknown status is open (BRD OQ-02–03). |
| Usage and rate card | Observed model identifier, nonnegative input/output token counts; tenant/model USD input/output rates and effective period. | Missing values remain unknown; reject negative rates and overlapping periods. Decimal precision, currency rounding and period boundary semantics are open. |
| Finding and review | Tenant, agent, root category, evaluation window, rule, qualifying execution links, count and occurrence state; reviewer and review time when reviewed. | Identity is tenant + agent + category; requalification after evaluated inactivity is a new occurrence. Threshold transitions between evaluations are not detected. |
| Ingestion and data freshness | Accepted span identity and ingestion time represented; rejection/conflict outcome according to contract. | Payload-level versus record-level rejection and retained operational metadata remain open; do not persist a rejected record. |

### Calculation and missing-data rules

- Duration is root end minus root start in milliseconds; p95 is the sorted duration at rank `ceil(0.95 × N)`. Failure rate is failed completed roots / all completed roots × 100.
- For each priced observed model span, USD estimate = input tokens × input USD rate per token + output tokens × output USD rate per token. Only priced steps are summed; no priceable steps means unavailable. A valid zero-token priced step costs zero.
- Completeness refers only to observed model steps; it cannot establish that every call was instrumented. No model steps observed is unavailable, including for agent/window aggregates.
- Analysis windows are start-inclusive/end-exclusive UTC and use root end time. The finding's exact rolling-window endpoint inclusivity is still an open decision.

## Edge cases and failures

| Situation | Required behavior or unresolved decision |
| --- | --- |
| Duplicate delivery | One execution/span and no double-counted cost or metrics (FR-003). |
| Different payload for the same span identity | Report conflict under the published contract; do not silently overwrite (FR-004). Exact reconciliation is open. |
| Missing parent or late child | Label referenced missing parent incomplete; incorporate a valid later child on the next view/calculation (FR-004, FR-007). |
| Missing category or step type | Display unavailable/unknown; an execution without a root category cannot qualify for that finding group (FR-007–008, FR-012). |
| No completed runs | Explicit empty list; p95 and failure rate unavailable (FR-005–006). |
| Unknown status | Do not call it successful; include in completed denominator and show its count (FR-006). |
| Missing usage/rate or no observed model step | Partial or unavailable as appropriate; never fabricate zero (FR-010). |
| Unauthorized identity, tenant or role | Reject rather than expose data; user-facing error details remain to be designed without disclosing other tenant data (FR-014). |
| Disallowed field | Reject and do not persist/display the record (FR-015); handling other records in a batch is open. |
| Empty/negative interval, timestamp inversions, negative usage, duplicate or concurrent reviews | Exact validation, conflict and error behavior requires approval and a published contract; no silent success assumed. |
| Data retention or evidence deletion | Retention and deletion policy, effect on finding links, and legal holds are open; do not promise permanent evidence availability. |
