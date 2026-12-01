---
name: act-mkt-investigate
description: Use when investigating an idea, feature, technical or general question, writing an RFC or detailed investigation report, or refining that report with the user.
---

# Investigate

Turn the user's question or idea into an evidence-backed report and refine it until accepted. A tracker, repository and telemetry are optional. Honor requested depth, template and destination; chat is the default presentation destination.

Run `scripts/...` from this skill root or use absolute paths. Read only the current stage and references needed for it. Execute helpers using their documented commands or `--help`; inspect implementation/tests only when debugging or changing them.

| Stage | Instructions | Next |
| --- | --- | --- |
| Understand | [intake](workflows/intake.md) | Resolve material scope gaps |
| Plan | [plan](workflows/plan.md) | Research |
| Research and draft | [research](workflows/research.md) | Validate |
| Validate | [validate](workflows/validate.md) | Present, or close evidence gaps |
| Present | [write-report](workflows/write-report.md) | Discuss the complete report |
| Refine | [review-report](workflows/review-report.md) | Revise until accepted |

Advance when prerequisites are met; a plan, progress update or saved draft is not completion. No formal scope-plan approval gate applies unless explicit user/AGENTS instructions require one. Resolve material scope choices before affected research; continue independent work while required input is pending. Preserve completed work and name factual blockers. Missing optional sources are limitations.

## Artifacts and continuation

Establish/recover the root using [task directory](generic/task-directory.md); keep its artifact and checkpoint contract throughout the workflow. Update `.task-context.json` with the [checkpoint CLI](generic/task-context.md) after each stage and save/readback/review decision. Preserve unrelated fields, user edits, agreed decisions and finalized contracts. Resume the latest canonical report, never a stale draft. A later breakdown inherits this root without replacing investigation artifacts.

Read [cleanup](generic/cleanup.md) only for resource registration or an explicit cleanup request. Honor canonical destinations and retain a complete local review copy; the intake stage registers new owned roots before adding artifacts.

## Judgment and boundaries

- Use sources suited to the claim: supplied material, code, internal knowledge, primary public sources or telemetry. Cite evidence beside claims with revision, coverage and access limits; distinguish facts, inference, proposals, assumptions and unknowns. Reconcile stale evidence with current sources and user corrections. Assistant assertions and failed retrievals are not execution proof or proof of absence.
- For software features use the [RFC](generic/rfc.md); for explanations use the adaptable [investigation result](generic/investigation-result.md). Load only the chosen template. [Calculation/report commands](references/calculation-inputs.md) verify mechanics, not claim truth. Load [traffic evidence](generic/traffic-evidence.md) only for relevant load/capacity decisions.
- Product code stays read-only. Keep the active branch; use [local code access](generic/local-code-access.md) for other repositories and [host CLI](generic/host-cli.md) only for needed metadata. Do not wait for CI.
- Present decision-critical findings, evidence and limits in the active conversation, linking the complete report. Prefer useful tables/diagrams over duplicate prose; honor requested detail. The [report review protocol](generic/report-review.md) governs feedback and acceptance without an iteration limit.
- Report acceptance authorizes neither implementation, tracker creation, hosted writes nor automatically starting another skill. Report-level implementation planning is allowed; an epic/story backlog is a separate request. Respect model/runtime restrictions; delegation is optional.
