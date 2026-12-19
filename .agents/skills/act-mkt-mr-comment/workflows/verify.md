# Stage: verify

Check local work against approved verdicts and the reviewer's supported intent. Validate the recorded workspace/repository bindings, dirty progress and roles under [task workspace](../generic/task-workspace.md). Exclude edits from launch checkouts, backing clones and read-only references. Reply/evidence-only standalone work requires pinned inspection/current host identity, not an editable worktree.

Reconcile every verdict/scoped change with the [plan](../generic/plan-template.md) and native reply contract. Each actionable hosted implement/decline needs one planned reply; already-addressed entries need current proof and no invented edit/reply.

Run approved checks in their repository cwd at relevant revisions/conditions, including dependent contract checks. Verify integrated fix groups, repository guidance, refactor callers and cited patterns. Reuse valid artifact/environment evidence; rerun checks invalidated by later edits or unresolved concerns. Mark results completed, pending, failed, unverified or waived with actual revision/environment.

Inspect added lines for prohibited source/test comments. Each evidence result must demonstrate the approved scenario on the candidate revision, including unchanged-source cases. For API changes, check applicable executable requests and response fixtures. For UI changes, exercise the browser flow. For file-producing changes inspect the actual download content and format; serialization tests alone do not prove saving. Record native-dialog limits and explicit waivers.

For a shared-code change, compare the final callers, fixtures, assertions and narrative to the plan’s validated inventory. If any changed, update it and run `python3 scripts/surface_inventory.py check --record <inventory.json>`. Carry a matching result forward by reference. Do not treat a green suite as an inventory. A Search-only diagram or test summary fails while other reachable callers remain unclassified.

## Pre-push evidence

For an authorized push, derive the required commands from changed modules, earlier failed CI and dependent contracts. For each executed command retain cwd, result, completion time, candidate HEAD, diff fingerprint and target revision. Include a target-merged tree when CI uses one. Capture the exercised tree with `python3 scripts/pre_push_evidence.py fingerprint --repo <candidate-repo>`.

If the final commit is still to be assembled in deliver, defer commands needed specifically for the pre-push gate to that commit. Record those commands as pending delivery checks. Keep the local behavior proof already obtained. Deliver runs missing checks on the final candidate and performs the live pre-push comparison immediately before pushing.

An edit or target-revision change invalidates the affected result. Delivery requires passing final-commit checks before pushing and source-matched CI afterward.

Do not require delivery's commit/push/CI/replies yet. Preserve local-only/no-commit restrictions and carry observed proof plus authorized destination to delivery.

`ready`: local verdicts and scenario evidence hold. Hand off the approved contract, candidate-bound test results and any commands deferred to the final commit. `gaps`: implementation/check failure with exact evidence. `refresh`: changed evidence/verdict/reply/source assumptions. `handoff`: running checks/transient read failure. `blocked`: unsafe workspace or unavailable required verification.

Checkpoint the verification ledger, current workspace state and no-action evidence against the approved plan.
