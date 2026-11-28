# Stage: verify

Use the invoking request and complete source evidence, inline or through the evidence references defined in SKILL.md.

---

Independently check the implementation against the approved goal and acceptance criteria. Read-only.

Request: `the invoking request`
Approved plan: `the approved plan artifact from this run`
Feedback: `approval feedback from this run`
Ledger: `{{last.summary}}`

Run approved reviewer/check commands in every changed `primary` or `editable` repository, confirm each origin/branch/head and status against its dirty baseline, verify every `reference` repository remains pinned and unchanged, and check each acceptance criterion including affected cross-repository consumers. Record check results per repository; one passing repository does not establish that the whole requirement passes. Reuse valid results for the same code/environment; broaden or repeat checks when changes, failures or unresolved concerns justify it. Confirm commit title only when commits are authorized. Verify actual job results against the current change; a command being started, tests being written, or a worker saying “done” is not evidence of a pass. Include any required checks missing from the planned command list. Reduced broad regression scope does not waive verification of the changed work.

Verify the prerequisites and affected interfaces/consumers needed for each requested outcome at the relevant revisions and conditions. Tie every check to the actual artifact and environment observed. Distinguish completed, pending, failed, unverified and waived checks; report an unresolved prerequisite as a limitation or blocker according to its effect on the outcome. Examine only affected contracts, without expanding the task.

Check that each changed hunk serves an acceptance criterion or its verification, including any necessary refactor. For a stack, confirm each target SHA is an ancestor of its source, inspect the diff against that target for just the planned feature and its tests, and run the feature checks at that revision. Verify the combined behavior at the stack tip.

Inspect the combined diff for added code comments, including tests, scripts and delegated changes. Return any additions to implementation. Check the final combined tree against the approved task table. Confirm every task is complete, all implementation workers have returned and been reconciled, changed paths respect ownership, and shared-file/interface integration is correct. Worker passes alone do not establish combined correctness: run the planned integration/shared-contract checks and rerun checks invalidated by later edits. Serialize checks with conflicting mutable resources. Reuse still-valid task evidence rather than rerunning everything by default. Apply the approved selective testing approach; do not impose blanket TDD or a serial per-task review gate during verification.

For changed API contracts, check parity of request/query variables, selected fields, DTOs and realistic fixtures, and run executable request collections when applicable. Return gaps to implementation for missing/stale collections, fixtures or code; do not edit them during verification. For changed UI behavior, exercise the affected flow in a browser with controlled dependencies. For download/save changes, inspect the actual file bytes, row/content counts and format rather than trusting the extension or serialization unit tests. Cover relevant empty, cancellation, error and stale-result paths. State native-dialog or browser limits precisely.

When feasible, run the service and manually exercise the changed feature through its real entry point: the browser flow for UI work, or executable local requests/commands for API, CLI and backend work. Run the happy path and 1–2 obvious relevant edge cases selected from the changed behavior. Automated test/CI results alone do not satisfy this check. Record the tested revision (including uncommitted changes), local environment/setup, scenario, steps/inputs, expected and actual result, pass/fail and evidence paths under `<workspace.root>/.artifacts/`. Use screenshots or recordings for visible behavior and request/response captures, debug logs or debugger observations for nonvisual behavior; keep secrets out of evidence. For documentation-only changes with no runnable feature, state why product-flow captures do not apply and manually walk through the affected workflow/examples instead.

For experiments, force and confirm both A/control and B/treatment locally with equivalent inputs and environment. Record how each variant was selected and confirmed, capture labeled proof of each, and compare the observed behavior against the expected difference (or expected parity for a behavior-preserving rollout). A single variant or an unconfirmed flag setting is incomplete evidence.

Carry the manual-test results and artifacts into publish. Reuse evidence only while its tested code, inputs and environment remain applicable; rerun affected cases after changes invalidate it. Return failed cases or missing/stale required evidence through the implementation/verification loop. If the service cannot run, record the unavailable prerequisite, scenarios left unexecuted and actual results from available feature or other relevant checks. Block only when the missing run is explicitly required or prevents verification of an acceptance criterion. An explicit user waiver is a stated limitation, never a passing result.

Assert the behavior at its test layer: visible UI in component/browser checks, data/logic in unit/integration checks. Avoid test-only production counters or hidden state. Ignored/unrun tests are not passing coverage. Respect explicit reduced-scope waivers and repository test layout/commands.

Before publication, confirm the relevant local checks passed. The publish stage owns post-push CI waiting and readback: it must inspect the pipeline for the published commit, including required downstream jobs, before reporting delivery complete. A previous commit's green pipeline is not current evidence. For merged-result pipelines, verify the current source association and record both source and synthetic merge-result SHAs. Record the tested commit, pipeline/job links, and final statuses; do not claim a pending, skipped required, canceled, failing, or unavailable check passed. Explicit user waivers remain stated limitations, never green results.

Return code or test failures through the implementation and verification loop. Report infrastructure failures with their actual job evidence; do not assume they are unrelated to the change. Keep waiting/running CI distinct from completed verification, and report unavailable access as a factual blocker.

`ready`: acceptance criteria and required local checks, including feasible manual scenarios and applicable experiment captures, pass (or explicit waivers are stated); carry their evidence to publication. A publication contract is complete only after current-source required CI passes or an explicit waiver is reported. Local-only/no-commit contracts finish with verified local evidence and do not require a push or CI.
`gaps`: return to implement with the exact failed or missing check.
`handoff`: local checks are still running or a transient read-only failure prevents confirmation; resume verification without claiming completion. Post-push CI handoffs belong to publish.
`blocked`: corrupted workspace or required verification evidence cannot be accessed or obtained safely.
