# Traffic evidence

Use this only when traffic/load/capacity is relevant. Reuse valid captured measurements; execute missing or stale queries within authorized read-only access. Otherwise carry the draft forward unchanged with traffic marked not applicable. Missing optional telemetry/rendering is a limitation; decision-critical unavailable evidence is a factual blocker.

## Choose and verify the source

- Use Grafana for existing backend traffic and the available query interface for consumer exposure. Discover current tool schemas. Choose sources for the claim, not by ritual: code establishes emitters; executed aggregates establish observed volume; neither proves future demand.
- Prefer exact consumers, routes and frontend elements. Keep proxy envelopes separate from component observations. Collect aggregates, never raw customer identifiers, wallet contents or sensitive payloads.
- Query drafts, failures and error images are not executed traffic proof. Preserve queries, original results, source revisions, windows, filters, warnings and access limitations under the [provenance contract](../references/calculation-inputs.md#provenance).

## Existing backend workload

1. Start from a relevant dashboard and inspect the actual datasource, panel queries, variables and instrumentation. Verify route, units, environment and region; include all relevant production deployments and separate mirror/test traffic where possible.
2. Execute bounded queries through the supported datasource API. Record any documented permitted fallback; do not bypass access controls or claim a different tool executed it. Prefer a recent complete window, typically 24 hours, with minute buckets when affordable.
3. Match semantics to instrumentation: cumulative counters need rate/increase; measurement histograms need the source's count/average/quantile semantics. Verify units from code/metadata rather than metric naming. Cardinality is not volume, and overlapping lookback counts cannot be summed as independent buckets.
4. Normalize captured aggregates using `python3 scripts/investigation-tools.py calculate <input.json>` and the [traffic contract](../references/calculation-inputs.md#traffic). The command enforces aligned non-overlapping buckets, unit conversion, full-window averages, missing-data policy and combined peaks. Keep raw requested/returned timestamps and lookback in the evidence. Missing measurements remain unknown.
5. Interpret the quantity precisely: route timers count executions, not unique users; an exception-success tag may differ from business success. Duration and cache hits do not establish read-after-write freshness.

### Graph proof

Generate links only from verified dashboard/panel/datasource identities, queries, windows and variable values; a display label such as `All` may differ from its serialized value. Inspect returned images: an error image remains a failed render even when the tool reports success.

Check read, render and write capabilities separately. Create a dashboard only with authorization and supported write access, then read it back. Otherwise preserve the limitation and label local charts/importable dashboards local/unpublished. Never invent links, successful renders or missing instrumentation.

## Consumer exposure

1. Trace the feature/tracker mapping and actual frontend emitter: element, action (`seen`, reveal, click, visit), platform, variant, gates and repetition. DOM component names and similarly named elements are not equivalent analytics identities.
2. Verify the current table/schema, partitions, timestamp, action/element, platform/variant and certification fields. Start with one completed partition and source-verified elements; inspect stored values before filtering. Variants may normalize, and native platforms may need an emitter-verified field to split a common `mobile` value.
3. Execute bounded warehouse aggregates for the correct exposure action. Exclude unrelated clicks/header/card events unless in the model. Verify brand/platform/certification filters and prevent joins from multiplying events. Preserve repeated exposures as such; do not relabel them unique users or deduplicated renders.
4. Aggregate into comparable time buckets. Use the calculator for total/average/combined peak; separate deployment/platform/variant rows as needed. On resource guards, keep the failure and narrow the query rather than retrying the same broad scan. Do not describe a partial interval as a complete longer window.
5. An empty query establishes only no matching rows for its source/window/filter. Check emitter action, deployment, gates and instrumentation; missing future-consumer telemetry is unknown demand, not zero users.

## Conditional forecasts and report proof

Keep observed backend requests, frontend exposures and modeled demand distinct. Verify eligible population, current allocation versus full rollout, effective calls per action, batching, caching, retries and refetch behavior before [capacity/storage calculations](../references/calculation-inputs.md#capacity). Fetch-before-visibility and repeated `seen` events can break a one-call-per-exposure assumption. Batch reads are not multiplied by card count; request-local deduplication does not cross independent consumers.

Compare backend and analytics windows/timezones explicitly. Separate averages may support scenarios without establishing a jointly observed peak or available capacity. Missing throughput, future consumers and downstream proxies remain named measurements/budgets/unknowns. Every recommendation still needs a magnitude and timing or the measurement that closes the gap.

Put an understandable result, units, filters, window, derivation and source/query reference beside each numeric claim. Retain complete aggregates and the calculator input/output with the draft, and use the [report evidence manifest](../references/calculation-inputs.md#report-check) to check required provenance fields. A detached artifact or screenshot alone is insufficient. Verify graph/publication status and distinguish measured, derived, modeled, unavailable and failed results.

Return the complete reconciled draft with applicability, proof, assumptions and gaps. Continue to validation when ready; retain complete partial evidence on handoff, and report an exact factual blocker when required access/evidence is unavailable. Never replace the draft with a tool-activity summary.
