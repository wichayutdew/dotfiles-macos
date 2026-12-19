# Issue input

Use one JSON object per failure mechanism. The helper renders the five issue sections and derives the problem marker from provider, repository, skill and stable `problem_key`. Keep the same key when the title or evidence changes.

```json
{
  "provider": "gitlab",
  "repo": "team/skills",
  "skill": "example-review",
  "source": "skills/example-review/SKILL.md at <verified SHA>",
  "problem_key": "wrong-target",
  "title": "Check the review target",
  "problem": "The reviewer used the default branch.",
  "expected": "Review the requested revision.",
  "evidence": "Requested revision A, inspected B.",
  "kind": "deterministic",
  "improvement": "Compare the local HEAD with the requested revision before reviewing the diff.",
  "acceptance": ["Mismatched revisions stop the review and identify both revisions."],
  "benefit": "Findings apply to the requested change."
}
```

Use `gitlab` or `github` and a verified repository path. Choose `deterministic`, `judgment` or `mixed`. For a deterministic improvement, specify the input, check, expected result and where it runs. For judgment, give a decision method, representative case and observable rubric.

Optional `side_notes` is an array of objects with `repo`, `problem`, `measure` and `verification` for independently observed issues. For a verified recurrence after closure, set `regression_of` to the old issue URL and choose a new key.
