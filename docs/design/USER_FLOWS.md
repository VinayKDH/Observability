# User Flows

**Status:** Proposed UX flows, not implemented or approved. The [PRD](../product/PRD.md) is product-manager-approved; the user reported general architecture approval while the [LLD](../architecture/LLD.md) retains open implementation decisions. Each operation requires current tenant authorization.

## Register and instrument an agent

1. Admin selects an authorized tenant → opens Agents → selects **Register agent**.
2. Enter name and owner → validate nonempty values → submit.
3. On success show the returned ID and instrumentation guidance for the eventual supported profile; duplicate names remain distinct.
4. On validation or server error keep safe entered values and show the error; a non-Admin cannot submit. No credential or example data is fabricated.

**Trace:** REQ-001, REQ-011; AC-01–02. Profile and credential issuance details remain open.

## Monitor executions and investigate a trace

1. Select tenant and agent → choose UTC interval and optional status → view completed executions, latest represented ingestion time and metrics.
2. No matches → show an empty state; missing values → show unavailable/unknown, not zero or healthy.
3. Open an execution → inspect parent-child spans and explicit model/tool steps using keyboard-accessible disclosures.
4. Missing parent/category → display incomplete/unavailable; accepted late spans appear on the next fresh view. Never infer a hidden span or display prohibited raw content.

**Trace:** REQ-002–004, REQ-006; AC-03–05, AC-07, AC-11–12, AC-14.

## Analyze cost

1. Select an authorized tenant, agent and UTC window → open Cost Intelligence.
2. Review the USD estimate, rate basis, observed-step completeness and contributing executions.
3. When usage or rate is missing, inspect identified unpriced steps; do not treat unavailable as zero. A valid zero-token priced step can show zero.
4. Admin may manage rates in Settings once details are approved; Operator/Viewer remain read-only.

**Trace:** REQ-005; AC-06, AC-10, AC-13–14.

## Inspect and review a finding

1. Open Insights or Recommendations for an agent. The final permission-safe evaluation interaction is **blocked pending LLD-OQ-01**; do not use a stale finding as if freshly evaluated.
2. For each active repeated-failure finding, inspect rule, exact category/count/window, every qualifying execution link and the prescribed action text.
3. Admin/Operator may mark an active occurrence reviewed; on success show reviewer/time. Viewer cannot review.
4. On stale/inactive occurrence or failure, show an explicit error; never automatically remediate or invent a cause/savings. Requalification after evaluated inactivity is a new unreviewed occurrence.

**Trace:** REQ-007, REQ-010; AC-08–10.

## Review governance evidence

1. Select an authorized tenant → open Governance or agent detail.
2. Inspect agent ownership and authorized finding review evidence.
3. Deny unauthorized requests without revealing other tenants' objects. An owner label does not grant access.

**Trace:** REQ-010; AC-01, AC-09–11.

## Future alert management

An alert setup/delivery flow is a V1 candidate only. Do not implement alert configuration, notifications or counters in MVP; conditions, permissions, routing and lifecycle need product approval (REQ-008).
