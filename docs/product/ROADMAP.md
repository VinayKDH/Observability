# Product Roadmap

**Status:** Proposed; product-owner approval required. Phases describe scope boundaries, not committed dates, releases, staffing, or completed work. See the [PRD](./PRD.md) for definitions and acceptance criteria.

## MVP: establish trustworthy investigation

- Register an agent and owner; ingest the explicitly supported OpenTelemetry profile from compatible sources and custom Python agents.
- Browse completed executions, correlated traces, failures, observed model/tool steps, count, failure rate, and p95 duration.
- Display USD token-based estimates with completeness and a configured rate basis.
- Offer the deterministic repeated-failure finding with linked evidence and human review.
- Provide the proposed tenant isolation, role restrictions, minimum data-capture rules, and recommendation review audit.

MVP exit proposal: product owner accepts all Must criteria AC-01 through AC-14, required security and operational decisions are resolved, and actual test and release evidence is recorded. These conditions are proposed, not a claim that approval or tests exist. No alert delivery, evaluation framework, autonomous remediation, or unqualified native integration is included.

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

Agree on MVP profile, data access, identity, cost semantics, acceptance criteria, and operational targets before committing implementation or production release. MVP evidence informs V1 prioritization; no specific V1 or future item is committed. A change to an approved baseline must follow the project change/approval process and update [traceability](../../REQUIREMENTS_TRACEABILITY.md).
