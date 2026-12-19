# Stage: implement

Implement the approved plan under the entrypoint's execution policy. Reconcile the request, feedback, manifest, task ledger, actual origins/branches/base/heads/dirty baselines and live workers before edits. Modify only assigned paths in approved `primary`/`editable` worktrees; references and pre-existing unrelated edits remain untouched. Use the approved selective testing approach and existing owners/helpers. Never add code comments. Do not push, open reviews or mutate trackers here. Honor local-only/no-commit limits; never stage credentials or disposable smoke artifacts.

For each stack edge, the parent records the verified upstream commit and fast-forwards the clean child to it before child edits; keep that review base separate from original `baseHead`. Cross-repository consumers use their own base and the approved producer contract/revision. Reconcile downstream compatibility after upstream changes. If a slice needs additional branches/reviews, return `refresh` with a proposed feature split first.

Schedule independent ready tasks as capacity permits. Reconcile existing workers before dispatching replacements. Each task needs verified dependencies/interfaces, exclusive repository-qualified paths and nonconflicting check resources. Workers preserve peers' edits and return changed paths, actual checks, concerns and unfinished work; only the parent changes shared files or Git/index state. Ownership/interface changes pause affected dispatches for repartitioning or sequencing; invalid approval assumptions require `refresh`.

Review diffs against criteria, representative siblings and callers. Reuse or extract duplicated behavior at its established owner and record material deviations. Route failures to the responsible task while independent work continues. Serialize tests sharing mutable resources, or use approved isolation. Worker claims do not establish completion.

## Repository standards

Follow the applicable repository guidance recorded at intake and its representative implementation or test pattern. If the change reaches a new repository or directory, discover the guidance for that scope before editing. Record the checks actually performed for verification.

Test the changed behavior through its public interface. Derive expected values and boundary fixtures from a contract, recorded dependency response or known-good case. Reuse existing scenarios, runners and mocks. When a regression needs new coverage, first exercise the failing case in the owning test module, then show the fix passes it. Use integration tests for real external contracts and functional tests for end-to-end behavior with mocked dependencies. Keep scenario assertions with the fixture and record the module command and result.

Before advancing, reconcile all workers, inspect the combined tree and run required integration/shared-contract checks. Retain valid task evidence and rerun invalidated checks. Commit only when authorized and peers cannot race Git. Save task states, worker identities, owned paths, checks, commit SHA/subject or uncommitted status and remaining work in the checkpoint; return evidence under `Completed` and `Remaining`.

`ready`: all tasks/workers reconciled and combined checks recorded; `Remaining` is exactly `No active-step work remains.`
`handoff`: work/checks genuinely remain or continuation is needed; retain live IDs and exact work, not a handoff merely because one feature finished.
`refresh`: scope/commands/assumptions invalidate the plan.
`blocked`: a required prerequisite or authorized safe path is unavailable.
