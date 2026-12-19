# Stage: checkout-source

Bind fetched evidence to the recorded task under [task workspace](../generic/task-workspace.md). Preserve inherited paths, root name, dirty progress, ownership and confirmed action IDs. This stage does not change checkout contents, branches or indexes.

For prepared helper-managed workspaces, run `python3 scripts/task-workspace.py <absolute-manifest> --check`; validate custom contexts in place. For standalone intake, validate read-only inspection evidence and the proposed manifest without creating editable worktrees or checking nonexistent paths. Check the repositories needed for the selected review against the fetched source, including local changes, and preserve fork identity. A reply-only question can use already pinned inspection evidence. Acquire a read-only clone only when a claim or binding still needs local inspection.

Retrieval may fetch objects/remote refs, never checkout, pull, reset, stash, clean or overwrite bound worktrees. Distinguish verified local/pushed progress from external commits using the checkpoint. Refresh invalid assumptions through fetch/plan. Retain closed/merged-entry evidence for reporting while independent reviews continue.

Missing paths retain their original identities. Use separate read-only inspection if needed, documenting exact reconstruction for approval; never silently substitute that clone as editable. Reused resources are not re-enrolled for cleanup. Unsafe identity/path/branch collisions block affected work.

`ready`: safe existing bindings, exact missing-resource recovery proposal, or verified standalone evidence/proposed preparation. `gaps`: changed/incomplete source evidence. `handoff`: transient retrieval failure. `blocked`: no safe binding/reconciliation.

Checkpoint the source/binding and dirty-state comparison, including any exact recovery proposal.
