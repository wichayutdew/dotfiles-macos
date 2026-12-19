# Stage: deliver

Execute only the verified approved contract via [host CLI](../generic/host-cli.md). Reconcile actual state before each mutation: review/source identity and SHA, recorded editable paths/dirty baseline, existing actions/replies. Keep fork source push identity distinct from target review identity. Reply/evidence-only standalone delivery uses pinned inspection and current native identities without requiring a worktree. Never deliver edits from launch/backing/reference checkouts.

Reuse confirmed IDs. After timeouts, inspect remote state before retrying; an absent response does not prove failure. Preserve uncertain actions and stop writes when readback is unavailable/ambiguous. External source movement returns `refresh`. Closed/merged entries stop obsolete delivery and stale success replies; independent active entries continue. New feedback belongs in a new planning delta.

For an approved reply-only action, go directly to **Evidence and replies**. Before posting, [confirm its supporting proof](../generic/feedback-lifecycle.md#reuse-a-prior-observation) still describes the published revision. For a local-only result, return the verified evidence and remaining limitations.

## Code delivery

Follow approved dependency order, retaining per-repository commit/push/CI results. Cross-repository claims wait for all prerequisites.

1. In the recorded editable cwd, stage exact authorized paths against the dirty baseline. Create the approved commit only if no compliant commit exists. On the resulting candidate, run any required command without a passing result bound to that HEAD, diff fingerprint, target and merge condition. If any required check fails or remains pending, hold the push. Immediately before `git push`, run `python3 scripts/pre_push_evidence.py check --evidence <evidence.json> --candidate <candidate.json>` from this skill's root. Exit 1 returns to verify and blocks the push, including when another required command is still pending or the recorded tree is stale. On exit 0, non-force-push the existing source branch to its verified source origin when authorized and read back the SHA. Never sweep nested resources into broad staging. Never force-push from this gate.
2. Observe required checks with `bash scripts/ci-wait.sh <gitlab|github> <host> <project> <published-sha> [--mr <iid>] --timeout 0`, including downstream jobs. Associate merged-result pipelines with current source and retain both source/synthetic SHAs; older green pipelines are insufficient.
3. Running CI returns `handoff`; failed/missing required jobs return `gaps` with evidence. Fix and rerun local checks before repushing. Inaccessible required evidence blocks; waivers remain limitations, not green results.

For a shared-change description or diagram, use the verified inventory. Re-run `python3 scripts/surface_inventory.py check --record <inventory.json>` only if the tree, caller evidence or proposed narrative invalidates that result. A single-endpoint narrative is rejected while other classified callers are omitted. Coverage notes stay explicit: reachable without a fixture is not verified call coverage.

## Title and description

For an implementation change or an authorized metadata edit, draft the exact `title` and `description` using the [MR/PR format](../generic/review-format.md). For implementation changes, use the final aggregate diff and current acceptance criteria. Reconcile any old agent-owned summary or evidence with the latest behavior and preserve unrelated content.

Verify both fields against the current native response using the metadata comparison in the MR/PR format above.

## Evidence and replies

Reconcile approved uploads and current proof. For evidence-only changes, update the designated section using the existing repository template or the fallback acceptance criteria table. If the table lives inside the managed region, prepare its full replacement, preserving still-applicable evidence, and preview with `bash scripts/update-managed-region.sh <kind> <host> <project> <iid> <content.md> --dry-run`. Apply only the approved change and verify access and readback. Evidence-only and reply-only deliveries keep the title unless a title edit was authorized.

Publish exact native-parent actions under [reply delivery](../generic/reply-delivery.md): `python3 scripts/publish_replies.py <actions.json> --apply --approved-sha256 <approved-digest>`. Preserve its journal and checkpoint confirmed IDs. Identity/parent/marker and uncertain-POST reconciliation belong to that helper; you remain responsible for truthful claims, prerequisite checks and approved wording. Changed reply type/claim returns `refresh`.

Evidence/reply/decline-only contracts do not stage, commit, push or wait for unrelated CI. Respect local-only/no-commit restrictions. Never force-push, resolve, approve or merge.

`ready`: every authorized action read back, matching pushed SHA/required CI or explicit waivers, title and description metadata check passed when the delivery changed implementation, and no unrelated staged changes. `gaps`: local mismatch or failed/missing required check. `refresh`: changed source/contract. `done`: no active delivery, reporting actual completed/unconfirmed/undelivered entries. `handoff`: running CI/transient failure/pending readback. `blocked`: unreconciled scope, identity, authority or remote state. Babysitting continues to monitor after ready/done.

Hand off the MR/current SHA, addressed actions, delivery receipts, tested revision/proof and outstanding findings. Identify local-only or unconfirmed results.
