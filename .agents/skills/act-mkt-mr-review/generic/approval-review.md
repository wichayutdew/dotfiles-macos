# Review approval in the active conversation

Save the complete current Markdown plan under `<root>/.artifacts/` and preserve user edits. Record its path, version/digest, reviewed base/head, canonical review identity, exact actions and pending decision in the task context. Keep the full publication ledger in that artifact; it is supporting detail, not the opening review surface.

Present an actionable review in the current conversation:

1. The advisory verdict (`no blocking issue found` or `blocking: <reason>`), the five-pillar results, and a compact table of observable acceptance criteria, evidence and limits. State that the verdict does not approve the MR.
2. A small Mermaid diagram when it explains the affected flow or failure; use a concise text flow if rendering is unavailable.
3. Each proposed finding's interpretation, supporting/counter-evidence, impact and exact comment text and `file:line@SHA` anchor on the new side. Design and minor test-gap comments start with `nit:`. Link deeper evidence without hiding material uncertainty or actions. For each human reply on a thread this review started, say whether it addresses the concern and include the proposed follow-up or `resolve-ready`.
4. The exact decision: approve these comments/actions for this MR and head, or provide corrections. State what approval permits and link the complete saved artifact. Approval permits only those comments. It does not approve, merge, or resolve the MR. Do not dump machine-readable execution fields into the conversation. Omit a comment the human already rejected as an intended decision.

Use the host's native Plan mode if available or already selected. The host controls mode changes; this skill cannot switch it by declaration. Ordinary read-only planning and explicit conversation approval remain sufficient. Do not require a separate review app, CLI, plugin or renderer.

Debate the reasoning with the user. Feedback revises the same artifact; refresh affected evidence when the head or intended comments change. Once the actionable review is ready, ask for explicit approval and end the turn. Do not poll or manufacture a decision. Silence, elapsed time, another bot's verdict, notification acknowledgment or a tool response is not approval. Record attributable human approval of the artifact version and exact publication scope. Then execute authorized publication without routine reconfirmation.

On continuation, reconcile the existing artifact, decision, current MR/head and confirmed/unconfirmed action IDs before resuming. Reuse valid approval. Materially changed findings, anchors or publication scope require approval only for affected actions. Reconcile ambiguous writes before retrying.

Approval permits only the exact reviewed comments/actions. It does not approve, merge or close the MR, implement fixes, or authorize unrelated writes. A `resolve-ready` mark stays in the artifact until a human asks to resolve the thread. Include any new request for missing test results in the same publication decision. When the human rejects a comment as an intended decision, keep that rejection in the task record and leave the comment out of later reviews of the same MR. When there are no new actions, finish locally with the reviewed SHA, advisory verdict, outstanding requests and limitations.
