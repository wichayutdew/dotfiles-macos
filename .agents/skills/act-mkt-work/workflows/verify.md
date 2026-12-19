# Stage: verify

Independently verify the combined implementation against the approved request, criteria and feedback. Keep product code read-only; return code/fixture/test gaps to implementation.

Check every changed repository's identity, head and dirty baseline and confirm reference repositories remain pinned/unchanged. Each hunk must serve a criterion or necessary verification/refactor. Reconcile all tasks/workers and ownership, inspect shared interfaces/callers and reject added code comments. Match the recorded check results to the combined tree, inputs, environment and dependency revisions. For reused proof, open the capture and compare its immutable artifact version or digest with the observed run. A replaced, inaccessible or differently scoped capture reopens that criterion, even at the same SHA. Run missing or invalidated checks, including shared-contract checks, and serialize conflicting resources. Do not impose blanket TDD, duplicate coverage or a new per-task gate.

For stacks, verify target ancestry and each feature's target-relative diff/checks, then the repository tips and combined journey at exact producer/consumer revisions. Story evidence stays scoped to that story and its blockers. Epic evidence covers every child, criterion and applicable launch prerequisite. Record deployment/release/flag/experiment state only from the relevant environment; code or CI readiness alone cannot establish it.

## Real-entry-point evidence

Exercise every changed behavior through its real entry point using [feature proof](../references/feature-proof.md): happy path and 1–2 relevant edge cases. Record revision including uncommitted changes, environment/setup, scenario/inputs, expected/actual outcome, status and sanitized evidence in `.artifacts/`. Use screenshots/recordings for visible behavior and request/response, command-output or data captures for nonvisual behavior. Compare with existing behavior using equivalent inputs when compatibility or regression is part of the claim. Tests/mocks/CI alone do not replace this run. Docs/config without a runnable feature use an observed workflow/example walkthrough with captured results.

- API changes: verify query/request variables, selected fields, DTOs and realistic fixtures; run applicable request collections. Missing/stale collections return to implementation.
- UI changes: exercise the flow with controlled dependencies, including relevant empty, cancellation, error and stale-result cases. For file-producing flows, inspect the saved bytes, counts and format and state any browser limits.
- For an active experiment, confirm each effective branch at the consuming layer under matched inputs. When retiring the experiment, verify the approved winning behavior at each former consumer with the gate absent.

For shared, asynchronous or instrumented flows, [trace one journey across its consumers](../references/feature-proof.md#verify-one-journey-across-its-consumers). For configuration, jobs or shared artifacts, [verify the operation and its delivered output](../references/operational-artifacts.md).

Assert behavior at its appropriate layer without test-only production counters/hidden state. Respect repository layout/commands and explicit reduced-scope waivers. A started command, written test, worker claim or ignored/unrun check is not a pass.

Carry current evidence to publication. Distinguish passed, failed, pending, unverified and waived checks and affected prerequisites. If the real entry point cannot run, state the missing prerequisite and available results, then block MR delivery until the required observation is possible. A waiver is a limitation, never passing proof. Infrastructure failures require actual evidence, not an assumption that they are unrelated.

Complete intake’s standards record against the actual diff, sibling pattern and checks. For implementation or test changes, run `python3 scripts/repo_standards.py check --record <record.json>` here, when the pre-MR evidence exists.

Publish owns post-push CI for the current source, including required downstream jobs and verified synthetic-merge provenance. Old-source success, skipped required/canceled/pending/unavailable jobs are not passes. Local-only/no-commit contracts need no push or CI.

`done`: the local-only contract is fulfilled. Return the scoped changes, observed results, limitations and checkpoint here.
`ready`: the verified changes have authorized publication actions. Carry current evidence to publish.
`gaps`: failed or missing/stale required checks; return to implement.
`handoff`: local checks run or a transient read prevents confirmation; retain exact work.
`blocked`: corrupt workspace or required verification cannot safely be obtained.
