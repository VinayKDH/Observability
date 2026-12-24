# AgentOps Intelligence: Project Context

Status: The [PRD](./docs/product/PRD.md) and [roadmap](./docs/product/ROADMAP.md) were approved by the product manager, as reported by the user on 2026-12-23. The approval date and approver's name were not supplied. Product-owner sign-off, where separately required, remains to be confirmed.

The user reported that the architecture and LLD are approved on 2026-12-23. The approver's name, role and actual approval dates were not supplied; outstanding implementation, product, security and operational decisions are not thereby resolved. See the [LLD](./docs/architecture/LLD.md#8-decisions-and-blockers).

## Product vision

Provide a platform for observability, monitoring, analytics, governance, and evidence-based recommendations for AI agents.

## Business objectives

- Monitor agents and understand execution behavior.
- Identify performance and cost inefficiencies.
- Detect reliability and governance risks.
- Provide optimization recommendations supported by evidence.

## Target users

Candidate users, subject to validation: agent developers, operations and reliability teams, platform owners, and governance or compliance stakeholders.

## MVP boundaries

- Prioritize OpenTelemetry-compatible and custom Python agents for integration.
- The product's target integrations also include Microsoft Copilot Studio, Azure AI Foundry, LangGraph, CrewAI, AutoGen, and OpenAI Agents SDK. Their delivery timing and integration approach are not yet determined.
- The product modules are Agent Registry, Execution Monitoring, Distributed Tracing, Performance Analytics, Cost Intelligence, Agent Behavior Analysis, Insights and Recommendations, Alerts, Evaluations, and Governance. See the product-manager-approved [PRD](./docs/product/PRD.md) and [roadmap](./docs/product/ROADMAP.md) for MVP boundaries and future candidates.
- Initial project setup was documentation-only. The user later authorized an isolated presentation-only UI foundation; product workflows remain unimplemented.

## Technology decisions

The project brief specifies Next.js and TypeScript, Tailwind CSS, FastAPI and Python, PostgreSQL, OpenTelemetry, Redis and Celery, and Docker Compose. See [DECISIONS.md](./DECISIONS.md) for the recorded baseline and unresolved implementation choices.

## Architecture principles

Initial working principles, subject to validation:

- Favor interoperable telemetry and preserve trace context across supported agent integrations.
- Make recommendations traceable to their supporting evidence and distinguish observations from inferences.
- Design for privacy, security, and governance without assuming specific controls or compliance certifications.
- Keep integrations adaptable and separate product capabilities from integration-specific concerns.
- Document decisions, requirements, and verification evidence; do not imply unimplemented capabilities exist.

## Assumptions

- The listed target users are hypotheses, not validated personas.
- The named technology stack is the requested starting constraint; versions, deployment topology, and operational limits have not been selected.
- Integration priority does not by itself approve a complete MVP feature set or a delivery schedule.

## Open questions

1. Is separate product-owner sign-off required and obtained for the product-manager-approved MVP scope and acceptance criteria, and who accepts delivery?
2. Which telemetry signals, ingestion protocols, semantic conventions, and data fields are required for the priority integrations?
3. What scale, availability, latency, retention, and cost targets apply?
4. What are the tenant isolation, authentication, authorization, privacy, and regulatory requirements?
5. How are agent costs measured, attributed, and updated when usage or pricing data is incomplete?
6. What constitutes sufficient evidence for recommendations, evaluations, alerts, and governance findings?
7. Which integrations beyond the priority group are in scope for each release?
8. What are the deployment environments, operational ownership, approval gates, and release criteria?

## SDLC deliverables and working rules

Use the [documentation index](./docs/README.md) to locate product, requirements, architecture, design, database, API, AI engine, testing, security, deployment, and release deliverables. Record cross-cutting decisions in [DECISIONS.md](./DECISIONS.md) and connect requirements to evidence in [REQUIREMENTS_TRACEABILITY.md](./REQUIREMENTS_TRACEABILITY.md).

Every SDLC role must read the existing project documents relevant to its work, including this context, the decision log, and the traceability matrix, before producing or changing artifacts. Identify contradictions between artifacts and record them for resolution; do not silently change approved requirements. Propose changes with their impact and obtain the applicable approval before updating an approved baseline. Maintain links and statuses as work evolves, and never fabricate implementation, test, or release results. Stop at any explicitly required approval gate.
