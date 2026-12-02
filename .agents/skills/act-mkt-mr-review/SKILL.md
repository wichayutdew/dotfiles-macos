---
name: act-mkt-mr-review
description: Review an assigned PR/MR directly or review a software factory story or epic’s MRs for correctness, security, performance, repository maintainability and test evidence. Report five pillars and an advisory verdict; never approve the MR.
---

# MR Review

Review assigned MRs directly from their linked requirements; no prior investigation, tracker epic or author checkout is required. For a story/epic, use the work handoff to cover its selected MRs and dependencies. Return per-MR advisory verdicts to the requester/author. Never approve, merge or resolve an MR.

When `act-mkt-work` invokes this skill immediately after publishing an MR, use author-side mode: fetch the exact MR/head and complete the five-pillar findings, then return the local verdict, blocking findings, evidence requests and advisory notes to work. Do not draft or publish reviewer comments in this mode; work fixes its own findings and reruns review at the updated head. A separate user request to publish comments follows the normal plan and approval gate.

## Load and execute

Read only the current stage and references needed for that operation, not every workflow or helper implementation. Execute shipped helpers directly; use their command contracts or `--help` for inputs. All resources are local to this package; no sibling installation is required. Run commands from the skill root or use absolute helper paths. Markdown links resolve from their containing document.

Lead chat with the verdict, acceptance criteria, exact proposed actions and material limits. Link complete artifacts; use tables or a small diagram when useful. Preserve requested detail, evidence and machine-readable fields.

## Workspace and evidence

Resolve canonical host/project/review identity to its recorded root before writing. Recover a missing mapped context; do not substitute the invocation directory. For a verified new review, create `<invocation-directory>/mr-<number>/` or a unique descriptive root, then immediately run `python3 /absolute/skill/scripts/cleanup-workspaces.py register-root <absolute-root>` before artifacts or clones.

Keep task files in `<root>/.artifacts/`, read-only clones in `<root>/.sources/`, and the checkpoint at `<root>/.task-context.json`. For a shared factory root, use dedicated host/project/review subdirectories as `<review-artifacts>` and `<review-sources>`; preserve other entries. Honor recorded/custom destinations and required external copies, retaining a local copy. Do not move existing tasks or write beside the root.

Carry the cleanup ledger into every worker; new-root workers set `ACT_MKT_CLEANUP_LEDGER=<root>/.artifacts/cleanup-ledger.json` and `ACT_MKT_REGISTER_LEDGER=1`. Track newly created resources, never enroll reused checkouts. An explicit cleanup request takes the [cleanup-only route](generic/cleanup.md), including the owned root and artifacts. Use [local code access](generic/local-code-access.md) and [host CLI](generic/host-cli.md) when needed.

Keep complete sources inline or in stable readable references, preserving identities and ordering. Read missing pages/chunks before deciding; previews and summaries are not proof. Handoffs carry references rather than repeated diffs.

## Continuation and delegation

Use the [checkpoint CLI](generic/task-context.md) after stages/actions. Retain requirements, boundaries, accepted decisions, stage, approved artifact/digest and human evidence, review/clone/base/head identities, full-source references, checks, cleanup ledger, confirmed/unconfirmed action IDs and exact remaining work. Record human-rejected intended decisions so later reviews do not repeat them. Keep known execution handles, unknown values as null, and no credentials.

Follow the stage routes automatically. Resume the same scope, root and artifact after compaction or continuation; reconcile actual state and existing approval before acting. Apply steering to that record, integrating relevant workflow steps without replaying completed work or expanding authority. Explicit scoped user instructions override redundant skill gates. Refresh stale base/head or evidence; re-present only changes that invalidate approval and continue unaffected approved work. Authorized rebase/continuation remains authorized. Retry transient failures with bounded backoff; reconcile uncertain writes before retrying. A factual blocker ends only work that cannot safely continue.

The parent dispatches fresh subagents for bounded stage/recovery tasks, reviews their evidence and owns subsequent routes. Workers do not recursively delegate their assigned task. Give each worker the request, scope/current stage, approved artifact/evidence when required, workspace/review identities, source references, checks and expected outcome. Run independent work concurrently without conflicting edits; dependent work is sequential. Choose available models/effort by complexity, quality, latency and cost, respecting user choice and runtime limits; stage guidance is advisory. Unknown model identity is not a blocker; never claim an unverified model/tier. If dispatch/model controls are unavailable, use the configured model or continue inline and record the fallback.

CI is context only: never poll it, wait for green or gate review/comment publication on its status.

## Stages

| Stage | Prompt | Model guidance | Thinking guidance | Outcomes |
| --- | --- | --- | --- | --- |
| fetch | [fetch.md](workflows/fetch.md) | fast economical | low | `ready` → review; `blocked` → terminal report; `handoff` → fetch |
| review | [findings.md](workflows/findings.md) | strong reasoning | high | `ready` → local verdict in author-side mode, otherwise plan; `gaps` → fetch; `blocked` → terminal report; `handoff` → review |
| plan | [plan.md](workflows/plan.md) | fast economical | low | `ready` → plan review, then publish on approval; `done` → local verdict and outstanding items; `refresh` → fetch; `gaps` → review; `blocked` → terminal report; `handoff` → plan |
| publish | [publish-approved.md](workflows/publish-approved.md) | fast economical | low | `ready` → done; `done` → local report; `refresh` → fetch; `blocked` → terminal report; `handoff` → publish |

## Review approval gate

At plan, fill the [complete template](generic/plan-template.md) and follow [conversation approval](generic/approval-review.md). Present the advisory verdict, five-pillar results, acceptance criteria, useful diagram, exact comments/actions and all material uncertainties in one review; link detailed evidence. Discuss corrections, then obtain explicit human approval of the current artifact and exact publication actions before publishing. Feedback revises the same gate. A tool acknowledgment, running session or mode switch is not approval; use native Plan mode when available, without claiming the skill can switch host mode. Continue approved routes without routine reconfirmation, raising only new material decisions that block dependent work. An advisory verdict never approves the MR.
