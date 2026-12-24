# Business Requirements Document

**Status:** Draft proposal, 2026-12-23. Product owner and reviewers are unassigned. This BRD is not independently approved; no implementation, test, or release is claimed.

## Context and approval discrepancy

The user reported on 2026-12-23 that the product manager approved the [PRD](../product/PRD.md) and [roadmap](../product/ROADMAP.md); the approver's name and approval date were not supplied. The earlier product documents called for product-owner sign-off, so confirm whether that is the same role or a separate outstanding approval. Product-manager approval of those documents does not independently approve this BRD, its additions, or delivery. This document refines the product baseline without changing it.

Sources: [project context](../../PROJECT_CONTEXT.md), [PRD](../product/PRD.md), [roadmap](../product/ROADMAP.md), [personas](../product/PERSONAS.md), and [decision log](../../DECISIONS.md). Success hypotheses are in [product metrics](../product/SUCCESS_METRICS.md); no business baseline is established.

## Business outcomes and requirements

The intended outcome is to help organizations find, understand, and improve AI-agent execution with evidence, while limiting inappropriate access and disclosure.

| ID | Business requirement | Source | Proposed scope |
| --- | --- | --- | --- |
| BR-001 | Identify agents and accountable owners to support onboarding and investigation. | REQ-001; PRD AC-01 | MVP |
| BR-002 | Receive and correlate supported agent telemetry so operators can inspect executions. | REQ-002, REQ-003, REQ-011; PRD AC-02, AC-04, AC-12 | MVP |
| BR-003 | Allow users to understand execution health, performance, failures, and observed steps. | REQ-002, REQ-003, REQ-004, REQ-006; PRD AC-03–05, AC-07, AC-14 | MVP |
| BR-004 | Make available model-token cost estimates and their completeness and rate basis. | REQ-005; PRD AC-06, AC-13 | MVP |
| BR-005 | Provide repeatable recommendations tied to evidence and human review. | REQ-007; PRD AC-08–09 | MVP |
| BR-006 | Limit access and data capture, associate ownership, and record finding reviews. | REQ-010; PRD AC-01, AC-09–11 | MVP, limited governance |
| BR-007 | Enable operational alert management once its delivery scope is agreed. | REQ-008; PRD scope and roadmap | V1 candidate; additional detail requires approval |
| BR-008 | Support evaluations once their scope is agreed. | REQ-009; PRD scope and roadmap | V1 candidate; detail not defined |
| BR-009 | Assess additional named integrations individually without assuming compatibility or a release date. | REQ-012; PRD scope and roadmap | Future candidate |
| BR-010 | Define production readiness for security, scale, service quality, maintainability, observability, and data lifecycle. | PRD open decisions; project context | Requirements and targets proposed in [NFR](./NFR.md); approval required |

## Stakeholders and boundaries

Stakeholders include AI application engineers, platform engineers, operations staff, governance leads, product owners, and security/privacy and finance reviewers. The MVP roles proposed in the PRD are Admin, Operator, and Viewer; the persona-to-role assignments are hypotheses, not a separate authorization policy. An authenticated ingestion identity is tenant-scoped.

The MVP covers a defined OpenTelemetry profile and custom Python agent example, not universal compatibility. Alerts and evaluations are V1 candidates, not MVP capabilities; additional native integrations have no committed phase. Autonomous remediation, inferred agent intent, and invoice reconciliation are outside the MVP.

## Business processes

Each process assumes a provisioned tenant and authorized identity; tenant provisioning and identity mechanisms remain open.

