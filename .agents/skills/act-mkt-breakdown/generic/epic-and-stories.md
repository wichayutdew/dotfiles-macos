# Epic and story content

Author [structured backlog JSON](../references/backlog-cli.md) and render its approval Markdown with `scripts/backlog.py render`. Keep source report/version, verified destination, hierarchy, selected metadata and relationship mapping in the proposal. Use accessible references; include essential decisions directly when readers cannot access a source.

## Epic

Give the outcome, scope and overall feature flow. Link relevant Figma design or use a short diagram/numbered journey. For each in-scope happy path and selected consequential outlier, specify the starting condition/action, observable result and covering stories. Cross-story checks name their contributing stories and execution location.

Include report-supported launch prerequisites as acceptance checks: observable condition, responsible story or external owner, and inspectable pre-launch proof. Examples are a deployed API, an available app release or a configured flag with its intended initial state. Do not manufacture a standard checklist unrelated to the report.

## Stories

Use stable `S1`, `S2`, … labels. Titles use `[repository/service]Short outcome` with at most ten outcome words; labels stay out of tracker titles. Multi-repository slices identify the primary owner in the prefix and all affected repositories in the body.

| Required section | Content judgment |
| --- | --- |
| Repositories | Every repository to change; entry points/contracts when helpful |
| Scope / goal | Observable outcome, real prerequisites and relevant RFC decisions |
| Things to do | Concrete changes for the working slice, including assigned security, capacity, flag or experiment decisions |
| Acceptance criteria | E2E starting condition, UI/API/CLI/service action, expected observable result and evidence to capture |

The CLI enforces four sections and renders them in this order. Acceptance criteria go to the verified dedicated field when supported, otherwise the fourth description section. Keep tracker metadata outside the story body.

## Dependencies and approval

Add each real `prerequisite blocks dependent` once, with its reason. Parent membership or convenient execution order does not imply a blocker. The helper rejects cycles and unknown endpoints; judge the direction against the report and native tracker semantics. Show an explicit supported fallback and its limitations when native links are unavailable.

Resolve outstanding content/destination questions, render the complete proposal, and follow [conversation approval](approval-review.md). Approval must cover the displayed content, metadata, provenance markers, hierarchy and relationships in the actual destination. Rendering and validation create no tracker items.
