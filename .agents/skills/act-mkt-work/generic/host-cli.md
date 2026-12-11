# Host CLI

Use `glab` for GitLab and `gh` for GitHub. Helpers require Python 3; shell helpers also require Bash and jq. Use absolute helper paths, or run from the skill root. Let the CLI use existing credentials; never extract or print tokens.

`python3 scripts/host_cli.py <gitlab|github> <logical-host> user` checks access through the same transport as subsequent operations. If a sandbox hides credentials or blocks network access, retry this read-only check through the execution tool's authorized escalation mechanism. Report access failures separately from authentication failures. Use a permitted MCP fallback only when the CLI is unavailable or actually unauthenticated; record why.

`ACT_MKT_GITLAB_TRANSPORT=auto|proxy|direct` defaults to `auto`, which detects CodeMaster environment keys. Proxy mode uses the configured CLI endpoint and verifies the logical hostname against `ACT_MKT_GITLAB_PROXY_HOST` (default `gitlab.agodadev.io`); never pass the upstream hostname or a hostname-prefixed repository to the proxy. Direct mode and GitHub bind `--hostname`. Fetch additionally verifies project URL/path and source/target IDs. `ACT_MKT_HOST_TIMEOUT` controls each request (default 60 seconds). API mutations use JSON stdin; a timeout is uncertain and must be reconciled before retrying.

| Command | Contract |
| --- | --- |
| `python3 scripts/host_cli.py <kind> <host> <endpoint> [--paginate] [--array-key <key>]` | Read JSON; reject malformed or repeated pages. |
| `bash scripts/repo-sync.sh …` | Pin a clone; see [local code access](local-code-access.md). |
| `python3 scripts/cleanup-workspaces.py …` | Track and clean owned resources; see [cleanup](cleanup.md). |
| `python3 scripts/review_delivery.py …` | [Fork-aware creation/reconciliation and evidence rendering](../references/review-delivery.md). |
| `python3 scripts/review_metadata.py refresh --input <metadata.json>` | Derive the final MR title and description from the current scope, preserving unrelated sections. |
| `python3 scripts/review_metadata.py check --input <metadata.json> --expected-revision <sha>` | Reject a missing title/description assessment, a readback mismatch, or a stale source SHA. |
| `python3 scripts/task-workspace.py …` | Prepare/check the approved [workspace manifest](task-workspace.md). |
| `bash scripts/update-managed-region.sh …` | Change only the description's managed region and verify readback. |
| `bash scripts/ci-wait.sh <kind> <host> <project> <sha> [--mr <iid>] --timeout 0` | One CI read for the published source SHA. |

CI exits: `0` current-source success, `1` failure, `2` pending/unverifiable, `10` source moved. GitLab synthetic merge pipelines count only with verified source-parent provenance. Use a platform event callback for pending CI when available; portable polling remains bounded. Never substitute an old successful pipeline.
