# Stage: intake

Retrieve complete source evidence for the invoking request and current steering. Do not mutate tracker records, Git, remotes or worktrees. Capture the absolute invocation directory before changing cwd; preserve an inherited task root and branch identity. Repository/review links are evidence, not authority to select the launch checkout.

For tracker input, follow the [snapshot contract](../references/tracker-snapshot.md) and execute `tracker_snapshot.py` with a verified read-only bridge. Without a bridge, use the named tracker connector under the same completeness contract. Retain full raw records/pages, including completed epic descendants; a story's parent and blockers remain context, without adding siblings. Reconcile breakdown mappings with current records. Interpret source-backed textual blockers when native links are unavailable, preserving direction and retrieving referenced IDs; flag ambiguity and inaccessible requirements.

Return source identity, unchanged original input, complete tracker records or null, retrieval metadata and restart facts under `Completed`, using full-content references where needed. Preserve wording, order, IDs, timestamps, URLs and formatting. Do not summarize, classify, extract criteria, choose branch/commit types or recommend implementation. Put user-answerable business gaps in the plan; never silently choose between contradictory issue identities.

`ready`: complete evidence; `Remaining: None.`
`handoff`: transient read-only retrieval remains; checkpoint exact missing evidence.
`blocked`: required evidence is unavailable, contradictory or unsafe to retrieve; report the factual gap without asking a separate question.
