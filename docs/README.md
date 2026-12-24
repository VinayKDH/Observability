# Project documentation

Read [project context](../PROJECT_CONTEXT.md), [architectural decisions](../DECISIONS.md), and [requirements traceability](../REQUIREMENTS_TRACEABILITY.md) before working on an SDLC artifact. Folder presence does not indicate that deliverables exist or are approved.

| Area | Intended contents |
| --- | --- |
| [product](./product/) | Vision, personas, and product scope |
| [requirements](./requirements/) | Requirements, acceptance criteria, and approvals |
| [architecture](./architecture/) | System architecture and integration designs |
| [design](./design/) | User experience and detailed design |
| [database](./database/) | Data models, migrations, and retention design |
| [api](./api/) | API contracts and integration specifications |
| [ai-engine](./ai-engine/) | Evidence, evaluation, and recommendation design |
| [testing](./testing/) | Test strategies, cases, and execution evidence |
| [security](./security/) | Security and privacy requirements and controls |
| [deployment](./deployment/) | Deployment and operations guidance |
| [release](./release/) | Release scope, approvals, and evidence |

The product area contains the product-manager-approved [PRD](./product/PRD.md) and [roadmap](./product/ROADMAP.md), plus [personas](./product/PERSONAS.md) and [success metrics](./product/SUCCESS_METRICS.md), which remain hypotheses or proposals.

The requirements area contains the draft [BRD](./requirements/BRD.md), [FRD](./requirements/FRD.md), [NFRs](./requirements/NFR.md), [user stories](./requirements/USER_STORIES.md), and [acceptance criteria](./requirements/ACCEPTANCE_CRITERIA.md).

The architecture area contains the [high-level design](./architecture/HLD.md), [system context](./architecture/SYSTEM_CONTEXT.md), [components](./architecture/COMPONENTS.md), [data flows](./architecture/DATA_FLOWS.md), and [architecture decisions](./architecture/ADRs.md). The user reported general architecture approval; specific decisions and sign-offs remain open.

The low-level design comprises the [LLD](./architecture/LLD.md), [API contracts and models](./api/API_CONTRACTS.md), [interfaces](./architecture/INTERFACES.md), [sequence diagrams](./architecture/SEQUENCE_DIAGRAMS.md), and [project structure](./architecture/PROJECT_STRUCTURE.md). Implementation is gated on architecture consistency and the open decisions in the LLD.

The proposed UX design comprises the [design system](./design/DESIGN_SYSTEM.md), [screen specifications](./design/SCREEN_SPECIFICATIONS.md), [user flows](./design/USER_FLOWS.md), and [component library contract](./design/COMPONENT_LIBRARY.md).
