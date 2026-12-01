# Stage: checkout-source

Bind fetched evidence to the recorded task under [task workspace](../generic/task-workspace.md). Preserve inherited paths, root name, dirty progress, ownership and confirmed action IDs. This stage does not change checkout contents, branches or indexes.

For prepared helper-managed workspaces, run `python3 scripts/task-workspace.py <absolute-manifest> --check`; validate custom contexts in place. For standalone intake, validate read-only inspection evidence and the proposed manifest without creating editable worktrees or checking nonexistent paths. Compare every repository's local source origin/branch/HEAD with the fetched review, keeping fork source and target distinct.

Retrieval may fetch objects/remote refs, never checkout, pull, reset, stash, clean or overwrite bound worktrees. Distinguish verified local/pushed progress from external commits using the checkpoint. Refresh invalid assumptions through fetch/plan. Retain closed/merged-entry evidence for reporting while independent reviews continue.

Missing paths retain their original identities. Use separate read-only inspection if needed, documenting exact reconstruction for approval; never silently substitute that clone as editable. Reused resources are not re-enrolled for cleanup. Unsafe identity/path/branch collisions block affected work.

`ready`: safe existing bindings, exact missing-resource recovery proposal, or verified standalone evidence/proposed preparation. `gaps`: changed/incomplete source evidence. `handoff`: transient retrieval failure. `blocked`: no safe binding/reconciliation.

## Required response

# Completed

source references, validated workspace/manifest/ledger, repository identity/head/dirty-state comparison and exact recovery proposal if needed.

# Remaining

exact mechanical work, or None.
