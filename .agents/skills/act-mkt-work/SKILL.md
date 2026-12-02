---
name: act-mkt-work
description: Implement a feature, fix, single story or entire epic. Plan and verify reviewable changes across the repositories needed for the requested scope.
---

# Work

Implement the user's selected scope from a direct request or backlog. A story covers its own criteria; an epic covers every child, dependencies and the combined journey, with evidence for the user's launch decision. Later steering updates the same task.

## Load and execute

Read only the current stage and references needed for its decisions. Execute bundled helpers by absolute path or from this skill root; do not load their implementation into context unless debugging or adapting them. References and templates hold detailed contracts once; retain readable evidence paths rather than copying full artifacts between workers. This package's helpers install independently; MR delivery also requires `act-mkt-mr-review`.

| Need | Read/use when needed |
| --- | --- |
| Inspect code | [Local code access](generic/local-code-access.md): local clones and `rg` |
| Host operations | [Host CLI](generic/host-cli.md): `glab`/`gh`, including managed proxy handling |
| Bind repositories/resume paths | [Task workspace](generic/task-workspace.md) and `task-workspace.py` |
| Save stage/action progress | [Checkpoint CLI](generic/task-context.md): validated atomic updates |
| Explicit cleanup request | [Cleanup](generic/cleanup.md): remove tracked resources and owned artifacts; never enroll reused checkouts |

## Workspace and continuation

Capture the absolute invocation directory before changing cwd; it is not repository authority. Resolve repositories from complete requirements and verified identities. New tasks use `<invocation-directory>/<ticket-ID-or-short-summary>/`; explicit locations and recorded continuations take precedence. Register a new empty root with `cleanup-workspaces.py register-root` before adding artifacts. Keep artifacts in `.artifacts/`, discovery clones in `.sources/`, approved worktrees beneath the root, and context/helper state at the root. Carry the registered cleanup ledger into resource-creating workers; preserve externally required canonical/review destinations and a local copy.

Use the workspace guide's manifest and work-to-comment handoff as the canonical field contract. Persist `.task-context.json` after preparation and every stage/write checkpoint: scope/decisions, approved plan/version and evidence, repository identities/revisions/dirty baselines, cleanup ledger, full sources, checks, confirmed/unconfirmed actions and exact remaining work. Bind every review identity to this context and known execution handles; unknown handles stay null and credentials stay out. Subsequent `act-mkt-mr-comment` runs reuse those paths, including from another conversation. Publication alone creates no scheduler or reminders.

Resume by reconciling actual state and recorded human decisions. Preserve source wording, order and identities; retrieve missing pages/chunks before deciding. Do not replay completed actions or duplicate tasks. Revalidate base/head before edits and publication. Reconcile ambiguous writes before retrying; transient failures use bounded retries with retained progress. Stale evidence follows recovery routes; `blocked` requires an actual missing prerequisite or unsafe continuation.

## Decisions and execution

- Build the complete [plan template](generic/plan-template.md) and use the [conversation approval procedure](generic/approval-review.md). Present outcome, acceptance criteria, architecture/data-flow visual, TDD/concurrency overview, separate E2E methods and exact authorized actions. Collect all user-resolvable decisions in that gate. Feedback revises the same artifact; explicit human approval advances automatically. A tool/mode change or bot response is not approval.
- Honor existing authorization and scoped user exceptions, including direct small-fix instructions. Do not ask again between approved tasks. Re-present only materially invalidated scope/actions while continuing independent approved work. Integrate relevant workflow steps without restarting or widening the task.
- Use available models/effort suited to each task; table values are guidance. Respect explicit user choices. Missing model introspection/selection is not a blocker; use the configured default without claiming a verified identity.
- The parent coordinates fresh bounded workers and owns shared-file integration and Git/index operations. Workers return evidence rather than recursively replacing themselves. Give each the request, current stage, approved plan/evidence, repository cwd/base/head, exclusive paths, full-source references, checks and expected outcome.
- Normally run 2–3 independent ready implementers within capacity. Dependencies, shared interfaces, overlapping paths and mutable test resources determine sequencing. If delegation is unavailable, continue inline and record the fallback. Verify worker diffs and the combined tree before independent verification.
- Make the smallest complete change using repository conventions and existing owners/helpers. Keep behavior and tests reviewable in their owning repository; track stack and cross-repository dependencies in the plan. Reference repositories stay read-only; preserve unrelated edits and staging.
- Never add code comments, including in scripts, tests or delegated changes. Reuse feature/E2E coverage; add focused unit tests only for distinct gaps or explicit mandates. Use TDD where a failing behavioral test helps and relevant validation for docs/config. Do not import blanket TDD or a serial per-task approval workflow.
- Lead reports with the outcome and concise tables/bullets. Preserve required fields, evidence, limitations and handoffs; link supporting detail. Applicable real-entry-point checks and current-source CI are delivery requirements, as defined by verify/publish.
- A publishable MR requires reviewer-accessible proof of the changed behavior at its current source revision. Tests and CI supplement that proof. Follow [feature proof](references/feature-proof.md) when planning and verifying each changed surface. Missing, stale, failed or inaccessible required proof stops MR delivery; an explanation of why a runnable feature was not exercised is not proof.
- After each MR is created and its proof is read back, run `act-mkt-mr-review` on that exact MR/head as an author-side review. If it is unavailable, install it from the verified skill source or block ready handoff; do not silently skip review. Address blocking findings and evidence requests through implement → verify → publish, then review the updated head. Carry the five-pillar verdict and advisory notes in the handoff. Do not approve or merge the MR on the user's behalf.

## Stages

Dispatch each declared route automatically, including recovery and continuation. Stop at a required human decision or factual blocker; an unfinished stage retains its checkpoint.

| Stage | Prompt | Model guidance | Thinking guidance | Outcomes |
| --- | --- | --- | --- | --- |
| intake | [intake.md](workflows/intake.md) | fast economical | low | `ready` → plan; `blocked` → terminal report; `handoff` → intake |
| plan | [plan.md](workflows/plan.md) | strong reasoning | high | `ready` → plan review, then prepare-workspace on approval; `gaps` → intake; `blocked` → terminal report; `handoff` → plan |
| prepare-workspace | [prepare-workspace.md](workflows/prepare-workspace.md) | fast economical | low | `ready` → implement; `gaps` → plan; `blocked` → terminal report; `handoff` → prepare-workspace |
| implement | [implement.md](workflows/implement.md) | balanced | medium | `ready` → verify; `refresh` → plan; `blocked` → terminal report; `handoff` → implement |
| verify | [verify.md](workflows/verify.md) | balanced | medium | `ready` → publish; `gaps` → implement; `blocked` → terminal report; `handoff` → verify |
| publish | [publish-remote.md](workflows/publish-remote.md) | fast economical | low | `ready` → done; `done` → local report; `gaps` → implement; `refresh` → plan; `blocked` → terminal report; `handoff` → publish |
