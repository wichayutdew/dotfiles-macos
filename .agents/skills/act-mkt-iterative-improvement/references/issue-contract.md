# Improvement issue contract

Title: a short imperative improvement, such as `Check the remote before filing skill feedback`.

The helper renders these five sections:

1. **Skill to improve** — exact name, source repository, and source path/revision.
2. **Current behavior** — concise observed failure, expected behavior, evidence.
3. **Proposed improvement** — deterministic command/script/check with input and
   expected result, or a concrete judgment-based method and evaluation rubric.
4. **Goal and benefit** — assessable acceptance criteria and practical benefit.
5. **Repository side notes** — each affected repository, symptom, deterministic
   measure and verification; `None identified` is valid.

One issue per coherent improvement. Use a stable, lowercase `problem_key` describing
the failure mechanism, not the date, title, or user mood. Reuse that key when the
same complaint recurs. The marker hashes provider, repository, skill and key; it
supports exact deduplication, while the agent still checks semantic duplicates.

Example input (illustrative, not an issue to publish):

```json
{
  "provider": "gitlab",
  "repo": "Activities/activities-marketing-tech/act-mkt",
  "skill": "act-mkt-iterative-improvement",
  "source": "skills/act-mkt-iterative-improvement/SKILL.md at verified source SHA",
  "problem_key": "wrong-source-repository",
  "title": "Resolve the skill source before creating improvement issues",
  "problem": "Feedback about a shared skill was filed in the application's repository.",
  "expected": "File feedback in the verified repository that maintains the skill.",
  "evidence": "A sanitized example identifying the invoked skill, observed destination, and source metadata.",
  "kind": "deterministic",
  "improvement": "Read the installed source manifest and git remote get-url origin in its source checkout. Validate that the referenced skill path exists; stop with a saved draft when ownership is unresolved.",
  "acceptance": [
    "With distinct application and skill repositories, the issue targets the skill repository.",
    "An unresolved source produces a local draft and no remote issue."
  ],
  "benefit": "Feedback reaches the maintainer who can fix the repeated failure.",
  "side_notes": [
    {
      "repo": "provider:group/affected-repository",
      "problem": "Describe an independently observed repository problem.",
      "measure": "Name the lint/format/repo-skill rule to add and the failing example it rejects.",
      "verification": "Give the command and expected pass/fail result."
    }
  ]
}
```

`kind` is `deterministic`, `judgment`, or `mixed`. Use an empty `side_notes` array
when there are none. For a regression after a completed fix, add `regression_of`
with the old issue URL and choose a distinct problem key. Read the old fix and
verify the recurrence first. For additional evidence on an open issue, reuse its
key or explicitly select it with `--issue`.
