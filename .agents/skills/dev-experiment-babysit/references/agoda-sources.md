# Agoda evidence sources

These are discovery leads from an Activities Calculon investigation, not universal source contracts. Verify tool schemas, table availability, dimensions, filters, timezone, freshness, and metric configuration for the requested run. Keep case-specific IDs, thresholds, and results in the run artifact.

## Calculon

Known tool capabilities include `calculon_get_details`, `calculon_get_timeline`, `calculon_check_status`, `calculon_get_hypo_metrics`, `calculon_get_indicators`, and `calculon_get_impact_seg`. Resolve the experiment direction before interpreting status and use the exact requested run in every run-scoped call.

Inspect raw responses as well as processed summaries. In a prior response, the processed timeline claimed no runs and blank timestamps while raw milestones contained start/stop timestamps and run IDs. An impact-segment response synthesized a score and user count while the raw payload contained configuration/URLs rather than measured population results. Do not present wrapper defaults as observed zeros or counts. A `no_result` status and an empty allocation result indicate missing reporting, not measured zero allocation.

## Analytics SQL

Where available, use Query Intelligence knowledge search followed by the specific source/rule bundle and read-only query execution. Discover schemas before composing queries; use bounded partitions and result limits. Save exact executed SQL and error responses.

| Lead | Useful for / traps |
| --- | --- |
| `bi_dw.dim_experiment_runs` | Exact run, assignment unit, configured impact segment, traffic/ramp metadata and duration. Verify semantics of startdate, traffic_rate and timezone; do not infer A/B ratio from overall traffic percentage. |
| `prism.aggregated_allocations` | Cumulative run/date/segment/certification A/B counts. Choose a compatible snapshot; do not sum cumulative dates or overlapping segments. Empty rows are unavailable reporting. |
| `trafficdw.exp_allocation_agg`, `trafficdw.user_exp_runs_daily` | Potential raw allocation/assignment sources. Verify grain, clocks, identity and processing rules before establishing a spine. |
| `webanalytics.feanalytics` | Certified event analysis, with `datadate` partition and confirmed certification predicates. Keep event rows and distinct identity counts separate. |
| `messaging_exectime.webanalytics` | Raw message observation independent of certified reporting. Verify epoch units for `logtime`, actual message fields and available assignment context. Raw events are not certified users. |

Known consumer rule for `webanalytics.feanalytics`: run slot `runs_<run_id % 100>`; comma-delimited positive run ID means A and negative means B. Reconfirm this rule from the current knowledge bundle before use. Match delimiters, preserve unassigned and dual-sign ambiguity, and inspect switchers before distinct-user comparisons. Do not apply this convention to unrelated raw tables without a source contract.

For each stream, record observed latest event time, extraction time, timezone and any actual processing watermark. The maximum event timestamp is not proof of complete ingestion. Client send times can be skewed; do not use them as a server ingestion watermark without verification.

Repeated identical query output, including identical execution metadata, can be a cache hit. Check the tool's cache controls/metadata. When needed, issue a fresh diagnostic with server-side `NOW()` and the aggregate of interest, then verify the returned query time. This is a freshness probe, not a completeness guarantee; SQL engine and tool caches differ. Never claim a resubmitted cached result is newly ingested evidence.

## Production telemetry

Use the available metrics skill, such as `triage-whitefalcon-guide`, to discover metrics/tags and execute queries. WhiteFalcon has discovery and measurement APIs; a previously working PromQL-compatible endpoint was `https://whitefalcon.agoda.is/promql/api/v1/query_range`. Verify current connectivity and contracts. Follow the environment's documented headers/authentication, never infer or print credentials.

For the Activities Near me feature, useful discovery leads were:

```text
FE.ACTIVITIES.NEARME.LOCATION_SOURCE
FE.ACTIVITIES.NEARME.CLICK_TO_REDIRECT_DURATION
FE.ACTIVITIES.API.CITYUSERORIGIN.SUCCESS
FE.ACTIVITIES.API.CITYUSERORIGIN.NO_RESULTS
FE.ACTIVITIES.API.CITYUSERORIGIN.ERROR
FE.ACTIVITIES.GQL.SEARCH.STATUS
FE.ACTIVITIES.GQL.RTT
```

Example query shapes, only after confirming current metrics/tags:

```text
count(FE.ACTIVITIES.NEARME.LOCATION_SOURCE[5m]) by (source,permissionstate)
count(FE.ACTIVITIES.NEARME.CLICK_TO_REDIRECT_DURATION[5m]) by (source,outcome)
avg(FE.ACTIVITIES.NEARME.CLICK_TO_REDIRECT_DURATION[5m]) by (source,outcome)
count(FE.ACTIVITIES.GQL.SEARCH.STATUS{whitelabelid="1",isinternal="false"}[5m]) by (status,devicetype,iswebview,isbot)
quantile by (devicetype) (0.95, FE.ACTIVITIES.GQL.RTT{whitelabelid="1",operation="search"}[5m])
```

These filters describe Agoda external traffic, not an experiment cohort; `isinternal=false` does not exclude bots. Confirm whether absent labels are grouped as unknown or filtered out. Preserve the aggregate view when investigating classifications. A missing device tag on source telemetry does not inherit device labels from a separate API metric.

Inspect returned timestamp alignment: a backend can floor labels to buckets or return a bucket beyond requested bounds. Do not sum overlapping rolling windows; establish interval semantics first. Derive weighted mean from sums/counts, or compatible per-bucket means weighted by their counts; never average bucket percentiles into a run percentile.

Percentile queries can fail for metrics lacking configuration. Keep count/mean results if valid and state that p95 was unavailable. No returned ERROR/NO_RESULTS series is not a proven zero error rate or matched success denominator. Selection counts matching redirect counts do not establish that each selection redirected.

For Loki, follow `triage-grafana-logs` when available, including its required subagent isolation. Discover datasource and labels; previous Activities services used `activities-web` and `activity-search`. Query small windows with caps and inspect truncation. Range queries may work when instant aggregates fail; do not treat failed queries as clean health. Correlate error signatures with a pre-rollout window and assignment/exposure evidence before attributing them to an experiment.
