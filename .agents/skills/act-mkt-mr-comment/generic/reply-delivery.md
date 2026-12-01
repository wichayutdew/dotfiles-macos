# Reply delivery contract

`actions.json` contains `kind`, `host`, `project`, `iid`, `expectedHeadSha`, `sourceProjectId`, `targetProjectId`, `sourceBranch`, `targetBranch`, and `actions`. Copy review identity from the current fetch index. Each action requires unique `id` and stable `marker` (letters, digits, `:._/-`), exact `body`, `type`, and positive integer native `parentId`.

| Type | Native target |
| --- | --- |
| `gitlab-discussion` | Existing parent note in the exact `discussionId`; reply inside that discussion. |
| `gitlab-note` | Verified standalone note; approved body must include its canonical `#note_<id>` URL. Posts a general note. |
| `github-review` | Original root review-comment ID; replies use the native replies endpoint. A reply-to-reply parent is rejected. |
| `github-issue` | Existing general PR comment; approved body must include its exact `html_url`. Posts a general comment. |

The delivered body is the exact `body` plus two newlines and `<!-- marker -->`. Show this representation before approval. Dry-run prints `actionsSha256`; record it with human approval and pass it to `--apply --approved-sha256 <digest>`. Changed actions require refreshed approval.

The helper checks every parent and existing marker before any write, then rereads source/target/state and comments before each action. It never changes reply type, resolves a thread, approves or merges. A changed source or closed review stops delivery. Defect interpretation, truthful fix claims, accepted declines and completion criteria remain the agent's responsibility.

Delivery uses `<actions.json>.delivery.json` by default, or `--journal <path>`. The journal binds the action document, locks concurrent delivery and records intent before a POST. A confirmed matching reply can be recovered after a timeout without another write. If an attempted reply remains absent or readback fails, it stays unconfirmed and blocks another POST for that action. Preserve the journal; reconcile with host evidence before explicitly retiring an uncertain action. Never delete or replace it merely to retry. Checkpoint its path and confirmed IDs in the task context.
