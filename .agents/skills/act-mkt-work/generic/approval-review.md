# Conversation plan review

Save the latest complete plan as Markdown under `<root>/.artifacts/`, preserving user edits and every required template field. Record its absolute path, version or digest, approval purpose, current source head and exact actions being authorized. Keep detailed implementation tables, commands and machine-readable state in that supporting artifact.

## Make the decision actionable

Present the saved plan in the active conversation under `Overview`, `Step(s)` and `Test(s)` using the [plan template](plan-template.md). Include the Mermaid diagram or table and keep the bullets at the level needed to steer the work. Connect proposed E2E checks to observable acceptance criteria and identify the evidence to capture. Link any detailed execution record.

Alongside the plan, show the material decisions and the exact implementation, validation and publication actions being authorized. Identify the plan version and surface unresolved decisions or permissions before approval.

Use the host's native Plan mode when it is available and selected. In Codex, the user can enter it with `/plan` or the app's Plan mode control. A skill does not itself switch system-controlled modes. If the host exposes no mode-switch capability, continue read-only planning and present the same review in chat; no separate service is required. Host command permissions and plan-mode transitions do not count as approval of the plan.

Apply existing attributable human approval to the exact actions and unchanged scope it covers. When a decision is outstanding, present it once, record it against the plan version, and pause the affected actions. Scheduled continuations retain the pending decision. A relayed approval must identify the same plan, review/source and actions. Silence, a tool response or an approval for materially different work grants no authority.

On feedback, revise the same artifact and show the changed acceptance criteria, flow or actions; ask for approval of the current version. On explicit approval, retain the decision evidence and proceed with all authorized stages without routine reconfirmation. Revalidate current source and discussion state before edits or publication. Materially changed assumptions or actions return only the affected scope for review; unchanged valid approval remains usable.

## Approval purpose and next stage

Approval authorizes the scoped implementation, validation and publication actions explicitly listed in the work plan. Continue to workspace preparation or the recorded approved stage, then complete the authorized lifecycle. It does not authorize unrelated external changes, merging, releases or deployment.
