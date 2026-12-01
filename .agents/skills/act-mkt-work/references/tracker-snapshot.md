# Complete tracker snapshots

Use this for tracker-backed intake. The helper preserves source records and retrieves hierarchy/dependency context; it does not summarize criteria, infer implementation scope, parse textual blockers or write to a tracker.

```bash
python3 /absolute/skill/scripts/tracker_snapshot.py \
  --adapter /task/tracker-adapter.json \
  --request /task/tracker-request.json \
  --output /task/tracker-snapshot.json \
  2> /task/tracker-snapshot-error.json
```

Requires Python 3.9+ and an available, verified **read-only provider bridge**. There is no assumed universal Jira/Linear CLI. Configure the bridge only after inspecting the actual connector/provider schema and auth available in the environment. An MCP-only connector needs an environment-provided executable bridge implementing the contract below; this helper cannot invoke arbitrary MCP tools by name. If no bridge exists, retrieve the complete evidence through the available connector directly and retain the same scope/completeness obligations.

`tracker-adapter.json` is an explicit argv array, such as `["python3", "/absolute/task/verified-provider-bridge.py"]`. The command invokes it without a shell, inherits its configured auth, and sends one JSON request on stdin per operation. Use absolute executable/script/config paths; the bridge runs from the invoking cwd. Only configure trusted bridge code; its `read_only` declaration is a contract, not a security sandbox.

`tracker-request.json`:

```json
{
  "schema_version": 1,
  "tracker": "verified-provider-and-workspace-identity",
  "root_id": "ACT-123",
  "scope": "epic",
  "original_input": "The complete original user request, unchanged.",
  "context_ids": []
}
```

`scope` is `story` or `epic`. Optional `context_ids` adds explicitly identified contracts/blockers as evidence, without expanding implementation scope. A story fetches no children or siblings. An epic traverses every direct-child page recursively, including completed items and nested types. Parent ancestors, native incoming blockers and typed required references are context only. Outgoing dependents are retained as native relations but not fetched merely because they are linked.

## Bridge protocol v1

Every request contains `protocol_version: 1`, the configured `tracker`, and `operation`. Return exactly one JSON object on stdout; diagnostics belong on stderr and must not expose credentials. Authentication and provider-specific pagination/mapping are the bridge's responsibility. Failed access returns a nonzero exit or `{"error": {...}}`; never return an empty successful page for inaccessible data.

| Operation and request fields | Required response |
| --- | --- |
| `describe` | `{protocol_version:1, tracker, read_only:true, capabilities:{complete_records:true, relations:true, all_children:true, native_dependencies:true}}` |
| `record`, `id` | `{id, record_complete:true, raw:{...}, parents:[id], requirements:[id]}` |
| `children`, `id`, `cursor`, `include_completed:true` | `{id, items:[child_id], next_cursor:string_or_null, all_statuses:true, raw:...}` |
| `relations`, `id`, `cursor` | `{id, items:[relation], next_cursor:string_or_null, raw:...}` |

Use stable IDs consistently in requests and responses; preserve original provider IDs/URLs in `raw`. `record_complete:true` attests that required field expansions and provider-internal record pagination are complete, including original description, criteria, status, timestamps, formatting and linked requirement evidence. Do not substitute a search-result summary. `parents` follows the provider's actual hierarchy; `requirements` includes only source-backed typed required references, not semantic guesses or every related issue.

A relation is `{id, source, target, kind, native_type, raw}`. Normalize a verified native blocker into `kind:"blocks"`, with `source` the prerequisite and `target` the blocked item. Preserve the exact native type and payload. Use `kind:"other"` for other native relations, without inventing a dependency. A relation returned from both endpoints must have the same canonical orientation, identity and raw payload.

A null initial cursor means first page; a null `next_cursor` means proven exhaustion. Every child page must include all statuses and types. Return duplicate IDs unchanged if the provider repeats them across pages; the helper reconciles record retrieval while retaining all original pages. Complete relation pagination is required even for completed items. The bridge must surface provider truncation/errors instead of claiming exhaustion.

If the provider has no native dependencies, set `native_dependencies:false`, return other native relations normally, and preserve textual references in raw records. The snapshot then reports `dependency_coverage:"textual_review_required"`; the agent must interpret agreed directional references and retrieve their IDs through `context_ids` or the connector before planning. `all_children:false` is allowed for story scope but blocks an epic.

## Output and failure contract

The snapshot contains the unchanged request, ordered implementation `scope_ids`, complete records with context reasons, native relations, hierarchy edges, dependency coverage and every raw adapter request/response. Ordering, IDs, timestamps and source strings are preserved; JSON whitespace is reserialized. `complete:true` attests protocol retrieval completeness, not semantic accuracy or readiness to implement.

Repeated cursors, missing required records, incomplete fields/status coverage, contradictory identities/relations, hierarchy/dependency cycles and provider failures produce exit `1`. Captured responses and the exact failure are emitted as JSON on stderr; retain that evidence. The final output is atomically replaced only after every required read succeeds, with owner-only permissions. An existing snapshot stays unchanged on failure and must not be mistaken for a fresh result. CLI usage errors exit `2`.

Defaults bound each bridge call to 30 seconds, records to 1000 and pages to 10000; override with `--timeout`, `--max-records` or `--max-pages` when justified. Reaching a limit fails as incomplete. No credentials, provider mutation, shell evaluation or Git operation is introduced by the helper.
