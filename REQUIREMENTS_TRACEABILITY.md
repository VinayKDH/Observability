# Requirements Traceability

The following are candidate requirements derived from the initial project brief, not an approved detailed requirements baseline. The [product proposal](./docs/product/PRD.md) defines proposed MVP acceptance criteria and sequencing; owners, approval, and actual release assignment remain open. No implementation or test results are claimed.

| ID | Candidate requirement or capability | Source | Requirement status | Implementation | Tests / results | Release |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-001 | Provide an agent registry. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-002 | Monitor agent execution. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-003 | Provide distributed tracing. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-004 | Provide performance analytics. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-005 | Provide cost intelligence. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-006 | Analyze agent behavior. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-007 | Provide evidence-based insights and recommendations. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-008 | Provide alerts. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-009 | Provide evaluations. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-010 | Support governance. | Initial project brief | Candidate | Not implemented | Not defined / not run | Unassigned |
| REQ-011 | Prioritize OpenTelemetry-compatible and custom Python agent integrations for the MVP. | Initial project brief; [ADR-002](./DECISIONS.md#adr-002-initial-integration-priority) | Candidate; priority specified | Not implemented | Not defined / not run | MVP priority; release unassigned |
| REQ-012 | Target Microsoft Copilot Studio, Azure AI Foundry, LangGraph, CrewAI, AutoGen, and OpenAI Agents SDK integrations. | Initial project brief | Candidate; timing unspecified | Not implemented | Not defined / not run | Unassigned |

## Proposed product coverage

The links below point to proposed acceptance criteria, not implemented tests or approved release commitments. All AC IDs are defined in the [PRD acceptance criteria](./docs/product/PRD.md#5-mvp-acceptance-criteria). Proposed phase boundaries are in the [roadmap](./docs/product/ROADMAP.md).

| Requirement | Proposed coverage | Proposed phase | Implementation and test evidence |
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

## Maintenance

- Refine candidates into independently verifiable requirements with stable IDs, acceptance criteria, owners, approval status, and MVP/release scope. Link each ID to its authoritative requirement document.
- Link implementation artifacts and test cases to the relevant IDs. Record actual test executions and results with dated evidence; a test definition is not a passing result.
- Record planned and actual release inclusion separately when releases are defined. Update links and statuses as evidence changes.
- Flag contradictions and proposed changes in the relevant artifacts, including impact on requirements, design, tests, and releases. Do not silently alter an approved requirement; obtain applicable approval and retain the change history.
