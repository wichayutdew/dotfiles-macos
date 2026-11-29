---
name: act-mkt-breakdown
description: Use when turning an investigation report or RFC into a draft epic and stories, refining the backlog with the user, and creating approved work items in Jira, Linear, or another tracker.
---

# Breakdown

Run `scripts/...` commands from this skill root (beside `SKILL.md`) or use absolute paths. Markdown links are relative to their containing document.

Turn an investigation report into an epic covering the feature journey and small, independently implementable and reviewable stories for the software factory. The user can take a single story or the whole epic into implementation. Each story carries its own repositories, prerequisites, scoped changes and expected E2E proof. The epic connects those stories and gives the user observable criteria for the manual launch decision. Refine the draft until the user explicitly approves creating the work items in the selected tracker. This skill is self-contained: a report from any source is valid input; no other skill installation is required.

## Concise output

Apply this format to plans, reports, reviews, replies and chat responses:

- Lead with the answer, verdict or decision in one short sentence.
- Make review actionable: lead with the outcome, show observable acceptance criteria and a small useful diagram, then state the exact decision and consequences. Keep detailed implementation steps, evidence and machine-readable state in the complete saved artifact; link them instead of flooding the review conversation.
- Prefer compact tables for comparisons, findings, tasks, risks and validation results; keep cells brief.
- Prefer a small Mermaid diagram for flows, dependencies or interactions when it makes the relationships clearer. If the destination cannot render Mermaid, use a concise numbered flow or bullets.
- Put necessary detail in short bullets, one point each. Use short prose only for nuance that needs it; keep simple answers to a sentence or a few bullets.
- Let each table or diagram replace the equivalent prose. Include only visuals that explain the content.
- Preserve technical facts, evidence links, material limitations, required handoffs and complete required artifact or machine-readable fields. Honor explicitly requested detail; link supporting evidence instead of repeating it. Use plain, concise language without requiring a separate brevity skill.

## Execute the whole workflow

Read each linked step prompt before executing it. Track the current step, completed outputs, remaining steps, and review decision in the continuation record. Follow the listed order and advance to the next step immediately when its prerequisites are met; a progress update, working outline, completed research, or saved draft is not a handoff or completion condition.

Continue independent work while resolving material questions. Missing optional sources become explicit limitations. Pause dependent work for required user input, review, an explicit pause/cancellation, or a factual blocker that prevents further authorized work. State the exact blocker and retained progress. Honor explicit user/AGENTS requirements for additional approval gates.

Before finishing, execute any independent ready step. When the complete creation proposal is ready, present the actionable review in the active conversation using [creation approval](generic/approval-review.md), record the pending decision, and end the turn. Creation waits for explicit approval.

## Task directory

Recover the preceding investigation's absolute root and `.task-context.json` using [task directory](generic/task-directory.md), even when invoked elsewhere. Save `breakdown-plan.md` and `breakdown-draft.md` in that same directory, preserving investigation artifacts and context. Standalone reports remain supported with the fallback directory contract in that guide.

## Workflow steps

Follow these step prompts in order, preserving their approval and permission requirements.

1. [Read the report](workflows/read-report.md)
2. [Plan the breakdown](workflows/plan.md) using the [plan template](generic/plan-template.md)
3. [Draft the backlog](workflows/draft.md)
4. [Review and refine](workflows/review.md), presenting the complete creation proposal for [conversation approval](generic/approval-review.md)
5. [Create approved items](workflows/create.md)

Use native Plan mode when the host exposes it; mode switching remains host-controlled. When it is unavailable, perform the same read-only planning and review in the active conversation. No particular UI or mode-switch tool is required.

## Delivery and continuation

Only after the creation gate, follow [create.md](workflows/create.md). Create the approved epic, its stories and their directed blocker links, using the approved tracker representation; do not also publish reports, create branches, implement code, change existing issue status, or notify others.

Persist `<workspace.root>/.task-context.json`, preserving investigation state and adding the breakdown plan/draft paths and a record of the source report, latest draft, feedback resolved, pending questions, explicit creation approval, and confirmed or unconfirmed items and blocker links. On continuation, reconcile actual tracker state before resuming. Report verified created links and any remaining failures; a partially created backlog is not complete.

No CI waiting or Git worktree is needed for report-to-backlog drafting; the shared artifact directory is required. Choose an available model/effort suitable for the task and respect user/runtime constraints; no mandatory per-step delegation is needed.
