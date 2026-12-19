# Task checkpoint CLI

Use this skill's `scripts/task_context.py` to write `<workspace.root>/.task-context.json` for durable progress, handoffs and confirmed or unconfirmed actions. Combine consecutive read-only stages into one checkpoint when they produce one saved result. It validates the shared envelope, locks writes, replaces the file atomically and preserves unrelated fields. Workflow-specific evidence remains required by the stages; structural validation cannot establish authorization or truth.

- New record: `python3 scripts/task_context.py init <absolute-context> --input <complete-context.json>`.
- Read/validate: `python3 scripts/task_context.py validate <absolute-context>` returns the content digest.
- Update: `python3 scripts/task_context.py patch <absolute-context> --input <patch.json> --expect <digest>`.

The envelope requires absolute `workspace.root` and `launchDirectory`, a nonempty `workId`, and `workIdSource: tracker|summary`. Optional `repositories[]` uses unique `name`/absolute `cwd`, `origin` and `role: primary|editable|reference`. Known local path fields must be absolute. An approved `approval` requires recorded `evidence`; accepted investigation reports require `review.acceptanceEvidence`. Unknown values remain null, and additional workflow fields are retained.

Patches recursively merge objects; arrays replace whole arrays, and null remains a value. Read the current record before updating arrays so other reviews, repositories and confirmed action IDs survive. Workspace identity is immutable. A stale digest fails: reread and reconcile instead of overwriting another worker. A parent owns updates; workers return evidence for integration. Keep this record separate from the workspace helper's mechanical state. The CLI uses Python 3 and POSIX file locks and exits 3 for invalid/stale writes. It never authorizes work, contacts a host or derives approval from a tool response.
