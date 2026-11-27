# Validate the report

Read the complete current draft against the user's request, latest feedback, and selected template. This is a focused content check, not a new user approval gate.

- Every material question is answered, or its evidence gap is explicit. Claims and citations agree; observations, inferences, assumptions, recommendations, and unknowns remain distinct. Source coverage and access limits are stated where material, superseded information is reconciled, and claimed execution/delivery has supporting evidence.
- For a software-feature RFC, compare the headings and order with the [canonical template](../generic/rfc.md). Trace the proposed journey through intended and excluded users, trust boundaries, access checks, failure behavior and latency-sensitive operations. Verify that experiment or flag choices, rollout exposure and guardrails justify each expansion or rollback action. Investigation results explain the subject in detail without forcing irrelevant engineering sections. Honor the user's requested depth, format, destination and template over default headings; a narrow request does not require unrelated report sections.
- Alternatives and recommendations follow the latest scope. No invented ticket mappings, measurements, metrics, API contracts, approvals, or decisions. Proposed monitoring is labeled proposed, not already deployed.
- When measured load is relevant, check [traffic evidence](../generic/traffic-evidence.md): source/emitter, filters, window/timezone, units, executed query/result, and derivations. Keep proxies and modeled demand separate from observations. No telemetry does not mean zero usage.
- For applicable RFC sizing, recompute both initial and full eligible exposure. Check baseline plus incremental demand per deployment, peak units and window, pod rounding and headroom against replica limits, and retained writes plus backfill against space after reserve. Confirm that each change has a magnitude and timing, or name the missing measurement. Check any claimed lack of storage impact against the actual write path.
- Preserve the current user-edited report, unrelated content, and finalized contracts. Do not replace an edited document with a stale mirror.
- No epic/story backlog, tracker creation, product implementation, or unapproved hosted writes have been added to the investigation.

Fix gaps through research, then present the report. Do not claim the user accepted it just because validation passed.
