# Epic and stories draft

Use the epic and story bodies below for the approved tracker items. Keep source, destination, hierarchy and approval details in the proposal. Use audience-accessible references. Include essential decisions in the item when a source is unavailable to its readers.

Source report: <canonical report reference and version>
Creation destination: <tracker and workspace/team/project>
Hierarchy: <actual supported parent/child object types proposed for approval>

## Epic: <Outcome-oriented title>

### Overall feature flow
Give the outcome, scope and overall journey. Link the relevant Figma design if it explains the end-to-end flow, or show a short flow diagram. Use a numbered flow if the tracker cannot render the diagram.

### Acceptance criteria

| In-scope happy path or consequential outlier | Expected observable result | Covering story or cross-story E2E check |
| --- | --- | --- |
| <actor, condition and action> | <what the actor or system observes> | <story label or named journey check spanning stories> |

Include every in-scope happy path and selected outliers from the report. For a cross-story check, identify the contributing stories and where that check will run.

## S1: <One independently implementable and reviewable outcome>

### Repositories
- Name each repository to change. Add an entry point or contract when it helps locate the work.

### Scope / goal
- State the observable outcome and any prerequisite, using a stable draft label or confirmed tracker ID. Include the relevant RFC decision or accessible reference here or next to the change it informs.

### Things to do
- List concrete changes for the working slice. Carry through security, capacity, flag or experiment decisions assigned to this story.

### Acceptance criteria
- Give each E2E scenario a starting condition, an action through the UI, API, CLI or service, the expected observable result, and the evidence to capture.

Repeat these four sections once per story. Keep tracker metadata outside the story body.

## Questions and creation approval
State unresolved report/backlog/destination decisions. Once resolved, state: "Approving this proposal authorizes creating exactly the epic/stories above with the listed metadata and relationships in <tracker and workspace/team/project>." Use the real destination, then submit the complete document through [conversation approval](approval-review.md). No work items have been created yet.
