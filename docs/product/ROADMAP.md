# Product Roadmap

**Status:** Approved by the product manager, as reported by the user on 2026-12-23; the approval date and approver's name were not supplied. Whether separate product-owner sign-off is required and obtained remains to be confirmed. Phases describe scope boundaries, not committed dates, releases, staffing, or completed work. See the [PRD](./PRD.md) for definitions and acceptance criteria.

## MVP: establish trustworthy investigation

- Register an agent and owner; ingest the explicitly supported OpenTelemetry profile from compatible sources and custom Python agents.
- Browse completed executions, correlated traces, failures, observed model/tool steps, count, failure rate, and p95 duration.
- Display USD token-based estimates with completeness and a configured rate basis.
- Offer the deterministic repeated-failure finding with linked evidence and human review.
- Provide tenant isolation, role restrictions, minimum data-capture rules, and recommendation review audit.

MVP exit conditions: product owner accepts delivery against all Must criteria AC-01 through AC-14, required security and operational decisions are resolved, and actual test and release evidence is recorded. Product-manager approval of the documents is not delivery acceptance or evidence that tests passed. No alert delivery, evaluation framework, autonomous remediation, or unqualified native integration is included.

## V1: expand operational workflows

Candidates, subject to discovery and approval:

- Alert configuration and notification delivery with ownership, routing, and noise-control criteria.
- Evaluation definitions and execution-linked results with an explicit methodology and data policy.
- Broader performance, cost, and governance reporting based on validated user demand.
- Hardened production operations, retention and lifecycle management, and additional access/audit capabilities as required by approved nonfunctional requirements.

V1 exit criteria, support targets, and scope remain to be defined; V1 does not imply a launch date.

## Future: validate and expand

- Assess native or documented integrations for Microsoft Copilot Studio, Azure AI Foundry, LangGraph, CrewAI, AutoGen, and OpenAI Agents SDK; sequence each only after compatibility, access, and customer value are validated.
- Explore richer behavior analysis, recommendation types, and governance workflows with explicit evidence and safety constraints.
- Consider additional costing models and currencies after validating data availability and reconciliation needs.

## Dependencies and sequencing

Resolve the remaining MVP profile details, data access, identity, cost semantics, operational targets, and applicable sign-offs before committing implementation or production release. MVP evidence informs V1 prioritization; no specific V1 or future item is committed. A change to an approved baseline must follow the project change/approval process and update [traceability](../../REQUIREMENTS_TRACEABILITY.md).
