# Acceptance Criteria

**Status:** Proposed scenarios, not approval, test cases, execution results, or evidence of implementation. BAC IDs are distinct from PRD AC IDs. Read each scenario with its mapped [functional requirements](./FRD.md) and [PRD](../product/PRD.md); unresolved contract and environment details remain in [BRD](./BRD.md) and [NFR](./NFR.md). Unless stated otherwise, assume a selected tenant and authorized user.

## MVP candidate scenarios

### BAC-001 — Registration (FR-001; PRD AC-01)

**Given** an Admin and a nonempty agent name and owner, **when** the Admin registers the agent, **then** a tenant-unique ID is returned and the agent appears in that tenant's registry. **Given** a missing name or owner, or an Operator/Viewer attempting registration, **when** registration is requested, **then** it is rejected. Duplicate display names remain distinguishable by ID.

### BAC-002 — Supported ingestion and validation (FR-002–003; PRD AC-02)

**Given** a registered agent and authenticated producer, **when** a conforming completed root and child are sent, **then** they appear for the correct tenant and agent. **Given** an unknown agent or invalid mandatory field, **when** a record is sent, **then** a documented rejection is returned. The eventual test suite must exercise both a compatible OpenTelemetry producer and the documented custom Python example.

### BAC-003 — Duplicate delivery (FR-003; PRD AC-02, AC-12)

**Given** an accepted span, **when** the same tenant/trace/span identity and content is delivered again, **then** the execution and span appear once and metrics and cost are not double-counted.

### BAC-004 — Out-of-order and conflicting spans (FR-004; PRD AC-04, AC-12)

**Given** a referenced parent is absent, **when** the trace is viewed, **then** it is labeled incomplete. **Given** a valid child arrives late, **when** the next view or calculation is made, **then** it is incorporated without duplication. **Given** conflicting content for an existing span identity, **when** the update is submitted, **then** the conflict is reported according to the published contract and evidence is not silently overwritten.

### BAC-005 — Execution filters (FR-005; PRD AC-03)

**Given** completed runs for multiple agents, statuses and end times, **when** an agent, status and UTC `[start, end)` interval are selected, **then** only matching completed runs appear with identity, status, start, end and duration; **when** none match, **then** an explicit empty state appears.

### BAC-006 — Analytics and unknown status (FR-006; PRD AC-05)

**Given** four completed durations of 100, 200, 300 and 400 ms and one failed root, **when** analytics are calculated, **then** count is 4, nearest-rank p95 is 400 ms and failure rate is 25%. **Given** a completed root with unknown status, **when** failure rate is calculated, **then** it remains in the denominator, is counted as unknown and is not labeled successful. **Given** no completed runs, **when** analytics are displayed, **then** p95 and failure rate are unavailable.

### BAC-007 — Trace and failure evidence (FR-007; PRD AC-04)

**Given** root A, child B and grandchild C, **when** the trace is opened, **then** A → B → C appears with names and timestamps; a supplied error category is shown and an absent category is labeled unavailable.

### BAC-008 — Observed behavior (FR-008; PRD AC-07)

**Given** spans explicitly tagged model or tool, **when** the step view is opened, **then** steps are ordered by start timestamp and span ID for ties and each links to its span. **Given** an absent step type, **when** displayed, **then** it is unknown; intent and hidden steps are not inferred.

### BAC-009 — Rate management (FR-009; PRD AC-13)

**Given** an Admin, **when** a valid tenant/model USD token rate is configured, **then** estimates use the rate effective at each span's start and later rate updates are reflected on recalculation. **Given** a negative rate, overlapping effective period for the same tenant/model, or a non-Admin request, **when** a rate is submitted, **then** it is rejected.

### BAC-010 — Cost completeness (FR-010; PRD AC-06)

**Given** an observed model step with 100 input tokens at $0.01/token and 50 output tokens at $0.02/token, **when** cost is calculated, **then** the estimate is $2.00 complete for observed steps and the rate basis is visible. **Given** a second step without usage or rate, **when** recalculated, **then** $2.00 is partial with one unpriced step. **Given** no priceable steps or no observed model steps, **when** calculated, **then** cost is unavailable; a priceable zero-token step is $0.00.

### BAC-011 — Repeated-failure finding (FR-012; PRD AC-08)

**Given** three distinct failed completed runs for one agent with the same nonempty root error category within the rolling 24-hour window, **when** recommendations are viewed, **then** one active finding shows the rule, category, count, window, links to all qualifying runs, and “Inspect the linked failures and validate their shared cause.” **Given** only two matching runs, a missing root category, a different agent or a run outside the window, **when** evaluated, **then** that evidence does not independently satisfy the group threshold. The exact window boundary remains an open decision.

### BAC-012 — Human review and finding lifecycle (FR-013; PRD AC-09)

**Given** an active finding, **when** an Admin or Operator marks it reviewed, **then** reviewer and timestamp persist on reload. **When** a Viewer attempts review, **then** the write is rejected. **Given** the finding stays active across evaluations, **when** its count changes, **then** review status remains; **given** an evaluation below threshold followed by a qualifying evaluation, **when** reopened, **then** the new occurrence is unreviewed. No recommendation triggers remediation.

### BAC-013 — Tenant and role isolation (FR-014; PRD AC-10)

**Given** a user or ingestion credential scoped only to tenant A, **when** it attempts to read or write tenant B's agents, telemetry, costs or recommendations, including by direct object ID, **then** access is denied. **Given** an unauthenticated request, **when** it reaches a protected operation, **then** it is rejected.

### BAC-014 — Data minimization (FR-015; PRD AC-11)

**Given** a telemetry record with a field designated for a prompt, response, tool argument or secret, or containing a free-form attribute or event, **when** submitted, **then** the record is rejected and not persisted or displayed. **Given** an accepted record, **when** displayed, **then** only allowlisted metadata appears. This does not claim that allowed values are free of sensitive content.

### BAC-015 — Governance evidence (FR-016; PRD AC-01, AC-09–10)

**Given** an agent with an owner and a reviewed finding, **when** an authorized Viewer opens the corresponding records, **then** the owner, reviewer and review time are visible. **Given** an owner identifier without tenant access, **when** that identity requests the agent, **then** ownership alone does not grant access.

### BAC-016 — Freshness and missing states (FR-011; PRD AC-14)

**Given** an execution or analytics view, **when** data is displayed, **then** it indicates the latest ingestion time represented. **Given** a missing required source, **when** its result is shown, **then** it is labeled unavailable, incomplete or partial as applicable rather than zero or inferred.

## Future candidate scenario

### BAC-017 — Alert management (FR-017; proposed addition, V1 candidate)

**Given** an approved alert policy, authorized owner, configured route and an observable matching condition, **when** the condition is evaluated, **then** the proposed system should generate and route a notification and make its delivery outcome reviewable. This is a placeholder for product-owner approval, not an MVP criterion: threshold semantics, delivery guarantees, retry behavior, deduplication, noise controls, permissions and lifecycle must be specified before it is test-ready.

## Non-functional verification

NFR-001 through NFR-008 have proposed verification methods and unresolved thresholds in [NFR.md](./NFR.md). None has an executed test or result; tests for TBD thresholds cannot pass until the owners agree on measurable criteria.
