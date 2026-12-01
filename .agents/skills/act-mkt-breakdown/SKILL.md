---
name: act-mkt-breakdown
description: Use when turning an investigation report or RFC into a draft epic and stories, refining the backlog with the user, and creating approved work items in Jira, Linear, or another tracker.
---

# Breakdown

Turn any report into a coherent epic and independently implementable, testable, reviewable stories, then refine until the user explicitly approves tracker creation. Each story owns its repositories, prerequisites, changes and E2E proof; the epic connects the journey and launch criteria.

This skill is self-contained. Set `SKILL_ROOT` to this directory and `TASK_ROOT` to the recovered task root; run scripts by absolute path or from the skill root. Read only the current stage and needed references. Execute helpers from documented commands or `--help`; inspect source/tests only to debug or change them. The [backlog CLI](references/backlog-cli.md) validates, renders and journals creation; it supplies no production tracker adapter.

1. [Read the report](workflows/read-report.md).
2. [Plan](workflows/plan.md).
3. [Draft and validate](workflows/draft.md).
4. [Review and refine](workflows/review.md), then obtain explicit creation approval.
5. [Create and verify](workflows/create.md).

Advance when prerequisites are met. A saved draft/progress update is not completion. Resolve material questions while continuing independent work; optional source gaps become limitations. Pause dependent work for required input/approval, explicit pause/cancellation or factual blockers. Honor user/AGENTS gates and model/runtime constraints; native Plan mode and delegation are optional.

Recover the investigation root and preserve its artifacts using [task directory](generic/task-directory.md), including its standalone fallback and checkpoint contract. Use the [checkpoint CLI](generic/task-context.md) after stages and writes/readbacks; preserve investigation state. Resume by reconciling the existing creation journal and actual tracker state, never restarting partial creation. No worktree or CI wait is needed.

Follow [conversation approval](generic/approval-review.md): show every decision-critical choice and link the complete draft, record the pending decision and end the turn. Approval covers only the displayed content, destination, hierarchy, metadata, provenance markers and directed relationships/fallback. Continue after valid approval without routine reconfirmation. Create only the backlog; report publication, implementation, status changes and notifications require separate scope. Completion requires all approved actions verified; hand off verified links and name unfinished work.
