# Stage: fetch

Use the invoking request and complete source evidence, inline or through the evidence references defined in SKILL.md.

---

Recover the matching task record and published review identities across conversations per [Task workspace](../generic/task-workspace.md), then fetch the current GitHub PR(s) or GitLab MR(s). A supplied mapping with a missing artifact follows recovery; only verified absence of prior work permits that guide’s standalone intake. Read-only; use `glab`/`gh` per [Host CLI](../generic/host-cli.md).

Input: `the invoking request, canonical review identity and supplied task mapping/checkpoint (or verified standalone entry)`

Read the canonical `<root>/.task-context.json` and retain its absolute path, the recorded absolute task root, repository manifest, branches/heads, dirty baselines, cleanup ledger and publication IDs. For standalone entry record verified no-prior-context evidence and proposed repository bindings; editable paths may remain unprepared until approval. The current launch directory may be unrelated or non-Git; it does not select a review or a replacement workspace. Use explicit Jira/Linear references with the named tracker connector when needed for full requirements or linked-review resolution; preserve direct input unchanged. Resolve ambiguity against the inherited publication readback instead of guessing a PR/MR.

For babysitting, recover the user-selected story or epic, all in-scope review identities and dependency order, the requested endpoint and per-review checkpoints. A parent epic or linked sibling can supply context for a single story. Follow only the MRs in the selected scope. Include current-head required checks, merge conflicts, latest approval/review state, and changes since the previous observation even when there are no new comments.

For each implicated review, retrieve canonical URL, host/repository/number, source and target repository/origin identities (including forks), open/merged/closed state, source/target branches and SHAs, inherited local origin/status, complete current description, linked acceptance criteria, changed files/diff, attached or linked test results, checks and all relevant discussion pages. For a local review handoff, retain the reviewed SHA, action and evidence reference even when there is no hosted discussion ID. Include replies and general comments explicitly targeted by the user, with IDs, author, timestamp, anchors, resolution state and original text. Preserve prior reply IDs and delivery state from the checkpoint. A closed/merged review retires only that review’s code-delivery actions; retain evidence for its local report and continue independent active reviews.

Return factual source evidence in source order; planning owns verdicts. Retrieve missing pages/chunks instead of treating a truncated preview as complete. An unresolved flag alone does not establish that a comment still needs a reply.

`ready`: complete current evidence.
`handoff`: transient retrieval failure; retain fetched pages and remaining cursors.
`blocked`: identity, access or decision-critical evidence cannot be obtained safely.

## Required response

# Completed
<updated canonical task-context path, inherited workspace/repositories/manifest/cleanup ledger and completed action IDs; complete evidence or full-content references, per-review source/target/head/state, comment and reply identities, retrieval metadata>

# Remaining
<exact missing retrieval work, or None.>
