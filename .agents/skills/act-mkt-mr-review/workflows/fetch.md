# Stage: fetch

Read-only host intake for one review. Use the invoking request and [host CLI](../generic/host-cli.md):

```bash
bash scripts/fetch-mr.sh <url> <review-artifacts>/fetch
bash scripts/repo-sync.sh <index.cloneUrl> <review-sources> <index.headSha> --mr <iid>
```

Use `--pr <n>` for GitHub. Follow [local code access](../generic/local-code-access.md); code comes from the local clone, not remote search. `cloneUrl` targets native review refs; preserve the separate fork source identity. Record clone `{dir, sha}` and base SHA (GitHub: `git merge-base <baseBranchSha> <headSha>`).

The bundle/index preserves complete native metadata, diff, discussion and paginated checks with revision/digest validation. Read the full title, description, associated requirements and discussion results; retrieve linked evidence and record inaccessible attachments. Preserve source wording, IDs, order, authors, timestamps and URLs. Do not call a separate tracker. CI is one observation, never a gate.

Return source evidence without rewriting, classification, risk assessment or recommendations. Keep full-content references; truncated previews are insufficient.

`ready`: complete evidence. `handoff`: transient retrieval remains, without user input. `blocked`: invalid identity/host or decision-critical evidence remains unavailable; state the limitation without silently omitting it or waiting for input.

## Required response

# Completed

index/bundle paths, clone `{dir, sha}`, base and full-source references. Tool activity alone is not evidence.

# Remaining

exact retrieval work/limitation, or None.
