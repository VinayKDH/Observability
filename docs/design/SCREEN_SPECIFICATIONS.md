# Screen Specifications

**Status:** Proposed screen designs. Product-manager-approved requirements are in the [PRD](../product/PRD.md); the user reported architecture approval, while detailed UI design and unresolved decisions remain open. A presentation-only foundation page exists, but none of the product screens, APIs, metrics or operational data described here is implemented. Shared patterns and states are in the [design system](./DESIGN_SYSTEM.md).

## Shared layout

```text
+-------------------+------------------------------------------------+
| Product / Tenant  | Breadcrumb / Page title             User menu  |
| Overview          | Agent selector    UTC window      Refresh      |
| Agents            | Context / latest represented ingestion time   |
| Executions        +------------------------------------------------+
| Analytics         | Primary content and decision-support evidence  |
| Insights          |                                                |
| Governance        |                                                |
| Settings          |                                                |
+-------------------+------------------------------------------------+
```

Only display context controls applicable to the screen. A refresh starts a fresh authorized request; it must not claim to include data that arrived after its read snapshot. On narrow screens the navigation becomes a menu/drawer and sections stack in priority order. Across screens use explicit loading, empty, incomplete, unavailable, error and denied patterns; no mock values are required.

## 1. Executive Overview Dashboard

- **Purpose / audience:** Product owner or executive quickly reviews an agent's operational evidence, not an invented organization-wide score.
- **Layout:** Tenant/agent selection and UTC window; KPI row for completed runs, failure rate, p95 duration and observed-step estimated cost; latest represented ingestion time; links to filtered executions, cost and recommendations.
- **Interaction:** Selecting an agent/window updates the view; any chart is shown only if a real, defined series is available. If no agent selected, prompt selection; if data is absent, show the correct empty/unavailable state.
- **Scope / trace:** Agent-scoped summary is a UX composition of REQ-002, REQ-004–005 and AC-03, AC-05–06, AC-14. Portfolio aggregates, comparisons, business value and trends are **proposed additions**, not approved MVP requirements; no such KPI is implied.

## 2. Agent Registry

- **Purpose:** Locate an agent and its accountable owner.
- **Layout:** Page header and Admin-only “Register agent”; table of name, owner, state and unique ID; agent name links to detail.
- **Interaction:** Admin enters nonempty name and owner, submits and sees the returned ID. Duplicate names remain distinguishable; Operator/Viewer cannot register. Show inline errors and preserve safe user input on failure.
- **Trace:** REQ-001; AC-01, AC-10. No unapproved archive action or agent count is assumed.

## 3. Agent Detail

- **Purpose:** Provide an agent-specific starting point for operators and owners.
- **Layout:** Name, unique ID, owner and state; selected UTC interval; completed execution metrics and cost completeness; links to execution list, trace, analytics and findings.
- **Interaction:** Navigate to associated evidence with the same authorized agent context. Do not infer agent health, supported integrations or ownership permissions.
- **Trace:** REQ-001–005, REQ-010; AC-01, AC-03, AC-05–06, AC-14.

## 4. Execution Explorer

- **Purpose:** Find completed executions for investigation.
- **Layout:** Agent, status and UTC `[start, end)` filters; freshness; table of execution identity, status, start, end and duration.
- **Interaction:** Apply filters; select an execution to open its trace. Unknown remains unknown; empty filter result is distinct from failure to load. No in-progress run or unapproved search/pagination is implied.
- **Trace:** REQ-002; AC-03, AC-14.

## 5. Distributed Trace Viewer

- **Purpose:** Investigate observed parent-child activity and failures.
- **Layout:** Execution identity, status and timestamps; expandable nested span list with name, time, type and supplied error category; optional timeline aligned to the same textual details; incomplete/missing-parent indicator.
- **Interaction:** Disclosure buttons expand/collapse children; focus remains predictable. Explicit model/tool steps are ordered by start time and span ID for ties and link to their span. Missing type/category is unknown/unavailable; do not infer an orphan's parent. Do not render prompts, responses, tool arguments, free-form attributes or secrets.
- **Trace:** REQ-003, REQ-006; AC-04, AC-07, AC-11–12. Multi-root/orphan presentation remains an architecture question.

