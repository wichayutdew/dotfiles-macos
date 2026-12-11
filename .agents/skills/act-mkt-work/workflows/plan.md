# Stage: plan

Use the current request, intake/recovery evidence and prior feedback to fill the complete [plan template](../generic/plan-template.md). Keep product code read-only until approved. Follow [task workspace](../generic/task-workspace.md) for repository discovery, root/branch naming, roles and manifest fields; discovery clones belong in `.sources/`, separate from future worktrees. Preserve explicitly bound existing contexts and prior edits.

Inspect verified origins, base/target SHAs, repository guidance and the host description template. Search local code with `rg`, including the closest existing client/query, utility, service, tests and actual callers. Record reuse/extension choices and justify new abstractions. Preserve requested semantics and numerical/operational bounds. Base changes, commands and publication metadata on observed evidence.

Use the template's architecture/data-flow visual, task/dependency/ownership table and testing fields. Prefer existing feature/E2E coverage; add unit coverage for distinct gaps or explicit mandates. Plan 2–3 independent ready workers within capacity, or justify sequencing. Establish shared contracts before consumers and serialize conflicting files/check resources; the parent owns integration and Git. Include required combined-tree checks.

Plan real-entry-point verification separately from unit/TDD checks: startup prerequisites, inputs, observable outcomes and evidence paths. Use [feature proof](../references/feature-proof.md) for the changed platform and [verify](verify.md) for happy/edge paths, A/B experiments and actual downloaded bytes. Docs/config without a runnable feature use an observed workflow/example walkthrough with captured results. Plan how to establish every prerequisite for required proof before MR delivery; an unexecuted scenario cannot qualify an MR for handoff. Scope interface checks to the requested result.

For a story, map its criteria and external blockers to checks. For an epic, map every child and criterion to status, repositories, slices, prerequisite order and proof; verify completed-item evidence before reuse. Resolve contradictory/cyclic blockers before scheduling affected tasks. Map applicable deployment, app release, flag and experiment conditions to observable checks and owners.

Choose reviewable slices per repository. Independent roots target its integration branch; a same-repository child targets its direct parent's branch, with a distinct workspace entry/cwd sharing the verified backing checkout and initial integration base. Cross-repository dependencies record producer artifact/revision, consumer check and coding/merge/deploy/activation order; consumers target their own repository. Record per-entry commit/push/review authority—discovery is not publication permission. Branches use `<type>/<KEY>` or `<type>/<semantic-summary>`, without random/run suffixes.

Put all user-answerable missing facts, decisions and authorizations in `Risks/Decisions Needed`. Present the current artifact through [conversation approval](../generic/approval-review.md); preserve its required visual, criteria, TDD/concurrency bullets, E2E list and exact decision in chat. Feedback revises that same gate.

## Bug-fix diagnosis

Before approving a repair, record the diagnosis and assess it from this skill's root:

```bash
python3 scripts/bugfix_diagnosis.py assess --record <record.json>
```

Required fields are `symptom`, `working_control`, `failing_path`, `candidate_cause`, `discriminating_test`, `discriminating_result` (`reproduced`, `not_run`, or `contradicted`), `proposed_boundary`, `causal_link_demonstrated`, `original_failure_rerun`, and `claim` (`confirmed_fix` or `hypothesis`).

Approve a product change as the fix only when the verdict is `confirmed_fix`: the discriminating test reproduced the original failure, that same scenario was rerun, the causal link is demonstrated, and `proposed_boundary` is the `failing_path`. Preserve a working control as a control. Doctor, installer, unit, or normal-MCP success does not substitute for the original failure rerun.

A `hypothesis` verdict may name the next probe only. Do not describe it as the fix and do not schedule that repair as confirmed. A `stale_plan` verdict means the cause was invalidated (`user_invalidated_cause`) and the plan still continues it (`continues_old_plan`) or has no `revised_probe`. Revise the probe before any further repair. Keep unrelated hardening as a separate finding. Judge the recorded evidence, not the wording of the narrative. The fixture check is:

```bash
python3 scripts/bugfix_diagnosis.py check --fixtures scripts/fixtures/bugfix-diagnosis.json
```

`ready`: complete plan and publication metadata ready for human review.
`gaps`: exact missing intake evidence; return to intake.
`handoff`: actionable planning remains without user input.
`blocked`: required evidence or authority cannot safely be established; report the factual blocker.
