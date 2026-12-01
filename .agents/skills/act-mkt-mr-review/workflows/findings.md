# Stage: review

Use the request and complete fetch evidence. Review locally without publishing or editing product code; CI never gates review.

Before the diff, read title/description/linked requirements and enumerate their claims. Flag ambiguity or conflict that affects the verdict, resolving material interpretation with the user while continuing independent evidence work. Show base/head and a concise approach in conversation: acceptance criteria, five pillars, boundaries and planned checks (including feasible unit tests), with a useful flow diagram. This read-only approach is not a separate approval gate.

## Evidence and judgment

- Compare `git diff <base_sha>...<head_sha>` and `git show <base_sha>:<path>`. Trace affected callers, consumers, schemas, configuration and tests with `rg`; a diff alone is insufficient. Follow [local code access](../generic/local-code-access.md) for additional consumer repositories, pinning the contract/rollout-relevant revision. Default-branch HEAD alone does not prove compatibility; record the limitation.
- Prioritize supported behavior, explicit new-feature contracts, auth/session boundaries, asynchronous state, completeness, empty/error paths, security and data loss. Validate suspicions with focused reproduction, realistic fixtures, source trace or measurements against actual selected fields and request/response contracts. Green CI does not disprove a defect.
- Trace affected performance mechanisms: I/O, batching/concurrency, queries/indexes, rendering/refetches, blocking, cache use, work/memory bounds, retries/timeouts and fan-out. Distinguish measurements from estimates with scale and assumptions; never invent timings. Obvious serialized I/O needs no benchmark.
- Compare repository guidance, nearby responsibilities, names, helpers and ownership. Ground maintainability suggestions in a concrete example or cost; extract meaningful responsibilities, not arbitrary fragments. Identify pre-existing debt against base and keep unrelated cleanup outside scope.
- Deduplicate by root cause and current discussions/fixes. Assess human replies on threads this review started; propose follow-up or `resolve-ready`, never resolve. Respect recorded intended decisions unless new evidence reopens a defect, explaining the difference.

## Five-pillar report

Apply every relevant checklist and the report/required-change rules in [five-pillar review](../generic/review-pillars.md): description match, security, performance, design/data correctness, and test gaps. This reference defines coverage marks/ratio, pass versus unverified, blocking versus advisory, exact comment expectations and re-review behavior; do not duplicate its schema.

For material scenarios, inspect observed test results and verify revision applicability. Plans, bare CI badges and “not run” do not prove behavior. Request the specific missing/inaccessible/stale result even on a clean diff; reuse an existing request rather than duplicating it. A demonstrated failure follows the finding path.

Run feasible relevant unit tests in the clone; record exact command/result or why unavailable. Do not commit, push, reset or mutate tracked product files to run tests. Required findings must include severity, tight `file:line@SHA`, trigger, baseline/new contract, demonstrated impact, evidence/counter-evidence, concrete fix and verification limits. A core/risky test-gap block instead identifies uncovered behavior, why it matters and a given/when/then test; no already-failing test is required. Keep uncertainty outside publishable findings. Optional nits name location, repository evidence, maintenance benefit and concrete change.

`ready`: report complete, including empty required-change/nit/evidence-request lists and exactly `no blocking issue found` or `blocking: <reason>`. Missing author proof proceeds as an evidence request. `gaps`: existing host data omitted from fetch; name it. `handoff`: transient read failure. `blocked`: decision-critical evidence cannot safely be obtained.

## Required response

# Completed

MR/base/head, five-pillar report, advisory verdict, checks with no issue, unverified checks, unit-test result/reason, distinct findings/nits/evidence requests, proof references and limitations.

# Remaining

exact missing evidence/work, or None.
