# Stage: prepare-workspace

Bind only the repositories/bases in the approved manifest using [task workspace](../generic/task-workspace.md):

```bash
python3 /absolute/skill/scripts/task-workspace.py /absolute/approved-workspace.json
```

For continuation, add `--check` for read-only reconciliation. Compare actual heads/dirty baselines with the task checkpoint: approved local progress is expected; external movement can invalidate assumptions. Keep references pinned/read-only and partial resources registered after failure. Never reset/stash, overwrite collisions or steal checked-out branches. Explicitly approved existing contexts are validated in place, preserving their paths and dirty dependency work.

Persist the manifest, actual repository bindings/heads/dirty baselines, cleanup ledger and full-source references using the [checkpoint CLI](../generic/task-context.md). Return those records or their full-content paths under `Completed`, plus exact `Remaining` work. Later comment runs reuse this context.

`ready`: every approved path is safely bound and recorded.
`gaps`: missing evidence/external movement invalidates assumptions.
`handoff`: transient preparation remains; retain partial resources.
`blocked`: unsafe identity, ownership, path, branch or revision conflict.
