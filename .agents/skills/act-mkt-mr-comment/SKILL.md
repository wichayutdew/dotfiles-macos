---
name: act-mkt-mr-comment
description: Address PR/MR feedback, fixes and missing test evidence. Babysit author-owned reviews for a requested story or epic through the agreed endpoint.
---

# MR Comment

Use absolute helper paths, or run `scripts/...` commands from this skill root (beside `SKILL.md`). Changing directories to run a helper does not change the inherited task workspace. Markdown links are relative to their containing document.

## Concise output

Apply this format to plans, reports, reviews, replies and chat responses:

- Lead with the answer, verdict or decision in one short sentence.
- Prefer compact tables for comparisons, findings, tasks, risks and validation results; keep cells brief.
- Prefer a small Mermaid diagram for flows, dependencies or interactions when it makes the relationships clearer. If the destination cannot render Mermaid, use a concise numbered flow or bullets.
- Put necessary detail in short bullets, one point each. Use short prose only for nuance that needs it; keep simple answers to a sentence or a few bullets.
- Let each table or diagram replace the equivalent prose. Include only visuals that explain the content.
- Make plan review actionable: outcome, acceptance-criteria table, useful flow diagram, then the exact decision and authorized actions. Save detailed execution notes and machine-readable state in the linked plan instead of flooding the review conversation.
- Preserve technical facts, evidence links, material limitations, required handoffs and complete required artifact or machine-readable fields. Honor explicitly requested detail; link supporting evidence instead of repeating it. Use plain, concise language without requiring a separate brevity skill.

## Local resources and cleanup

This package includes its own [local code access](generic/local-code-access.md), [host CLI](generic/host-cli.md), and [cleanup script and instructions](generic/cleanup.md); no sibling skill installation is required. Track every newly created clone/worktree. When the user says “clean everything up”, take the cleanup-only route and delete all tracked local resources, including recent clones, using the shipped cleanup helper. Carry the cleanup ledger path in every checkpoint; do not enroll reused existing checkouts.

## Task artifact location

Immediately after creating a new, empty task root, run `python3 /absolute/skill/scripts/cleanup-workspaces.py register-root <absolute-root>` before creating task artifacts or repositories. This creates the owned task ledger and registers the root even when no Git repository is needed. A continuation reuses its recorded root and must not register it as new. On an explicit cleanup request, use the cleanup helper to remove the complete owned task root, including all artifacts.

Recover an existing matching task’s absolute root before writing any files; do not create a second root for an already-mapped review. Only a genuinely standalone review with no prior work context may establish a new root under [task workspace](generic/task-workspace.md). Keep all task-specific plans, manifests, references, evidence, reports, scratch files, review actions and cleanup records under `<root>/.artifacts/`, repository checkouts under `<root>`, and the canonical `.task-context.json` checkpoint at the root. Use the inherited `cleanupLedger` in every worker; for a new task-local ledger also set `ACT_MKT_REGISTER_LEDGER=1`. Record the root and ledger in the task checkpoint and reuse them on continuation. Never place task files beside the task root. A user-specified canonical destination or an instruction requiring an external review copy remains authoritative; record it and keep a local copy in the root. Do not move existing tasks or override their recorded paths.

## Workflow direction

Treat the invoking request and later user steering as the authoritative review-comment request, whether invoked after work, from another conversation or by an authorized scheduled dispatcher. First recover the canonical review-to-task mapping and matching `<root>/.task-context.json` checkpoint and [workspace manifest](generic/task-workspace.md): absolute task root, repository paths, source branches/heads, review URLs, dirty baselines, cleanup ledger and completed publication IDs. Reuse that directory and its worktrees. A missing mapped context requires recovery, not a duplicate task. If verified evidence establishes genuinely no prior work context, use the standalone read-only intake defined in that guide; editable preparation remains part of the approval gate. The launch directory is not repository or review identity evidence.

Derive current hosted-review and discussion evidence from the inherited record and explicit request. Jira/Linear records or direct user input supplement that record; use the named tracker connector for complete linked requirements when needed. Validate each source repository separately, including fork source versus target identities, and retain every affected repository in `repositories[]`. `primary` and `editable` repositories may receive approved fixes; `reference` repositories remain read-only. Missing or stale handoff evidence follows the workspace recovery procedure instead of silently inventing a workspace, review or branch.

