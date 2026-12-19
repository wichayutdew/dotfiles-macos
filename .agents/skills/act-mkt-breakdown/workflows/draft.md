# Draft the backlog

Use the [content guide](../generic/epic-and-stories.md) to map each requirement to an owner, blockers and observable evidence. Check the combined journey, dependency direction and unresolved choices against the report. Deliver an ordinary Markdown draft here, even when a tracker is named.

For a tracker-ready proposal or creation, incorporate the latest canonical edits in `breakdown.json`. Verify the destination, field mappings, identity marker and relationships against the [schema](../references/proposal-schema.md). From the skill root run:

```bash
python3 scripts/backlog.py propose --draft "$TASK_ROOT/breakdown.json"
```

Assess the warnings and present the returned Markdown. Preserve any specified canonical destination. For creation, [review](review.md) this exact digest.
