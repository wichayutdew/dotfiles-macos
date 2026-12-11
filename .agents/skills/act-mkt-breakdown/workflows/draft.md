# Draft the backlog

Author `$TASK_ROOT/breakdown.json` using the [content guide](../generic/epic-and-stories.md) and [CLI schema](../references/backlog-cli.md). Preserve the user's presentation/canonical document alongside the structured source.

Choose one coherent epic and independently implementable/testable/reviewable slices. Keep cross-repository changes together when necessary for a working outcome; split by outcomes and real prerequisites. Surface unrelated work, avoid duplicates and invented estimates/assignees/dates/priorities. Carry report decisions into the responsible stories, including security, capacity, rollout, flags and experiments. Keep unresolved decisions explicit while progressing independent slices.

```bash
python3 "$SKILL_ROOT/scripts/backlog.py" validate --draft "$TASK_ROOT/breakdown.json"
python3 "$SKILL_ROOT/scripts/backlog.py" lint --draft "$TASK_ROOT/breakdown.json"
python3 "$SKILL_ROOT/scripts/backlog.py" render --draft "$TASK_ROOT/breakdown.json" --output "$TASK_ROOT/breakdown-draft.md"
```

Before rendering, incorporate canonical user edits. Validation checks structural contracts and executable order. Lint warns when prose is too long to scan and fails when an acceptance criterion is copied into another section. A lint warning does not authorize deleting a contract. Judge coverage, achievable acceptance criteria and meaningful dependencies yourself. Checkpoint JSON/draft/digest and proceed to [review](review.md).