| ID / process | Actor and trigger | Main flow and outcome | Exception / boundary | Related requirements |
| --- | --- | --- | --- | --- |
| BP-01 Agent onboarding | Admin needs to monitor an agent | Register name and owner → obtain tenant-unique ID → instrument producer using the published profile. | Missing fields or insufficient privileges are rejected; duplicate names are distinguishable by ID. | BR-001, BR-002; FR-001–002 |
| BP-02 Telemetry ingestion | Tenant-scoped producer sends data | Authenticate and validate → associate registered agent → record supported spans → make evidence available. | Invalid, unauthorized, unknown-agent, or disallowed-field records are rejected; duplicates and conflicts use the documented contract. | BR-002, BR-006; FR-002–004, FR-014–015 |
| BP-03 Agent monitoring | Authorized user investigates an interval | Select tenant, agent, UTC interval and status → inspect completed executions and summary. | Show empty or unknown states and latest represented ingestion time, not invented zeros. | BR-003; FR-005–006, FR-011 |
| BP-04 Trace investigation | Authorized user opens a run | Inspect parent-child spans and explicit model/tool steps → locate observed error category where supplied. | Missing parent is incomplete; missing category/type is unavailable or unknown. | BR-002–003; FR-007–008 |
| BP-05 Cost analysis | Authorized user examines an agent and window | Admin maintains rates → estimate observed model steps → inspect completeness and contributing runs. | Missing usage or rate gives partial/unavailable, not an assumed zero; estimates are not bills. | BR-004; FR-009–010 |
| BP-06 Recommendation generation | User opens recommendations | Evaluate repeated failures → display active rule and links → authorized user may mark reviewed. | Below threshold or missing category does not create an active finding; no automatic remediation. | BR-005; FR-012–013 |
| BP-07 Alert management | Proposed V1: operator needs notification of a defined condition | Candidate only: authorized user configures conditions, ownership and routing → system evaluates and delivers notification → user reviews delivery. | Conditions, thresholds, permissions, retries, noise controls and lifecycle require approval; no MVP delivery. | BR-007; FR-017 |
| BP-08 Governance review | Authorized governance stakeholder reviews an agent | View owner and authorized evidence; where permitted, review finding and its reviewer/timestamp. | Access denied across tenant or role boundaries; data lifecycle and broader audits remain undecided. | BR-006; FR-013–016 |

## Business rules

These are translations of the product-manager-approved PRD, not independently approved additions or policies.

| ID | Rule |
| --- | --- |
| RULE-01 | Agent IDs are unique within a tenant; ownership identifies a user or team but does not confer access. |
| RULE-02 | Analysis uses completed root executions and root end times in UTC `[start, end)`; unknown root status remains unknown and counts in the failure-rate denominator. |
| RULE-03 | Deduplicate by tenant, trace ID and span ID. Invalid or unknown-agent records are rejected; conflicts must not silently overwrite evidence. |
| RULE-04 | Cost equals input tokens × effective input rate plus output tokens × effective output rate for each observed model span; aggregate only priced steps and label completeness. |
| RULE-05 | A finding is grouped by tenant, agent and root error category and requires at least three distinct failed completed runs in a rolling 24-hour window at evaluation. Only a human review changes its review status; it never remediates an agent. |
| RULE-06 | Tenant isolation and Admin/Operator/Viewer permissions apply; reject designated sensitive fields, free-form attributes and events as specified in the published profile. |
| RULE-07 | Empty, missing, incomplete, partial and unavailable states are distinguished from measured zero; observable steps do not imply unobserved intent. |

## Dependencies, questions, and risks

| ID | Open issue and impact | Proposed owner |
| --- | --- | --- |
| OQ-01 | Confirm the product manager's name and approval date, whether separate product-owner sign-off is required and obtained, and who accepts delivery. Product-manager approval of the PRD and roadmap was reported by the user. | Product owner |
| OQ-02 | Publish OTLP transport, SDK and semantic-convention versions, exact allowlisted fields, errors, batch behavior, duplicate/conflict handling and root category representation. PRD §3.2 mentions optional child error categories while §3.3 requires a root category; clarify the profile explicitly. | Architecture / integration |
| OQ-03 | Clarify how a required root status field represents OpenTelemetry unset/unknown status without treating it as success; define invalid status handling. | Architecture / product |
| OQ-04 | Resolve tenant provisioning, authentication, user/team ownership validation, role assignment and audit access. | Security / platform |
| OQ-05 | Agree scale, performance, availability, retention, deletion, recovery, and support targets; [NFR](./NFR.md) contains proposals, not commitments. | Product / platform / security |
| OQ-06 | Decide rate precision, monetary rounding, overlapping interval boundaries and corrections; inaccurate or absent usage and uninstrumented calls limit cost confidence. | Product / finance |
| OQ-07 | Define finding window boundaries, concurrent reviews, eventual consistency, retention and handling of late or corrected evidence. | Product / architecture |
| OQ-08 | Resolve residual sensitive values in allowlisted fields and legal/privacy obligations before production; allowlisting field names alone does not detect secrets in values. | Security / privacy |
| OQ-09 | Define V1 alert and evaluation semantics, ownership, channels and delivery guarantees before implementation or release assignment. | Product / operations |

Maintaining requirement-to-story-to-criterion links and actual evidence is governed by the [traceability matrix](../../REQUIREMENTS_TRACEABILITY.md). Conflicts or changes to an approved baseline require the applicable documented approval.
