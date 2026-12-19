# Five-pillar review

Every review produces this report during the review stage. When hosted actions are needed, the plan stage turns eligible items into exact proposed comments. Publication posts only comments a human has approved. This skill never approves, merges, or resolves the MR. The advisory verdict is not an approval.

Apply the checklists to the change under review. Skip a check the diff cannot affect, and say why it was not relevant. Do not audit the rest of the repository.

## Report shape

Include all of the following:

- An explicit result for each pillar: `pass`, `issue`, or `not verified`.
- The checks that were applied and found no issue.
- What could not be verified, and why.
- Relevant unit tests when a local command is feasible: the exact command and pass/fail, or why it was not run.
- One advisory verdict, exactly `no blocking issue found` or `blocking: <reason>`.

`pass` means the relevant checks were applied and no issue was found. List unverified items separately. Do not mark an unverified check as a pass. Use `not verified` for the pillar when a relevant check could not be completed and no issue was otherwise shown. Use `issue` when the pillar has one or more findings. Say which findings are advisory and which are blocking.

A local pass of the review (intended behavior verified, no required changes, no outstanding evidence requests) uses the verdict `no blocking issue found`. That pass does not approve the MR. Optional nits can accompany it.

## Proposed comments

Each proposed comment is exact text the human can approve or reject. Anchor it as `file:line@SHA` on the new side of the diff. The publication action keeps the existing fields: `path`, `line`, `side` (`new`), and `expectedHeadSha`. Use the old side only when the relevant line was removed, and say that in the anchor.

Start a non-blocking design or minor test-gap comment with `nit:`. Post a comment only after the human approves that exact text. Approval of comments does not approve, merge, or resolve the MR.

## What can block

Required changes still need a demonstrated failure introduced by the MR or a violation of its explicit contract. Record trigger, user or operational impact, evidence, and counter-evidence.

Two further cases may be required changes:

- Pillar 4: a demonstrated data-correctness bug. Show the wrong data, the schema, writer, or existing reader you checked, and the counter-evidence.
- Pillar 5: a missing test on a core acceptance point, or on a risky path (data loss, wrong data written, or silent failure). State the uncovered behavior, why it is core or risky, the anchor, and the test to add.

Design notes and minor test gaps stay advisory. Pillars 1–3 do not block on a suspicion. A pillar 1–3 finding is a demonstrated problem the MR introduces.

## Pillar 1 — Description match

Build a traceability matrix for every tracker requirement, acceptance criterion and MR-description claim. Mark each item:

| Mark | Meaning |
| --- | --- |
| `matched` | The diff at the reviewed head implements the item. Cite `file:line@SHA` on the new side. |
| `partial` | Part of the item is implemented. Cite what is present and what is absent. |
| `missing` | The item has no corresponding change. |
| `contradictory` | The implementation, MR description and tracker disagree. Name which pair disagrees. |
| `extra` | The diff changes behavior no claim asked for, or the story lists optional work this MR does not contain. Cite `file:line@SHA` for an extra implementation change. |

Compare the three sources explicitly. Record implementation-versus-MR, implementation-versus-story or acceptance criteria, and MR-description-versus-story even when the implementation matches the MR description. Keep optional or out-of-scope story work distinct from extra implementation. When the tracker was updated after the reviewed head, qualify the result as current alignment and do not invent the earlier text or silently choose a source.

Linked requirements are the saved current tracker description and dedicated acceptance criteria. When that text is absent or the tracker is inaccessible, say the requirements are unverified and do not give them a match pass. A standalone MR with no associated tracker is still reviewed against its title and description; state that boundary and do not invent a story.

Record every extra unrequested change in this table. It is a required change only when it is also a demonstrated problem or an explicit contract violation. Otherwise it stays in this table and may be an advisory comment. Publication still posts only comments a human has approved. This skill never approves, merges, or resolves the MR.

## Pillar 2 — Security

Check the changed code and configuration for:

- Input validation.
- Authorization and authentication.
- Secrets in code or config.
- Injection.
- Personal or sensitive data in logs.
- Dependency changes: versions, snapshots, and checksums.
- Unsafe defaults or flag exposure.

A finding needs a demonstrated problem this MR introduces: trigger, user impact, evidence, and counter-evidence. A clean applicable check is a pass, not a comment.

## Pillar 3 — Performance

Check mechanisms this change affects:

