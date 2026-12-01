# Understand the investigation

Capture the invoking cwd, then establish/recover the root and artifact paths using [task directory](../generic/task-directory.md). Immediately after creating a new empty root, run `python3 scripts/cleanup-workspaces.py register-root <absolute-root>` before adding artifacts. Record its cleanup ledger; resource-creating workers set `ACT_MKT_CLEANUP_LEDGER=<root>/.artifacts/cleanup-ledger.json` and `ACT_MKT_REGISTER_LEDGER=1`. Never re-register a continuation or enroll a reused checkout.

Read the request and, for revisions, the latest canonical report and feedback. Identify audience, questions, boundaries, depth, constraints and supplied sources. Discover referenced records only as needed for scope; no tracker is required. Honor a supplied template and exact destination, including a narrow edit or short answer. Otherwise select [RFC](../generic/rfc.md) for software features or [investigation result](../generic/investigation-result.md) for explanations. Do not ask for a report path when chat suffices.

Restate the scope and expected output in the conversation. Reuse supplied decisions; clarify only material gaps. Until resolved, limit reads to discovery needed to clarify them. This is scope refinement, not formal plan approval. Reopen it only for material changes; preserve agreed decisions, user edits and protected contracts.

Checkpoint the request, scope, resolved questions, source references, selected template/destination and remaining evidence questions. Continue to [plan](plan.md); reading a source does not authorize editing it.
