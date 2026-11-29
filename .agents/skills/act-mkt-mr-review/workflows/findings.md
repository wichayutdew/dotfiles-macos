# Stage: review

Use the invoking request and complete source evidence, inline or through the evidence references defined in SKILL.md.

---

Review the fetched change for demonstrated introduced regressions, compatibility failures, security or data-loss risks, performance degradation, or violations of an explicit new-feature contract. Review maintainability in the surrounding repository as well. Do not publish or edit product code.

Input: `the invoking request`
Evidence: `{{last.summary}}`

CI does not gate this stage: review the available code now and report relevant CI context without waiting for green checks. Required changes need a demonstrated failure introduced by the MR or a violation of its explicit contract. Report evidenced maintainability improvements as optional nits.

## Validate the description first

Before inspecting the diff, read the current MR description. Extract its intended behavior, scope, and acceptance criteria. Cross-check them with linked requirements where available. If the description is empty, ambiguous, or conflicts with those requirements, record the gap and seek clarification where it affects the verdict. Continue with independently verifiable risks.

Inspect the attached or linked test results for the changed flow. Match each material scenario to an observed result and confirm that the evidence applies to the reviewed source revision. A UI screenshot, API exchange, sanitized log, or feature/E2E report can demonstrate the outcome. Record missing, inaccessible, or stale proof and request the specific scenario and result the author should attach. A test plan, bare CI badge, or “not run” entry leaves that scenario unverified. An observed failure with a demonstrated code cause follows the finding path.

## Show the read-only approach

Before substantive review, show the current base/head and a concise coverage outline in the active conversation: the intended behavior/acceptance criteria, affected flow (a small Mermaid diagram when useful), boundaries and planned evidence checks. This is a visible approach, not a separate mandatory approval gate for already requested read-only review. Resolve material interpretation questions with the user; continue independent evidence work. Exact finding/comment approval happens after validation in the plan stage.

## Review method

- In the local clone from fetch (`<review-sources>/<repo-name>`, detached at head), compare base and head with `git diff <base_sha>...<head_sha>` and `git show <base_sha>:<path>`. Trace changed code into callers, consumers, response models, configuration and tests with `rg` (search guidance in [Local code access](../generic/local-code-access.md)); a diff alone is insufficient. When a caller/consumer lives in another repository, sync it into `<review-sources>/<other-repo>` per [Local code access](../generic/local-code-access.md) at the revision relevant to the supported contract or intended rollout, and record that association plus repo and SHA with the finding's evidence. If only default-branch HEAD is available, state that limitation; it alone does not establish compatibility with the reviewed change.
- Prioritize broken supported behavior, compatibility/schema drift, auth/session boundaries, stale asynchronous results, pagination/completeness, empty/error paths, and introduced security or data-loss failures. For new functionality, use its explicit contract rather than inventing prior behavior.
- Follow performance mechanisms affected by this change: per-item I/O, lost batching/concurrency/connection reuse, query/index changes, repeated rendering/refetches, blocking, cache behavior, unbounded work/memory, retry/timeout budgets and fan-out. Select relevant checks; do not perform a whole-repository audit.
- Validate suspicions with a focused reproduction/test, source trace, or measured comparison. Check realistic fixtures against actual selected fields and request/response contracts; green CI alone does not disprove a defect.
- Distinguish measured degradation from a static estimate. Explain the mechanism, supported input scale and assumptions; do not invent timings. Obvious serialized I/O need not wait for a benchmark.
- Read applicable repository guidance and comparable implementations outside the diff. Look at how nearby features divide responsibilities, name domain operations and share common behavior. For a tangled function, identify a meaningful responsibility to extract. For duplication, check existing helpers, callers and module ownership before recommending reuse or extraction.
- Compare with the base to identify pre-existing debt. Label observations relevant to the affected flow as pre-existing and explain their connection. Keep unrelated cleanup outside the review. Ground style or architecture suggestions in a specific repository example or concrete maintenance cost.
- Check existing discussions and current fixes. Report one finding per root cause; do not repeat an already-addressed issue or manufacture a finding to fill a quota.

## Finding contract

For every required change, provide severity, changed path and tight line anchor, trigger, baseline versus changed behavior (or new-feature contract), concrete user/operational impact, evidence and a concrete fix direction identifying the affected code or behavior and how the author can verify the correction. Set priority by demonstrated impact and plausible exposure, not preference. Keep uncertain suspicions out of publishable findings and state material verification limits separately.

`ready`: validated findings are complete; proceed to plan.
For each optional nit, name the location, cite a comparable path/symbol or supporting code, explain the maintenance benefit, and suggest a concrete improvement. Use a path and symbol for observations outside the diff.

Return `ready` with distinct lists of required changes, optional nits and outstanding evidence requests, including empty lists. Include the MR URL, reviewed SHA, inspected proof references, coverage and limitations. A missing author-provided result goes to plan as an evidence request.
`gaps`: the fetch packet omitted existing host data needed for review. Name exactly what to retrieve.
`handoff`: transient read failure with captured evidence retained.
`blocked`: decision-critical evidence cannot be obtained safely.

## Required response

# Completed
<MR URL, reviewed base/head, required changes with fix guidance, optional nits with repository evidence, evidence requests, proof references, verification coverage and limitations>

# Remaining
<exact missing evidence/work, or None.>
