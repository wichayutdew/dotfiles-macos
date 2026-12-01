# Stage: deliver

Execute only the verified approved contract via [host CLI](../generic/host-cli.md). Reconcile actual state before each mutation: review/source identity and SHA, recorded editable paths/dirty baseline, existing actions/replies. Keep fork source push identity distinct from target review identity. Reply/evidence-only standalone delivery uses pinned inspection and current native identities without requiring a worktree. Never deliver edits from launch/backing/reference checkouts.

Reuse confirmed IDs. After timeouts, inspect remote state before retrying; an absent response does not prove failure. Preserve uncertain actions and stop writes when readback is unavailable/ambiguous. External source movement returns `refresh`. Closed/merged entries stop obsolete delivery and stale success replies; independent active entries continue. New feedback belongs in a new planning delta.

## Code delivery

Follow approved dependency order, retaining per-repository commit/push/CI results. Cross-repository claims wait for all prerequisites.

1. In the recorded editable cwd, stage exact authorized paths against the dirty baseline. Create the approved commit only if no compliant commit exists. Non-force-push the existing source branch to its verified source origin when authorized; read back SHA. Never sweep nested resources into broad staging.
2. Observe required checks with `bash scripts/ci-wait.sh <gitlab|github> <host> <project> <published-sha> [--mr <iid>] --timeout 0`, including downstream jobs. Associate merged-result pipelines with current source and retain both source/synthetic SHAs; older green pipelines are insufficient.
3. Running CI returns `handoff`; failed/missing required jobs return `gaps` with evidence. Fix and rerun local checks before repushing. Inaccessible required evidence blocks; waivers remain limitations, not green results.

## Evidence and replies

Reconcile approved uploads/current proof. For a description change, prepare the complete two-column `Scenario` / `Result` table preserving prior scenarios and accessible links, then run:

```bash
bash scripts/update-managed-region.sh <kind> <host> <project> <iid> <content.md> --dry-run
```

Apply the approved result without `--dry-run`; use `--under-heading <existing-test-heading>` for a new region there. The helper rejects ambiguous markers, preserves outside text and verifies readback. Confirm evidence access before claiming delivery.

Publish exact native-parent actions under [reply delivery](../generic/reply-delivery.md): `python3 scripts/publish_replies.py <actions.json> --apply --approved-sha256 <approved-digest>`. Preserve its journal and checkpoint confirmed IDs. Identity/parent/marker and uncertain-POST reconciliation belong to that helper; you remain responsible for truthful claims, prerequisite checks and approved wording. Changed reply type/claim returns `refresh`.

Evidence/reply/decline-only contracts do not stage, commit, push or wait for unrelated CI. Respect local-only/no-commit restrictions. Never force-push, resolve, approve or merge.

`ready`: every authorized action read back, matching pushed SHA/required CI or explicit waivers, and no unrelated staged changes. `gaps`: local mismatch or failed/missing required check. `refresh`: changed source/contract. `done`: no active delivery, reporting actual completed/unconfirmed/undelivered entries. `handoff`: running CI/transient failure/pending readback. `blocked`: unreconciled scope, identity, authority or remote state. Babysitting continues to monitor after ready/done.

## Required response

# Completed

updated canonical checkpoint, actual workspace state, per-review delivery IDs/readbacks or local-only result; re-review handoff with MR/current SHA, addressed actions, tested revision/proof and outstanding findings. Label unconfirmed/local-only evidence explicitly.

# Remaining

exact CI/actions/blocker, or None.
