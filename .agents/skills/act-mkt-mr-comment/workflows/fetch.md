# Stage: fetch

Read-only intake from the invoking request and canonical review/task mapping. Recover context per [task workspace](../generic/task-workspace.md); missing mapped artifacts require recovery, not standalone fallback. Preserve checkpoint paths, repository bindings, dirty progress and action IDs. Launch cwd never selects a review. Use the named tracker for explicit linked requirements when needed; retain direct input unchanged and resolve ambiguity against publication readback.

For babysitting, recover selected MR/story/epic scope, dependency order, endpoint and prior observations. Parent/sibling context does not expand a single-story scope. Observe required checks, conflicts and review state even without new comments.

For each review, use [host CLI](../generic/host-cli.md):

```bash
bash scripts/fetch-mr.sh <url> <review-artifacts>/fetch-<observation-id>
python3 scripts/review_snapshot.py delta <previous-snapshot.json> <current-snapshot.json>
```

Keep the full native bundle/index, source/target fork identities and prior snapshots/reply IDs. Fetch linked acceptance criteria and accessible proof separately; record omissions, local status and unhosted handoff evidence in context. Closed/merged entries retire only their own delivery; independent reviews continue.

Return factual sources in original order; planning owns verdicts. Retrieve missing pages/chunks rather than relying on previews. An unresolved flag alone does not justify another reply.

`ready`: complete current evidence. `handoff`: transient retrieval; retain progress/cursors. `blocked`: identity, access or decision-critical evidence unavailable.

## Required response

# Completed

canonical checkpoint and full evidence references, per-review identity/head/state, native discussion/reply IDs and retrieval metadata.

# Remaining

exact retrieval work, or None.