## 6. Performance Analytics

- **Purpose:** Understand completed-run performance and failure rate for a selected agent/window.
- **Layout:** Count, failed and unknown counts, failure rate and nearest-rank p95 duration; calculation explanation and freshness; matching executions link.
- **Interaction:** Change agent/window; no completed runs means p95 and rate unavailable, not zero. Unknown status remains in the denominator. A time-series chart requires a defined source, aggregation and semantics; it is a proposal, not an existing API or MVP commitment.
- **Trace:** REQ-004; AC-05, AC-14.

## 7. Cost Intelligence

- **Purpose:** Understand observed model-token estimates and their limitations.
- **Layout:** Estimated USD total and complete-for-observed/partial/unavailable status; priced step contributions and effective rate basis; unpriced observed steps and missing reasons; latest represented ingestion time.
- **Interaction:** Select agent/window; drill into contributing execution. Distinguish a valid zero-token price from no priceable steps. Label estimates as not billed totals; completeness cannot prove all calls were instrumented. Admin rate editing belongs in Settings.
- **Trace:** REQ-005; AC-06, AC-13–14. Trend charts and invoice reconciliation are not implied.

## 8. Insights Dashboard

- **Purpose:** Offer an evidence-first entry point to current repeated-failure findings for an agent.
- **Layout:** Finding list with category, count, 24-hour window and evidence links; link to Recommendations for review. Explain that no finding does not prove absence of all problems.
- **Interaction:** Opening or navigating to findings must follow the eventual approved evaluation/permission policy; show an explicit error or unresolved access state rather than a stale result presented as current.
- **Trace:** REQ-007; AC-08–09. This is a presentation of the same rule, not additional analytics or autonomous insight generation.

## 9. Recommendations

- **Purpose:** Inspect and review the deterministic repeated-failure finding.
- **Layout:** Card shows rule, exact category, count, window, **all** qualifying execution links and exact action “Inspect the linked failures and validate their shared cause.” Show reviewer and timestamp if reviewed.
- **Interaction:** Admin/Operator can mark an active occurrence reviewed; Viewer cannot review. Show explicit conflict if an occurrence is no longer active. Do not predict a cause, savings or remediation. The Viewer access/evaluation conflict remains unresolved; no UI implementation may silently decide it.
- **Trace:** REQ-007, REQ-010; AC-08–10; [LLD-OQ-01](../architecture/LLD.md#8-decisions-and-blockers).

## 10. Alerts

- **Purpose:** Future operational alert configuration and delivery review, if separately approved.
- **Layout / interaction:** Concept only. Future requirements must define conditions, routing, role access, delivery states and retries before screen controls or behavior are implemented.
- **MVP boundary:** No alert route, active alert count, fake notification or enabled “create alert” action. Alerts are a V1 candidate, not an MVP capability (REQ-008).

## 11. Governance

- **Purpose:** View agent ownership and finding review evidence within authorized tenant access.
- **Layout:** Agent owner and ID; authorized links to relevant finding, reviewer and timestamp.
- **Interaction:** A Viewer can read authorized evidence but cannot mark a finding reviewed. A user listed as owner receives no access solely through that label.
- **Trace:** REQ-010; AC-01, AC-09–11. Compliance scores, broad audit logs, policy enforcement and certifications are not implied.

## 12. Settings

- **Purpose:** Manage rate cards used in estimated costs.
- **Layout:** Tenant-scoped model, USD input/output per-token rates and effective period; Admin controls to create/update after design approval; read-only view for authorized non-Admins.
- **Interaction:** Reject negative rates and overlapping periods, show a clear error without losing safe input. Effective-period boundaries, precision, rounding and correction semantics require approval. No tenant provisioning, credential issuance or identity-management UI is implied.
- **Trace:** REQ-005, REQ-010; AC-10, AC-13.

## Shared gaps and approval

The proposed API offers agent-scoped aggregates, not portfolio summaries or chart time series. The product owner must approve any extra metric, data source, chart aggregation or navigation capability before it becomes a requirement. Security and architecture must resolve Viewer evaluation semantics, data handling, tenant/session behavior and permitted metadata. Product, design and accessibility owners must review these designs before implementation.
