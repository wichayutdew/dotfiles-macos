# Stage: verify

Check local work against approved verdicts and the reviewer's supported intent. Validate the recorded workspace/repository bindings, dirty progress and roles under [task workspace](../generic/task-workspace.md). Exclude edits from launch checkouts, backing clones and read-only references. Reply/evidence-only standalone work requires pinned inspection/current host identity, not an editable worktree.

Reconcile every verdict/scoped change with the [plan](../generic/plan-template.md) and native reply contract. Each actionable hosted implement/decline needs one planned reply; already-addressed entries need current proof and no invented edit/reply.

Run approved checks in their repository cwd at relevant revisions/conditions, including dependent contract checks. Verify integrated fix groups, repository guidance, refactor callers and cited patterns. Reuse valid artifact/environment evidence; rerun checks invalidated by later edits or unresolved concerns. Mark results completed, pending, failed, unverified or waived with actual revision/environment.

Inspect added lines for prohibited source/test comments. Each evidence result must demonstrate the approved scenario on the candidate revision, including unchanged-source cases. For API changes, check applicable executable requests and response fixtures. For UI/save changes, exercise the browser flow and actual download content/format; serialization tests alone do not prove saving. Record native-dialog limits and explicit waivers.

For a shared-code change, rerun `python3 scripts/surface_inventory.py check --record <inventory.json>` from this skill's root against the current diff. Every discovered caller and fixture group still needs one row. Do not treat a green suite as an inventory. A Search-only diagram or test summary fails while other reachable callers remain unclassified.

## Pre-push evidence

After a code or test edit, record each required local command with its cwd, exit code, completion time, candidate HEAD, staged and unstaged diff fingerprint, and target revision. Derive the command set from the changed modules and failed CI jobs, and include dependent contract checks. When the pipeline tests a merged result, run the checks on that target-merged tree and set `merged_tree` true. Immediately before any later push, from this skill's root:

```bash
python3 scripts/pre_push_evidence.py fingerprint --repo <candidate-repo>
python3 scripts/pre_push_evidence.py check --evidence <evidence.json> --candidate <candidate.json>
```

Exit 1 blocks the push. A failed, pending, missing, or stale result is not a pass. An edit or target-revision change after a run invalidates that result and requires the affected checks again. A passing final tree permits a non-force push. Exact-head CI stays a separate gate after the push.

Do not require delivery's commit/push/CI/replies yet. Preserve local-only/no-commit restrictions and carry observed proof plus authorized destination to delivery.

`ready`: local verdicts/checks hold; retain context, scoped changes and pending contract. `gaps`: implementation/check failure with exact evidence. `refresh`: changed evidence/verdict/reply/source assumptions. `handoff`: running checks/transient read failure. `blocked`: unsafe workspace or unavailable required verification.

## Required response

# Completed

verification ledger, actual workspace state and full approved contract, including no-action evidence.

# Remaining

exact verification work, or None.
