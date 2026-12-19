---
name: act-mkt-mr-comment
description: Address author-side MR/PR feedback, fixes and missing proof. Babysit a requested MR, story or epic through its agreed endpoint.
---

# MR Comment

Bind the requested review or work handoff by host, project and review number. Assigned independent review belongs to `act-mkt-mr-review`. Read only the active stage and its needed references. A checkpoint carries earlier evidence and decisions by reference. Run bundled helpers from this skill root or by absolute path.

| Stage | On success | Recovery |
| --- | --- | --- |
| [Fetch](workflows/fetch.md) | Use the current observation. Finish or monitor a verified no-action case | Bind source for fresh evaluation |
| [Checkout source](workflows/checkout-source.md) | Plan against the current head | Gaps → fetch |
| [Plan](workflows/plan.md) | On approval, implement changes or collect missing proof. Verified reply-only → deliver | Gaps → fetch |
| [Implement](workflows/implement.md) | Verify approved fixes or evidence | Refresh → fetch |
| [Verify](workflows/verify.md) | Deliver | Gaps → implement, refresh → fetch |
| [Deliver](workflows/publish.md) | Finish a one-pass request or continue babysitting | Gaps → implement, refresh → fetch |
| [Monitor](workflows/monitor.md) (babysitting only) | Continue to the agreed endpoint | New feedback, failed checks or conflicts → fetch |

Advance automatically. A handoff resumes the stage. Stop affected work for a material decision or factual blocker and continue independent approved work.

- Recover the [task workspace](generic/task-workspace.md), source/target fork identities and dirty baselines before writing. Recover a missing mapped artifact at its recorded path. Standalone inspection is read-only. Register a genuinely new empty root with `python3 /absolute/skill/scripts/cleanup-workspaces.py register-root <absolute-root>` before artifacts. Workers inherit its ledger. [Explicit cleanup](generic/cleanup.md) covers owned resources only.
- Use the [host CLI](generic/host-cli.md) and [local code access](generic/local-code-access.md) to trace each concern to a current caller or observable behavior. Judge the defect and suggested remedy separately. Group fixes by proven cause, account for each note and follow-up, and recheck earlier replies after local edits even at the same remote SHA. Keep evidenced nits optional. Missing proof can be supplied at the existing revision.
- Record each implement, decline or already-addressed decision in the [plan template](generic/plan-template.md). Present the evidence, proposed patch or no-code exemption, checks and exact replies together for [human approval](generic/approval-review.md). Honor existing authority. A reply states the decision and reason in one or two sentences. Use the plan’s tone check for a required request, optional suggestion or completed fix.
- Edit only approved primary/editable paths. Never add source/test comments. Handle a coherent fix inline. Split independent groups only with exclusive paths and checks. The parent owns Git and combined verification. For failed CI, inspect the first relevant failed job and its log. Retry a job only with evidence of a transient failure. Recheck the final tree and required CI on the pushed head before posting a verified fix.
- [Checkpoint](generic/task-context.md) each stage/action. Return completed evidence by reference and exact remaining work. Keep source revision, approval and receipts in that record. Reconcile uncertain writes before retrying. Report verified delivery and outstanding items. For babysitting, refresh checks, conflicts and required feedback at the endpoint and map the result to the selected story or epic criteria.
