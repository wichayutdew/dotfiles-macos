# Reference-first dashboard workflow

## Reuse the reviewed result

Use [Activities Cross-sell — Source to Outcome (ACTB-3031)](https://grafana.agodadev.io/d/act-mkt-ucs-flow/activities-cross-sell-e28094-source-to-outcome?orgId=1) as a worked example. The owner’s export was the accepted layout. The final local revision added two LLAMA Template Builder function panels with verified data while preserving existing panel definitions. The six added queries returned data in WhiteFalcon. Rendering of that local revision after import remained unverified.

The reference uses five on-call sections in order: Overall health, Reveal rate, Navigation, Client calls to server, and Server health. Its component selector drives source events and service attribution. Reuse those patterns when relevant. Confirm the section order and capabilities for each new dashboard. Use current source and deployment evidence to establish datasource IDs, placement mappings, campaign IDs and thresholds.

For an update to an accepted export, preserve panel IDs, order, variables, queries and layout outside the approved change. Diff against the supplied base and keep unrelated live edits. For a new dashboard, choose a working team reference for panels, plugin conventions and query readability, then adapt it to the requested workflow.

## Make the first review count

Use these steps for a new dashboard or material redesign. For a bounded edit to the accepted export, use its existing decisions and go straight to the affected checks in the [export guide](grafana-export.md#validate-the-result).

1. Read the task, user decisions and reference together. Build one coverage table with **section and operator question**, **component and platform**, **signal and source**, **evidence or gap**, and **alert disposition**. Ask only for unresolved decisions that affect what is shown or how it is interpreted.
2. Replay one representative on-call journey before export. For frontend activity, inspect the emitted page, element and action by platform. Distinguish exposure, click and candidate destination visit from confirmed completion. Use component-scoped Save events where available and label proxy taps. For client and server signals, verify actual request paths and exact caller/context pairs. Inspect single, multiple, All and unmapped selections where supported.
3. Build each server section around success rate and mean, P95 and P99 request latency. Put the service and metric in the panel title. Use approved legend statistics over plotted interval averages as the fallback when request percentiles are unavailable. Describe that population in the panel. For tracked and untracked metrics, label the attribution boundary and keep the streams separate. A tracked template filter cannot scope an untracked series.
4. Validate the exact exported targets. For partitioned warehouse queries, run the expanded default and maximum supported intervals, including a partition boundary when applicable. Verify partition pruning or use a bounded list of literal partitions when computed filters fail. For legends, inspect returned label values and, when possible, rendering. ACTB-3031 switched to campaign names returned by the query because a static rename check did not establish live legend rendering.
5. Present the approved structure, the path through the dashboard for one incident, and the remaining gaps together. Report query execution, imported rendering and alert provisioning separately. A dashboard export can explain an alert and link to rules while a companion artifact provisions it. Revalidate only the panels, selectors or rules affected by localized feedback.
