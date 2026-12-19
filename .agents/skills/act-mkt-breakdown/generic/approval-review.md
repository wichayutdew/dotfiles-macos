# Creation approval in the active conversation

Use the existing checked render and digest. If the canonical content changed, first incorporate user edits and regenerate that proposal. Record source report/version, JSON and Markdown paths, rendered digest, resolved feedback and pending decision in `.task-context.json`. Resolve destination and supported mapping before requesting creation approval.

Present the review in this order:

1. Intended outcome.
2. Epic acceptance paths, expected results, launch checks and covering stories/E2E checks/external owners.
3. A useful dependency diagram or numbered flow when dependencies need explanation.
4. Exact items, tracker/workspace/team/project, object types, parent relationships, selected metadata, provenance markers, and directed blocker links or approved fallback with its limitation.
5. Link to the complete draft, including epic flow and each four-section story. Expose every material decision in the conversation; the link supports the review.

State that approval authorizes creating exactly the displayed items and relationships with the displayed metadata in that destination. Invite corrections and request explicit creation approval, record the pending decision, and end the turn. Native Plan mode is optional and host-controlled. Do not poll or infer approval from silence, acknowledgment, report/content acceptance or a materially different draft.

After an explicit instruction to create this final draft in the named destination, record the actual decision evidence and exact digest as `approval.json` using the [CLI contract](../references/backlog-cli.md). Continue immediately to [creation](../workflows/create.md); do not request routine reconfirmation. CLI preparation records approval evidence supplied by the agent; it does not establish that the human approved.

Feedback updates the same canonical proposal and returns to review. Material changes require approval for affected writes. Retain confirmed IDs and unconfirmed attempts; reconcile before any retry. Never discard partial creation to restart.
