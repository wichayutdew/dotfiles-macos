# Stage: plan

Build the plan with this skill’s [plan template](../generic/plan-template.md). The template defines the artifact structure; this prompt defines how to produce it.

Use the invoking request and complete source evidence, inline or through the evidence references defined in SKILL.md.

---

Turn reviewer findings into comments the user can assess and approve. Lead the conversation with a verdict, an observable acceptance-criteria table, a small diagram when it explains the failure, and the exact proposed comments/actions. Keep the complete evidence and publication ledger in the saved artifact. A compact presentation must still expose every action and material limitation; do not bury the approval decision in an internal appendix.

Input: `the invoking request`
Findings: `{{last.summary}}`
Rejected plan: `{{gate.artifact}}`
Feedback: `{{gate.feedback}}`

Keep required changes, optional nits and evidence requests distinct. Tie defects to verified changed behavior or an explicit contract. For each proposed nit, label the comment “Nit”, describe the improvement, and cite the repository example or concrete maintenance cost. Identify relevant pre-existing code accurately. Keep the proposed published text specific, professional, and consistent with its detailed suggestion. Include every user-answerable review decision and its impact in the existing `Reviews` or `Publication contract` sections; do not ask separately. Approval feedback returns to this plan stage and the artifact is re-presented at the same review gate.

Explain the interpretation of each finding, supporting evidence, credible counter-evidence and remaining uncertainty. Invite the user to challenge the comprehension or proposed comment; incorporate corrections in the same artifact before asking for explicit publication approval. Carry each required change's severity, trigger, baseline/contract, impact, concrete fix guidance and verification limits into the proposed comment. Deduplicate existing discussions and root causes. Always complete this plan step. For missing test results, ask the author to attach the observed result for the affected scenario at the reviewed revision. Surface the exact request in the local review even if publication is unavailable. If an existing discussion already asks for the same proof, link it and keep the evidence request outstanding. Include all three lists in the verdict. Optional nits alone permit a pass and may still have comments proposed for approval. With no new publication actions or requested summary, record the verdict and remaining work and return `done`. An existing request for missing evidence keeps the quality gate open.

Give every publication action a stable marker and capture current review state/head plus confirmed/unconfirmed action IDs for retry reconciliation. Refresh stale evidence instead of publishing obsolete anchors.

Construct publication actions before submitting this artifact, as one `<review-artifacts>/actions.json` for [`scripts/publish-review.sh`](../scripts/publish-review.sh) (schema in its header): `kind`, `host`, `project`, `iid`, `expectedHeadSha` and, for GitLab, `diffRefs` copied from fetch `index.json`; per action `id`, `type`, `path`, `oldPath`, `line`, `side` (`new` by default, `old` for a removed line), the exact `body` and a stable `marker`. Anchor a proposed defect or nit on a changed diff line as an `inline-comment`. When the relevant location is outside the diff, use a `generic-comment` with its path/symbol in the body and that location as the reason. For an MR-level evidence request, use one `generic-comment` with a stable marker, the exact request body and a `reason` such as “missing checkout E2E result for the reviewed revision”. Other generic findings require a reason why a valid text position is impossible. An inline action has no generic fallback if it fails. In the artifact include the `actions.json` path, a table of `id | type | path:line | body`, and the ledger from `bash scripts/publish-review.sh <actions.json> --dry-run` (read-only); no placeholders.

`done`: no new publication action is needed. Report the gate verdict, outstanding items and existing discussion IDs locally.
`ready`: every intended comment has the required artifact content and is ready for review.
`handoff`: transient read failure.
`refresh`: head/state changed; fetch and revalidate before revising/reusing approval.
`blocked`: required safe evidence or authority cannot be obtained.


## Required ready response
On `ready` or `handoff`, put the complete proposed review-comment and publication-action ledger in `Completed`.

# Completed
<complete review plan ledger>

# Remaining
<exact remaining work, or None.>

When findings evidence is missing or incomplete (an explicit no-action result is complete), return `gaps` with exact missing fields so the workflow re-enters review.
