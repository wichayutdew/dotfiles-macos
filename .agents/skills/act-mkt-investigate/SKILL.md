---
name: act-mkt-investigate
description: Investigate a question, feature or incident. Write and refine an evidence-backed explanation or RFC.
---

# Investigate

For a self-contained chat question, check available read-only evidence, cite the source beside the answer and distinguish what it proves from what remains unknown. Apply [investigation methods](references/investigation-methods.md) when the answer depends on incident attribution, cohort maturity or sample coverage. Use the report workflow for an RFC, named destination, requested artifact, ongoing investigation, durable handoff or task-owned resource.

1. [Bind the question and report](workflows/intake.md). Use the [task directory](generic/task-directory.md) for durable work. Add a [separate plan](workflows/plan.md) when requested or required. Otherwise keep questions and sources with the report.
2. [Research](workflows/research.md) and [validate](workflows/validate.md) the consequential claims. Trace product behavior using [local code](generic/local-code-access.md) and [host metadata](generic/host-cli.md) as needed. Keep product code read-only.
3. [Deliver](workflows/write-report.md) the validated revision with its evidence and limitations. On feedback, [refine](workflows/review-report.md) that revision. Capture explicit acceptance when given. Hosted writes and subsequent delivery have separate authority.

For an explicit cleanup request, follow [workspace cleanup](generic/cleanup.md), including the session retention step before deletion.

Read stages on demand. [Checkpoint](generic/task-context.md) durable progress at artifact changes, decisions, hosted actions and handoffs.
