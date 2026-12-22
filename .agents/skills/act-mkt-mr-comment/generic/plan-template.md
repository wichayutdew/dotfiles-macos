# Review-comment plan

Lead with the response/fix summary. Use compact tables for comment verdicts, fix groups and validation; short bullets for reasoning. Add a small Mermaid diagram when dependencies or interactions need explanation. Preserve exact replies and machine-readable fields in this saved artifact. The conversation review leads with observable acceptance criteria, the useful flow and the exact decision; implementation commands and machine state stay here as supporting detail.

Use one short bullet per action. For several threads, use a decision/evidence table. Link the diff and detailed logs once. For example, a single test failure can be reviewed as symptom, fix and evidence in three bullets.

## Goal/Acceptance Criteria
<Observable outcomes for the feedback response and how each will be checked; preserve the reviewer’s intent and the user’s corrected interpretation.>

## Flow
<Small Mermaid diagram when it clarifies the response/fix flow; otherwise concise numbered steps.>

## Decision to approve
<Current recommendation, material uncertainty/alternatives and exact scoped preparation, implementation, validation and reply/publication actions. Invite correction of comprehension before approval.>

## Comments
<Canonical review and source repository identity, native comment/discussion identity and anchor or local review action reference, reviewer concern, agent interpretation, supporting/counter-evidence, implement/decline/already-addressed verdict, reasoning, and exact actionable reply. No new reply for already-addressed entries.>

## Proposed patch
<For a code change: link to the saved unified diff under `<root>/.artifacts/`, source and base SHA, digest, proposed/not applied, and any incomplete sections. For a reply-only plan: explicit `no-code` exemption. Do not treat the patch as a passing test or compile.>

## Implementation plan (for code changes)
<Recovered task directory and repository manifest, or verified standalone entry with no-prior-context evidence and proposed editable preparation; coherent fix groups, repository-qualified scoped paths, applicable repository guidance, existing candidate paths/symbols and reuse decisions, owning responsibilities and dependencies. Record prerequisites/readiness, affected consumers/conditions, exclusive ownership and independent groups where relevant.>

## Validation
<Proportionate checks and rationale per changing group, artifact/revision/environment and expected evidence, applicable required CI for authorized code delivery, explicit waivers, and local-only restrictions. Reuse valid results and rerun checks invalidated by later edits.>

## Execution appendix (machine-readable)
<Recorded workspace launchDirectory/workId/workIdSource/root (recovered or verified standalone), manifest path, cleanup ledger, per-repository origin/cwd/role/branch/base/head and verbatim dirty baseline; review source/target identities, known prior edits, repository-qualified scoped paths, worker/check commands, and enabled/disabled delivery actions. Reference existing manifest and checkpoint fields by path/version. Record changed bindings, the current approval scope and outstanding actions; avoid transcribing the same execution state into each stage.>

<Per-repository publication commit subject, source origin/branch, authorized non-force push and required CI; replies carry canonical review identity, native parent IDs, reply types and exact bodies. Carry forward existing commit/push/review/reply IDs rather than treating this skill as a new publication run. Any missing-resource recovery is explicit and uses the inherited paths after approval.>

```yaml
entryMode: <recovered-or-standalone>
followUp: <one-pass-or-babysit>
selection: <requested-review-story-or-epic-and-identities>
endpoint: <requested-or-default-babysitting-endpoint-if-applicable>
workspace: {launchDirectory: <original-absolute-launch-directory>, workId: <ticket-ID-or-short-summary>, workIdSource: <tracker-or-summary>, root: <recorded-absolute-root>}
taskContext: <recorded-root>/.task-context.json
manifest: <absolute-manifest-path-or-null-for-reply-only>
mechanicalState: <absolute-state-path-or-null-if-no-editable-preparation>
cleanupLedger: <recorded-ledger-path>
repositories:
  - {name: <repo>, role: primary, origin: <source-origin>, primaryCheckout: <backing-checkout-or-null>, cwd: <approved-repo-cwd>, baseBranch: <branch>, baseHead: <sha>, sourceBranch: <existing-review-source-branch>, head: <current-local-sha>, dirtyBaseline: <verbatim-status>}
reviews:
  - {url: <canonical-review-url>, repository: <repo-name>, sourceOrigin: <source-origin>, targetOrigin: <target-origin>, sourceBranch: <branch>, sourceHead: <fetched-sha>}
publication:
  evidence: []
  repositories: [] # Approved code-delivery actions keyed by repository/review.
  replies: [] # Canonical review plus native parent ID, reply type and exact body.
completedActions: [] # Confirmed IDs carried from work and earlier comment passes.
unconfirmedActions: []
execution: {codemasterWorkspaceId: <verified-or-null>, agentSessionId: <verified-or-null>, codexHostId: <verified-or-null>, codexThreadId: <verified-or-null>}
```
