# Stage: publish

Reconcile the approved plan, current workspace/remote heads, review state and confirmed/unconfirmed actions. Use [Host CLI](../generic/host-cli.md). Reconcile ambiguous writes before retrying; external movement on an open review requires `refresh`, never overwriting contributor commits. Stop obsolete delivery to merged/closed entries and continue other authorized entries. Local-only/no-commit/no-publication contracts return verified local evidence without prohibited remote actions/uploads.

Confirm [verify](verify.md)'s scenario evidence still applies to the current source and environment. Before pushing or creating a review, map every in-scope criterion to passing real-entry-point proof and confirm reviewer-accessible copies or links exist. Run `python3 scripts/review_delivery.py check-evidence --input <evidence.json> --expected-revision <source-sha>`; inspect its criterion mapping against the approved plan and open the hosted proof links yourself. Failed, waived, unexecuted or stale scenarios do not qualify for MR delivery: return `gaps` for fixable gaps or `blocked` for unavailable required prerequisites. Do not repeat unchanged valid runs. Local-only results may use local proof paths.

Serialize authorized `publication.repositories[]` writes, parent first for stacks. Bind cwd, fork source/target identities, branches and expected head; confirm each child target still equals its verified parent SHA. Never publish reference repositories or infer another repository's authority. Validate the approved Conventional Commit title, then push without force: `git push --set-upstream origin <sourceBranch>`.

Use the [review delivery contract](../references/review-delivery.md): prepare/preview the payload, then apply authorized creation with the exact digest and persistent journal. The helper handles paginated fork-aware matching, revision guards and readback. Preserve unconfirmed publication state.

New descriptions use a verified repository/host template with its headings/prompts/order. Insert the rendered evidence table in its test/results section before creation, using a managed marker pair there if needed. If no template is verified, create with the rendered evidence table as the initial description. Never create a new MR with an empty or unverified test/results section.

For an existing review, render the current evidence summary into its `<!-- ai-only-start -->` / `<!-- ai-only-end -->` region, then reconcile the title and the full description with `scripts/review_metadata.py` before `ready` or `done`:

```bash
python3 scripts/review_delivery.py render-summary --input <summary.json> > <region.md>
bash scripts/update-managed-region.sh <gitlab|github> <host> <project> <iid> <region.md>
```

Replace the owned region with one current summary: the final behavior, the current validation, visible image proof, and only unresolved limitations. Drop superseded warnings, pending notes that a later result replaces, and chronological updates from that region. Link historical investigations instead of embedding them. Add a diagram only when `include_diagram` is set because it explains the changed flow more clearly than the summary. The region helper preserves text outside the markers, and it does not change the title. Reuse an existing marker pair; for the first pair, pass `--under-heading "<exact test/results heading>"` when available, otherwise append. The helper validates placement and readback. Keep real multiline bodies in files. Never approve, merge or close from this step. The metadata refresh below writes the title and the refreshed description, which is what clears a superseded summary that lives outside the markers. Verify image and evidence links and the final readback. Unshareable required proof stays local and blocks delivery.

Every implementation-changing delivery, including a follow-up fix or a requirement change, refreshes the MR title and description from the final aggregate implementation and the current acceptance criteria before `ready` or `done`. Do not keep the previous title. Build `metadata.json` with `priorDescription`, the final `scope` (`capability`, `behavior`, `acceptance`, `proof`, `superseded` phrases, and applicable `evidenceLinks`), and, for the check, `revision`, the desired `title` and `description`, `assessment` with both `title` and `description` set to true, `readback`, and `preserved` unrelated snippets.

```bash
python3 scripts/review_metadata.py refresh --input <metadata.json>
```

The refresh replaces stale agent-owned summaries wherever they occur: inside `<!-- ai-only-start -->` / `<!-- ai-only-end -->`, any `## Behavior`, `## Acceptance`, or `## Validation` summary, and any paragraph that still states a superseded contract or starts an `Update:` / `Progress:` log. It keeps unrelated author, template, and bot sections and applicable evidence links, and it does not append a progress log. Update the review title and that full description with the host CLI, then read both fields back at the delivered source SHA.

```bash
python3 scripts/review_metadata.py check --input <metadata.json> --expected-revision <source-sha>
```

The check fails when either field was not assessed, when either desired field differs from host readback, or when the recorded source SHA is not the delivered head. A repeat delivery with the same final metadata and matching readback is idempotent. A failed check blocks `ready` and `done`.

Immediately after each created or updated MR has its proof read back, run `act-mkt-mr-review` against that MR and exact source head. Use its read-only five-pillar findings as the author-side check; its separate approval gate applies only if publishing reviewer comments is requested. Fix blocking findings or missing-evidence requests through implement → verify → publish, update proof for the new head, then rerun review. Record the final advisory verdict and nonblocking notes in the task handoff. A review that cannot inspect the current MR and proof blocks ready handoff. This review does not approve or merge the MR.

Check the pushed source with `bash scripts/ci-wait.sh <kind> <host> <project> <sha> [--mr <iid>] --timeout 0`. Exit `0` confirms required CI; `1` returns job evidence to implementation; `2` continues via platform callback or bounded polling; `10` refreshes moved source. Keep source/synthetic SHAs and job links. Push/review creation alone is incomplete.

Checkpoint the [workspace handoff](../generic/task-workspace.md#work-to-comment-handoff) with reviews, source/target heads, delivery IDs, journal/context/ledger paths and scenario evidence. Preserve pending decisions and unconfirmed actions. Story handoffs retain only their scope; epic handoffs map every criterion to stories, reviews, dependency edges, proof and verified/pending/blocked launch checks, including dependencies without reviews. The user decides launch. Later review/comment runs reuse this record; retain resources until explicit cleanup.

`ready`: authorized delivery and reviewer-accessible current proof read back, title and description metadata check passed at the delivered source SHA, author-side review has no blocking finding or evidence request, and required CI passes; local-only contracts report local evidence.
`gaps`: failed CI/scenario or missing/stale required proof.
`refresh`: source/target movement invalidates delivery.
`done`: all remaining entries merged/closed; report actual completed/unconfirmed work.
`handoff`: CI runs or transient confirmation remains; resume the same commit/review.
`blocked`: unsafe identity/state, missing required prerequisite or unavailable evidence-sharing authority.
