# Stage: deliver

Execute only the verified approved contract via [host CLI](../generic/host-cli.md). Reconcile actual state before each mutation: review/source identity and SHA, recorded editable paths/dirty baseline, existing actions/replies. Keep fork source push identity distinct from target review identity. Reply/evidence-only standalone delivery uses pinned inspection and current native identities without requiring a worktree. Never deliver edits from launch/backing/reference checkouts.

Reuse confirmed IDs. After timeouts, inspect remote state before retrying; an absent response does not prove failure. Preserve uncertain actions and stop writes when readback is unavailable/ambiguous. External source movement returns `refresh`. Closed/merged entries stop obsolete delivery and stale success replies; independent active entries continue. New feedback belongs in a new planning delta.

## Code delivery

Follow approved dependency order, retaining per-repository commit/push/CI results. Cross-repository claims wait for all prerequisites.

1. In the recorded editable cwd, stage exact authorized paths against the dirty baseline. Create the approved commit only if no compliant commit exists. Immediately before `git push`, run `python3 scripts/pre_push_evidence.py check --evidence <evidence.json> --candidate <candidate.json>` from this skill's root. Exit 1 returns to verify and blocks the push, including when another required command is still pending or the recorded tree is stale. On exit 0, non-force-push the existing source branch to its verified source origin when authorized and read back the SHA. Never sweep nested resources into broad staging. Never force-push from this gate.
2. Observe required checks with `bash scripts/ci-wait.sh <gitlab|github> <host> <project> <published-sha> [--mr <iid>] --timeout 0`, including downstream jobs. Associate merged-result pipelines with current source and retain both source/synthetic SHAs; older green pipelines are insufficient.
3. Running CI returns `handoff`; failed/missing required jobs return `gaps` with evidence. Fix and rerun local checks before repushing. Inaccessible required evidence blocks; waivers remain limitations, not green results.

Before publishing a shared-change description or diagram, `python3 scripts/surface_inventory.py check --record <inventory.json>` must pass from this skill's root. The description and diagram use that matrix. A single-endpoint narrative is rejected while other classified callers are omitted. Coverage notes stay explicit: reachable without a fixture is not verified call coverage.

## Title and description

When the delivery changes implementation, including a follow-up fix or a requirement change, refresh the MR title and description from the final aggregate diff and the current acceptance criteria before `ready` or `done`. Do not keep the previous title, and do not treat a description edit as optional. Build `metadata.json` with `priorDescription`, the final `scope`, and, for the check, `revision`, the desired `title` and `description`, `assessment` with both fields true, `readback`, and `preserved` unrelated snippets.

```bash
python3 scripts/review_metadata.py refresh --input <metadata.json>
```

The refresh replaces stale agent-owned summaries wherever they occur: inside `<!-- ai-only-start -->` / `<!-- ai-only-end -->`, any `## Behavior`, `## Acceptance`, or `## Validation` summary, and any paragraph that still states a superseded contract or starts an `Update:` / `Progress:` log. It keeps unrelated author, template, and bot sections and applicable evidence links, and it does not append a progress log. Update the review title and that full description with the host CLI, then read both fields back at the delivered source SHA.

```bash
python3 scripts/review_metadata.py check --input <metadata.json> --expected-revision <source-sha>
```

The check fails when either field was not assessed, when either desired field differs from host readback, or when the recorded source SHA is not the delivered head. A repeat delivery with the same final metadata and matching readback is idempotent. A failed check blocks `ready` and `done`. Evidence-only or reply-only delivery that does not change the diff does not rewrite the title.

## Evidence and replies

Reconcile approved uploads/current proof. When the scenario table changes, prepare the complete two-column `Scenario` / `Result` table preserving prior scenarios and accessible links, then run:

```bash
bash scripts/update-managed-region.sh <kind> <host> <project> <iid> <content.md> --dry-run
```

Apply the approved result without `--dry-run`; use `--under-heading <existing-test-heading>` for a new region there. The helper rejects ambiguous markers, preserves outside text and verifies readback. An unchanged scenario table does not skip the title and description refresh above. Confirm evidence access before claiming delivery.

Publish exact native-parent actions under [reply delivery](../generic/reply-delivery.md): `python3 scripts/publish_replies.py <actions.json> --apply --approved-sha256 <approved-digest>`. Preserve its journal and checkpoint confirmed IDs. Identity/parent/marker and uncertain-POST reconciliation belong to that helper; you remain responsible for truthful claims, prerequisite checks and approved wording. Changed reply type/claim returns `refresh`.

Evidence/reply/decline-only contracts do not stage, commit, push or wait for unrelated CI. Respect local-only/no-commit restrictions. Never force-push, resolve, approve or merge.

`ready`: every authorized action read back, matching pushed SHA/required CI or explicit waivers, title and description metadata check passed when the delivery changed implementation, and no unrelated staged changes. `gaps`: local mismatch or failed/missing required check. `refresh`: changed source/contract. `done`: no active delivery, reporting actual completed/unconfirmed/undelivered entries. `handoff`: running CI/transient failure/pending readback. `blocked`: unreconciled scope, identity, authority or remote state. Babysitting continues to monitor after ready/done.

## Required response

# Completed

updated canonical checkpoint, actual workspace state, per-review delivery IDs/readbacks or local-only result; re-review handoff with MR/current SHA, addressed actions, tested revision/proof and outstanding findings. Label unconfirmed/local-only evidence explicitly.

# Remaining

exact CI/actions/blocker, or None.
