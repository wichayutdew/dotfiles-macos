---
name: act-mkt-work
description: Implement and verify a feature, fix, story or epic across its owning repositories. Deliver local changes or a reviewable MR/PR within the user's scope.
---

# Work

A story covers its criteria and blockers. An epic covers every child, dependency and the combined journey. Read the current stage and the references its decisions require. Run bundled helpers from the skill root or by absolute path.

| Stage | On success | Recovery |
| --- | --- | --- |
| [Intake](workflows/intake.md) | Plan from complete requirements and repo standards | Retrieve missing pages before interpreting them |
| [Plan](workflows/plan.md) | Obtain approval, then prepare workspace | Gaps → intake |
| [Prepare workspace](workflows/prepare-workspace.md) | Implement in bound worktrees | Gaps → plan |
| [Implement](workflows/implement.md) | Verify the combined tree | Refresh → plan |
| [Verify](workflows/verify.md) | Hand off local-only work here, otherwise publish | Gaps → implement |
| [Publish](workflows/publish-remote.md) | Hand off observed results | Gaps → implement, refresh → plan |

Advance automatically. A handoff resumes the same stage. Report a factual blocker when dependent work cannot continue.

- Capture invocation cwd. Resolve origins, base, head and dirty state using the [workspace manifest and work-to-comment handoff](generic/task-workspace.md). Reuse the recorded or explicit root. For a new task register the empty `<invocation-directory>/<ticket-ID-or-short-summary>/` with `cleanup-workspaces.py register-root` before adding artifacts. Pass its ledger to workers. [Cleanup](generic/cleanup.md) requires an explicit request and covers owned resources only.
- Use [local code access](generic/local-code-access.md) to trace real callers and the closest existing implementation. Keep reference repos read-only. Record scope, approvals, full-source paths, checks, action IDs and remaining work in the [stage/action checkpoint](generic/task-context.md). Resume against actual state and reconcile uncertain writes before bounded retries.
- Use the [plan template](generic/plan-template.md) and [approval procedure](generic/approval-review.md). Show Overview, Step(s), Test(s), a diagram or table, and exact implementation and publication actions. Honor existing authorization. Seek human approval only for uncovered or materially changed actions.
- Run a single coherent task inline. When splitting independent slices, assign exclusive paths and checks, sequence shared contracts, and keep Git and combined verification with the parent.
- Keep changes in their owning repository. Never add code comments. Reuse existing tests. For a bug, compare the failing route with a working control and rerun the original case. Test the public interface with expected values and boundary mocks grounded in a contract or recorded example.
- Map each criterion to [real-entry-point proof](references/feature-proof.md) at the delivered revision. For active gates, confirm and exercise both arms at each consumer. For retirement, prove the chosen behavior with the gate absent. Capture the first failure before retrying. Use the [host CLI](generic/host-cli.md) for authorized publication. Confirm reviewer access, source-matched CI and author-side `act-mkt-mr-review` on each published head. Install that skill from its verified source if missing or block ready handoff. Fix blocking findings or missing proof, then verify, publish and review the updated head. Return the five-pillar verdict, advisories and material limitations. Approval, merge and launch stay with the user.
