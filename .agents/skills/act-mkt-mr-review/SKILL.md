---
name: act-mkt-mr-review
description: Review an assigned PR/MR, the MRs for a story or epic, or a newly published MR for its author. Return a five-pillar advisory verdict and actionable findings.
---

# MR review

Review each selected MR at its source head. Use linked requirements for a standalone review and the work handoff for a story or epic. Approval, merge and thread resolution belong to the human reviewer. CI supplies context without delaying review.

1. [Fetch the evidence](workflows/fetch.md). Pin the base and head, read the complete requirements, diff and discussions, and retrieve missing pages. Compare the tracker criteria, description and implementation. Where criteria are absent, label scenarios inferred from design or code. Use the [host CLI](generic/host-cli.md) for metadata and a [local checkout](generic/local-code-access.md) to trace consumers.
2. [Review the change](workflows/findings.md) against the [five pillars](generic/review-pillars.md). Try to disprove a suspected defect using a reachable input, the base behavior and the narrowest caller trace or check. Anchor surviving findings to the reviewed line and describe who gets which wrong result. For missing proof, name the scenario, expected outcome and artifact that would establish it. Keep advisory nits distinct. Check existing threads and human decisions before proposing a comment.
3. **Author-side review from work:** return the local verdict, blocking findings, evidence requests and advisory notes. Report the defect verdict and outstanding proof separately. Either a blocker or an open evidence request keeps delivery pending. Work addresses them and requests a fresh review on the current head. End here without drafting hosted comments.
4. **Assigned review:** return the findings when the request is local-only or there is no new hosted action. Include unresolved evidence requests and their existing discussion IDs. Otherwise [plan the exact comments](workflows/plan.md), obtain [human approval](generic/approval-review.md), then [publish and read back](workflows/publish-approved.md) the approved actions.

## Workspace and recovery

Resolve host/project/review to its recorded root. For a verified new review, create a unique root and run `python3 scripts/cleanup-workspaces.py register-root <absolute-root>` from the skill directory before creating artifacts. Keep full evidence under `.artifacts/` and read-only clones under `.sources/`. Namespace each by host/project/review in a shared root. Honor canonical destinations and keep a local copy.

Read stages on demand. Give independent reviewers bounded questions, pinned evidence and the cleanup ledger. For a new root pass `ACT_MKT_CLEANUP_LEDGER` and `ACT_MKT_REGISTER_LEDGER=1` to resource-creating workers. Integrate findings once, or review inline if delegation is unavailable.

[Checkpoint](generic/task-context.md) the stage, source references, base/head, approval, rejected findings, confirmed or uncertain action IDs and remaining work. Resume from that record. Refetch incomplete evidence or a moved head, reassess affected findings and refresh invalidated approval. Reconcile uncertain writes before retrying. A handoff resumes its stage. Surface a blocker when a required source or authority is unavailable. Use [cleanup](generic/cleanup.md) upon request.
