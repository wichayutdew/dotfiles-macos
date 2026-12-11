# Host CLI

Use `glab` for GitLab and `gh` for GitHub. Helpers require Python 3; shell helpers also require Bash and jq. Use absolute helper paths, or run from this skill root without changing the inherited task root. Let the CLI use existing credentials; never extract or print tokens.

`python3 scripts/host_cli.py <gitlab|github> <logical-host> user` checks access through the helper transport. If sandbox restrictions block access, retry this read-only check through the execution tool's authorized escalation mechanism; access denial is not evidence of missing authentication. A permitted MCP fallback is only for an unavailable or actually unauthenticated CLI; record why.

`ACT_MKT_GITLAB_TRANSPORT=auto|proxy|direct` defaults to `auto`, detecting CodeMaster environment keys. Proxy mode uses the configured endpoint and requires `ACT_MKT_GITLAB_PROXY_HOST` (default `gitlab.agodadev.io`) to match the logical host. Never pass the upstream hostname or a hostname-prefixed repository through that proxy. Direct mode and GitHub bind `--hostname`. `ACT_MKT_HOST_TIMEOUT` sets each request timeout (default 60 seconds); writes use JSON stdin and are never retried blindly.

| Command | Contract |
| --- | --- |
| `python3 scripts/host_cli.py <kind> <host> <endpoint> [--paginate] [--array-key <key>]` | Read JSON, including complete paginated arrays. |
| `bash scripts/fetch-mr.sh <url> <out>` | Evidence, source/target fork identities and `snapshot.json`, with revision recheck. |
| `python3 scripts/review_snapshot.py delta <before.json> <after.json>` | Native-ID additions, changes, removals and revision/status changes; no semantic verdict. |
| `python3 scripts/publish_replies.py <actions.json>` | Read-only reconciliation and exact action digest; see [reply delivery](reply-delivery.md). |
| `python3 scripts/publish_replies.py <actions.json> --apply --approved-sha256 <digest>` | Native-parent replies with persistent journal and readback. |
| `bash scripts/update-managed-region.sh <kind> <host> <project> <iid> <content.md> [--under-heading <heading>] [--dry-run]` | Preserve description text outside one managed region; content must include retained scenarios. |
| `python3 scripts/review_metadata.py refresh --input <metadata.json>` | Derive the final MR title and description from the current scope, preserving unrelated sections. |
| `python3 scripts/review_metadata.py check --input <metadata.json> --expected-revision <sha>` | Reject a missing title/description assessment, a readback mismatch, or a stale source SHA. |
| `bash scripts/ci-wait.sh <kind> <host> <project> <sha> [--mr <iid>] --timeout 0` | One current-source CI observation; `2` means pending/missing/unverified. |
| `python3 scripts/task-workspace.py … --check` | Validate inherited paths without creating resources; see [task workspace](task-workspace.md). |
| `bash scripts/repo-sync.sh …` | Dedicated inspection clones only; see [local code access](local-code-access.md). |
| `python3 scripts/cleanup-workspaces.py …` | Owned-resource tracking; see [cleanup](cleanup.md). |

Exit codes: `0` confirmed; `1` failed checks or unconfirmed writes; `2` pending CI; `3` invalid/ambiguous input or host failure; `10` moved revision; `11` closed review. Use the environment's external-event callback when available; otherwise a bounded wait is permitted. GitLab merged-result CI requires current-MR pipeline association plus source-parent evidence; an older green pipeline never satisfies the check.
