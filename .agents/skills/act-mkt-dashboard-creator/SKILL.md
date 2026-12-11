---
name: act-mkt-dashboard-creator
description: Interview users, iteratively design feature-oriented Grafana dashboards and alert policies, and export importable dashboard JSON after design approval. Use when creating a dashboard from requirements or an investigation, including user-facing features and offline pipelines with SLI, SLO and SLA monitoring.
---

# Dashboard Creator

Turn the user's feature requirements and backing evidence into a Grafana dashboard they can import. Design for understanding the entire data flow, maintaining SLI/SLO/SLA commitments, diagnosing failures and identifying opportunities to improve those commitments.

Work through **Interview → Discover → Design → Refine → Export → Validate**. Keep requirements and design in Markdown until the user explicitly accepts the current design and asks to proceed. Do not generate a dashboard JSON draft, JSON preview or alert provisioning file before that acceptance. Read-only retrieval of existing JSON for evidence is allowed. Approval to create this skill is not approval of a future dashboard design.

## Interview

Establish these four questions in the user's language, using supplied answers rather than asking them again:

1. **What dashboard would you like to create?** Clarify its audience, operational decisions and desired outcome.
2. **What features should it include?** Identify user-facing components, platforms, offline jobs, dependencies and scope boundaries.
3. **What counts as healthy?** Ask for healthy and unhealthy examples, existing SLI/SLO/SLA definitions, objectives, deadlines and severity expectations. If unknown, propose candidates for review; do not present guesses as existing commitments.
4. **How many sections should it include, and how should they be grouped?** Organize sections by feature or user-facing component. Put shared information, such as common backend metrics, in a common section and link from consumers. If the user has no preferred count, suggest one with reasons and refine it together.

Ask for backing information: prior investigations/results, tickets, architecture/data-flow documents, existing dashboards/alerts, example incidents and relevant repositories. Accept URLs, paths or pasted content; do not require an investigation to exist. If sources are unavailable, record the gap and continue the interview/design using explicitly labelled assumptions.

Use short conversational rounds, normally two or three related questions at a time. Follow up only on gaps that affect scope, measurement, structure or delivery. Also establish the target Grafana instance/version, datasource access or exported examples, owner, and output location before export. Existing context may answer these. Never ask for credentials in chat.

## Discover and design

Read [the design contract](references/design-contract.md) and [telemetry discovery](references/telemetry-discovery.md) before proposing a dashboard. Complete that bounded read-only matrix first. Inspect the supplied evidence and available Grafana datasource, dashboard, query and alert tools. Reconcile historical investigations with current sources. Use existing authenticated connectors; when unavailable, use user-provided exports/schema and disclose verification limits. For repository evidence, inspect local code with `rg`; use the authenticated `glab` CLI for GitLab metadata.

```bash
python3 scripts/telemetry_discovery.py check --record <discovery.json>
```

Trace each included feature from trigger/input through processing and dependencies to its actual output or user outcome. Cover offline generation, online consumption and their connection where applicable. Map every required stage to a panel or an explicitly unresolved measurement gap. Identify shared sources before designing separate feature sections so the same backend call does not become several fictitious independent services.

Maintain one working `dashboard-design.md` in the chosen output directory with a revision, interview answers, evidence links, proposed structure, pending decisions and acceptance record. Use the contract's tables; detailed panel specifications may follow them. Preserve user edits. Use stable design IDs for sections, panels and requirements so changes and eventual JSON coverage can be checked.

The proposal must include:

- Dashboard purpose, included features, a data-flow diagram and measurable acceptance criteria.
- Global variables, defaults, allowed values, dependencies and panel applicability; examples include environment, UI component, platform and whitelabel ID when supported by the sources.
- Agreed section count/names, ordered child panels and the common dependency section where needed.
- For **every panel**: name; metric/log source and query; legends/statistics; alert setup or reason for no alert; numbered troubleshooting guidance; external investigation and mitigation links. Use `not applicable` or `unverified` with a reason instead of omitting a field.
- SLI definitions, SLO targets, SLA meaning, alert thresholds/windows, ownership/routing, and how historical trends or error-budget reporting support improvements.
- Defaults for time range, refresh, timezone, layout, units, thresholds, null/low-sample states and drilldowns; target schema/plugins and import prerequisites.
- Requirement-to-panel mapping, source readiness, unsupported measurements and the exact export contents.

## Refine until accepted

Present the design in the active conversation with its revision/path, section and panel tables, variable table, health/alert policy and material gaps. Invite corrections and ask whether the user is satisfied with that revision and wants the JSON generated. A generic request to create a dashboard begins the workflow; it does not waive design review. A factual answer, silence, tool success or approval of an older materially different design is not acceptance.

Apply feedback to the same design, increment the revision and show the consequential changes. Resolve conflicts with the user rather than silently dropping requirements or inventing sources. If a requested measurement is unavailable, propose a real alternative, an explicitly labelled coverage panel, or deferred scope; the user must accept the resulting requirement change before export. Do not report full coverage of the original requirements when any remain deferred.

Record the explicit human acceptance, accepted revision and scope in the design. Once accepted, proceed automatically through export and validation without asking again for routine formatting choices. If discovery or validation materially changes a source, health definition, layout scope or alert behavior, return the affected change for review before exporting a revised artifact. Keep existing approved exports identifiable; do not silently overwrite them with an unapproved design.

## Export and validate

After acceptance, read [the Grafana export guide](references/grafana-export.md) and [the on-call walkthrough](references/oncall-walkthrough.md). Generate a real `<dashboard-slug>.json` file for the agreed Grafana import path, matching every accepted requirement and retaining panel descriptions, troubleshooting and useful links. Verify datasource/plugin/schema compatibility; do not substitute a generic skeleton or unsupported query for an approved operational panel.

```bash
python3 scripts/dashboard_acceptance.py check --record <walkthrough.json>
```

Grafana dashboard JSON and alert resources may require different import/provisioning mechanisms. Establish that distinction during design. Export a companion alert file only when required by the accepted alert scope and supported by the target engine; explain exactly how it is applied. A colored panel threshold is not an enabled notification rule. Default newly authored rules to paused/disabled unless the user explicitly accepts an active-on-import configuration.

Perform the guide's JSON, coverage, query and rendering checks. Report what was actually checked and what remains unverified. Exporting files does not authorize importing/updating a live dashboard, enabling alerts, sending test notifications, provisioning contact points or committing/pushing files. Perform such actions only if separately requested.

Finish with clickable file paths, accepted revision, requirement coverage, validation results, datasource mappings/plugin requirements and concise import instructions. Clearly identify any accepted deferrals and separately provisioned alerts. The primary deliverable is the importable dashboard JSON; the reviewed design and validation notes support it.
