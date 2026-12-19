# Stage: plan

Use the current request, intake/recovery evidence and prior feedback to fill the complete [plan template](../generic/plan-template.md). Keep product code read-only until approved. Follow [task workspace](../generic/task-workspace.md) for repository discovery, root/branch naming, roles and manifest fields; discovery clones belong in `.sources/`, separate from future worktrees. Preserve explicitly bound existing contexts and prior edits.

Use intake’s recorded origins, revisions and applicable guidance. Inspect the host description template only when preparing a hosted review. Search local code with `rg`, including the closest existing client/query, utility, service, tests and actual callers. Record reuse/extension choices and justify new abstractions. Preserve requested semantics and numerical/operational bounds. Base changes, commands and publication metadata on observed evidence.

Use the template's three sections for the reviewable plan. Record task dependencies, ownership, shared contracts, conflicting resources, and combined-tree checks in the supporting execution record.

Prioritize functional and regression E2E tests through the real entry points. Use [feature proof](../references/feature-proof.md) and [verify](verify.md) for scenario inputs, expected outcomes and accessible evidence. Propose unit tests for complex, bug-prone logic and record explicit test requirements. For docs/config without a runnable feature, use a workflow walkthrough or applicable validation.

For a story, map its criteria and external blockers to checks. For an epic, map every child and criterion to status, repositories, slices, prerequisite order and proof; verify completed-item evidence before reuse. Resolve contradictory/cyclic blockers before scheduling affected tasks. Map applicable deployment, app release, flag and experiment conditions to observable checks and owners.

For shared producers or multiple clients, [trace criteria through their consumers](../references/feature-proof.md#plan-a-change-across-boundaries) before splitting worktrees.

Choose reviewable slices per repository. Independent roots target its integration branch; a same-repository child targets its direct parent's branch, with a distinct workspace entry/cwd sharing the verified backing checkout and initial integration base. Cross-repository dependencies record producer artifact/revision, consumer check and coding/merge/deploy/activation order; consumers target their own repository. Record per-entry commit/push/review authority—discovery is not publication permission. Branches use `<type>/<KEY>` or `<type>/<semantic-summary>`, without random/run suffixes.

Present the concise plan and exact approval decision through [conversation approval](../generic/approval-review.md). Surface material risks, prerequisites and authorizations at this gate. Feedback revises that same plan.

## Bug-fix diagnosis

Before approving a repair, record the diagnosis and assess it from this skill's root:

```bash
python3 scripts/bugfix_diagnosis.py assess --record <record.json>
```

Required fields are `symptom`, `working_control`, `failing_path`, `candidate_cause`, `discriminating_test`, `discriminating_result` (`reproduced`, `not_run`, or `contradicted`), `proposed_boundary`, `causal_link_demonstrated`, `original_failure_rerun`, and `claim` (`confirmed_fix` or `hypothesis`).

Approve a product change as the fix only when the verdict is `confirmed_fix`: the discriminating test reproduced the original failure, that same scenario was rerun, the causal link is demonstrated, and `proposed_boundary` is the `failing_path`. Preserve a working control as a control. Doctor, installer, unit, or normal-MCP success does not substitute for the original failure rerun.

A `hypothesis` verdict may name the next probe only. Do not describe it as the fix and do not schedule that repair as confirmed. A `stale_plan` verdict means the cause was invalidated (`user_invalidated_cause`) and the plan still continues it (`continues_old_plan`) or has no `revised_probe`. Revise the probe before any further repair. Keep unrelated hardening as a separate finding. Judge the recorded evidence. The helper’s own fixture suite is a maintenance check when modifying the assessor.

`ready`: complete plan and publication metadata ready for human review.
`gaps`: exact missing intake evidence; return to intake.
`handoff`: actionable planning remains without user input.
`blocked`: required evidence or authority cannot safely be established; report the factual blocker.
