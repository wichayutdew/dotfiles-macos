# <Feature or idea> RFC

## Summary and decision sought
State the feature outcome and the decision needed to build or launch it. Surface any security or capacity dependency that could change that decision.

## Background and current behavior
Trace the current journey through the affected services. For relevant traffic, latency, replicas and database usage, cite the observed baseline with units, deployment/region, measurement window or snapshot time, and source.

## Goals and non-goals
Identify intended users, surfaces, behavior and exclusions. Give observable correctness, security and performance targets where applicable.

## Feature flow and proposed design
Show the user or system journey, affected repositories and contracts. Trace the happy path and consequential failures, including what happens to ineligible or unauthorized requests. Identify trust boundaries, access checks and performance-sensitive operations. Link a supplied design or use a small flow diagram when helpful.

## Alternatives and tradeoffs
Compare the feasible designs and explain the choice of experiment, feature flag, both or neither. Tie an experiment to its testable hypothesis and success metric, and a flag to its rollout or rollback purpose. Compare capacity options when they affect the decision.

## Implementation plan
Summarize the main changes, dependencies, sequence and validation. For capacity decisions, use the [traffic evidence guide](traffic-evidence.md) and a compact table. Use one row per affected deployment and rollout phase. Cite measured inputs and label forecasts.

| Deployment / exposure | Baseline + incremental demand | Pods required / available | Database growth / usable space | Change and timing |
| --- | --- | --- | --- | --- |
| Initial exposure | Average and peak rates with windows | Required vs current replicas and autoscaler bounds | Retained writes and backfill vs space after reserve | Amount to add or measurement needed before launch |
| Full eligible rollout | Same units and eligible population at full exposure | Same comparison at full load | Same comparison at the retention horizon | Amount to add and latest safe expansion point |

- Forecast extra calls from eligible actions per window × exposure × calls per action. Account for applicable fan-out, retries, batching and cache hits once at the affected layer. Add the increment to the baseline for each deployment. Report average and peak RPS/RPM with explicit windows. Peak-minute RPM divided by 60 is average RPS during that minute. State when finer-grained peak measurements are unavailable.
- Estimate required pods by dividing forecast peak request rate by comparable sustainable per-pod throughput at the target latency, then round up. Include headroom and availability requirements once and compare with current replicas and autoscaler limits. If throughput is unknown, identify the load test or production measurement needed before committing to a pod count.
- Estimate incremental storage as retained new records × stored bytes per record including relevant indexes, plus any non-overlapping retained backfill bytes. State the retention and backfill periods. Compare with usable space after reserve and specify whether, when and by how much to expand. For a read-only path, explain whether it adds stored records and still account for database request load.

## Rollout and rollback plan
Give the environments, surfaces, markets or cohorts, exclusions and exposure at each phase. State experiment assignment and flag defaults when applicable. For each expansion, identify prerequisites, the trigger to pause or roll back, and the action that restores safe behavior.

## Monitoring plan
Connect each success metric and guardrail to a decision to expand, hold or roll back. Include relevant correctness or security failures, traffic, latency, saturation and storage growth. Identify existing signals and instrumentation to add.

## Potential risks
List material feature, security, performance and capacity failure modes with impact and mitigation. Refer to sizing or rollout decisions above where they already explain a mitigation.

## Open questions and evidence limits
Distinguish agreed decisions, assumptions, missing measurements and unresolved choices. Give the measurement or decision that would close each material gap. Briefly explain when a dimension has no impact.
