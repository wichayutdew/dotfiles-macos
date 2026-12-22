# Research and draft

Answer the established questions in the chosen template, revising the canonical report on feedback. Lead with the answer or customer/product benefit; explain flows, decisions and consequences at the requested depth.

Use short bullets for confirmed facts, numbered steps for sequences, and a table for competing explanations or platform evidence. Prefer a supported flowchart for cross-service handoffs and a relevant dashboard view for observed trends. Give a short text fallback when a visual cannot render. Link detailed traces and keep open questions visible. For example, state where the request stopped, link the last observed hop, and list the next trace.

- For software features, follow the [RFC](../generic/rfc.md), including consequential failures, eligibility, access/trust boundaries and latency-sensitive operations. Ground design, capacity, experiment/flag, monitoring and rollback decisions in evidence; name missing measurements and their effect.
- For explanations, connect concepts/current behavior to the questions, reasoning, examples and limitations. Do not force unrelated engineering sections.
- Follow evidence across relevant sources. For code, use `rg` and [local code access](../generic/local-code-access.md), tracing callers/contracts rather than isolated names. Verify source/feature identity and freshness; cite revision/file:line, document or executed query/result beside each claim and retain its coverage/access limits.
- Distinguish observations, inferences, hypotheses and recommendations. Reconcile superseded claims and user corrections. Explain alternatives before comparing them; distinguish changed/reused components, local/shared caches and diagrams/deployed topology. Preserve finalized contracts and user-owned API examples.
- For relevant load/capacity, follow [traffic evidence](../generic/traffic-evidence.md) and the [calculator contract](../references/calculation-inputs.md). Reuse valid measurements; keep forecasts conditional and gaps explicit. No mandatory analytics stage applies to unrelated questions.

For a requested architecture document, runbook or durable knowledge handoff, follow [knowledge artifacts](../references/knowledge-artifacts.md). Surface newly exposed outcome choices before affected work. Use focused diagrams/comparisons without duplicate prose or unsupported precision. Save the draft at its canonical local path or in the local review copy for a hosted destination. [Validate](validate.md) that revision before delivery.
