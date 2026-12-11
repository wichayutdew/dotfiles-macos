# Stage: fetch

Read-only host intake for one review. Use the invoking request and [host CLI](../generic/host-cli.md):

```bash
bash scripts/fetch-mr.sh <url> <review-artifacts>/fetch
bash scripts/repo-sync.sh <index.cloneUrl> <review-sources> <index.headSha> --mr <iid>
```

Use `--pr <n>` for GitHub. Follow [local code access](../generic/local-code-access.md); code comes from the local clone, not remote search. `cloneUrl` targets native review refs; preserve the separate fork source identity. Record clone `{dir, sha}` and base SHA (GitHub: `git merge-base <baseBranchSha> <headSha>`).

The bundle/index preserves complete native metadata, diff, discussion and paginated checks with revision/digest validation. Read the full title, description, associated requirements and discussion results; retrieve linked evidence and record inaccessible attachments. Preserve source wording, IDs, order, authors, timestamps and URLs.

Resolve associated stories from MR metadata, the description, the branch and the commits. Confirm the association, then fetch the full current story description and the dedicated acceptance criteria with the tracker integration that owns the link. Save the complete source, URL and update timestamp. An acceptance criterion that is also embedded in the description is kept once. Missing access is unverified, not a requirements pass. Do not invent intent or rewrite the tracker. A standalone MR with no associated tracker stays reviewable; state that boundary and do not invent a story. CI is one observation, never a gate.

```bash
python3 scripts/requirement_trace.py check --record <trace.json>
```

Return source evidence without rewriting, classification, risk assessment or recommendations. Keep full-content references; truncated previews are insufficient.

`ready`: complete evidence. `handoff`: transient retrieval remains, without user input. `blocked`: invalid identity/host or decision-critical evidence remains unavailable; state the limitation without silently omitting it or waiting for input.

## Required response

# Completed

index/bundle paths, clone `{dir, sha}`, base and full-source references. Tool activity alone is not evidence.

# Remaining

exact retrieval work/limitation, or None.
