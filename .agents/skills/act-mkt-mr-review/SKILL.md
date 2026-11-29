---
name: act-mkt-mr-review
description: Review an assigned PR/MR directly or review a software factory story or epic’s MRs for correctness, security, performance, repository maintainability and test evidence.
---

# MR Review

Run `scripts/...` commands from this skill root (beside `SKILL.md`) or use absolute paths. Markdown links are relative to their containing document.

## Concise output

Apply this format to plans, reports, reviews, replies and chat responses:

- Lead with the answer, verdict or decision in one short sentence.
- Prefer compact tables for comparisons, findings, tasks, risks and validation results; keep cells brief.
- Prefer a small Mermaid diagram for flows, dependencies or interactions when it makes the relationships clearer. If the destination cannot render Mermaid, use a concise numbered flow or bullets.
- Put necessary detail in short bullets, one point each. Use short prose only for nuance that needs it; keep simple answers to a sentence or a few bullets.
- Let each table or diagram replace the equivalent prose. Include only visuals that explain the content.
- Preserve technical facts, evidence links, material limitations, required handoffs and complete required artifact or machine-readable fields. Honor explicitly requested detail; link supporting evidence instead of repeating it. Use plain, concise language without requiring a separate brevity skill.

## Local resources and cleanup

This package includes its own [local code access](generic/local-code-access.md), [host CLI](generic/host-cli.md), and [cleanup script and instructions](generic/cleanup.md); no sibling skill installation is required. Track every newly created clone/worktree. When the user says “clean everything up”, take the cleanup-only route and delete all tracked local resources, including recent clones, using the shipped cleanup helper. Carry the cleanup ledger path in every checkpoint; do not enroll reused existing checkouts.

## Task artifact location

Immediately after creating a new, empty task root, run `python3 /absolute/skill/scripts/cleanup-workspaces.py register-root <absolute-root>` before creating task artifacts or repositories. This creates the owned task ledger and registers the root even when no Git repository is needed. A continuation reuses its recorded root and must not register it as new. On an explicit cleanup request, use the cleanup helper to remove the complete owned task root, including all artifacts.

For a new task, establish one absolute task root before writing any files. Keep all task-specific plans, manifests, references, evidence, reports, scratch files, review actions and cleanup records under `<root>/.artifacts/`, repository checkouts under `<root>`, and the canonical `.task-context.json` checkpoint at the root. Set `ACT_MKT_CLEANUP_LEDGER=<root>/.artifacts/cleanup-ledger.json` and `ACT_MKT_REGISTER_LEDGER=1` in every worker that creates resources. Record the root and ledger in the task checkpoint and reuse them on continuation. Never place task files beside the task root. A user-specified canonical destination or an instruction requiring an external review copy remains authoritative; record it and keep a local copy in the root. Do not move existing tasks or override their recorded paths.

## Workflow direction

Use the MR identity from the user’s request or the work handoff. An assigned review starts directly from the MR and its linked requirements, without a preceding investigation, tracker epic or author checkout. Return the verdict to the assigned reviewer. For factory work, review each MR in the requested story or epic against its actual target and applicable acceptance criteria. Use the work handoff to check evidence across dependent MRs and return per-MR results to the author for follow-up.

Capture the invocation directory and resolve each canonical host/project/review identity to its recorded task root first. Recover a missing mapped context. For a new standalone review, verify the identity and create `<invocation-directory>/mr-<number>/` or a unique descriptive task root. Store evidence, plans and publication actions in `<root>/.artifacts/` and read-only clones in `<root>/.sources/`. In a shared factory root, use dedicated subdirectories under each, keyed by host, project and review number. Pass these paths as `<review-artifacts>` and `<review-sources>` to stages. Preserve other MRs’ artifacts and checkpoint entries. Use [Host CLI](generic/host-cli.md) for host operations and [Local code access](generic/local-code-access.md) for code.

Execute the linked stages sequentially and automatically. Carry the invoking request and complete source evidence forward using the continuation contract below. After each stage, immediately dispatch its declared outcome route without returning control to the user. `gaps` and `handoff` follow their declared recovery routes automatically.

Collect known user decisions, required authorizations and publication choices in the complete plan-review gate below. After approval, continue every authorized route without routine reconfirmation. If a new material decision or required user action prevents dependent work, raise only that item through the applicable review or clarification route and continue independent approved work. Preserve explicit user exceptions within their stated scope; changed assumptions follow the recovery contract below.

A `blocked` outcome is terminal only when safe continuation is impossible: report the factual blocker, never bypass required evidence, access, authority, or safety checks. Report recoverable stale evidence through the declared recovery route instead.

CI status is context only: do not poll CI, wait for green checks, or block review/comment publication on pending, failed, skipped, or unavailable CI. Publish only within the approved review contract.

## Model selection and task delegation

