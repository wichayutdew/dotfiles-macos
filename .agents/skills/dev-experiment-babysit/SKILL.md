---
name: dev-experiment-babysit
description: Use when asked to monitor or recheck a live Calculon experiment run, investigate rollout errors or analytics anomalies, or assess run quality and readiness for an A/B decision. Experiment creation and implementation use separate workflows.
---

# Experiment Run Babysitter

Assess one exact run. Keep **production health, data quality, design quality, and decision readiness** separate.

Requires run configuration and relevant analytics/telemetry access. Use configured read-only tools or supplied exports; complete available checks and name missing coverage. Companion skills are optional: use available source tools when they are absent.

Works from a local terminal or hosted agent. For CodeMaster-specific tool discovery and watch registration, read [Using with CodeMaster](references/using-with-codemaster.md) only on that host.

## 1. Establish context

- Resolve the requested experiment/run; load its previous checkpoint. Never substitute the latest run.
- Record UTC check time, run timeline/timezone, audience, allocation ratio/unit, exposure, hypothesis, primary metric, guardrails, and impact predicates.
- Reuse authorized scope and watch preferences. Complete the initial check while clarifying any missing watch duration/destination.
- Read [source guidance](references/agoda-sources.md) for queries; verify current schemas before use.

## 2. Assess

Start with run status, official results, source freshness, and service telemetry together. Investigate anomalies with bounded queries.

| Check | Required evidence |
| --- | --- |
| Design | Coherent hypothesis, audience/trigger, metric contract, sample/duration plan, and decision rule. Use the [quality checklist](references/assessment.md). |
| Freshness | Extraction time, event cutoff, processing watermark/SLA and cache status where available. Missing reporting is unavailable evidence; pre-rollout data cannot assess treatment. |
| Production | Failures/attempts and latency in complete pre-rollout and recent windows; inspect feature paths and broad guardrails. Split anomalies by surface, bot/nonbot/unknown and error signature. |
| Analytics | Assignment/exposure, raw-event coverage, certification, required fields, duplicates, switchers, identity joins, impact qualification and funnel continuity. Retain unmatched allocations. |
| Results | Mature comparable A/B counts, denominators, effects/intervals and guardrails. Follow the configured sequential or fixed-horizon method; avoid repeated uncorrected significance tests. |

- Population mismatch: use `dev-reconcile-experiment-populations`. See [Vasu’s CXP example](references/examples.md#1-cxp-balanced-allocation-unequal-certification).
- Attribution: use `dev-skeptical-flow-rca`. Timing alone does not establish causality.
- Logs: follow `triage-grafana-logs`, including its subagent requirement, when available.
- Investigate persistent gaps beyond a verified SLA. Record failed queries, sparse samples and unknown exposure.

## 3. Save and recheck

Use the workspace's durable artifact convention, otherwise `~/.sdd/experiment-watches/<experiment-id>/<run-id>/`. Keep credentials out and minimize identifiers.

Save:

- Run/configuration, source links, exposure and timeline/timezones.
- Executed queries/parameters, results/errors, extraction times and source cutoffs.
- Cohort identities/predicates, baseline and complete windows, counts/denominators/units.
- Four assessment statuses, open questions, last reported state and next discriminating check.
- Watch cadence/horizon, registration ID/expiry and authorized destination if armed.

Append timestamped snapshots. Re-query freshness and relevant telemetry. Report **new-window and cumulative values separately**; backfilled cumulative totals cannot be subtracted to infer new activity. Flag changed definitions before comparing.

## 4. Continue only with a verified watch

- For an ongoing request, discover an available scheduler/event mechanism that can resume this task. Reuse matching live registrations. A local snapshot or manual recheck needs no scheduler.
- Verify registration ID, next wake/expiry and saved context. Otherwise report **unattended monitoring not armed**; still complete manual rechecks. Avoid detached polling loops.
- On wakes, report meaningful changes; suppress duplicates using the host's silence mechanism. Always answer direct requests.
- End at the authorized deadline, explicit stop or confirmed run termination; cancel only this watch. Obtain an extension for further unattended checks.
- Monitoring permits read-only assessment. Changing allocation, stopping runs, deploying or messaging others needs authorization; honor authorization already given.

## 5. Report

Lead with the conclusion and UTC check time. Include material counts/denominators, freshness, scope, uncertainty, source/artifact links and the next check. State watch status when introducing or changing it.

Use bounded conclusions: “no regression observed in these windows,” “analytics immature,” or “investigate this guardrail.” Sparse successes, absent error series and intervals crossing zero cannot establish safety, complete tracking or equivalence.

See the [worked-example index](references/examples.md) for population gaps, delayed analytics, error spikes, cross-funnel leakage, attribution defects and segment-mix reversals.
