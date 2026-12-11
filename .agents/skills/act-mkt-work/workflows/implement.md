# Stage: implement

Implement the approved plan under the entrypoint's execution policy. Reconcile the request, feedback, manifest, task ledger, actual origins/branches/base/heads/dirty baselines and live workers before edits. Modify only assigned paths in approved `primary`/`editable` worktrees; references and pre-existing unrelated edits remain untouched. Use the approved selective testing approach and existing owners/helpers. Never add code comments. Do not push, open reviews or mutate trackers here. Honor local-only/no-commit limits; never stage credentials or disposable smoke artifacts.

For each stack edge, the parent records the verified upstream commit and fast-forwards the clean child to it before child edits; keep that review base separate from original `baseHead`. Cross-repository consumers use their own base and the approved producer contract/revision. Reconcile downstream compatibility after upstream changes. If a slice needs additional branches/reviews, return `refresh` with a proposed feature split first.

Schedule independent ready tasks as capacity permits. Reconcile existing workers before dispatching replacements. Each task needs verified dependencies/interfaces, exclusive repository-qualified paths and nonconflicting check resources. Workers preserve peers' edits and return changed paths, actual checks, concerns and unfinished work; only the parent changes shared files or Git/index state. Ownership/interface changes pause affected dispatches for repartitioning or sequencing; invalid approval assumptions require `refresh`.

Review diffs against criteria, representative siblings and callers. Reuse or extract duplicated behavior at its established owner and record material deviations. Route failures to the responsible task while independent work continues. Serialize tests sharing mutable resources, or use approved isolation. Worker claims do not establish completion.

## Repository standards

Before editing implementation or any test, read the target repository and follow its standards for that kind of change. That includes production code, unit tests, integration tests, and functional tests. Find how this repository organizes that kind of change and match it. Do not copy a class name, filename, language, or sample payload from another repository.

Carry the intake skill record into the edit. The applicable `AGENTS.md` and `SKILL.md` requirements stay in the plan and in the pre-MR check, including the sibling implementation or test pattern being reused and the command results for that pattern. A checkout with no applicable skill keeps the recorded "none apply" finding.

Select the existing test layer for the behavior under change. An external API interaction that needs verification gets integration coverage. End-to-end behavior with external connections mocked gets functional coverage. Check existing scenarios first. When they already prove the behavior, record that coverage and do not add a duplicate. Otherwise add the missing scenarios in the existing module and record the module command and result. Reuse current JSON fixtures, shared runners and dependency mocks. Do not put a hard-coded scenario assertion in a generic runner, and do not add a parallel feature-specific harness.

Before advancing, reconcile all workers, inspect the combined tree and run required integration/shared-contract checks. Retain valid task evidence and rerun invalidated checks. Commit only when authorized and peers cannot race Git. Save task states, worker identities, owned paths, checks, commit SHA/subject or uncommitted status and remaining work in the checkpoint; return evidence under `Completed` and `Remaining`.

`ready`: all tasks/workers reconciled and combined checks recorded; `Remaining` is exactly `No active-step work remains.`
`handoff`: work/checks genuinely remain or continuation is needed; retain live IDs and exact work, not a handoff merely because one feature finished.
`refresh`: scope/commands/assumptions invalidate the plan.
`blocked`: a required prerequisite or authorized safe path is unavailable.
