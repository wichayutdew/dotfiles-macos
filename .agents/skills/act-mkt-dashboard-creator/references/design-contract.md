# Dashboard design contract

Use this contract to turn interview answers into a reviewable design. Choose the number of sections and panels from the user's feature scope; there is no fixed dashboard size or universal threshold set.

## Requirements and flow coverage

Record dashboard purpose/audience, features and exclusions, healthy/unhealthy examples, the complete requested section list, order, scope and operator capabilities, owner and evidence. Give each requirement an ID. Distinguish current facts, proposed choices and unverified assumptions with source links and verification dates.

| Requirement | Feature/component and stage | Healthy/unhealthy outcome | Planned panel IDs | Evidence/readiness | Acceptance check |
| --- | --- | --- | --- | --- | --- |

Show a Mermaid diagram or equivalent from trigger to final outcome, including intermediate storage, asynchronous boundaries and shared dependencies. Explain the observable meaning of each stage:

| Flow type | Coverage to consider where applicable |
| --- | --- |
| Offline generation | Expected schedule and due runs, including never-started runs; input volume/freshness; execution success/duration/retries/backlog; output completeness/quality; publication and downstream availability/freshness |
| User-facing feature | Eligible opportunity; request/shared data; rendering or viewability; interaction; navigation/action; correct completed user outcome; latency, errors and platform/version/rollout splits |
| Offline-to-online | Published artifact/version/watermark → serving store/cache → API response → observed user output; a successful job alone does not prove serving freshness |
| Common dependencies | Shared API/transport, storage/cache, queue and telemetry health; show the true scope and link affected features to the same source |

Represent unavailable stages as gaps with a proposed resolution. Do not turn no-rollout, ineligibility, valid no-result or no-scroll into failures. Do not mistake a raw event count for a joined funnel rate or HTTP success for a successful application/user outcome.

## Global variables and dashboard settings

Propose only useful dimensions supported by actual queries. Consider environment, UI component/feature, platform, whitelabel ID, region/DC, caller/context, app version, experiment variant, destination, traffic classification and time granularity. Avoid a dropdown for every possible label.

| Variable | User-facing label/type | Values/source and default | Multi/All semantics | Dependencies/refresh | Applicable panels and exceptions |
| --- | --- | --- | --- | --- | --- |

Specify how selections apply consistently to numerator and denominator, errors and latency. Document the mapping when sources use different label names/casing. Preserve unknown values as visible when they matter; do not silently discard them. Scope `All` to the intended population, define escaping for regex/SQL interpolation, and validate chained selectors and combinations with no data.

If a source cannot isolate a selected UI component, platform or whitelabel, label that panel as shared scope or unavailable for the selection. Do not fabricate a filter. Global variables affect all applicable panels, while exceptions must be visible. Alert evaluations have fixed or explicitly enumerated scopes independent of interactive dashboard selection.

Record proposed title/UID, folder, Grafana version/schema, required plugins, source UIDs or import-time mappings, time range, refresh, timezone, section order/collapse behavior, units, annotations and drilldowns. Keep credentials and secret URLs out of generated artifacts.

## Sections and complete panel specifications

| Section ID/name | Scope and exclusions | Questions and actions it supports | Child panel IDs in order | Flow stages and shared dependencies |
| --- | --- | --- | --- | --- |

For each panel, record all of the following. A compact inventory table may link to expanded per-panel details in the same design.

| Field | Required content |
| --- | --- |
| Identity | Stable panel ID, name, parent section, visualization type and operational question answered |
| Metric/log source | Datasource type/UID or approved import mapping; metric name, log selector or SQL tables; exact query or explicitly pending query contract; units and current evidence |
| Measurement | Numerator/denominator, eligibility/exclusions, deduplication/join keys, aggregation, window, sample floor and freshness/maturity requirements as applicable |
| Legends/statistics | Meaningful series names showing relevant dimensions and statistic; supported mean, maximum, P95/P99, count/rate or other summaries; distinguish query statistics from Grafana legend calculations |
| Variables | Applied filters, dependent values and clearly labelled shared-scope exceptions |
| Healthy/unhealthy | SLI, SLO target and period, SLA definition if one exists, warning/error limits and evidence/calibration status |
| Alert | Owning rule ID or explicit no-alert reason; full settings below; whether a shared rule already covers it |
| Troubleshooting | Concrete numbered diagnostic/mitigation/recovery steps tailored to the actual feature, source and failure boundary |
| External links | Verified existing dashboard/panel, scoped logs/traces, runbook, investigation, service/deployment/rollout or dependency links; explain what each helps establish |
| Readiness/checks | Verified vs proposed/unavailable source, query/sample evidence, edge cases and expected output |

