# Grafana export and validation

Use the current accepted design or the requested bounded edit to an accepted dashboard. Start from its latest export and preserve user edits.

## Establish the target format

Use the target Grafana version, installed plugins, existing compatible exports and current official documentation to choose the supported import format. Prefer a verified example from the destination instance. Classic dashboard JSON, schema v2 and HTTP API request envelopes are different formats; produce the one accepted by the user's chosen import path and label it correctly.

Official references to consult when needed:

- [Dashboard JSON model](https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/view-dashboard-json-model/)
- [Dashboard HTTP API and schema versions](https://grafana.com/docs/grafana/latest/developer-resources/api-reference/http-api/dashboard/)
- [Export alerting resources](https://grafana.com/docs/grafana/latest/alerting/set-up/provision-alerting-resources/export-alerting-resources/)
- [Alert file provisioning](https://grafana.com/docs/grafana/latest/alerting/set-up/provision-alerting-resources/file-provisioning/)

Check version-specific support instead of assuming the latest documentation matches the instance. Confirm any internal extensions (for example WhiteFalcon panel `alarm` objects or ag-dashboard configuration) against an actual supported export/schema. A field seen in one instance is not portable Grafana functionality.

## Dashboard artifact

Write `<dashboard-slug>.json` in the agreed output location. Use strict JSON with no Markdown fences, comments, unfinished query placeholders, credentials or unsupported values. For a new dashboard, use the target format's new-resource identity semantics: do not reuse a source dashboard's database ID or an unrelated UID. Use an approved unused stable UID or let Grafana assign one where the import path supports it. Preserve approved IDs during subsequent revisions of the same artifact.

Generate the agreed variables, sections/rows, panel layout, queries, expressions/transformations, legends, units, value mappings, thresholds, descriptions and links. Include numbered troubleshooting and useful investigation/mitigation links inside the panels or directly linked in-dashboard guides, so they remain accessible after import. Retain flow context and SLI definitions, relevant periods and measurement limitations in dashboard/panel descriptions or appropriate text panels as approved.

Use real datasource UIDs for a known destination or supported import inputs for a portable export. Document required selection/mapping and plugins. Import-time datasource inputs are allowed; unresolved metric names, tables or query logic are not a substitute for an operational dashboard. Export a coverage placeholder only if explicitly accepted as deferred scope and visibly labelled in the dashboard. Never claim the original measurement requirement is met by that placeholder.

## Maintainable panel queries

Keep the approved section order and scope. Within each section, use clear panel and target names and group related signals so the operator can trace the investigation. Use an existing team dashboard as a reference when the user supplies one.

For PromQL and native WhiteFalcon, keep each target focused on one signal or a named input to a calculation. Make the metric, filters, aggregation window and calculation easy to read in Grafana. For a rate, make the numerator, denominator and minimum sample gate easy to identify. Reuse a verified query result or a shared variable for repeated mapping or filtering logic when it keeps the dashboard easier to edit. Verify that each selection still resolves to the correct series. Keep meaningful formatting and explain any complexity required for correctness in the panel description.

When designing or changing queries, inspect the affected targets for repeated selectors, joins or calculations. Verify the final queries for single, multiple, All and unmapped selections where supported. Keep changes within the accepted scope.

## Alerts are a separate deliverable when the engine requires it

Determine during design whether the target uses Grafana-managed rules, datasource-managed rules or a verified internal panel-alert extension. Standard dashboard JSON does not by itself provision all Grafana-managed rules, contact points and notification policies. A panel color threshold only affects visualization.

When accepted requirements include alert configuration:

- Use the target engine's supported representation. Generate a companion `<dashboard-slug>.alerts.json` or other agreed provisioning format if needed; do not put invented rule fields into the dashboard JSON.
- Map alert rules to dashboard/panel identities where supported. Validate rule expressions and datasource references independently; interactive dashboard variables and browser-only transformations cannot be assumed to work in server-side rule evaluation.
- Use fixed selectors or explicit multi-dimensional series, independent of interactive dashboard state. Preserve the accepted per-slice sample/eligibility/freshness gates.
- Use the engine's actual paused/disabled mechanism for new rules unless the accepted design explicitly calls for active-on-import configuration. If the engine cannot safely encode the accepted state, return that limitation for review rather than silently producing active rules.
- Reference existing contact points/routing profiles only after verifying identity. Do not export secrets or overwrite a shared notification policy tree. Creating new routes/contact points is a separate external action, not an implicit part of a dashboard file.
- If the user requires a single dashboard JSON but their alert requirements need separate provisioning, resolve that conflict in design. Do not promise one-file alert activation or quietly omit required rules.

File generation is distinct from provisioning or activating alerts. State the exact import mechanism for each file, its prerequisites and resulting activation state. No live Grafana writes or test notifications occur unless the user separately authorizes them.

## Validate the result

Run `python3 scripts/export_diff.py FINAL [--base ACCEPTED]` on each saved JSON artifact. It parses the file, hashes its bytes and, given a base, lists added, removed or replaced JSON paths by key and array index. If `omitted` is positive, use `--all-paths` to inspect the remainder. An added or removed subtree is listed at its root.

For edits, follow changed fields into transformations, overrides, alerts and external consumers. Replay supported default, single, multi, All and unmapped selections for affected queries. Check linked rules with their fixed scope and route. Keep reused evidence at its original revision. Bind new runtime proof to the returned final digest.

For a new dashboard, check the accepted scope:

1. **Target structure.** Run the available target schema validator. Check panel and target IDs, row membership, layout bounds and datasource/plugin mappings. Successful JSON parsing establishes syntax only.
2. **Accepted-design coverage.** Compare every requirement, variable, section and panel against the accepted revision. Verify the approved section order and each section’s scope and operator capabilities. Check all six panel fields: name, source/query, legend/statistics, alert/no-alert decision, troubleshooting and external links. Check companion rules separately. Record intentional accepted deferrals.
3. **Query semantics.** Run bounded read-only queries where access exists. Verify population, numerator/denominator alignment, units, label case, counter vs event/sample semantics, aggregation, quantile support and actual source freshness. An empty result alone does not prove a query is valid or the feature is healthy. Use exported samples/known schema when live access is unavailable and label that limit.
4. **Variables.** Exercise default, single, multi, All, chained and no-match selections where supported; inspect rendered query interpolation. Verify whitelabel/platform/component isolation and visible shared-scope exceptions. Ensure an interactive selection cannot change alert scope.
5. **Health and alert evaluation.** Check healthy, warning, error, zero/low sample, missing/stale, datasource error and recovery cases using historical data or isolated replay. For offline jobs check due-but-never-started, failed retry, late publication and stale serving output. For user flows check valid ineligibility/no-result, failed completion and missing join events. Do not trigger a production incident to test configuration.
6. **Chart defaults and alert routing.** Check the approved axes, legends, saved filters and escalation behavior. For the [client on-call profile](oncall-walkthrough.md), verify connected lines, the 0–100 percent success axis, table legend reducers, saved All filters, direct legend alarms and P0/P1/P2 calls against platform settings. Its helper checks these when the record includes `charts`, `customerImpact` or `alarmReview`.
7. **Final export runtime.** Bind the renderer result to the export digest. Replay the final panel request, including default and representative selections, and for partitioned SQL check resolved boundaries and the configured maximum. Prefer a populated example with its exact filters and time window. Mark unavailable verification explicitly.
8. **Rendering/import compatibility.** Use an available offline renderer, supported dry-run validator or already-authorized isolated instance. Inspect section order, collapse behavior, legends, units, thresholds, guide readability and drilldown links. A live import is a write even if intended only as validation; obtain authorization if not already supplied. If no renderer/import environment exists, report static validation and live rendering as unverified rather than claiming successful import.

Fix defects within the accepted design and rerun the affected checks. A material scope/measurement/alert change returns to design review. If a required query/schema cannot be established, keep the output labelled incomplete and resolve the blocker or an explicit scope revision; do not call an invalid skeleton ready for import.

## Shared delivery check

Use this check for servers, features, scheduled jobs, debugging and diagnostics. Keep the profile-specific walkthroughs where they apply. Compare the export with the agreed sections, panels, controls, alarm/no-alarm decisions and accepted deferrals.

1. **Read back saved alarms.** Open the owning panel's Alarm tab for an inline alarm. Inspect the linked rule for separate provisioning. Compare the actual placement, engine, scope, series, trigger, activation, priority and route with the approved design. Verify the selected profile's ID and exact name against an existing configuration. Check matcher, comparator and threshold, count or duration, lookback, consecutive and missing-data behavior, and the saved escalation settings as applicable. Check that the impact, on-call action and links still describe the saved behavior. Verify raw evaluator series independently from browser-transformed legends. Carry over unchanged approved alarms when revising an existing dashboard. Record whether each rule was replayed in the evaluator separately from this configuration check.
2. **Render every affected panel.** Use Grafana MCP for the exact saved revision or provisioning preview. When unavailable or insufficient, inspect that revision in an authorized Grafana browser preview and use Query Inspector when needed. Select a known populated window where applicable. Inspect visible fields, units, legends and transformations and exercise changed selectors. Fix errors and rerender. Screenshots from an earlier revision, Explore queries and datasource-only replays do not verify the panel. Use an expected-empty case as an additional check when appropriate.
3. **Record the evidence.** Use a classic dashboard's panel ID or a v2 dashboard's element name. For revisions, compare to the accepted export. Shared selector, layout or time changes may affect otherwise unchanged panels. List any additional panels affected by companion rule, library, plugin or datasource changes. If no authorized render surface is available, record the reason per affected panel. Keep the dashboard's render status separate from query replay, alarm execution and notification delivery.

Run from the skill directory. Omit `--base` for a new dashboard.

```bash
python3 scripts/dashboard_acceptance.py check-delivery --record delivery.json --final dashboard.json --base accepted.json
```

Example delivery record for one changed diagnostic panel with no alarms:

```json
{
  "scope": {
    "decision": "Extend the existing dashboard with the agreed diagnostic table",
    "acceptance": "Link or reference to the user's accepted revision",
    "openChoices": []
  },
  "exportDigest": "<SHA-256 from export_diff.py>",
  "approvedAlarms": {},
  "savedAlarms": {},
  "renders": {
    "41": {
      "status": "verified",
      "surface": "grafana-browser",
      "exportDigest": "<same SHA-256>",
      "timeRange": {"from": "2026-12-19T04:00:00Z", "to": "2026-12-19T05:00:00Z"},
      "variables": {"env": "prod"},
      "evidence": "<panel link or inspected MCP image reference with observed result>",
      "panelError": false,
      "variableError": false
    }
  }
}
```

Use a stable alarm name as the key in both alarm objects. Each approved alarm supplies `panelId`, the owning `component`, `engine`, `placement` (`inline` or `companion`), `scope`, `trigger`, `state`, `route`, `profile` and `settings`. Use `{"id": 123, "name": "<exact profile name>"}` for a configured profile and `null` when no profile applies. Record the same fields from the saved rule, plus `source` (the panel or rule evidence), the final dashboard's `exportDigest`, and the `ruleDigest` for a companion rule.

For each component that uses a profile, record verified choices in `profilesByComponent`, keyed by the stored component identifier. Each value is a list of entries with `id`, `name` and `source` (an existing alarm or profile configuration that establishes ownership). Verify each alarm's profile against its own component's entries. Classic native panels also compare the approved component with the alarm's saved `componentName`.

Read both saved descriptions alongside the rule and the rendered series. Check that stated thresholds and units, count or duration, activation, scope, priority, route and panel links agree with what the operator sees. A changed legend, query, rule or panel reference invalidates the affected description review. If the saved rule differs from the approved intent, confirm that intent before changing the rule. If the saved rule reflects the approved intent, correct the stale description and reread the final revision.

In each `savedAlarms` entry, add `descriptionReview` with the exact `panelDescription` and `alarmDescription`, a `claims` object for the concrete settings stated in those descriptions, and a `mismatches` array. Use empty strings for absent descriptions and an empty claims object if they make no configuration claims. For companion rules or v2 panels, also include the saved rule's `alarmDescription` at the top of the evidence entry. Translate numeric claims into the rule's units. For example, `{"settings.conditions.0.checkerType.params.0": 3, "state": "disabled"}` records prose promising three samples and a disabled rule. Classic native claims are checked against the actual alarm export. Other claims are checked against the saved rule evidence. Inspect prose for scope and link issues that cannot be expressed as saved fields. The review passes with no unresolved mismatches.

For a classic native panel alarm, use `active` or `disabled` for `state`. In `settings` include `conditions` (the raw matcher, checker, comparator and evaluator thresholds), `lookBackPeriod`, `consecutive`, `missingDataAlert`, `tags`, `impactSummary` and `oncallAction`. Include other approved fields, such as team or channels, when they are part of the requested route. The checker compares these fields and the profile with the panel's actual `alarm` object. For companion rules, use the engine's settings and record the actual configured receiver or policy in `route`. Include changes to companion rules and external consumers in `affectedPanels` when the dashboard bytes alone do not identify them.

Use `{"status":"pending","reason":"<why the exact panel could not be rendered>"}` for unavailable renders. Exit 0 means the delivery record passed. Exit 1 means it records pending renders. Exit 2 means the export or evidence failed validation. The checker checks evidence coverage and saved configuration agreement. Inspect Grafana and replay rules separately to establish runtime behavior.

Use examples appropriate to the dashboard. For server health, inspect the actual latency and success series. For feature health, change the filter and check that unrelated traffic stays out. For scheduled jobs, verify gaps, distinct logical runs and retry handling. For debugging and diagnostics, verify that Grafana renders the typed fields and table rows after its transforms.

## Handoff

Deliver the dashboard JSON as a clickable file or downloadable attachment, not just a pasted code block. Include:

- Accepted design revision and requirement/panel coverage summary.
- Target Grafana version/schema, required plugins and datasource mapping instructions.
- The supported dashboard import steps and companion alert provisioning steps, if applicable; explain each file's activation state.
- What syntax/schema, query, filter, rendering and rule checks actually ran, with evidence and limits.
- Accepted deferred signals, proposed/unvalidated thresholds, and remaining actions needed before operating alerts.

Keep the reviewed Markdown design and short validation notes alongside the output for subsequent iterations. When feedback arrives, revise the design and regenerate only after acceptance of material changes. Dashboard or alert publication, notification tests, Git operations and deployment are outside export-only scope unless separately requested.
