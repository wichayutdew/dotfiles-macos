# Stage: verify

Independently verify the combined implementation against the approved request, criteria and feedback. Keep product code read-only; return code/fixture/test gaps to implementation.

Check every changed repository's identity, head and dirty baseline and confirm reference repositories remain pinned/unchanged. Each hunk must serve a criterion or necessary verification/refactor. Reconcile all tasks/workers and ownership, inspect shared interfaces/callers and reject added code comments. Run approved and otherwise required local checks, including combined-tree checks; serialize conflicting resources. Reuse evidence for unchanged code/environment and rerun invalidated checks. Do not impose blanket TDD, duplicate coverage or a new per-task gate.

For stacks, verify target ancestry and each feature's target-relative diff/checks, then the repository tips and combined journey at exact producer/consumer revisions. Story evidence stays scoped to that story and its blockers. Epic evidence covers every child, criterion and applicable launch prerequisite. Record deployment/release/flag/experiment state only from the relevant environment; code or CI readiness alone cannot establish it.

## Real-entry-point evidence

Exercise every changed behavior through its real entry point using [feature proof](../references/feature-proof.md): happy path and 1–2 relevant edge cases. Record revision including uncommitted changes, environment/setup, scenario/inputs, expected/actual outcome, status and sanitized evidence in `.artifacts/`. Use screenshots/recordings for visible behavior and request/response, command-output or data captures for nonvisual behavior. Compare with existing behavior using equivalent inputs when compatibility or regression is part of the claim. Tests/mocks/CI alone do not replace this run. Docs/config without a runnable feature use an observed workflow/example walkthrough with captured results.

- API changes: verify query/request variables, selected fields, DTOs and realistic fixtures; run applicable request collections. Missing/stale collections return to implementation.
- UI changes: exercise the flow with controlled dependencies, including relevant empty, cancellation, error and stale-result cases. Inspect actual downloaded/saved bytes, counts and format; state native-dialog/browser limits precisely.
- Experiments: force **and confirm** A/control and B/treatment under equivalent inputs/environment, capture labeled proof and compare the expected difference or parity. One variant or an unconfirmed flag is incomplete.

Assert behavior at its appropriate layer without test-only production counters/hidden state. Respect repository layout/commands and explicit reduced-scope waivers. A started command, written test, worker claim or ignored/unrun check is not a pass.

Carry current evidence to publication. Distinguish passed, failed, pending, unverified and waived checks and affected prerequisites. If the real entry point cannot run, state the missing prerequisite and available results, then block MR delivery until the required observation is possible. A waiver is a limitation, never passing proof. Infrastructure failures require actual evidence, not an assumption that they are unrelated.

Before accepting an implementation or test change, confirm the diff follows the standards discovered in the target repository for that kind of change, including production code, unit tests, integration tests, and functional tests. Confirm the applicable repository skills were read before the edits and that their requirements are still present. External API verification stays on the integration layer and mocked end-to-end behavior stays on the functional layer, using the existing fixtures and shared runners. A hard-coded scenario branch in a generic runner or a parallel harness returns to implementation. A change that does not follow those standards returns to implementation.

Publish owns post-push CI for the current source, including required downstream jobs and verified synthetic-merge provenance. Old-source success, skipped required/canceled/pending/unavailable jobs are not passes. Local-only/no-commit contracts need no push or CI.

`ready`: criteria and required local checks—including real-entry-point/A-B evidence—pass with captured proof; hand evidence to publish.
`gaps`: failed or missing/stale required checks; return to implement.
`handoff`: local checks run or a transient read prevents confirmation; retain exact work.
`blocked`: corrupt workspace or required verification cannot safely be obtained.
