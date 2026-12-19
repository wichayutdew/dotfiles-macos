# Stage: publish

For batch results, configuration refreshes, bundles or previews, check the delivered artifact and recipient access using [operational deliverables](../references/operational-artifacts.md).

Reconcile the approved plan, current workspace/remote heads, review state and confirmed/unconfirmed actions. Use [Host CLI](../generic/host-cli.md). Reconcile ambiguous writes before retrying; external movement on an open review requires `refresh`, never overwriting contributor commits. Stop obsolete delivery to merged/closed entries and continue other authorized entries. If no remote action is authorized, return the verified local result immediately.

Confirm [verify](verify.md)'s scenario evidence still applies to the current source and environment. Before pushing or creating a review, map every in-scope criterion to passing real-entry-point proof and confirm reviewer-accessible copies or links exist. Run `python3 scripts/review_delivery.py check-evidence --input <evidence.json> --expected-revision <source-sha>`; inspect the criterion mapping and open the reviewer-visible links to confirm they show the same verified captures. Failed, waived, unexecuted or stale scenarios do not qualify for MR delivery: return `gaps` for fixable gaps or `blocked` for unavailable required prerequisites. Do not repeat unchanged valid runs. Local-only results may use local proof paths.

Serialize authorized `publication.repositories[]` writes, parent first for stacks. Bind cwd, fork source/target identities, branches and expected head; confirm each child target still equals its verified parent SHA. Never publish reference repositories or infer another repository's authority. Confirm the approved commit, then push without force: `git push --set-upstream origin <sourceBranch>`.

Prepare a single title and body following the [MR/PR format](../generic/review-format.md). Use the aggregate diff, current criteria and repository template, or render the fallback criteria table with `python3 scripts/review_delivery.py render-evidence --input <evidence.json> --by-criterion`. Preserve unrelated author content. When screenshots exist, use `scripts/review_delivery.py render-summary --input <summary.json>` to embed each image with alt text and an explanation alongside its criterion. Use a managed region only where the host template supports it.

For creation, use the [review delivery contract](../references/review-delivery.md) to prepare the payload and apply its authorized digest with a persistent journal. Use the confirmed review identity for metadata verification.

Verify both fields against the current native response using the metadata comparison in the MR/PR format above.

Immediately after each created or updated MR has its proof read back, run `act-mkt-mr-review` against that MR and exact source head. Use its read-only five-pillar findings as the author-side check; its separate approval gate applies only if publishing reviewer comments is requested. Fix blocking findings or missing-evidence requests through implement → verify → publish, update proof for the new head, then rerun review. Record the final advisory verdict and nonblocking notes in the task handoff. A review that cannot inspect the current MR and proof blocks ready handoff. This review does not approve or merge the MR.

Check the pushed source with `bash scripts/ci-wait.sh <kind> <host> <project> <sha> [--mr <iid>] --timeout 0`. Exit `0` confirms required CI; `1` returns job evidence to implementation; `2` continues via platform callback or bounded polling; `10` refreshes moved source. Keep source/synthetic SHAs and job links. Push/review creation alone is incomplete.

Checkpoint the [workspace handoff](../generic/task-workspace.md#work-to-comment-handoff) with reviews, source/target heads, delivery IDs, journal/context/ledger paths and scenario evidence. Preserve pending decisions and unconfirmed actions. Story handoffs retain only their scope; epic handoffs map every criterion to stories, reviews, dependency edges, proof and verified/pending/blocked launch checks, including dependencies without reviews. The user decides launch. Later review/comment runs reuse this record; retain resources until explicit cleanup.

`ready`: authorized delivery and reviewer-accessible current proof read back, title and description metadata check passed at the delivered source SHA, author-side review has no blocking finding or evidence request, and required CI passes; local-only contracts report local evidence.
`gaps`: failed CI/scenario or missing/stale required proof.
`refresh`: source/target movement invalidates delivery.
`done`: all remaining entries merged/closed; report actual completed/unconfirmed work.
`handoff`: CI runs or transient confirmation remains; resume the same commit/review.
`blocked`: unsafe identity/state, missing required prerequisite or unavailable evidence-sharing authority.
