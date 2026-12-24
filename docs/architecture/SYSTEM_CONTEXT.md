# System Context Architecture

**Status:** Proposed end-to-end architecture for the product-manager-approved MVP scope. General architecture approval was reported on 2026-12-23, but the approver identity and role sign-offs remain unconfirmed. No implementation or test evidence is claimed.

## Purpose

AgentOps Intelligence provides tenant-scoped observability for AI agent executions. The MVP accepts a versioned OpenTelemetry-compatible profile, stores correlated traces, calculates execution and cost evidence, and presents one deterministic repeated-failure finding. It does not provide unapproved autonomous remediation, alerts, evaluations, or universal framework support.

Authoritative scope is the [PRD](../product/PRD.md), [roadmap](../product/ROADMAP.md), and [traceability matrix](../../REQUIREMENTS_TRACEABILITY.md).

## C4 Level 1: System Context

```mermaid
flowchart LR
    ADMIN["Admin<br/>register agents, manage rates"]
    OP["Operator<br/>monitor, trace, review findings"]
    VIEW["Viewer<br/>read-only evidence"]
    PRODUCER["OTel-compatible agent<br/>or custom Python agent"]
    FUTURE["Future framework adapter<br/>candidate only"]

    IDP["External identity provider<br/>OIDC, approval pending"]
    SECRET["Secret and credential manager"]
    CLOUD["Cloud platform services"]

    AO["AgentOps Intelligence"]

    ADMIN -->|"HTTPS / authenticated API"| AO
    OP -->|"HTTPS / authenticated API"| AO
    VIEW -->|"HTTPS / authenticated API"| AO
    PRODUCER -->|"Authenticated OTLP profile"| AO
    FUTURE -. "Translate to same profile" .-> PRODUCER

    AO <-->|"Authenticate users / validate tokens"| IDP
    AO <-->|"Read application secrets"| SECRET
    AO -->|"Deploy, operate, observe"| CLOUD
```

## Actors and External Systems

| Element | Responsibility | Interaction contract | Trust boundary |
|---|---|---|---|
| Admin | Register tenant-scoped agents and owners; manage USD rate cards; review findings | Authenticated HTTPS API and web UI | Server-side tenant membership and role required |
| Operator | Browse executions and traces; inspect analytics/cost; review findings | Authenticated HTTPS API and web UI | No write access to agents or rates |
| Viewer | Read permitted ownership and operational evidence | Authenticated HTTPS API and web UI | All writes denied |
| OTel-compatible producer | Emit the published MVP profile and retain trace context | Authenticated OTLP/HTTP or final approved transport | Credential identifies tenant; payload does not |
| Custom Python agent | Demonstrate the supported profile with local instrumentation | Same receiver contract as any compatible producer | No backend-specific bypass |
| Future framework adapter | Convert a framework's records to the profile when separately approved | Producer-side adapter; API validates independently | Untrusted and unsupported until assessed |
| Identity provider | Human sign-in and identity assertions | Proposed OIDC/OAuth | Provider and claims mapping require security approval |
| Secret manager | Store database credentials, ingestion credentials, signing keys and provider secrets | Workload identity, secret mounting or SDK | Restricted operational identities |
| Cloud platform | Run containers and managed databases, ingress, backup, logging and scaling | Provider-specific APIs | Not in the application trust boundary |

## System Responsibility

The system is responsible for:

- Agent and accountable-owner registration within a tenant.
- Authentication and authorization for human and ingestion identities.
- Validation and durable acceptance of only the approved telemetry profile.
- Deduplication of `(tenant_id, trace_id, span_id)` deliveries.
- Reconstruction of completed execution traces and explicit observed model/tool steps.
- Execution count, failure rate, nearest-rank p95, and time-effective USD cost estimates.
- Request-time evaluation of one repeated-failure recommendation rule.
- Human review persistence and evidence-linking.
- Explicit missing, incomplete, partial, unavailable, empty, and error states.
- Privacy-safe operational telemetry and auditable application outcomes.

The system is not responsible, in the MVP, for:

- Ingesting arbitrary prompts, responses, tool arguments, events, or free-form attributes.
- Inferring hidden agent intent or omitted spans.
- Automatic remediation or agent changes.
- Invoice reconciliation, tax, credits, tool charges, or multiple currencies.
- Alert delivery or evaluation scoring frameworks.
- Broad compliance certification or advanced governance/audit capabilities.
- Support for a named framework until compatibility and security acceptance are approved.

## Trust Boundaries

```mermaid
flowchart TB
    subgraph Internet["Untrusted Internet / customer network"]
        H["Human clients"]
        P["Telemetry producers"]
    end
    subgraph Edge["Public service boundary"]
        I["TLS ingress / reverse proxy"]
    end
    subgraph App["Private application network"]
        W["Web application"]
        A["API and ingestion boundary"]
    end
    subgraph Data["Restricted data boundary"]
        PG["PostgreSQL"]
        CACHE["Redis, optional broker only"]
    end
    subgraph Ops["Restricted operations boundary"]
        SM["Secret manager"]
        OBS["Operational telemetry"]
    end
    H --> I
    P --> I
    I --> W
    I --> A
    W --> A
    A --> PG
    A -. "Non-authoritative maintenance only" .-> CACHE
    A --> OBS
    A --> SM
```

1. The ingress only terminates transport and applies approved traffic controls.
2. The application authentication boundary derives identity and tenant context; client-supplied tenant/agent identifiers are not authority.
3. PostgreSQL holds the tenant's business evidence and is accessible only from application identities.
4. Redis is below the authoritative data boundary and never stores accepted evidence.
5. Operational telemetry is separate from application payloads and must omit secrets and prohibited fields.

## External Dependencies

| Dependency | Required behavior | Failure posture | Approval needed |
|---|---|---|---|
| Identity provider | Human token validation, federation and membership claims | Fail closed for affected protected operations | Security / architecture |
| PostgreSQL | Durable accepted telemetry and product state | No acceptance acknowledgment until commit; fail closed | Platform / data |
| Redis/Celery | Optional non-critical job transport | Business reads remain available; queued work may be delayed | Platform |
| Cloud DNS/ingress | TLS, routing and rate controls | Documented service failure; no direct bypass | Platform |
| Secret manager | Credential and key availability | Fail closed to start or to access secrets | Security / operations |
| Platform logging/metrics | Operational counts and freshness | Do not reduce data safety if telemetry is unavailable | Security / operations |

## Scope and Approval Highlights

- **Approved product scope:** MVP requirements in the PRD and roadmap.
- **Requires design approval:** exact OTLP transport/profile, authentication provider, tenant schema and RLS, data retention, RPO/RTO, NFR targets, cost precision, finding boundaries and conflict behavior.
- **Not MVP commitments:** alerts, evaluations, native integrations, and autonomous remediation.
