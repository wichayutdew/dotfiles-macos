# Replaying an outcome alert

Use this when a dashboard claims to detect an outcome by a deadline. Retrieve the proposed rule's query, dimensions, lookback, reducer, comparison, evaluation cadence, pending period and no-data settings. A panel and its alert can use different filters. Replay the rule as its evaluator would see it and inspect the actual exported panel separately.

## Build the cohort

Start from the authoritative eligible unit, such as a request or logical job. Fix the time zone and interval boundaries. Join outcomes to those keys with the same eligibility filters, a documented outcome horizon and a source cut-off. Reduce retries and duplicate deliveries by key under the product's actual terminal-state rules. Count successes, confirmed failures and unmatched units separately. Inspect ambiguous and orphaned events before treating totals as reconciled.

For each evaluation, restrict inputs to records available at that time. Event time selects a cohort. Ingestion time or a verified watermark determines which observations were knowable. If arrival history is unavailable, document what today's backfill establishes and instrument or shadow the next comparable window to establish detection time.

## Worked example

A file-export service wants a page within five minutes of a cohort closing. These illustrative cohorts contain jobs due in the same five-minute interval on comparable days. The request store supplies eligibility. The status feed supplies terminal outcomes. Counts below are per distinct job after matching on job ID.

| At the final cut-off | Eligible jobs | Raw terminal events | Distinct successes | Confirmed failures | No observed terminal state |
| --- | ---: | ---: | ---: | ---: | ---: |
| Known incident | 20 | 19 | 12 | 4 | 4 |
| Healthy comparison | 20 | 21 | 20 | 0 | 0 |

The incident feed repeated three events for already counted jobs. Its matched outcomes cover 16/20 jobs, or 80%. The confirmed failure fraction across all eligible jobs is 4/20, or 20%. The remaining four jobs could raise the true failure fraction to 40% if all failed. The 4/16 figure answers a different question about jobs with recorded outcomes. On the healthy day one event was repeated. Empty eligibility makes the outcome rate undefined. A fresh request count with no fresh outcomes calls for a telemetry check.

Assume an illustrative rule evaluates every minute for a fixed cohort and first fires at three confirmed failures among at least ten eligible jobs. The incident cohort closes at 10:05. All four failure records arrive at 10:12. The rule can first fire at 10:12 with no pending period, seven minutes after close. The five-minute commitment expires at 10:10. Replaying the final, backfilled table at 10:05 would conceal that miss. A rolling rule that has already dropped the incident interval could miss it entirely. Under those settings the healthy cohort would produce zero pages. For a real replay, retain the evaluated timeline and count false pages, missed incidents and time to recovery where observable.

## Verify the operational decision

- For late evidence, show the freshness watermark and join coverage alongside the outcome signal. Confirm a timely independent source or obtain agreement to revise the detection objective. A delayed feed can still support retrospective reporting.
- For confirmed impact, follow an affected key from trigger to terminal state, identify the first failing dependency, and link its owner and runbook. For missing observations, trace collection and ingestion with a known-good key. Verify recovery with a new mature cohort and restored coverage.
- Re-run the exported query with saved defaults and representative selections. Check cohort counts and displayed units in the rendered panel. Check the separately provisioned rule's fixed scope, timing and route where access permits. Record the final export revision or digest, the queries and results used, and whether notification delivery was observed. Material changes to the query or alert settings invalidate the affected replay.
