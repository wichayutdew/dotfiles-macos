# Host CLI

Use `glab` for GitLab and `gh` for GitHub. Helpers require Python 3; shell helpers also require Bash and jq. Use absolute helper paths, or run from the skill root. Let the CLI use existing credentials; never extract or print tokens.

`python3 scripts/host_cli.py <gitlab|github> <logical-host> user` checks access through the same transport as subsequent operations. If a sandbox hides credentials or blocks network access, retry this read-only check through the execution tool's authorized escalation mechanism. Report access failures separately from authentication failures. Use a permitted MCP fallback only when the CLI is unavailable or actually unauthenticated; record why.

`ACT_MKT_GITLAB_TRANSPORT=auto|proxy|direct` defaults to `auto`, which detects CodeMaster environment keys. Proxy mode uses the configured CLI endpoint and verifies the logical hostname against `ACT_MKT_GITLAB_PROXY_HOST` (default `gitlab.agodadev.io`); never pass the upstream hostname or a hostname-prefixed repository to the proxy. Direct mode and GitHub bind `--hostname`. Fetch additionally verifies project URL/path and source/target IDs. `ACT_MKT_HOST_TIMEOUT` controls each request (default 60 seconds). API mutations use JSON stdin; a timeout is uncertain and must be reconciled before retrying.

| Command | Contract |
| --- | --- |
| `python3 scripts/host_cli.py <kind> <host> <endpoint> [--paginate] [--array-key <key>]` | Read JSON; paginate arrays or an object array. Reject malformed or repeated pages. |
| `bash scripts/fetch-mr.sh <url> <out>` | Complete host evidence and fork identity; fails if the revision changes during retrieval. |
| `python3 scripts/validate_actions.py <actions.json>` | Offline schema, identity, diff digest and changed-line validation; prints approval digest. |
| `bash scripts/publish-review.sh <actions.json> --dry-run` | Validate and reconcile candidates without writing. Add `--with-digest` for the approval record. |
| `bash scripts/publish-review.sh <actions.json> --approved-sha256 <digest> [--journal <path>]` | Publish exact approved actions with locked persistent intent and native-ID readback. |
| `bash scripts/repo-sync.sh …` | Pin a local inspection clone; see [local code access](local-code-access.md). |
| `python3 scripts/cleanup-workspaces.py …` | Track and clean owned resources; see [cleanup](cleanup.md). |

See [review actions](review-actions.md) for the input contract. Exit codes: `0` confirmed; `1` unconfirmed write; `3` invalid/ambiguous input or host failure; `10` moved revision; `11` closed review. Read CI once as context; do not wait for CI to review or publish approved comments.
