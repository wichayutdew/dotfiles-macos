# Stage: publish

Reconcile the approved plan, current workspace/remote heads, review state and confirmed/unconfirmed actions. Use [Host CLI](../generic/host-cli.md). Reconcile ambiguous writes before retrying; external movement on an open review requires `refresh`, never overwriting contributor commits. Stop obsolete delivery to merged/closed entries and continue other authorized entries. Local-only/no-commit/no-publication contracts return verified local evidence without prohibited remote actions/uploads.

Confirm [verify](verify.md)'s scenario evidence still applies to the current source and environment. Carry unexecuted scenarios and reasons; failures/stale proof return `gaps`, unavailable required prerequisites `blocked`, and waivers remain limitations. Do not repeat unchanged valid runs.

Serialize authorized `publication.repositories[]` writes, parent first for stacks. Bind cwd, fork source/target identities, branches and expected head; confirm each child target still equals its verified parent SHA. Never publish reference repositories or infer another repository's authority. Validate the approved Conventional Commit title, then push without force: `git push --set-upstream origin <sourceBranch>`.

Use the [review delivery contract](../references/review-delivery.md): prepare/preview the payload, then apply authorized creation with the exact digest and persistent journal. The helper handles paginated fork-aware matching, revision guards and readback. Preserve an existing review's title and all unconfirmed state.

New descriptions use a verified repository/host template with its headings/prompts/order. If none is verified, create without description adjustment and use the returned body as the template. Never invent a replacement body.

For an existing review, change only its `<!-- ai-only-start -->` / `<!-- ai-only-end -->` region:

```bash
python3 scripts/review_delivery.py render-evidence --input <evidence.json> > <region.md>
bash scripts/update-managed-region.sh <gitlab|github> <host> <project> <iid> <region.md>
```

Preserve useful existing region content. Reuse an existing marker pair; for the first pair, pass `--under-heading "<exact test/results heading>"` when available, otherwise append. The helper validates placement and readback. Keep real multiline bodies in files. Never replace the whole description, approve, merge or close. The rendered `Scenario | Result` table must include observed outcomes, accessible proof, unexecuted reasons and applicable labeled A/B comparison; verify attachment access and final readback. Unshareable required proof stays local and blocks delivery.

Check the pushed source with `bash scripts/ci-wait.sh <kind> <host> <project> <sha> [--mr <iid>] --timeout 0`. Exit `0` confirms required CI; `1` returns job evidence to implementation; `2` continues via platform callback or bounded polling; `10` refreshes moved source. Keep source/synthetic SHAs and job links. Push/review creation alone is incomplete.

Checkpoint the [workspace handoff](../generic/task-workspace.md#work-to-comment-handoff) with reviews, source/target heads, delivery IDs, journal/context/ledger paths and scenario evidence. Preserve pending decisions and unconfirmed actions. Story handoffs retain only their scope; epic handoffs map every criterion to stories, reviews, dependency edges, proof and verified/pending/blocked launch checks, including dependencies without reviews. The user decides launch. Later review/comment runs reuse this record; retain resources until explicit cleanup.

`ready`: authorized delivery read back, current proof and required CI pass, or explicit waivers recorded; local-only contracts report local evidence.
`gaps`: failed CI/scenario or missing/stale required proof.
`refresh`: source/target movement invalidates delivery.
`done`: all remaining entries merged/closed; report actual completed/unconfirmed work.
`handoff`: CI runs or transient confirmation remains; resume the same commit/review.
`blocked`: unsafe identity/state, missing required prerequisite or unavailable evidence-sharing authority.
