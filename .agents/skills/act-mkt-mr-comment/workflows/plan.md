# Stage: plan

Build the plan with this skill’s [plan template](../generic/plan-template.md). The template defines the artifact structure; this prompt defines how to produce it.

Use the invoking request and complete source evidence, inline or through the evidence references defined in SKILL.md.

---

Validate the current feedback against the recovered task directory or verified standalone intake, bound read-only evidence and explicit user intent. Read-only. Preserve its actual root, repository paths, source branches, known local progress and publication IDs even when this skill was launched elsewhere.

Input: `the invoking request`
Evidence: `{{last.summary}}`
Prior artifact/feedback: `{{gate.artifact}}` / `{{gate.feedback}}`

Reconcile all relevant comments with current code, replies and the checkpoint. Distinguish new/changed or reopened feedback from already-addressed feedback. An older unresolved thread with a confirmed adequate reply needs no identical reply; new follow-up text still needs assessment.

For each comment record canonical review/source repository identity, native identity/anchor, the reviewer’s concern, your interpretation, supporting and counter-evidence, and an `implement`, `decline`, or `already-addressed` recommendation with reasoning. Explain uncertainty and invite the user to challenge that comprehension before approval; incorporate corrections in the same artifact. Test each claim against the feature described in the MR and the behavior of the changed path. A demonstrated regression still warrants a fix if the description omitted it. Decline unsupported or out-of-scope changes with a concrete reason. For a request to add a code comment, decline the comment itself. If the request reveals a genuine defect, assess the fix separately. Record applicable repository guidance and existing candidate paths/symbols: fit or gap, reuse/extension/new-code decision, and owning responsibility. Keep fixes within approved scope.

For a maintainability nit, compare the affected code with a representative implementation, layer boundary, or shared helper elsewhere in the repository. Cite the specific pattern and its consequence. Propose a meaningful function split, a clearer name or reuse at the established owner when it improves the approved change. Preserve caller behavior and keep unrelated cleanup separate. Record optional nits separately from required corrections. Resolve an evidenced CI failure or merge conflict from monitoring through the same scoped fix plan, with job or conflict evidence and no invented parent thread.

For each actionable implement/decline verdict on a hosted comment, draft one brief reply with the decision and decisive evidence and record one `publication.replies` entry with canonical review identity, its native discussion/comment ID and reply type; equal numeric IDs in different reviews are distinct. Inline feedback uses its existing discussion; a general comment uses the host's general-comment capability. Already-addressed/no-action entries have evidence but no new reply. An implement reply may claim only checks that delivery will actually confirm.

Treat missing proof as an actionable `implement` verdict for evidence, even on a clean diff. Check for a current, reviewer-accessible result first. Plan the scenario, revision, check, and authorized destination under `publication.evidence`. An evidence-only plan needs no source edit, commit, or push. Prefer the MR’s existing test section and managed region. Use a local handoff reference for an unpublished review action and omit the hosted reply unless it has an actual parent comment.

Group related fixes into coherent tasks. For each changing group, record dependencies, prerequisites with verified readiness or remaining assumptions, affected interfaces/consumers, owned paths and proportionate checks with rationale. Run independent ready groups concurrently when file ownership and check resources do not conflict; the parent owns integration and Git/index operations. Preserve an active task’s working context and approved progress when incorporating these verdicts.

For code changes, list repository-qualified scoped paths, local worker/check commands, required CI and an imperative Conventional Commit subject, verified source origin, existing review source branch and non-force push action per changing repository. Retain `repositories[]` roles: `primary` and `editable` permit approved fixes; `reference` remains read-only. A fix affecting an additional repository must establish its requirement/review identity and obtain approval for the added scope; do not create unrelated review branches. Map each reply claim to all prerequisite repositories/checks. Honor explicit local-only/no-commit restrictions by disabling those delivery actions. Include all implementation, validation and publication choices in the complete approval artifact; feedback revises that artifact at the same gate.

Any missing workspace/resource recovery must name the inherited paths and exact resources to recreate after approval, with identity/collision decisions resolved; do not authorize a second root as a routine fallback. A verified standalone entry instead names its proposed editable manifest and exact preparation actions under its already-registered root. For code delivery, confirm source-branch write authority; being assigned to an MR alone does not grant permission to change another author’s branch.

A newer head requires revalidation; a changed verdict, scope or publication action requires approval of the revised artifact. Retain existing approval when that artifact and its assumptions remain valid. New comments are a separate delta, never implicit authority to expand an approved plan.

Present the actionable conversation review per [approval procedure](../generic/approval-review.md): outcome, acceptance criteria, useful flow, comment comprehension/recommendations and exact replies, then the precise decision. Keep detailed execution state in the complete linked artifact.

`ready`: actionable verdicts and exact delivery contract are ready for the approval gate.
`done`: no actionable delta or active delivery remains across the implicated reviews; a one-pass request reports evidence locally. A babysitting request continues to monitor, including when CI is still pending. Neither route needs an empty approval cycle. For an externally merged/closed review, retire only that entry’s obsolete delivery and report its completed/undelivered actions; continue planning independent active entries.
`gaps`: incomplete/stale host evidence; return to fetch.
`handoff`: transient read failure.
`blocked`: actionable feedback has no safe identity, access or authorized reply capability.

## Required response

# Completed
<comment/verdict ledger, exact scoped changes/checks/replies, publication contract, approval identity or no-action rationale>

# Remaining
<exact decisions/work, or None.>
