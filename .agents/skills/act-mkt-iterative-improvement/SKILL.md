---
name: act-mkt-iterative-improvement
description: Capture a correction to a skill’s method as a deduplicated improvement issue in its source repository, or prepare a local draft.
---

# Iterative improvement

Apply the correction to the original task. Capture the first concrete example of a workflow failure. Identify the invoked skill, observed behavior, expected outcome and evidence. Check whether the source instruction was missing or the agent overlooked it. An application defect belongs with the application unless it also exposes a workflow lesson.

Verify the skill's maintained path and repository from its source metadata, plugin manifest or checkout. This collection lives in GitLab’s `Activities/activities-marketing-tech/act-mkt`. If the owner is unknown, save a local draft. Write the [issue input](references/issue-contract.md) with a stable problem key, a reproducible check or decision rubric, and pass/fail criteria. Remove credentials, customer data and private conversation details. Include repository side notes only for observed problems.

From the installed skill directory, use the Python 3.9+ helper:

```bash
python3 scripts/improvement_issues.py record --input lesson.json
```

This is an offline preview. A draft-only request ends here. Issue publication requires invocation of this skill or standing capture authorization. If neither applies, present the local draft for approval.

For authorized capture, discover candidates before writing:

```bash
python3 scripts/improvement_issues.py find --input lesson.json --term "distinctive symptom" --save candidates.json
```

This scans all issue and comment pages once, including closed issues, and saves ranked summaries to a new file. Read `matches`. For `nextPage`, run `python3 scripts/improvement_issues.py page --snapshot candidates.json --page N` offline. Each page defaults to 20 summaries, exact markers first. Repeat `--term` for alternate wording or omit it to search for the skill name. Inspect plausible issues and linked MRs/PRs for the same underlying problem. A text match is a candidate for judgment. Verify a recurrence against the closed fix before using a new key and `regression_of`.

```bash
python3 scripts/improvement_issues.py record --input lesson.json --apply
```

Reuse the matching open issue's key. For a verified unmarked issue, add `--issue NUMBER`. The recorder rechecks markers immediately before writing, appends new evidence and suppresses identical repeats. Use one publisher per problem. After an uncertain write, inspect remote evidence before retrying. Keep the draft if readback is inconclusive. The helper uses authenticated `glab` or `gh` and preserves the GitLab proxy.

Return the issue link or local draft with the lesson and any unresolved attribution. Feedback capture does not authorize a skill-source edit. Issue-only scope forbids a source diff and a skill-change MR. An explicit implementation request goes to the implementation workflow. The optional `scripts/issue_only_boundary.py` phrase check can flag common routes. The user’s actual scope controls permission.
