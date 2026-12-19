# Stage: fetch

Read-only intake from the invoking request and canonical review/task mapping. Recover context per [task workspace](../generic/task-workspace.md); missing mapped artifacts require recovery, not standalone fallback. Preserve checkpoint paths, repository bindings, dirty progress and action IDs. Launch cwd never selects a review. Use the named tracker for explicit linked requirements when needed; retain direct input unchanged and resolve ambiguity against publication readback.

For babysitting, recover selected MR/story/epic scope, dependency order, endpoint and prior observations. Parent/sibling context does not expand a single-story scope. Observe required checks, conflicts and review state even without new comments.

For each review needing a new observation, use the [host CLI](../generic/host-cli.md). Compute a delta when a previous snapshot exists. If monitor just captured the complete current snapshot and delta, consume that observation here. Fetch missing pages, external requirements or proof as needed.

```bash
bash scripts/fetch-mr.sh <url> <review-artifacts>/fetch-<observation-id>
python3 scripts/review_snapshot.py delta <previous-snapshot.json> <current-snapshot.json>
```

Keep the full native bundle/index, source/target fork identities and prior snapshots/reply IDs. Fetch linked acceptance criteria and accessible proof separately; record omissions, local status and unhosted handoff evidence in context. Closed/merged entries retire only their own delivery; independent reviews continue.

Return factual sources in original order; planning owns verdicts. Retrieve missing pages/chunks rather than relying on previews. An unresolved flag alone does not justify another reply.

`done`: finish a one-pass request, or continue monitoring, when complete evidence shows no outstanding work. Confirm the requested endpoint, discussions, checks and conflicts, linked proof requests, known local candidate changes, and pending or uncertain actions. For a previous assessment, [check its tree and proof](../generic/feedback-lifecycle.md#reuse-a-prior-observation) against the current source and target. An empty host delta alone cannot establish this. If any item needs judgment or its binding is uncertain, continue to checkout-source and plan.

`ready`: complete current evidence for remaining work. `handoff`: transient retrieval; retain progress/cursors. `blocked`: identity, access or decision-critical evidence unavailable.

Keep full evidence references, retrieval status, review identities, heads, states and native discussion/reply IDs in the checkpoint.
