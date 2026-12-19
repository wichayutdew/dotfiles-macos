# Create the approved backlog

Use the [approved](../generic/approval-review.md) tracker binding and the reviewed Markdown path (`PROPOSAL`) from drafting. Follow the [adapter contract](../references/backlog-cli.md).

```bash
python3 "$SKILL_ROOT/scripts/backlog.py" prepare --draft "$TASK_ROOT/breakdown.json" --approval "$TASK_ROOT/approval.json" --proposal "$PROPOSAL" --journal "$TASK_ROOT/backlog-journal.json"
```

Prepare once; continuations reuse the journal. Use a verified argument-array adapter's `run`, or the contract's native MCP receipt sequence. Keep uncertain writes recorded before mutation and independently read back exact approved content/destination. Same-title matches are insufficient. Never discard confirmed IDs or retry an ambiguous write without reconciliation.

Native blocker type/direction must match discovery; an existing reverse link blocks that action. Use only approved reference fallbacks. Unsupported mappings and ambiguous outcomes remain blockers; retry transient failures boundedly through the same journal. Scope changes return to affected approval; the CLI rejects changed digests.

Keep creation receipts in the journal and preserve existing investigation state. The runner returns the confirmed/remaining summary. On resumption or when using the native receipt route, inspect:

```bash
python3 "$SKILL_ROOT/scripts/backlog.py" status --draft "$TASK_ROOT/breakdown.json" --journal "$TASK_ROOT/backlog-journal.json"
```

Hand off verified epic/story links, directed relationships, launch criteria and remaining failures, plus root/context/draft paths and any separate plan. Every approved action must be confirmed for completion; perform no unrelated publication, implementation, status changes or notifications.
