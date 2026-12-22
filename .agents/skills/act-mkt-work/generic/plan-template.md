# Overview

<Summarize the proposed implementation and resulting behavior in at most three sentences.>

<Use one or more Mermaid diagrams or tables to show the affected flow, responsibilities, or acceptance outcomes. A table works when Mermaid cannot render.>

Use short numbered steps for execution order. Use a dashboard view for a decision about measured health, a table for comparisons or proof, and a diagram for handoffs or branches. Use only visuals the review surface supports and give a short list as a fallback. Link detailed execution evidence once. A simple edit usually needs only a short checklist or table.

# Step(s)

- <List the main steps the ticket owner can review for direction. Include relevant prerequisites and ordering. A step can cover a contract decision, setup, or validation as well as implementation.>

# Test(s)

- <List proposed functional and regression E2E tests through the real entry points. State what each test proves and how to capture evidence. Include the happy path, relevant edge cases, and both variants for active experiments or the surviving behavior after retirement.>
- <Propose a focused unit test only for complex, bug-prone logic. Record any tests the user or repository explicitly requires. For docs/config changes without a runnable entry point, plan a workflow walkthrough or applicable validation.>

Save detailed scenario inputs, expected results, repository guidance, task ownership, risks, commands and state in a linked execution record. For an epic, map criteria and children to slices, prerequisites and proof in that record. Present the material decisions and exact scoped actions for approval alongside the plan.

Use this YAML in the linked execution record.

```yaml
workspace: {launchDirectory: <absolute-invoking-cwd>, workId: <ticket-id-or-short-summary>, workIdSource: <tracker-or-summary>, root: <launchDirectory/workId>}
scope: {kind: <direct|story|epic>, source: <requirement or tracker identity>}
delivery: [<in-scope story/criterion, slice and workspace entry, target, dependencies, checks and external prerequisites>]
repositories:
  - {name: <unique-name>, role: primary, origin: <url>, primaryCheckout: <existing-clone-or-null>, cwd: <root/name>, baseBranch: <branch>, baseHead: <sha>, sourceBranch: <branch>}
  - {name: <unique-name>, role: editable, origin: <url>, primaryCheckout: <existing-clone-or-null>, cwd: <root/name>, baseBranch: <branch>, baseHead: <sha>, sourceBranch: <branch>}
  - {name: <unique-name>, role: reference, origin: <url>, primaryCheckout: <existing-clone-or-null>, cwd: <root/name>, rev: <pinned-sha>}
publication:
  repositories: [<per-repository actions, source/target identities, title/template and authorization>]
contextArtifact: <root/.task-context.json>
cleanupLedger: <absolute-ledger-path>
reviews: [<canonical URL, host/project/number, sourceOrigin/targetOrigin, sourceBranch/sourceHead, target branch, taskContext path, known execution workspace/session/host/thread references or null, confirmed commit/push/CI/reply IDs>]
```

Preserve this complete task record and its absolute artifact path across conversations for `act-mkt-mr-comment`; that workflow reuses the root and repository bindings. Store the helper input as JSON using the schema in [Task workspace](task-workspace.md); YAML above is the plan presentation, not helper input.
