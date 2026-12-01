# Stage: plan

Turn validated findings and any prior gate feedback into the [complete plan](../generic/plan-template.md). Present advisory verdict, five pillars, observable acceptance criteria, a useful diagram and every exact proposed action/limitation. Keep execution detail in the linked artifact and follow [conversation approval](../generic/approval-review.md).

Keep required changes, optional `nit:` comments and evidence requests distinct under [five-pillar rules](../generic/review-pillars.md). Explain each finding's interpretation, supporting/counter-evidence, uncertainty and concrete correction; test-gap comments name a given/when/then scenario. Use professional, specific wording and valid changed-line anchors; label relevant pre-existing code accurately. Include every user-answerable decision in this same gate. Incorporate corrections before explicit publication approval.

Deduplicate root causes and current discussions. Assess human responses on threads this review started, proposing exact follow-up text or local `resolve-ready` recommendations. Preserve rejected intended decisions. Missing proof needs an exact scenario/revision/result request; link an existing equivalent request and keep it outstanding. Surface it locally even when publishing is unavailable. Optional nits alone do not make the advisory verdict blocking.

Prepare `<review-artifacts>/actions.json` according to [review actions](../generic/review-actions.md), then run:

```bash
python3 scripts/validate_actions.py <actions.json>
bash scripts/publish-review.sh <actions.json> --dry-run
```

Put final bodies/markers, action table, approval digest, stable journal path and reconciliation ledger in the artifact. The contract owns field/anchor validation; you own finding truth and exact approval. Generic comments need a concrete reason or MR-level evidence request; never invent fallback types/placeholders. Refresh stale evidence rather than rewriting approved anchors.

Always complete the local plan/verdict, even without publication. `done`: no new publication action/requested summary; report outstanding proof and existing discussion IDs without an empty approval cycle. Outstanding proof keeps the quality gate open. `ready`: exact actions are ready for human approval, not yet publication. `gaps`: findings evidence incomplete (an explicit no-action result is complete). `refresh`: changed head/state. `handoff`: transient read failure. `blocked`: safe evidence or authority unavailable.

## Required response

# Completed

complete review artifact, exact action/digest/journal ledger or no-action rationale.

# Remaining

decisions/evidence/work, or None.
