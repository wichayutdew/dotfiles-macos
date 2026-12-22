# Epic and story content

Use the source report and version for every draft. Include essential decisions directly when a reader cannot open a source. For a tracker-backed draft, author [structured backlog JSON](../references/proposal-schema.md) with the verified destination, hierarchy, metadata and relationship mapping.

## Epic

Give the outcome, scope and overall feature flow. Link relevant Figma design or use a short diagram/numbered journey. For each in-scope happy path and selected consequential outlier, specify the starting condition/action, observable result and covering stories. Cross-story checks name their contributing stories and execution location.

Include report-supported launch prerequisites as acceptance checks: observable condition, responsible story or external owner, and inspectable pre-launch proof. Examples are a deployed API, an available app release or a configured flag with its intended initial state. Do not manufacture a standard checklist unrelated to the report.

## Stories

Use stable `S1`, `S2`, … labels. A Markdown draft needs each story’s outcome, owner, observable acceptance criteria and real blockers. For tracker-ready Jira drafts, use schema version 2. Title each story `[<service-name or service-slug>] <change>` with at most ten words after the prefix. Use the primary owning service for a multi-repository story and start the description with the Git URL of each affected repository, primary first.

```markdown
<repo Git URL>

# Problem(s) / Goal(s)
<Briefly describe the issue or capability to add.>

# Benefit(s)
<State the expected user or operational benefit.>

# Acceptance criteria(s)
- <Observable condition that defines success.>
```

Use the Acceptance criteria heading in the description when no dedicated field is mapped. When Jira has a verified dedicated field, show the criteria under that field in the proposal and publish them there once. Leave the goal and benefit in the description. Use short, observable pass/fail bullets and link technical context. A numbered flow or small diagram can replace a long explanation of dependent steps. Tracker metadata stays outside the story body.

For other tracker-ready drafts and already approved version 1 drafts, retain the [version 1 format](../references/proposal-schema.md).

## Dependencies and approval

Add each real `prerequisite blocks dependent` once, with its reason. Parent membership or convenient execution order does not imply a blocker. The helper rejects cycles and unknown endpoints; judge the direction against the report and native tracker semantics. Show an explicit supported fallback and its limitations when native links are unavailable.

Before tracker creation, resolve outstanding content/destination questions, render the complete proposal, and follow [conversation approval](approval-review.md). Approval must cover the displayed content, metadata, provenance markers, hierarchy and relationships in the actual destination. Rendering and validation create no tracker items.
