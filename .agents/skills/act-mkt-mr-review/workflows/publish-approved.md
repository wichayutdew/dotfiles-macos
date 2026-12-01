# Stage: publish

Execute only the current human-approved actions under [review actions](../generic/review-actions.md) and [host CLI](../generic/host-cli.md). Do not wait for CI.

Reuse confirmed IDs and the recorded journal. Before publishing proof requests, reread description, attachments and discussions even at the same SHA; new proof or an existing equivalent request routes to `refresh`. A closed/merged review retires obsolete publication with its actual completed/unconfirmed/undelivered ledger. Source or target movement on an open review requires fresh evidence and revalidation; materially changed actions require approval.

```bash
bash scripts/publish-review.sh <approved-actions.json> --approved-sha256 <approved-digest>
```

Keep the default `.delivery.json` journal or pass its recorded `--journal` path. The helper validates pinned/current identities, revisions and anchors, reconciles markers and reads back native IDs; GitHub inline actions use one `COMMENT` review. Never change approved text or convert failed inline actions to generic comments. Uncertain writes remain unconfirmed: do not delete/switch journals or repost an attempted action merely because it is absent. Ambiguous/unavailable readback blocks further writes.

Checkpoint the returned ledger, journal and generic-action reasons. Exit `10` means `refresh`, `11` means `done`, `3` invalid/conflicting actions, `1` unconfirmed publication. `conflict`, `not-found-after-post`, `readback-unavailable`, `unconfirmed` and `skipped-after-failure` statuses are not completion. Never approve, merge, resolve, close or delete.

Return MR/SHA, advisory verdict, required changes, nits, outstanding proof and confirmed IDs. Attach factory results to the matching story/MR handoff; re-review refreshes code and proof.

`ready`: all approved actions confirmed; report publication separately from quality. `handoff`: transient failure. `refresh`: changed open-review evidence. `done`: closed/merged review, actual ledger only. `blocked`: unreconciled identity, authority or ambiguous writes.
