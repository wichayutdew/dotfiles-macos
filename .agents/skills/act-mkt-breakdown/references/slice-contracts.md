# Designing independently verifiable stories

Start with the decision or user journey in the current report. Map each requirement to an existing or proposed story and to the check that will prove it. Verify claimed completed work against the relevant revision or deployment. Carry unresolved decisions forward with their effect on scope. A design suggestion remains a proposal until accepted.

## Slice at a verifiable boundary

Each story identifies the owner, entry point, input fixture, action, observable result and evidence. One acceptance criterion has one pass/fail outcome. Split assertions that require different observers. Use a setup another engineer can reproduce, including the flag or data state when relevant. For a time limit, name both clock events, the bound and what happens when the starting event never occurs. If the expected behavior is unknown, record an open decision. Include failure, empty, retry or compatibility cases when the source or changed contract makes them consequential.

For each dependency, record the producer, versioned contract or artifact, consumer and integration check. Distinguish what blocks implementation, verification, merge, deployment and activation. Multiple clients can implement against an agreed contract independently. A cross-client regression check belongs at the epic when no one consumer can prove the whole journey.

## Example

A report asks for a completed export to appear in two client views within 30 seconds of completion being recorded. Use the same export in the joined check.

| Slice | Observable acceptance | Dependency or launch check |
| --- | --- | --- |
| Producer | After completion is recorded for a pending export, reading its status returns the completed state for that export. | The recorded timestamp anchors both client timing checks. Verify compatibility with already deployed readers. |
| First client | With the pending export open, record completion. The first view shows completion within 30 seconds of that timestamp. | Pin the producer contract and capture when the view first displays completion. |
| Second client | Repeat with the second view and record its first visible completion. | Depends on the producer for verification. It can proceed independently of the first client. |
| Epic | Observe both views for the same completed export against the bound. | Record any required producer deployment, supported client releases and flag state before activation. |

If completion never arrives, the 30-second clock has no start. Record the expected pending or timeout state from the report, or ask for that decision. A green producer test alone cannot demonstrate either client's deadline.
