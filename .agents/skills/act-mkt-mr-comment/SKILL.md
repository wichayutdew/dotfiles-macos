---
name: act-mkt-mr-comment
description: Address PR/MR feedback, fixes and missing test evidence. Babysit author-owned reviews for a requested story or epic through the agreed endpoint.
---

# MR Comment

Own author-side feedback for the requested MR, story or epic. Use work/review handoffs for scope, acceptance criteria, dependencies, findings and evidence requests. One-pass work ends after its verified response; explicit babysitting continues through monitor to the agreed endpoint. Assigned review belongs to `act-mkt-mr-review`.

## Load and execute

Read only the current stage and references needed for that operation, not every workflow or helper implementation. Execute shipped helpers directly; use their command contracts or `--help` for inputs. This package is standalone. Use absolute helper paths or run from the skill root; changing cwd for a helper never changes task identity. Markdown links resolve from their containing document.

Lead chat with the decision, acceptance criteria, exact actions and material limits. Link complete artifacts instead of repeating execution fields. Use tables/diagrams where useful and honor requested detail.

## Workspace and evidence

Resolve canonical review identity to the recorded task root before writing, even across conversations or authorized scheduled invocations. Follow [task workspace](generic/task-workspace.md) to recover its checkpoint, repositories, branches/heads, dirty progress, cleanup ledger and publication IDs. A missing mapped artifact requires recovery; only verified absence of prior work permits standalone intake. Launch cwd is not identity evidence. Standalone inspection is read-only; editable preparation belongs in the approval gate.

Keep task files in the inherited `<root>/.artifacts/` and canonical context in `<root>/.task-context.json`; preserve existing/custom paths and required external destinations with a local copy. Never create a second root or write beside it. Register a genuinely new empty root with `python3 /absolute/skill/scripts/cleanup-workspaces.py register-root <absolute-root>` before artifacts. Workers inherit the cleanup ledger; use `ACT_MKT_REGISTER_LEDGER=1` for a new task-local ledger. Track newly owned resources, never reused checkouts. Explicit cleanup takes the [cleanup-only route](generic/cleanup.md), including the owned root and artifacts.

Validate each repository separately and distinguish fork source from target. Approved fixes use `primary`/`editable` cwd only; `reference` stays read-only. Obtain complete linked requirements through the named tracker when needed. Use [host CLI](generic/host-cli.md) and [local code access](generic/local-code-access.md) as needed. Preserve full source identities/order in readable references; retrieve missing pages/chunks before deciding. Summaries are not source proof.

## Continuation and execution

Use the [checkpoint CLI](generic/task-context.md) after stages/actions, preserving work history, approval/version, complete source references, checks and confirmed/unconfirmed IDs. Keep its record separate from mechanical workspace state. Resume that same scope, artifact and directory after compaction or continuation; reconcile actual state and prior decisions before acting or replaying anything.

Follow stage routes automatically. Incorporate steering and necessary related workflow steps into the same record without expanding authority. Explicit scoped instructions override redundant skill gates. Refresh invalid base/head assumptions or evidence; re-present affected approval changes while continuing independent authorized work. Authorized rebase/continuation remains authorized. Retry transient failures with bounded backoff; reconcile uncertain writes before retrying. Block only when safe continuation lacks a real prerequisite.

Validate feedback against current code, the described feature and established repository patterns. Keep evidenced nits nonblocking. Never add source/test comments, even when requested. Replies normally use one sentence: decision plus decisive evidence. Missing test proof can be supplied on the existing revision.

Group fixes by responsibility, dependencies, owned paths and proportionate checks. Use regression tests for behavioral corrections and existing validation for mechanical edits; honor mandates/waivers. The parent owns integration and Git/index operations, inspects the combined diff and reruns invalidated checks. Spawn fresh subagents for bounded tasks, with exclusive paths/check resources; serialize dependencies and conflicting mutations. Workers return evidence rather than recursively replacing themselves. Supply the original request, bounded stage/scope, approved artifact/evidence, workspace/review bindings, complete source references, checks and expected outcome. Choose available models/effort by task needs and user/runtime constraints; table guidance is advisory. If model controls or dispatch are unavailable, use the default or continue inline and record the fallback. Unknown model identity is not a blocker; never claim an unverified model/tier.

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

Fill the [complete template](generic/plan-template.md) and follow [conversation approval](generic/approval-review.md). Present acceptance criteria, useful flow, each concern/interpretation, supporting/counter-evidence, implement/decline/already-addressed verdict, verification and exact actionable replies. Include preparation, implementation and publication choices in one artifact. Discuss uncertainty and incorporate corrections; obtain explicit human approval of that current artifact before implementation/publication. Feedback revises the same gate. Link supporting execution fields and end the turn when awaiting approval. A mode switch, bot response or tool acknowledgment is not approval. Existing valid authorization advances automatically; raise only a new material decision that blocks dependent work.