Execute the linked stages sequentially and automatically. Carry the invoking request and complete source evidence forward using the continuation contract below. After each stage, immediately dispatch its declared outcome route without returning control to the user. `gaps` and `handoff` follow their declared recovery routes automatically.

Collect known user decisions, required authorizations and publication choices in the complete plan-review gate below. After approval, continue every authorized route without routine reconfirmation. If a new material decision or required user action prevents dependent work, raise only that item through the applicable review or clarification route and continue independent approved work. Preserve explicit user exceptions within their stated scope; changed assumptions follow the recovery contract below.

A `blocked` outcome is terminal only when safe continuation is impossible: report the factual blocker, never bypass required evidence, access, authority, or safety checks. Report recoverable stale evidence through the declared recovery route instead.

## Model selection and task delegation

- Use your judgment to choose an available model and supported thinking effort for each task, balancing complexity, quality, latency and cost. The stage table gives starting guidance, not eligibility requirements; adjust it when the task or results warrant it. Respect an explicit user model choice and actual runtime restrictions.
- The parent agent coordinates the workflow. Spawn a fresh subagent for each bounded task, including stage work, implementation slices, reviews and recovery tasks. This skill authorizes task delegation; it does not approve a plan or authorize publication. A worker assigned a bounded task completes it and returns evidence to the parent rather than recursively spawning a replacement for itself.
- When model selection is exposed, choose a suitable model from the available options. When model selection or parent-model introspection is unavailable, launch the subagent with its configured/default model and continue. An unknown parent model, unavailable tier catalog or inability to switch models inline is not a blocker. Do not claim a model identity or tier was verified when it was not.
- If subagent tools are unavailable or dispatch fails, continue the task inline using the available model and briefly record the fallback. Report a blocker only when a real task prerequisite, runtime restriction or required authorization prevents safe progress.
- Give each worker the original request, bounded scope, applicable stage prompt, approved plan and approval evidence when required, `workspace.root` and `repositories[]` (cwd/origin/base/head), review identities, full-source references, relevant checks and expected outcome. The parent dispatches subsequent routes and remains accountable for reviewing diffs, checking evidence and reporting results.
- Run independent tasks concurrently when they can avoid conflicting edits; run dependent stages and tasks sequentially. Preserve the approval gates, workspace restrictions and publication contract across every handoff.

## Software factory role

Own the author’s follow-up on the requested MR, story or epic. Use the work handoff to identify its MRs, acceptance criteria and dependencies, and the review handoff for findings, optional nits and evidence requests. A one-pass feedback request ends after its verified response. A babysitting request also runs [monitor](workflows/monitor.md) across the selected MRs. Return updated revisions for re-review and the acceptance evidence to the user. An assigned reviewer can start directly with `act-mkt-mr-review`.

## Iteration gate

Validate feedback against the described feature, current code and established patterns across the repository. An evidenced maintainability nit can justify a scoped improvement. Preserve its nonblocking status. Never add source or test comments, even when a reviewer requests one. Keep the thread reply to the decision and essential evidence, usually one sentence. A request for missing test results can be fulfilled on the existing revision. Return the MR, current SHA, evidence and outstanding actions to the review gate.

## Fix execution policy

Group related fixes into coherent tasks with scoped paths, applicable repository guidance, dependencies and a testing rationale. Use regression tests where they establish the correction and relevant existing validation for mechanical changes. Honor explicit test requirements and waivers. Run independent ready groups concurrently within runtime capacity, with exclusive file ownership and no conflicting check resources; serialize shared interfaces, resources and mutations. The parent owns integration and Git/index operations, reviews the combined result and reruns checks invalidated by later changes.

## Continuation and recovery

