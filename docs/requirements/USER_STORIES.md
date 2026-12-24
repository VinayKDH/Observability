# User Stories

**Status:** Proposed, not independently approved. Stories refine the product-manager-approved [PRD](../product/PRD.md); criteria are proposed scenarios in [ACCEPTANCE_CRITERIA.md](./ACCEPTANCE_CRITERIA.md), not executed tests. Admin, Operator and Viewer are the PRD access roles.

| ID | Story | Functional requirements | Scenario IDs | Scope |
| --- | --- | --- | --- | --- |
| US-001 | As an Admin, I want to register an agent and owner, so that telemetry has an identifiable owner and agent. | FR-001 | BAC-001 | MVP |
| US-002 | As a platform engineer operating a tenant-scoped producer, I want to send profile-conformant OpenTelemetry, so that agent executions can be observed consistently. | FR-002–004, FR-015 | BAC-002–004, BAC-014 | MVP |
| US-003 | As an Operator, I want to filter completed executions and see health metrics, so that I can identify affected runs and performance changes. | FR-005–006, FR-011 | BAC-005–006, BAC-016 | MVP |
| US-004 | As an Operator, I want to inspect a trace and observed model/tool steps, so that I can investigate an execution without inferring hidden behavior. | FR-007–008 | BAC-007–008 | MVP |
| US-005 | As an Admin, I want to configure effective token rates, so that estimates use the appropriate rate for each model step. | FR-009 | BAC-009 | MVP |
| US-006 | As a Viewer, I want to see estimated costs and completeness, so that I can understand spending without mistaking missing data for zero. | FR-010–011 | BAC-010, BAC-016 | MVP |
| US-007 | As an Operator, I want repeated-failure findings with execution evidence, so that I can investigate recurring problems. | FR-012 | BAC-011 | MVP |
| US-008 | As an Operator, I want to mark an active finding reviewed, so that others can see who reviewed it and when. | FR-013 | BAC-012 | MVP |
| US-009 | As a governance stakeholder with Viewer access, I want to inspect agent ownership and authorized review evidence, so that I can assess accountability without gaining write privileges. | FR-014, FR-016 | BAC-013, BAC-015 | MVP |
| US-010 | As a tenant administrator, I want unauthorized or disallowed data rejected, so that tenant data is not exposed or inappropriately captured. | FR-014–015 | BAC-013–014 | MVP |
| US-011 | As an operations user, I want to configure and review alerts, so that I can respond to agreed conditions. | FR-017 | BAC-017 | **Proposed addition; V1 candidate**, not MVP |
| US-012 | As a product owner, I want evaluation definitions and results to be specified, so that future evaluation outcomes can be interpreted consistently. | FR-018 | Criteria pending | V1 candidate; no evaluation feature specified |
| US-013 | As a platform owner, I want additional integrations assessed individually, so that supported coverage can be planned from evidence. | FR-019 | Criteria pending | Future candidates; no release assigned |
