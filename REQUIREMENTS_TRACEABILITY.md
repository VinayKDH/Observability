# Requirements Traceability

The [PRD](./docs/product/PRD.md) and [roadmap](./docs/product/ROADMAP.md) were approved by the product manager, as reported by the user on 2026-12-23; the approver's name and approval date were not supplied. Whether separate product-owner sign-off is required and obtained remains to be confirmed. The detailed business-analysis documents below are not independently approved; actual release assignment remains open. No implementation or test results are claimed.

| ID | Requirement or capability | Source | Product-manager status | Implementation | Tests / results | Release |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-001 | Provide an agent registry. | Initial project brief; PRD | MVP scope approved | Not implemented | Not defined / not run | Unassigned |
| REQ-002 | Monitor agent execution. | Initial project brief; PRD | MVP scope approved | Not implemented | Not defined / not run | Unassigned |
| REQ-003 | Provide distributed tracing. | Initial project brief; PRD | MVP scope approved | Not implemented | Not defined / not run | Unassigned |
| REQ-004 | Provide performance analytics. | Initial project brief; PRD | MVP scope approved | Not implemented | Not defined / not run | Unassigned |
| REQ-005 | Provide cost intelligence. | Initial project brief; PRD | MVP scope approved | Not implemented | Not defined / not run | Unassigned |
| REQ-006 | Analyze agent behavior. | Initial project brief; PRD | MVP scope approved | Not implemented | Not defined / not run | Unassigned |
| REQ-007 | Provide evidence-based insights and recommendations. | Initial project brief; PRD | MVP scope approved | Not implemented | Not defined / not run | Unassigned |
| REQ-008 | Provide alerts. | Initial project brief; PRD | V1 candidate; details not approved | Not implemented | Not defined / not run | Unassigned |
| REQ-009 | Provide evaluations. | Initial project brief; PRD | V1 candidate; details not approved | Not implemented | Not defined / not run | Unassigned |
| REQ-010 | Support governance. | Initial project brief; PRD | Limited MVP scope approved | Not implemented | Not defined / not run | Unassigned |
| REQ-011 | Prioritize OpenTelemetry-compatible and custom Python agent integrations for the MVP. | Initial project brief; [ADR-002](./DECISIONS.md#adr-002-initial-integration-priority) | MVP priority approved | Not implemented | Not defined / not run | Release unassigned |
| REQ-012 | Target Microsoft Copilot Studio, Azure AI Foundry, LangGraph, CrewAI, AutoGen, and OpenAI Agents SDK integrations. | Initial project brief; PRD | Target integrations approved; timing unspecified | Not implemented | Not defined / not run | Unassigned |

## Product coverage

The links below point to product-manager-approved PRD acceptance criteria, not implemented tests or release commitments. All AC IDs are defined in the [PRD acceptance criteria](./docs/product/PRD.md#5-mvp-acceptance-criteria). Phase boundaries are in the [roadmap](./docs/product/ROADMAP.md); V1 and future details remain candidates.

| Requirement | Coverage | Phase | Implementation and test evidence |
| --- | --- | --- | --- |
| REQ-001 | AC-01, AC-10 | MVP | Not implemented; tests not defined or run |
| REQ-002 | AC-02, AC-03, AC-12, AC-14 | MVP | Not implemented; tests not defined or run |
| REQ-003 | AC-02, AC-04, AC-12 | MVP | Not implemented; tests not defined or run |
| REQ-004 | AC-03, AC-05, AC-14 | MVP | Not implemented; tests not defined or run |
| REQ-005 | AC-06, AC-13, AC-14 | MVP | Not implemented; tests not defined or run |
| REQ-006 | AC-07 | MVP | Not implemented; tests not defined or run |
| REQ-007 | AC-08, AC-09 | MVP | Not implemented; tests not defined or run |
| REQ-008 | Alerting scope and acceptance criteria to be defined | V1 candidate | Not implemented; tests not defined or run |
| REQ-009 | Evaluation scope and acceptance criteria to be defined | V1 candidate | Not implemented; tests not defined or run |
| REQ-010 | AC-01, AC-09, AC-10, AC-11 | MVP, limited governance | Not implemented; tests not defined or run |
| REQ-011 | AC-02, AC-11, AC-12 | MVP | Not implemented; tests not defined or run |
| REQ-012 | Integration-specific scope and acceptance criteria to be defined | Future candidates; no committed phase | Not implemented; tests not defined or run |

## Business analysis traceability

These are draft links, not independent approvals of the business-analysis documents or release commitments. BR IDs are defined in the [BRD](./docs/requirements/BRD.md), FR IDs in the [FRD](./docs/requirements/FRD.md), US IDs in [user stories](./docs/requirements/USER_STORIES.md), BAC IDs in [acceptance criteria](./docs/requirements/ACCEPTANCE_CRITERIA.md), and NFR IDs in [non-functional requirements](./docs/requirements/NFR.md). PRD AC references above remain authoritative for the product-manager-approved PRD. “MVP” and “V1” refer to its phase boundaries; V1 details remain candidates and no release is assigned. All implementation is not implemented, test cases are not defined or run, and results are unavailable.

| Original requirement | Business requirement | Functional specification | Story | Proposed acceptance scenario | Phase |
| --- | --- | --- | --- | --- | --- |
| REQ-001 | BR-001 | FR-001 | US-001 | BAC-001 | MVP |
| REQ-002 | BR-002, BR-003 | FR-002–006, FR-011 | US-002–003 | BAC-002–006, BAC-016 | MVP |
| REQ-003 | BR-002, BR-003 | FR-002–004, FR-007 | US-002, US-004 | BAC-002–004, BAC-007 | MVP |
| REQ-004 | BR-003 | FR-005–006, FR-011 | US-003 | BAC-005–006, BAC-016 | MVP |
| REQ-005 | BR-004 | FR-009–011 | US-005–006 | BAC-009–010, BAC-016 | MVP |
| REQ-006 | BR-003 | FR-008 | US-004 | BAC-008 | MVP |
| REQ-007 | BR-005 | FR-012–013 | US-007–008 | BAC-011–012 | MVP |
| REQ-008 | BR-007 | FR-017 | US-011 | BAC-017, incomplete pending policy | V1 candidate; additional details proposed |
| REQ-009 | BR-008 | FR-018 | US-012 | Not yet defined | V1 candidate |
| REQ-010 | BR-006 | FR-013–016 | US-008–010 | BAC-012–015 | MVP, limited governance |
| REQ-011 | BR-002, BR-006 | FR-002–004, FR-014–015 | US-002, US-010 | BAC-002–004, BAC-013–014 | MVP |
| REQ-012 | BR-009 | FR-019 | US-013 | Integration-specific criteria not yet defined | Future candidates; no committed phase |

| Cross-cutting business requirement | Non-functional specification | Proposed verification | Scope / status |
| --- | --- | --- | --- |
| BR-006, BR-010 | NFR-001 | Tenant, authorization and data-minimization checks | PRD-derived; verification proposed, not run |
| BR-010 | NFR-002 | Sustained-load workload | New target proposed; not run |
| BR-010 | NFR-003 | Ingestion freshness and execution-list latency | New targets proposed; PRD next-view interaction unresolved; not run |
| BR-010 | NFR-004 | Per-operation monthly availability | New target proposed; not measured |
| BR-010 | NFR-005 | Versioned contract and compatibility review | New process proposed; not verified |
| BR-010 | NFR-006 | Operational telemetry reconciliation | New capability proposed; not verified |
| BR-010 | NFR-007 | Retention and deletion against an approved policy | New capability proposed; policy and tests undefined |
| BR-010 | NFR-008 | Backup/restore against approved objectives | New capability proposed; objectives and tests undefined |

## Architecture traceability

The user reported architecture approval on 2026-12-23; the approver's name, role and actual approval date were not supplied. The [architecture](./docs/architecture/HLD.md) and [ADR-003–009](./docs/architecture/ADRs.md) are not evidence of implementation or tests, and named stakeholder sign-offs and unresolved design details remain open. The PRD remains the source for approved product scope. V1 and future components are not MVP commitments.

| Requirement | Proposed architecture coverage | Decision / intended verification | Status |
| --- | --- | --- | --- |
| REQ-001 | Registry module and tenant-scoped agent identity | ADR-003, ADR-005; PRD AC-01 | Proposed; not implemented or tested |
| REQ-002–003 | Synchronous validated ingest, primary-backed monitoring and trace reconstruction | ADR-004, ADR-006; PRD AC-02–04, AC-12, AC-14 | Proposed; not implemented or tested |
| REQ-004–006 | On-demand performance, cost and observed-step analytics | ADR-006; PRD AC-05–07, AC-13–14 | Proposed; not implemented or tested |
| REQ-007 | Request-time deterministic rule, evidence and transactional review | ADR-007; PRD AC-08–09 | Proposed; not implemented or tested |
| REQ-008–009 | Alerting and evaluation explicitly outside MVP; evaluation is a future conceptual boundary only | ADR-003; future criteria and approval pending | No MVP implementation or tests |
| REQ-010 | Identity, role and tenant checks, field rejection, ownership and review evidence | ADR-005; PRD AC-01, AC-09–11 | Proposed; not implemented or tested |
| REQ-011 | Profile-conformant OTLP boundary and custom Python instrumentation example | ADR-004, ADR-009; PRD AC-02, AC-11–12 | Proposed; not implemented or tested |
| REQ-012 | Untrusted future producer-side adapter boundary; integrations evaluated individually | ADR-009; integration-specific criteria pending | No integration committed or tested |
| NFR-001–008 | Proposed tenant isolation, operational deployment, benchmark, job recovery, retention and restore design | ADR-004–006, ADR-008; [NFR](./docs/requirements/NFR.md) targets remain draft | No NFR targets approved or tests run |

## Low-level design traceability

The [LLD](./docs/architecture/LLD.md), [API models and contracts](./docs/api/API_CONTRACTS.md), [interfaces](./docs/architecture/INTERFACES.md), [sequences](./docs/architecture/SEQUENCE_DIAGRAMS.md), and [project structure](./docs/architecture/PROJECT_STRUCTURE.md) are not implementation or test evidence. Architecture and LLD approval were reported by the user; resolve the LLD's implementation blockers and specific outstanding approvals before coding.

| Requirement | Proposed low-level coverage | Intended verification | Status |
| --- | --- | --- | --- |
| REQ-001 | Registry service, AgentCreate/AgentView and registration sequence | PRD AC-01; role, tenant and duplicate-name tests | Not implemented or tested |
| REQ-002–003 | OTLP validator, tenant-scoped span repository, execution/trace endpoints and sequences | PRD AC-02–04, AC-12, AC-14; duplicate, late-span and orphan tests | Profile and architecture approval pending; not implemented or tested |
| REQ-004–006 | Analytics, cost/rate and behavior services and response models | PRD AC-05–07, AC-13–14; precision, missing-data and effective-rate tests | Cost details pending; not implemented or tested |
| REQ-007 | RepeatedFailureRule, evaluation/review API and sequence | PRD AC-08–09; rule, evidence and concurrency tests | Viewer evaluation permission unresolved; not implemented or tested |
| REQ-008–009 | No MVP alert or evaluation implementation | Future criteria pending | No MVP tests |
| REQ-010 | Auth/tenant dependencies, governance views, field validation and review controls | PRD AC-01, AC-09–11; RLS, direct-ID and payload-rejection tests | Security decisions pending; not implemented or tested |
| REQ-011 | OTLP profile boundary and custom Python producer interface | PRD AC-02, AC-11–12; producer contract and retry tests | Profile pending; not implemented or tested |
| REQ-012 | Untrusted producer-side adapter interface | Integration-specific criteria pending | No integration committed or tested |
| NFR-001–008 | Configuration, privacy-safe observability, durable optional-job handling and module test plan | Draft NFR verification; load, security and restore evidence pending | No targets approved or tests run |

## UX design traceability

The [design system](./docs/design/DESIGN_SYSTEM.md), [screen specifications](./docs/design/SCREEN_SPECIFICATIONS.md), [user flows](./docs/design/USER_FLOWS.md), and [component library](./docs/design/COMPONENT_LIBRARY.md) are UX proposals. Isolated presentation primitives were implemented under a user-authorized exception; no product screen or release is implied. Other implementation remains subject to the LLD gate.

| Requirement | Proposed UX coverage | Intended verification | Status |
| --- | --- | --- | --- |
| REQ-001, REQ-011 | Agent registry, registration flow and instrumentation guidance | PRD AC-01–02; Admin/Viewer and validation checks | Design only; profile and implementation pending |
| REQ-002–004, REQ-006 | Execution explorer, trace viewer, selected-agent overview and performance | PRD AC-03–05, AC-07, AC-12, AC-14; empty/unknown, missing-parent and keyboard checks | Design only; no implementation or tests |
| REQ-005 | Cost intelligence, rate settings and completeness states | PRD AC-06, AC-13–14; partial/unavailable and zero-value checks | Design only; rate semantics pending |
| REQ-007, REQ-010 | Evidence-linked insights/recommendations and limited governance | PRD AC-08–11; evidence, role and permission checks | Design only; Viewer evaluation policy unresolved |
| REQ-008 | Alerts concept explicitly outside MVP | Future scope and criteria pending | No alert UI implemented |
| REQ-009, REQ-012 | No MVP evaluation or unapproved native integration UI | Future scope and criteria pending | No implementation or tests |

## Maintenance

- Refine candidates into independently verifiable requirements with stable IDs, acceptance criteria, owners, approval status, and MVP/release scope. Link each ID to its authoritative requirement document.
- Link implementation artifacts and test cases to the relevant IDs. Record actual test executions and results with dated evidence; a test definition is not a passing result.
- Record planned and actual release inclusion separately when releases are defined. Update links and statuses as evidence changes.
- Flag contradictions and proposed changes in the relevant artifacts, including impact on requirements, design, tests, and releases. Do not silently alter an approved requirement; obtain applicable approval and retain the change history.
