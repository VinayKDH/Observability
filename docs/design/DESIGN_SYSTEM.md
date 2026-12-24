# AgentOps Intelligence Design System

**Status:** Proposed UX design, not independently approved. Isolated presentation primitives are implemented under a user-authorized exception; product screens remain unimplemented. Based on the product-manager-approved [PRD](../product/PRD.md), [personas](../product/PERSONAS.md), and [user stories](../requirements/USER_STORIES.md). The user reported architecture and LLD approval; other implementation remains subject to the [LLD gate](../architecture/LLD.md#8-decisions-and-blockers). Screen details are in [SCREEN_SPECIFICATIONS.md](./SCREEN_SPECIFICATIONS.md).

## Principles

- Calm enterprise interface: restrained color, strong typography, predictable interaction, and information density without crowding.
- Put evidence, tenant, time window, timezone and freshness near the decision; distinguish measured values from estimates and missing data.
- Progressive disclosure: show the summary first; expose traces and supporting evidence without hiding relevant uncertainty.
- Accessibility and responsive operation are part of the design, not an optional theme.
- Never display synthetic values as live operational results. If a separate demo mode is ever approved, clearly label it **Demo data** on every affected view and prevent mixing it with real data.

## Information architecture and navigation

```text
Tenant / global context
  Overview                  selected agent; no invented portfolio aggregate
  Agents                    registry → agent detail
  Executions                explorer → execution trace
  Analytics                 performance | cost
  Insights                  evidence-based findings → recommendations
  Governance                ownership | review evidence
  Settings                  rate cards (Admin writes; others read)
  Alerts                    future concept only; not an MVP route
```

Desktop uses a fixed-width left navigation (proposed 240 px), persistent product/tenant identification, a main header with page title and contextual filters, and a user/session control. Breadcrumbs appear on nested agent, execution and trace views. At narrow widths navigation becomes a labeled menu button opening a focus-managed drawer; its open/close state does not persist across tenants. The selected tenant is a context selection, not an authorization grant. Authorization is enforced by the backend, not by navigation visibility.

The PRD does not specify portfolio-wide aggregation, general account administration, notifications, or evaluation scoring. These must not be presented as working MVP features. “Insights” in MVP is a view of the same evidence-linked repeated-failure finding as Recommendations, not a second insight engine. Alerts are a future candidate; do not ship a functional alerts entry or suggest alert delivery exists.

## Visual tokens

Proposed light theme; do not assert accessibility compliance until combinations and interaction states are measured. Use semantic names, not hardcoded chart meanings tied solely to color.

| Token | Value | Intended use |
| --- | --- | --- |
| `canvas` | `#F8FAFC` | Application background |
| `surface` | `#FFFFFF` | Cards, menus and dialogs |
| `surface-subtle` | `#F1F5F9` | Table headers and neutral backgrounds |
| `text-primary` | `#0F172A` | Headings and primary values |
| `text-secondary` | `#475569` | Secondary labels on light surfaces |
| `border` | `#CBD5E1` | Dividers and control boundaries |
| `accent` | `#1D4ED8` | Links, selected navigation and primary actions |
| `accent-text` | `#FFFFFF` | Text on accent actions |
| `success` | `#166534` | Success text/icon plus explicit label |
| `warning` | `#854D0E` | Partial/incomplete warning text/icon |
| `danger` | `#B91C1C` | Error text/icon; no color-only meaning |
| `focus` | `#1D4ED8` | Visible focus outline on light surfaces; use contrast ring on other backgrounds |

Typography: system sans-serif stack for offline/local resilience; base 16 px / 1.5 line-height, supporting user font scaling. Proposed title 28/36, section heading 20/28, card title 16/24, body 16/24, compact table text 14/20, and KPI 28/36 px. Use tabular numerals for time, counts, duration and cost. A monospace system stack is reserved for trace and span identifiers; allow wrapping or copying without truncating the accessible name. No external font service is required.

Spacing uses a 4 px base scale: 4, 8, 12, 16, 24, 32 and 48 px. Cards use a proposed 8 px radius, 1 px border, 16–24 px padding, and subtle separation rather than excessive shadow. Target touch controls at least 44 × 44 CSS px where layout permits; do not rely on hover for essential information.

## Core patterns

| Pattern | Design contract |
| --- | --- |
| Header and context | Heading, selected tenant, relevant agent and `[start, end)` UTC window; show displayed timezone and latest represented ingestion time when applicable. |
| KPI card | Label, value with units, freshness and optional explanatory status. `0` is shown only when measured; no data is “Unavailable” or “No matching executions” as appropriate. Do not invent comparisons or trends. |
| Chart | Recharts is a proposed rendering library, not proof of data availability. Use only a defined, authorized data series; label units, timezone, window and completeness. Provide a visible table or equivalent data alternative. No unsupported trend/benchmark or fabricated point. |
| Data table | Semantic headers; keyboard-accessible row links and actions; visible loading, empty and error states. Preserve full identifiers in accessible text. Avoid unapproved pagination or silent truncation. |
| Trace | Nested lists with native disclosure buttons; preserve hierarchy and timestamps, identify unknown types and missing parents, and never attach an orphan to a guessed root. Visual timeline supplements textual durations. |
| Recommendation | Rule, exact category/count/window, all qualifying execution links, prescribed action text, and review status. Admin/Operator may review; Viewer review is denied. Viewer evaluation remains unresolved in [LLD-OQ-01](../architecture/LLD.md#8-decisions-and-blockers). |
| Cost | Show USD estimate, rate basis, priced/unpriced observed steps and completeness; “complete” means complete for observed steps, not all calls or invoice accuracy. |
| Status | Icon + text + optional color: success, error, unknown, incomplete, partial or unavailable. Never use color alone. |

## Common states

| State | Required behavior |
| --- | --- |
| Loading | Retain page title/context; use a labeled non-interactive skeleton or progress indicator. Announce loading without repeating on every chart change. |
| Empty | Explain whether no agents, no matching executions, or no active findings; provide the relevant authorized next action. Do not display invented values. |
| Partial / incomplete | Preserve known evidence and label exactly what is missing; keep available links working. |
| Error | Present a concise safe message, correlation/reference ID when available, and a retry only where the operation is safe to retry. Never render raw request bodies or stack traces. |
| Permission denied | Show a neutral access message without disclosing inaccessible tenant/object existence; offer navigation back. Hide/disable controls only as a usability aid, not authorization. |
| Unavailable / unknown | Explicit textual state; do not substitute `0`, “healthy,” success, or a stale result. |

## Responsiveness and accessibility

- Proposed breakpoints: compact `<640 px`, medium `640–1023 px`, wide `≥1024 px`; layouts reflow rather than hiding required evidence. At 320 CSS px and 400% zoom, no essential content is lost. Tables may scroll horizontally with a labeled region and an equivalent readable row detail on compact screens.
- Follow WCAG 2.2 AA as a proposed target: keyboard-only access, meaningful focus order, visible focus, semantic landmarks/headings, programmatic names and states, error association, 4.5:1 normal-text and 3:1 large-text/non-text contrast where applicable. These are design requirements, not a compliance claim.
- Provide skip link, focus restoration when dialogs/drawers close, no keyboard traps, and reduced-motion behavior. Use `aria-live` sparingly for status changes, not entire re-rendered dashboards.
- Charts have a textual title/summary and a complete table alternative; tooltips are not the only source of information. Disclosures use native buttons with `aria-expanded` and an associated region. Screen reader access, color contrast, keyboard use and zoom must be verified with actual rendered components.

## Open decisions

Product and design must approve tokens, navigation, MVP placement of overview/insights and any chart data requirements. Architecture/security must resolve recommendation evaluation for Viewers, session/tenant switching, endpoint contracts and allowed customer data. Accessibility must validate real implementations; no design document alone establishes conformance.
