# Stage: review

Use the request and complete fetch evidence. Review locally without publishing or editing product code; CI never gates review.

Use the requirements saved at fetch to select checks. For re-review, first compare the prior and current base, head, requirements, discussions and proof. Carry forward checks whose inputs and exercised path still match. Rerun checks affected by the delta, including consumers outside the diff. Resolve interpretation with the user when it would change the verdict, and continue independent evidence work. Include base, head, scope and material limitations with the findings. A diagram is useful when it explains a changed flow.

## Evidence and judgment

- Compare `git diff <base_sha>...<head_sha>` and `git show <base_sha>:<path>`. Trace affected callers, consumers, schemas, configuration and tests with `rg`; a diff alone is insufficient. Follow [local code access](../generic/local-code-access.md) for additional consumer repositories, pinning the contract/rollout-relevant revision. Default-branch HEAD alone does not prove compatibility; record the limitation.
- Prioritize supported behavior, explicit new-feature contracts, auth/session boundaries, asynchronous state, completeness, empty/error paths, security and data loss. Validate suspicions with focused reproduction, realistic fixtures, source trace or measurements against actual selected fields and request/response contracts. Green CI does not disprove a defect.
- Trace affected performance mechanisms: I/O, batching/concurrency, queries/indexes, rendering/refetches, blocking, cache use, work/memory bounds, retries/timeouts and fan-out. Distinguish measurements from estimates with scale and assumptions; never invent timings. Obvious serialized I/O needs no benchmark.
- Compare repository guidance, nearby responsibilities, names, helpers and ownership. Ground maintainability suggestions in a concrete example or cost; extract meaningful responsibilities, not arbitrary fragments. Identify pre-existing debt against base and keep unrelated cleanup outside scope.
- Deduplicate by root cause and current discussions/fixes. Assess human replies on threads this review started; propose follow-up or `resolve-ready`, never resolve. Respect recorded intended decisions unless new evidence reopens a defect, explaining the difference.

## Five-pillar report

Apply every relevant checklist and the report/required-change rules in [five-pillar review](../generic/review-pillars.md): description match, security, performance, design/data correctness, and test gaps. This reference defines coverage marks/ratio, pass versus unverified, blocking versus advisory, exact comment expectations and re-review behavior; do not duplicate its schema.

For a material user, API or event outcome, use the [acceptance evidence guide](../generic/acceptance-evidence.md) to distinguish a code match, a test assertion and an observed result. Verify proof at each changed boundary. Reuse an existing request for missing or stale proof and test a demonstrated failure against the finding criteria.

Run feasible relevant unit tests in the clone; record exact command/result or why unavailable. Do not commit, push, reset or mutate tracked product files to run tests. Required findings must include severity, tight `file:line@SHA`, trigger, baseline/new contract, demonstrated impact, evidence/counter-evidence, concrete fix and verification limits. A core/risky test-gap block instead identifies uncovered behavior, why it matters and a given/when/then test; no already-failing test is required. Keep uncertainty outside publishable findings. Optional nits name location, repository evidence, maintenance benefit and concrete change.

`done`: return the report for author-side or local-only review, or when no new hosted action remains. `ready`: proceed to plan for new hosted actions. Use explicit required-change, nit and evidence-request lists and exactly `no blocking issue found` or `blocking: <reason>`. Missing author proof proceeds as an evidence request. `gaps`: existing host data omitted from fetch; name it. `handoff`: transient read failure. `blocked`: decision-critical evidence cannot safely be obtained.

## Required response

Lead with the advisory verdict. Use a compact pillar table when it helps compare coverage, then separate required changes, evidence requests and nits into short lists. Link full traces. Use a diagram when it explains a changed path. For example, a blocking finding names the failed action, impact and fix, then links the exact line and evidence.

# Completed

MR/base/head, five-pillar report, advisory verdict, checks with no issue, unverified checks, unit-test result/reason, distinct findings/nits/evidence requests, proof references and limitations.

# Remaining

exact missing evidence/work, or None.
