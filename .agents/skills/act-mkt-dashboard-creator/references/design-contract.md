# Dashboard design contract

Use this contract for new monitoring and material design changes. For a revision, update the affected requirements and reuse the accepted decisions. A bounded correction to an accepted export goes directly to [verification](grafana-export.md#validate-the-result). Choose the number of sections and panels from the user's feature scope.

## Requirements and flow coverage

Record dashboard purpose/audience, features and exclusions, healthy/unhealthy examples, the complete requested section list, order, scope and operator capabilities, owner and evidence. Give each requirement an ID. Distinguish current facts, proposed choices and unverified assumptions with source links and verification dates.

When a reference has several plausible panels or the user could be asking for either a bounded edit or a new dashboard, identify the candidates and ask which scope they want. Apply the same rule to unresolved population, alarm placement, trigger and deliverable choices. Keep unaffected discovery moving. Capture the user's decision and the applicable accepted scope before building affected panels.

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

Draw success rate and latency as connected lines. A success-rate panel uses percent units with bounds 0–100 and a table legend containing Min and Mean. A latency panel uses a table legend containing Mean, P95 and P99. When those percentiles summarize plotted interval averages, the panel states that population and does not treat them as request-tail alerts. Measured mean, P95 and P99 use separate charts when that split is requested and supported.

Keep alarms on the approved investigation panels and match each rendered legend once. Do not add a duplicate alarm panel or an aggregate helper series unless the design explicitly approves it. Save placement/component, platform and DC monitoring filters as All. Temporary investigation filters stay separate from those saved defaults.

Route a confirmed customer-facing broken journey, such as failed navigation after a click, a customer-visible error or an app crash, to P0 with calls at any hour, and only after the evidence shows failed journeys or eligible demand on a fresh stream. Route a success-rate drop affecting some users to P1 with calls during office hours only. Route a mean, P95 or P99 latency SLA/SLO breach to P2 with a notification and no call. Compare the exported call behavior with the platform escalation setting for that priority. A matching priority label with the wrong call behavior fails review. P0 paging on a datasource that is unsuitable for critical alerting fails, and the rule stays pending until an eligible real-time or synthetic signal verifies the intended render, arrival, or durable outcome.

The handoff records query replay, legend replay, alarm-engine execution, deployed configuration and notification delivery as separate results.

For an alertable frontend behavior, record a producer-to-panel row: event and action, page and placement, source and destination platform, environment, sample evidence, metric and labels, owner, and rollout status. Reuse a suitable WhiteFalcon metric. Map an existing unmapped event only after a source sample, a stream mapping, and a tested output, without adding a duplicate producer event. When the event is missing, change the owning producer and show that it fires on the intended action or render before mapping it. Keep source and landing platform independently queryable for arrivals. Leave the alert disabled until deployment, a live series, freshness, expected volume, and evaluation are verified.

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

Write each alarm in operator terms before export. Name the owning panel, engine, inline or companion placement, counted unit and trigger, scope, intended activation state, priority and route, impact and on-call action. Record the approved alert profile ID and exact name when the engine uses profiles. Specify the saved matcher, comparator, threshold, count or duration, lookback, missing-data handling and escalation settings as applicable. State what resets a streak and how missing, pending and duplicate observations affect it. For example, four failed verifications per partner and three failed scheduled cleanup runs count different logical units. A bucket or retry count changes the trigger and requires agreement. A diagnostic dashboard can explicitly have no alarms.

Select the alert profile per alarm. Identify the monitored operation and the team that can act on its failure, then verify the equivalent component's profile ID, name and stored identifier in the target Grafana instance. MSE Spark job alarms use `activity-mse-job`. Activity Search, Soybean Activities and Activity Marketing alarms use their respective `activity-search`, `soybean-activities` and `activity-marketing` profiles. A shared dashboard can contain several owners, and a client call and server handler can have different owners. If one panel mixes independently owned signals, agree separate rules or panels so each owner receives the intended alarm. If ownership or routing is unclear, ask before configuring it.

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
