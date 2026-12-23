# Product Success Metrics

**Status:** Proposed hypotheses and targets; product-owner approval required. No baseline, pilot result, instrumentation implementation, or measured outcome exists. All rates below are calculated separately for each eligible tenant and then reported as the median across eligible tenants unless stated otherwise; show sample sizes and do not report a rate when its denominator is zero. Count unique IDs rather than event deliveries. Use UTC calendar periods and exclude internal test tenants by an explicit maintained list.

| Metric and purpose | Definition and source | Proposed target and window | Limitations / owner |
| --- | --- | --- | --- |
| Agent activation | Registered agents with at least one valid completed execution within 7 days of registration / agents registered in the cohort; registry and ingestion records. Include only agents whose full 7-day window has elapsed. | At least 80% per monthly registration cohort in a pilot. | Does not establish ongoing use; product owner. |
| Investigation success | In a moderated pilot, completed tasks where a participant identifies the fixture's known failed span / assigned investigation tasks. Record task outcome and participant; use a fixed test fixture and facilitator rubric. | At least 80% over the pilot, pooled across participants; at least 10 tasks before interpreting. | Synthetic tasks are not production outcomes; research lead. |
| Time to identify failed step | Elapsed time from task assignment to participant identifying the correct known failed span in successful moderated investigation tasks. | Median at most 5 minutes per pilot, pooled; at least 10 successful tasks before interpreting. | Excludes unsuccessful tasks; always report success rate and failures alongside it; research lead. |
| Cost coverage | Observed model steps with complete usage and an applicable rate / all observed model steps in completed runs; telemetry and rate-card records. | At least 90% per tenant per calendar month. | Cannot detect uninstrumented model calls and is not invoice accuracy; platform owner. |
| Evidence-linked findings | Active repeated-failure findings with the rule, count, window, and at least three resolvable execution links / active findings; finding and trace records. | 100% per tenant per calendar month, evaluated at month-end. | Measures evidence completeness, not correctness or user value; product owner. |
| Recommendation review | Active findings marked reviewed during the calendar month / distinct findings active at any time during that month; finding audit and lifecycle records. | At least 50% per tenant per calendar month in a pilot. | Reviewed does not mean accepted or effective; product owner. |
| Weekly active tenant | Tenants with at least one human viewing an execution, trace, cost summary, or finding in a UTC week / pilot tenants provisioned before that week. | At least 60% weekly during a pilot; report pooled percentage across tenants rather than median. | Requires privacy-reviewed usage events; pilot owner. |
| Cross-tenant access failures | Count of successful unauthorized cross-tenant reads or writes detected in scheduled isolation tests; test execution records. | Zero per release candidate; report attempted cases and test date. | Test outcome, not proof of absence of vulnerabilities; security owner. |

## Measurement plan and guardrails

- Define privacy-reviewed events and tenant/user identifiers with security and analytics owners before collecting product usage; avoid prompts, responses, secrets, and raw tool arguments in measurement events.
- Assign actual owners, pilot participants, cohort size, duration, and baseline during pilot planning. Targets are initial hypotheses, not commitments or claims of performance.
- Report numerator, denominator, date range, data freshness, excluded tenants, missingness, and sample size next to each metric. Investigate low data coverage before interpreting results.
- Actual optimization savings, invoice accuracy, and incident reduction are not claimed: attribution and validation methods must be defined before introducing such metrics.