- Keep one resumable task record in the conversation or an approved artifact: current requirements and boundaries, accepted decisions, stage, canonical plan/version or digest, explicit approval evidence, `workspace.root` and `repositories[]` (cwd/origin/base/head), review identities, dirty baselines and inherited cleanup ledger, full-source references, checks, completed/unconfirmed action IDs and exact remaining work. Persist every comment-stage checkpoint back to the same `<root>/.task-context.json` and carry its absolute path in the session, preserving prior work and confirmed IDs. Keep the helper’s mechanical `<root>/.task-workspace.json` state separate; it is not a replacement for task context. Template variables denote those artifacts; they do not require a particular orchestrator.
- Complete evidence may be inline or in stable, readable full-content references. Preserve original source ordering and identities; read missing chunks/pages before deciding. A summary or truncated preview is not source proof. Carry references rather than duplicating entire diffs at every handoff.
- Resume the same approved artifact/scope and recorded task directory after compaction, another conversation or scheduled continuation. Preserve the preceding work task’s checkpoint, commit/push/review IDs and all confirmed reply IDs; do not recreate resources or replay completed actions. Reconcile actual state first; consume the recorded human decision before reopening. Feedback revises the same gate; approval advances execution without another nudge.
- Apply later user corrections and related additions to the same task record, scope, checks and publication contract. When another workflow becomes relevant, integrate its necessary steps into that task without restarting completed stages, duplicating active work or expanding authorization. An explicit instruction to make a small scoped fix directly takes precedence over a redundant skill gate. Revalidate base/head before edits and publication; refresh stale evidence. Re-present affected scope when requirements, verdicts, publication actions or base assumptions invalidate its approval; continue unaffected approved work when its prerequisites remain valid. A user-authorized rebase/continuation remains authorized.
- Follow declared recovery routes automatically. Retry transient failures with bounded backoff and retained progress; repeated failure without new evidence is a factual blocker. Reconcile ambiguous writes before retrying. Never turn recovery into authority for unrelated edits or remote actions.

## Stages

| Stage | Prompt | Model guidance | Thinking guidance | Outcomes |
| --- | --- | --- | --- | --- |
| fetch | [fetch.md](workflows/fetch.md) | fast economical | low | `ready` → checkout-source; `blocked` → terminal report; `handoff` → fetch |
| checkout-source | [checkout-source.md](workflows/checkout-source.md) | fast economical | low | `ready` → plan; `gaps` → fetch; `blocked` → terminal report; `handoff` → checkout-source |
| plan | [plan.md](workflows/plan.md) | strong reasoning | high | `ready` → plan review, then implement on approval; `done` → monitor if babysitting, otherwise local report; `gaps` → fetch; `blocked` → terminal report; `handoff` → plan |
| implement | [implement.md](workflows/implement.md) | balanced | medium | `ready` → verify; `refresh` → fetch; `blocked` → terminal report; `handoff` → implement |
| verify | [verify.md](workflows/verify.md) | balanced | medium | `ready` → deliver; `gaps` → implement; `refresh` → fetch; `blocked` → terminal report; `handoff` → verify |
| deliver | [publish.md](workflows/publish.md) | fast economical | low | `ready` or `done` → monitor if babysitting, otherwise local report; `gaps` → implement; `refresh` → fetch; `blocked` → terminal report; `handoff` → deliver |
| monitor (babysitting only) | [monitor.md](workflows/monitor.md) | fast economical | low | `refresh` → fetch; `handoff` → monitor; `done` → scoped handoff; `blocked` → factual report |

## Comment-plan approval gate

Build the complete artifact using this skill’s [plan template](generic/plan-template.md), preserving its required headings and fields. Before `plan` continues with `ready`, save that complete artifact and present an actionable review led by acceptance criteria and a useful diagram, with the exact approval decision.

Obtain explicit human approval of the complete artifact before continuing. Explain each reviewer concern and your interpretation, supporting/counter-evidence, implement/decline/already-addressed recommendation, verification and exact actionable replies. Debate material uncertainty and incorporate the user’s corrections before approval. Include every implementation, validation and publication choice in the same artifact; do not ask separately. On denial or feedback, revise and re-present the artifact at this gate. After approval, continue under the task record and recovery rules above.

Follow this skill’s [conversation approval procedure](generic/approval-review.md): present the review in the active conversation, link the complete versioned artifact, request explicit approval and end the turn. Keep supporting detail in the saved plan. Resume the next authorized action after approval; a mode switch, bot response or tool acknowledgment is not approval.
