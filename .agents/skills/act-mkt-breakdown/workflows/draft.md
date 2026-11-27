# 2. Draft the backlog

Use [the epic/story template](../generic/epic-and-stories.md), adapting the user's preferred format. Propose one epic for the coherent outcome, with independently understandable stories in dependency order. If the report spans unrelated outcomes, surface that split for user review rather than creating extra epics automatically.

Build the epic’s journey and acceptance-path table from the report. Use a relevant Figma design or a short diagram. For every happy path in scope and each selected consequential outlier, give the expected result and owning story or cross-story E2E check.

Split by outcomes that can be implemented, tested and reviewed individually once their named prerequisites hold. Keep changes across repositories together when they form the smallest working slice. Use stable labels for dependencies until tracker IDs exist.

Use exactly the four story sections in the template. Keep the outcome, repository names, prerequisites, concrete work and E2E proof understandable from the story and references its readers can access. Carry each relevant RFC decision into the slice that implements it, including access controls, sizing changes, flag defaults or experiment behavior. Flag an unresolved decision that prevents implementation in the affected story’s scope and the proposal’s open questions. Keep unrelated slices moving.

Cover implementation, rollout, monitoring, and risk mitigation when the report requires them; do not manufacture a standard set of chores for every feature. Keep story boundaries practical and avoid duplicates or stories that merely restate another story's acceptance criteria. Do not invent estimates, assignees, dates, priority, or commitments the user has not chosen.

Save the complete draft at `<workspace.root>/breakdown-draft.md` and update the breakdown fields of `.task-context.json`, preserving investigation state and any explicit canonical draft destination. Read the complete draft for report coverage, observable acceptance criteria, dependencies, and duplicates, then immediately continue to [review and refine](review.md). A completed draft is not the end of this workflow.