A missing link or metric must be marked as missing during design, never filled with a plausible fabricated URL/name. Resolve required missing queries before final export or obtain acceptance of explicit deferred coverage. Use text/coverage panels only when the user accepts them as such.

Each monitored server should show success rate and mean, P95 and P99 request latency, or a visible coverage gap. Name the service and signal in each panel title and include the operation when it distinguishes multiple paths. If request percentiles are unavailable and the panel plots interval averages, show P95 and P99 in the Grafana table legend and state that they summarize the plotted averages over the selected range. Compute mean from the correct sum/count population. Quantiles require actual observations or a valid distribution; do not derive them from means, average P95s across series or apply `histogram_quantile` to a non-histogram. State whether a maximum is a raw event maximum or the maximum of aggregated buckets. No-data is not zero or success.

## Health and alert policy

Define SLI as the measured indicator, SLO as its target over a stated period, and SLA as the actual agreement or explicitly proposed internal operational limit. Do not invent a contractual SLA or silently equate an SLO target to a paging threshold. A diagnostic or engagement panel can be useful without alerting.

For each applicable alert, specify:

- Exact rule/query/expression, units, dimensions and fixed environment/population.
- Objective, warning/error thresholds and severity/priority; historical justification or proposed status.
- Measurement lookback, evaluation interval, pending duration, minimum samples, completion/ingestion allowance and recovery/hysteresis.
- Zero denominator, low volume, missing series, stale data, datasource errors, and whether a missing expected run/source is itself actionable.
- Owner, contact point/profile, escalation and response hours; grouping, duplicate suppression, repeat interval and maintenance behavior where supported.
- Dashboard/panel association, annotations, runbook and links; intended paused/disabled or active-on-import state and whether supported by the target alert engine.

Use available historical data appropriate to cadence, seasonality and rollout; up to 90 days can help when relevant and retained, but it is not a universal prerequisite. Record the actual range, volume, incidents and retention limits. Replay thresholds against healthy and known failing periods. Preserve user-specified commitments; suggest changes with evidence rather than silently replacing them with observed performance. Separate an aspirational objective from current attainment.

Low samples or delayed daily cohorts limit detection. Make that visible before accepting a real-time SLA. A no-hit alert needs a confirmed expected active population or scheduled run and fresh collection. For offline work include due-but-never-started runs, distinguish retry attempts from logical runs, and check the final output/serving watermark. Success count alone cannot prove completeness.

Provide reporting for SLO attainment, breaches, trends, error budget and improvement opportunities when the measurement supports them. Report which feature/dependency consumes the budget and why; avoid pooled rates or averages that conceal a failing slice. Keep historical reporting periods separate from alert lookbacks.

## Troubleshooting per panel and alert

Write actionable numbered steps using the panel's actual sources and failure modes:

1. Identify the affected feature/component, environment and dimensions, current breach and user/output impact.
2. Validate sample size, eligibility, freshness, schedule or event joins before interpreting the signal.
3. Follow the flow to locate the failing stage; name concrete queries, log fields, traces, data checks and relevant links.
4. Describe an established safe mitigation and its prerequisites; distinguish diagnosis from actions requiring the operator's normal authorization. Do not invent rollback flags, cache purges or resync commands.
5. Identify the responsible owner and escalation path with useful evidence to include.
6. Verify recovery at the original user/output boundary plus fresh healthy measurements; distinguish serving recovery from job completion.
7. State when to stop or reverse the mitigation, including worsening impact, invalid evidence or failure to recover.

Adapt this sequence to diagnostic panels without alerts. A generic “check logs” paragraph is insufficient; unsupported operational actions remain open questions.

## Review and acceptance record

Include a short readiness/decision table, requirement-to-panel coverage, exact export files and import mechanism. Show unsupported telemetry, proposed thresholds, scope exceptions and any companion alert provisioning before asking for acceptance.

Record revision, user acceptance evidence, accepted deferrals, and whether new alert configuration is paused/disabled or active on import. Acceptance must cover the current requirements and design. Preserve earlier revisions/exports or their digests so a later edit cannot silently inherit approval. Revisit only materially changed scope or behavior; ordinary formatting and validation fixes may proceed within the accepted design.
