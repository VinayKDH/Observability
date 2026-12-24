# Reusable Component Library

**Status:** Initial presentation-only foundation implemented in `frontend/`. Architecture and LLD approval were reported by the user, who explicitly waived the implementation gate only for isolated UI primitives. Product workflows and the remaining [implementation blockers](../architecture/LLD.md#8-decisions-and-blockers) remain outside this exception. The UX specifications and future components below are not independently approved.

## Foundation components

| Component | Purpose / inputs | Interaction and accessibility | Key cases for future verification |
| --- | --- | --- | --- |
| `AppShell` | Navigation, tenant label, page content and session slot; supplied authorized navigation items. | Landmarks, skip link, responsive drawer with labeled button and restored focus. | Keyboard navigation, tenant switch, 320 px/zoom, no unauthorized route assumption. |
| `PageHeader` | Title, optional description, breadcrumb and actions. | One logical page heading; actions remain reachable in reflow. | Long labels, keyboard order, narrow width. |
| `Button` / `Link` | Native semantic action/navigation with primary, secondary and quiet styles; label and disabled/busy states. | Focus visible; button never masquerades as link; busy state announced; no color-only state. | Keyboard, disabled behavior, contrast, long labels. |
| `Card` / `Section` | Present related content with optional heading. | Heading hierarchy is supplied by caller; no spurious interaction semantics. | Nested sections, reflow, empty content. |
| `StatusBadge` | Explicit text plus optional icon for success, error, unknown, partial, incomplete or unavailable. | Text conveys meaning independent of color; accessible name matches display. | Every state and contrast on its actual background. |
| `DataState` | Loading, empty, unavailable, error or permission-denied title and safe detail. | Appropriate `status`/`alert` usage; retry only when safe; no raw exception. | Missing vs empty vs zero; focus and screen-reader announcements. |
| `MetricCard` | Label, formatted value or missing state, unit, optional freshness and explanatory text. | No inferred zero or trend; accessible complete textual label. | Zero, unknown, partial, long units and UTC. |
| `DataTable` | Headings, typed rows and explicit empty/loading/error content. | Semantic table; links/buttons remain native; labeled overflow region on narrow screens. | Screen-reader headers, focus order, zoom and no silent truncation. |
| `Disclosure` | Label, open state and associated content. | Native button with `aria-expanded` and `aria-controls`; no fake tree keyboard interaction. | Keyboard toggle, nested focus, collapsed content. |
| `TimeWindow` / `Freshness` | UTC interval and latest represented ingestion timestamp or unavailable. | Explicit timezone; accessible labels; `[start, end)` semantics conveyed where relevant. | No selected range, invalid interval, unavailable freshness. |
| `ChartFrame` | Labeled chart slot, units, window, completeness and visible data table alternative. | Recharts may render visualization only when real/clearly labeled demo data exists; keyboard access to the data must not depend on hover. | Empty, incomplete, single point, table parity, contrast and reduced motion. |
| `TraceTree` | Authorized span hierarchy, unknown/incomplete markers and timestamps. | Nested lists + disclosure; preserve full accessible identifiers. | Missing parent, nested expansion, no raw disallowed content. |
| `RecommendationCard` | Rule, category, count, window, every evidence link, exact action and review state. | Review action role-gated in UI but always rechecked by backend; Viewer evaluation unresolved. | All links, no inferred cause, requalification, review denied, text wrapping. |

Implemented: `Button`, `Card`, `StatusBadge`, `DataState`, `MetricCard`, `Disclosure`, and `ChartFrame` in `frontend/components/shared/`. The chart uses Recharts, requires caller-provided points and context, labels demo input, supplies an accessible table, and shows unavailable values without substituting zero. The foundation page contains no operational or demo data. The remaining components and all requested product screens are design-only.

Components are presentation-only. No data fetching, mock counters, synthetic dates, hardcoded tenants or route authorization is embedded in primitives. Parent screens own data and explicit empty/loading/error semantics.

## Future implementation and verification

1. Retain the narrow exception for presentation primitives only; resolve the implementation gate before adding product workflows or other application features.
2. The generic chart accepts data supplied by its caller; integration of a product chart requires an approved data source and semantics. Keep demo fixtures isolated and clearly labeled, never substituted for failed or missing real requests.
3. Run `npm run test`, `npm run typecheck`, and `npm run build` in `frontend/`. Further verify contrast, keyboard interaction, representative screen-reader behavior and zoom on rendered components; do not report compliance without evidence.

The component tests and build validate the foundation only; they do not establish end-to-end product behavior or accessibility certification.
