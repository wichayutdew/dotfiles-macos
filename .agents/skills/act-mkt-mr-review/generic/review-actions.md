# Review action contract

Create `actions.json` with `kind`, `host`, `project`, `iid`, `expectedHeadSha`, `sourceProjectId`, `targetProjectId`, `sourceBranch`, `targetBranch`, `baseBranchSha` copied from fetch `index.json`; GitLab also requires `diffRefs`. Set `evidenceIndex` to that index's absolute path or a path relative to the actions file. Fetch binds the adjacent `diff.patch` with `diffSha256`.

Each action has a unique `id`, stable unique `marker` (letters, digits, `:._/-`), exact `body`, and `type`:

| Type | Additional fields |
| --- | --- |
| `inline-comment` | `path`, `oldPath` for a rename, positive integer `line`, `side` (`new` for an added line; `old` for a removed line) |
| `generic-comment` | Nonempty `reason` explaining why a valid changed-line anchor is unavailable or identifying an MR-level evidence request |

`baseBranchSha` is the GitHub PR base SHA or the GitLab target branch commit from fetch. Publication rechecks it even when the source head is unchanged; GitLab also requires all three diff refs to match. Any target movement requires a fresh snapshot and approval of affected actions.

`validate_actions.py` checks identity, source/target revision, complete hunk counts, exact diff digest, changed-line membership, rename paths, unique IDs/markers and required fields. It does not establish defect validity or approval. The publisher adds exactly two newlines and `<!-- marker -->` to each body; include that final representation in the human-approved artifact. No fallback from inline to generic is permitted.

For approval, run `publish-review.sh <actions.json> --dry-run --with-digest` once. It performs the offline validation, reconciles current host state and returns `results` and `actionsSha256`. Record that digest with the human approval. Publication requires that digest and refuses any changed action file. The publisher rereads state/revision/source/target and reconciles all markers before writing. Existing comments must match body, root comment type, anchor and any previously confirmed native IDs exactly; a reply in another thread is not the approved action. GitHub inline findings use a single `COMMENT` review. No command approves, resolves or merges a review.

Real publication locks and persists `<actions.json>.delivery.json`, or the explicit `--journal <path>`. Keep that path with the immutable approved action file in the task checkpoint. The journal binds its complete document/digest and records every intended POST before sending, including every member of a GitHub batch. An accepted but not yet visible write, timeout or failed readback stays unconfirmed. Rerunning with the same journal reads host state and can recover an exact matching comment; absence of an attempted action blocks all further writes, rather than authorizing another POST.

Dry-run is read-only, including the journal. A conflicting marker, native identity or approved-document digest fails closed. Preserve journals across compaction and retries; never delete one, switch paths or change the action file merely to bypass an uncertain write. Reconcile unresolved attempts from host evidence before preparing a separately approved action version and its journal. The helper never infers failure from an absent response or retries a POST automatically.