- New remote calls on a hot path: count per request, timeouts, retries, and fallbacks.
- Database, search, or cache query shape and index use.
- N+1 access.
- Metric tag cardinality.
- Allocation in loops.
- Cache key or TTL changes.
- For a Spark job: shuffles, join and broadcast choices, partitioning and skew, caching, driver-side collect, user-defined functions versus built-ins, output size, and write mode.

Select the checks the diff can affect. A finding needs a demonstrated problem this MR introduces: trigger, user impact, evidence, and counter-evidence. Distinguish a measured degradation from a static estimate. Do not invent timings. Obvious serialized I/O does not need a benchmark. A clean applicable check is a pass, not a comment.

## Pillar 4 — Design and data correctness

Compare the change with repository conventions and nearby implementations. Propose a comment only for one of these, each with an anchor, a short why, and a suggested change:

- (a) Hand-rolled code where the language or this codebase already has an idiomatic construct. Example: a manual enum parser where enumeration or sealed-trait helpers already exist, or a string literal where a named constant already exists.
- (b) Parsing, defaulting, and validation of config or arguments scattered across call sites instead of one typed config or settings type.
- (c) Logic duplicated here or already covered by an existing helper.
- (d) Manual operational steps the job could perform itself, such as a manual table-creation script or a manual migration.
- (e) Large inline logic, such as a complex join or branching, that would be clearer as its own service or class.
- (f) Context or dependencies threaded explicitly where this codebase uses implicit parameters or dependency injection.
- (g) Timezone and unit assumptions. Verify how timestamps, partition date or hour fields, and windows are stored (UTC versus local, such as Bangkok) and that filters use the same zone. Cite the schema, the writer, or an existing reader.

Prefix non-blocking comments with `nit:`. Keep pure-style nits few. These notes are advisory. A demonstrated data-correctness bug, including a zone or unit mismatch that writes or filters the wrong data, can block. Ground a suggestion in a specific repository example or a concrete maintenance or correctness cost. Label pre-existing debt as pre-existing and keep unrelated cleanup out of the review.

## Pillar 5 — Test gaps

Build a coverage map from each feature, behavior, and acceptance point to tests. Take the points from pillar 1 and from behavior the diff actually adds or changes. Include tests in the diff and existing tests. Cite each test as `file:line@SHA`. Mark each point `covered`, `partially covered`, or `not covered`. Report the ratio, for example `5/7 covered`.

Check especially:

- Each new mode, flag, or parameter value: default, blank, and invalid.
- Error and fallback paths: a failed remote call, empty input, and write failure.
- Boundaries: time windows, timezone edges, pagination, and empty or large sets.
- Changed config or schema.
- Regressions of behavior the MR claims to preserve.

Flag a test that exists but does not assert the claimed behavior. Treat that point as not covered.

For each real gap, propose a comment anchored at the uncovered code line, or the nearest test line when the code line is not on the diff. Name the missing scenario and the concrete test to add, in given/when/then form. Group small gaps into one comment.

A gap on a core acceptance point, or on a risky path (data loss, wrong data written, or silent failure), can block. Minor gaps are advisory and use the `nit:` prefix. Always request a missing observed result for a material scenario, including when the diff is clean. An existing discussion that already asks for the same proof stays the evidence request. Link it instead of adding a second comment.

## Unit tests

Run feasible relevant unit tests in the pinned checkout. A re-review can reuse a prior run when its source, dependencies, command, fixtures and applicable contract still match. Record its provenance. Do not commit, push, reset, or edit product code. Record the exact command and whether it passed or failed. When the command needs a missing toolchain, credentials, or a mutation of tracked files, do not run it. Say why. Green or pending CI does not replace this record, and CI does not gate the review.

## Re-review

On every re-review, refresh the description, linked requirements, and evidence, even when the SHA is unchanged.

When the MR owner or another human replies in a thread this review started, read that reply. Use the discussion and action IDs already recorded for this review to recognize the thread. For each such thread, say whether the reply addresses the concern. Propose the exact follow-up reply, or mark the thread `resolve-ready`. `resolve-ready` is a local recommendation. Do not resolve the thread.

## Intended decisions

When the human rejects a proposed comment as an intended decision, record that decision in the existing task record. Do not propose that comment again on a later review of the same MR. A new diff that reopens the same defect with new evidence is a new finding. Say how the new evidence differs.
