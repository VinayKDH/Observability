# Personas and Jobs to Be Done

**Status:** Unvalidated product hypotheses; product-owner approval and customer research required. Personas may overlap in one person; segment, buyer, and role assignment are not assumed to be the same.

| Persona / segment | Goals and job to be done | Operational problems | MVP interaction and access hypothesis | Validation question |
| --- | --- | --- | --- | --- |
| AI application engineer / enterprise AI team | When an agent fails, trace the execution and identify the observed failing step so I can debug it. | Logs lack a shared execution identity; tool/model calls are hard to correlate. | Operator inspects executions and traces; no raw prompts or arguments in MVP. | What evidence is actually needed to diagnose failures without sensitive payloads? |
| AI platform engineer / platform engineering | When onboarding a team, register an agent and instrument it consistently so it can be monitored. | Frameworks emit different telemetry and ownership is unclear. | Admin registers agents, configures rates, and uses the published profile. | Which SDK versions, onboarding flows, and tenancy model are viable? |
| Reliability operator / AI operations | When reliability degrades, identify affected runs and review repeated failure evidence so I can prioritize investigation. | No single execution view; failures may arrive late or lack categories. | Operator filters failed runs, reviews trace evidence, and records recommendation review. | Which failure signals and response workflows are most useful? |
| Governance lead / AI governance | When reviewing agent operations, understand ownership and ensure evidence is available only to authorized users. | Unknown ownership and sensitive telemetry create control gaps. | Viewer reviews agent ownership and allowed evidence; governance controls beyond the MVP remain open. | Which access, retention, audit, and regulatory controls are mandatory? |
| AI product owner / AI product ownership | When choosing optimization work, compare reliability and estimated cost so I can prioritize investment. | Unattributed spend, incomplete usage and uncertain causes undermine decisions. | Viewer inspects cost completeness, analytics, and recommendation evidence. | What cost accuracy and decisions would make estimates actionable? |

All users share the need to distinguish unavailable or partial data from zero and to know when evidence is stale or incomplete. Validate these hypotheses through interviews and representative pilot tasks before treating them as established requirements.
