---
name: act-mkt-dashboard-creator
description: Design or revise feature and pipeline dashboards in Grafana. Turn requirements or an investigation into an accepted monitoring design, importable dashboard JSON and any agreed alert configuration.
---

# Dashboard Creator

## Edit an accepted dashboard

Run `python3 scripts/export_diff.py FINAL --base ACCEPTED` on the latest saved dashboard and each changed JSON rule file. Inspect the listed changes, including all omitted paths (`--all-paths`). A display edit needs a final render. For a selector, query, rule or label used by a matcher, trace its consumers and [replay affected behavior](references/grafana-export.md#validate-the-result). Reuse unaffected evidence. Take new populations, measurements or alert behavior through design review.

## Design new monitoring

For a new dashboard or a material redesign, inspect a [working reference](references/reference-first.md). Use the task and existing decisions to establish the audience, decision, feature scope, health criteria and investigation order. Ask only about unresolved choices. Trace a representative failure to the customer or served output. Probe the sources needed to establish eligibility, freshness and join coverage. Use the [five-family matrix and its checker](references/telemetry-discovery.md) for cross-source discovery.

Maintain one revisioned `dashboard-design.md` using the [design contract](references/design-contract.md). Map requirements to sections, panel IDs and observable checks. Specify queries, selectors, legends, troubleshooting and investigation links. Record agreed SLIs, SLOs or SLAs, alert disposition, owner and route.

For a paging proposal, [replay the rule](references/alert-replay.md) against a known incident and a comparable healthy window. Check which observations were available by the detection deadline. Mark thresholds provisional where history is unavailable.

Present the design, walkthrough, gaps, target instance, export files and import mechanism. Record acceptance of the current design and deferrals before generating its dashboard or alert files.

## Export and verify

Follow the [Grafana export guide](references/grafana-export.md) to write `<dashboard-slug>.json` for the target schema, plugins and datasources. When the agreed alerts need separate provisioning, export a companion file. New rules default to paused unless active-on-import was explicitly accepted. Live imports, rule activation, contact points, test notifications and Git publication require separate authorization.

Bind runtime proof to the saved export digest. Report query replay, rendering, deployed rules and notification delivery separately when in scope. Use the [profile-specific walkthrough and checker](references/oncall-walkthrough.md) for a client on-call dashboard or an A/B diagnostic table. Other dashboards use the accepted checks in the export guide.

Deliver linked files, accepted revision, coverage and deferrals, validation evidence, datasource/plugin mappings, import steps and alert activation state.