- Use your judgment to choose an available model and supported thinking effort for each task, balancing complexity, quality, latency and cost. The stage table gives starting guidance, not eligibility requirements; adjust it when the task or results warrant it. Respect an explicit user model choice and actual runtime restrictions.
- The parent agent coordinates the workflow. Spawn a fresh subagent for each bounded task, including stage work, implementation slices, reviews and recovery tasks. This skill authorizes task delegation; it does not approve a plan or authorize publication. A worker assigned a bounded task completes it and returns evidence to the parent rather than recursively spawning a replacement for itself.
- When model selection is exposed, choose a suitable model from the available options. When model selection or parent-model introspection is unavailable, launch the subagent with its configured/default model and continue. An unknown parent model, unavailable tier catalog or inability to switch models inline is not a blocker. Do not claim a model identity or tier was verified when it was not.
- If subagent tools are unavailable or dispatch fails, continue the task inline using the available model and briefly record the fallback. Report a blocker only when a real task prerequisite, runtime restriction or required authorization prevents safe progress.
- Give each worker the original request, bounded scope, applicable stage prompt, approved plan and approval evidence when required, local clone path/SHA, base/head, full-source references, relevant checks and expected outcome. The parent dispatches subsequent routes and remains accountable for reviewing diffs, checking evidence and reporting results.
- Run independent tasks concurrently when they can avoid conflicting edits; run dependent stages and tasks sequentially. Preserve the approval gates, workspace restrictions and publication contract across every handoff.

## Review focus

Validate the MR description and test evidence before inspecting code. Review correctness, security and performance against the supported behavior. Compare the affected flow with repository conventions and related implementations for actionable maintainability nits. Give a concrete fix direction for each finding. Always ask for missing test results, including when the diff is clean.

Hand back the canonical MR URL, reviewed SHA, findings requiring changes, outstanding evidence requests, optional nits and proof references. Pass a completed review when the intended behavior is verified and no required changes or evidence requests remain. Optional nits can accompany a pass. On re-review, refresh the description and evidence even when the SHA is unchanged. A completed review with no publication actions can finish locally.

## Continuation and recovery

- Keep one resumable task record in the conversation or an approved artifact: current requirements and boundaries, accepted decisions, stage, canonical plan/version or digest, explicit approval evidence, local clone path/SHA, base/head, full-source references, checks, completed/unconfirmed action IDs and exact remaining work. Persist this state in `<root>/.task-context.json`, including the canonical review identity, task root, approved artifact version, discussion/action IDs and CodeMaster workspace/session and Codex thread references when known. Missing optional handles remain explicitly unknown; never invent them or store credentials. This permits later scheduled runs to resume the same review without duplicate publication. Template variables denote those artifacts; they do not require a particular orchestrator.
- Complete evidence may be inline or in stable, readable full-content references. Preserve original source ordering and identities; read missing chunks/pages before deciding. A summary or truncated preview is not source proof. Carry references rather than duplicating entire diffs at every handoff.
- Resume the same approved artifact/scope after compaction or continuation. Reconcile actual state first; consume the existing user decision and current artifact version before reopening. Feedback revises the same gate; approval advances execution without another nudge.
- Apply later user corrections and related additions to the same task record, scope, checks and publication contract. When another workflow becomes relevant, integrate its necessary steps into that task without restarting completed stages, duplicating active work or expanding authorization. An explicit instruction to make a small scoped fix directly takes precedence over a redundant skill gate. Revalidate base/head before edits and publication; refresh stale evidence. Re-present affected scope when requirements, verdicts, publication actions or base assumptions invalidate its approval; continue unaffected approved work when its prerequisites remain valid. A user-authorized rebase/continuation remains authorized.
- Follow declared recovery routes automatically. Retry transient failures with bounded backoff and retained progress; repeated failure without new evidence is a factual blocker. Reconcile ambiguous writes before retrying. Never turn recovery into authority for unrelated edits or remote actions.

## Stages

| Stage | Prompt | Model guidance | Thinking guidance | Outcomes |
| --- | --- | --- | --- | --- |
| fetch | [fetch.md](workflows/fetch.md) | fast economical | low | `ready` → review; `blocked` → terminal report; `handoff` → fetch |
| review | [findings.md](workflows/findings.md) | strong reasoning | high | `ready` → plan; `gaps` → fetch; `blocked` → terminal report; `handoff` → review |
| plan | [plan.md](workflows/plan.md) | fast economical | low | `ready` → plan review, then publish on approval; `done` → local verdict and outstanding items; `refresh` → fetch; `gaps` → review; `blocked` → terminal report; `handoff` → plan |
| publish | [publish-approved.md](workflows/publish-approved.md) | fast economical | low | `ready` → done; `done` → local report; `refresh` → fetch; `blocked` → terminal report; `handoff` → publish |

## Review approval gate

Build the complete artifact using this skill’s [plan template](generic/plan-template.md), preserving its required headings and fields. Before `plan` continues with `ready`, save that full artifact and present an actionable review in the active conversation: verdict, acceptance criteria, a useful diagram and exact proposed comments/actions. Keep detailed evidence and execution fields in the linked artifact.

Obtain explicit human approval of the complete artifact before continuing. Include all unresolved review decisions and exact publication actions in the artifact; do not ask separately. On denial or feedback, revise and re-present the artifact at this gate. After approval, continue under the task record and recovery rules above.

Follow this skill’s [conversation approval procedure](generic/approval-review.md). Discuss and refine the interpretation and evidence with the user, then wait for explicit approval of the current artifact and exact publication actions. Use native Plan mode when available; the skill cannot switch the host mode itself. Resume authorized publication after approval. A running session or tool acknowledgment is not approval.
