# Architectural Decisions

This log records the supplied technology direction and future architectural decisions. The initial entries reflect the project brief; they do not imply that designs have been implemented or that detailed choices are approved.

## ADR-001: Initial technology baseline

- Status: Specified by project brief; detailed architecture pending.
- Context: AgentOps Intelligence needs a foundation for agent observability, analytics, governance, and recommendations.
- Decision: Use Next.js and TypeScript with Tailwind CSS; FastAPI and Python; PostgreSQL; OpenTelemetry; Redis and Celery; and Docker Compose.
- Consequences: Architecture, configuration, integration patterns, component versions, hosting, and operational requirements remain to be designed and validated.
- Source: Initial project brief.

## ADR-002: Initial integration priority

- Status: Specified by project brief; integration design pending.
- Context: The product targets multiple agent platforms and frameworks.
- Decision: Prioritize OpenTelemetry-compatible and custom Python agents for MVP integration.
- Consequences: Supported signal types, protocols, instrumentation, compatibility criteria, and timing for other integrations remain open.
- Source: Initial project brief.

## Recording future decisions

Use a unique ADR identifier and record status, date, context, decision, alternatives, consequences, source, and approver where applicable. Link affected requirements and artifacts. Mark superseded decisions explicitly and link to their replacements; do not overwrite the history of approved decisions without the applicable change process.
