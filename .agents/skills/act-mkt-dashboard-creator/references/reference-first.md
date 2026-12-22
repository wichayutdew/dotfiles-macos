# Reference-first dashboard workflow

## Reuse the reviewed result

Choose a working team reference that matches the operator's task. A feature dashboard can follow eligibility, user action, destination and service calls. A pipeline dashboard can follow scheduled runs, terminal outcomes, output quality and dependency logs. Use the reference to understand controls, query conventions and how the operator investigates. Confirm the scope and order for the new dashboard. Establish datasource mappings, identifiers and thresholds from current evidence.

For an update to an accepted export, preserve panel IDs, order, variables, queries and layout outside the approved change. Diff against the supplied base and keep unrelated live edits. For a new dashboard, choose a working team reference for panels, plugin conventions and query readability, then adapt it to the requested workflow.

## Make the first review count

Use these steps for a new dashboard or material redesign. For a bounded edit to the accepted export, use its existing decisions and go straight to the affected checks in the [export guide](grafana-export.md#validate-the-result).

1. Read the task, user decisions and reference together. Build one coverage table with **section and operator question**, **component and platform**, **signal and source**, **evidence or gap**, and **alert disposition**. Ask only for unresolved decisions that affect what is shown or how it is interpreted.
2. Replay one representative on-call journey before export. For frontend activity, inspect the emitted page, element and action by platform. Distinguish exposure, click and candidate destination visit from confirmed completion. Use component-scoped Save events where available and label proxy taps. For client and server signals, verify actual request paths and exact caller/context pairs. Inspect single, multiple, All and unmapped selections where supported.
3. Build each server section around success rate and mean, P95 and P99 request latency. Put the service and metric in the panel title. Use approved legend statistics over plotted interval averages as the fallback when request percentiles are unavailable. Describe that population in the panel. For tracked and untracked metrics, label the attribution boundary and keep the streams separate. A tracked template filter cannot scope an untracked series.
4. Validate the exact exported targets. For partitioned warehouse queries, run the expanded default and maximum supported intervals, including a partition boundary when applicable. Verify partition pruning or use a bounded list of literal partitions when computed filters fail. Inspect returned legend labels and render each affected panel. Prefer names returned by the query when the saved alarm engine evaluates the untransformed series.
5. Present the approved structure, the path through the dashboard for one incident, and the remaining gaps together. Report query execution, imported rendering and alert provisioning separately. A dashboard export can explain an alert and link to rules while a companion artifact provisions it. Revalidate only the panels, selectors or rules affected by localized feedback.
