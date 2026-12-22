# MR and PR format

Use `[<verified Jira key>] <final implementation summary>` with at most eight summary words. For direct requests omit the prefix and identify the spec in the fallback Jira section.

Follow the target repository template, including heading order, prompts and proof placement. Otherwise use the following body.

```markdown
# Jira ticket
<Jira spec URL>

# Experiment Id
<Experiment ID>

# Problem(s) / Goal(s)
<Brief description of the issue or capability.>

# Benefit(s)
<Expected user or operational benefit.>

# Change(s)
- <Feature-level change delivered by this review.>

# Acceptance criteria(s)
| Acceptance criteria | Proof |
| --- | --- |
| <Criterion from the spec> | <Reviewer-accessible current proof> |
```

Omit Experiment Id without an experiment. Support each criterion with reviewer-accessible backend request/response or debugger evidence, UI screenshots or Playwright captures. Verify access and disclose missing checks. Reconcile stale agent-owned sections against the latest description and preserve unrelated edits and applicable proof.

Use short change and verification bullets, with a proof table when it helps compare criteria. Link supporting logs and screenshots once. Preserve the target template and required evidence. Example: “Report redirects separately from completed arrivals” with a link to the observed result.

## Compare hosted metadata

Assess the final diff, criteria and template. Save `reviewUrl`, source `revision`, hosted `title` (including any draft prefix), `description`, `jiraTicket` (or null), boolean `repositoryTemplate`, and `assessment: {"title":true,"description":true}`. Use description excerpts for `scope.{behavior,acceptance[],proof}`. Include applicable `scope.superseded[]`, `scope.evidenceLinks[]` and `preserved[]` snippets.

```sh
python3 scripts/review_metadata.py compare --input <metadata.json> --readback <native-review.json>
```

Use fresh MR/PR API detail. For the CodeMaster GitLab footer add `--proxy-footer`. Exit 0 confirms both fields at that head. On 1, reconcile edits, write only authorized differing fields and recheck fresh readback. Other errors block writes. Normalized receipts can use `check --input <record> --expected-revision <sha>` with `readback.{title,description,revision}`.
