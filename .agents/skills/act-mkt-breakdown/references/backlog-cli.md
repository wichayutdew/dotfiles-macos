# Backlog CLI contract

`python3 <skill-root>/scripts/backlog.py` uses Python 3's standard library and POSIX file locks. It works from any directory and requires no other skill. It validates and renders the draft, binds explicit creation approval to its digest, resolves confirmed IDs, and journals every tracker action. It does not select scope, assess acceptance-criteria quality, establish human approval, or provide a production Jira/Linear adapter.

## Draft and approval

Start with [the executable fixture](../scripts/fixtures/backlog.json), replacing all fixture values with facts from the report and read-only tracker discovery. The JSON is the structured source; render `breakdown-draft.md` from it. Preserve an explicitly selected canonical document and synchronize user edits into the JSON before rendering and approval. Never overwrite unincorporated user edits.

| Field | Required contract |
| --- | --- |
| `schemaVersion` | `1` |
| `sourceReport` | Canonical `reference` and immutable `version` or digest |
| `destination` | `tracker` and at least one verified `workspace`, `team`, or `project` identity |
| `hierarchy` | Actual `epicType`, `storyType`, `parentField`, `descriptionField`, and `acceptanceCriteriaField` (null means fourth description section) |
| `identity.field` | Verified provider property/field that can persist and retrieve a unique operation marker; approval includes adding it to each item |
| `relationship` | Native: `representation: native`, exact `nativeType`, `prerequisiteRole`, `dependentRole`. Approved reference fallback: `representation: reference`, exact `field` and `heading` |
| `epic` | `title`, `flow`, nonempty `paths`, optional user-selected `metadata` |
| `epic.paths[]` | Unique `id`, `scenario`, `expected`, `stories` IDs. Multiple stories require `check: {name, location}`; an external launch prerequisite may instead identify `externalOwner` with empty `stories` |
| `stories[]` | Unique `S1`, `S2`, … `id`; `[repository/service]Outcome` `title` with at most ten outcome words; `sections`; optional user-selected `metadata` |
| `sections` | Exactly `Repositories`, `Scope / goal`, `Things to do`, `Acceptance criteria`, each a nonempty array of Markdown bullet text |
| `dependencies[]` | `prerequisite`, `dependent` story IDs and explanatory `condition`; each directed edge once |
| `questions` | Optional array; unresolved questions block creation preparation |

The validator rejects missing/unknown fields, duplicate IDs, unknown path/dependency endpoints, cycles and unusable content references. Use `{{S1.id}}` or `{{S1.url}}` in story content when a native identity is needed; those references add creation prerequisites. The epic cannot reference not-yet-created child IDs. Its approved coverage table retains stable draft labels, with their native mapping in the journal and final handoff. Native relationship creation uses confirmed endpoint IDs. External tracker prerequisites remain explicit story text or external-owner checks; automatically creating cross-project/existing-item links is not supported.

```bash
python3 "$SKILL_ROOT/scripts/backlog.py" validate --draft "$TASK_ROOT/breakdown.json"
python3 "$SKILL_ROOT/scripts/backlog.py" lint --draft "$TASK_ROOT/breakdown.json"
python3 "$SKILL_ROOT/scripts/backlog.py" render --draft "$TASK_ROOT/breakdown.json" --output "$TASK_ROOT/breakdown-draft.md"
```

`lint` prints JSON `warnings` and `errors`. Exit `0` when there are no errors, including when concise-story warnings remain. Exit `2` when an acceptance criterion is repeated outside its section. Set story `metadata.presentation` to `detail` only when the user asked for the longer form; that suppresses length and count warnings and does not suppress duplication or a missing multi-service flow.

Rendering is read-only toward the tracker and prints `draftDigest`. After the user explicitly authorizes this exact destination, content, hierarchy, markers and relationships, record `approval.json`:

```json
{"decision":"approved-create","draftDigest":"<rendered digest>","evidence":"<actual user decision and conversation reference>"}
```

```bash
python3 "$SKILL_ROOT/scripts/backlog.py" prepare --draft "$TASK_ROOT/breakdown.json" --approval "$TASK_ROOT/approval.json" --journal "$TASK_ROOT/backlog-journal.json"
```

Preparation refuses unresolved questions, a mismatched approval digest or an existing journal. The journal is locked, written atomically with restrictive file permissions, and flushed before an external write. Keep the journal, its lock, and the structured draft in the task root; record their paths and summary in `.task-context.json`. Never delete a journal to retry. Changed content/destination needs approval for the affected scope and deliberate reconciliation with existing confirmed IDs; this CLI deliberately refuses automatic migration to a new digest.

## Adapter protocol

Use an adapter only after inspecting its implementation and verifying the selected tracker's current fields, parent semantics, marker lookup, pagination, and native endpoint directions. No production adapter ships here. Native MCP use is supported by the receipt commands below. If the provider cannot persist/search the marker or establish a safe missing-write outcome, retain the action as unconfirmed instead of inventing capabilities.

```bash
python3 "$SKILL_ROOT/scripts/backlog.py" run --draft "$TASK_ROOT/breakdown.json" --journal "$TASK_ROOT/backlog-journal.json" --adapter-json '["python3","/absolute/path/verified_tracker_adapter.py"]' --limit 10
```

The explicit argument array is executed without a shell. Authentication stays in the adapter's normal authenticated environment; never place credentials in arguments, draft, approval, journal, or receipts. Each call receives one JSON request on stdin and returns one JSON object on stdout. Diagnostic logs belong on stderr without credentials. Calls have a configurable 30-second timeout. `run` locks the journal during reconciliation and mutation; do not run a second writer manually.

Request fields: `schemaVersion: 1`, `operation: probe|create`, stable `actionId`, write `attempt`, deterministic `operationKey`, `requestDigest`, and `expected`. `requestDigest` is SHA-256 of the sorted compact UTF-8 JSON request before `requestDigest` and `operation` are added. Each `begin` increments the attempt and changes its digest, so an old absence receipt cannot authorize retrying an uncertain write. The operation key stays stable across attempts and is derived from the approved draft digest and action ID, never a title match.

`expected` is the exact normalized readback contract:

- Item: `kind: item`, destination, `objectType`, `title`, mapped `fields`, user-selected `metadata`, `parent` (null or `{field,id}`), and `identity: {field,value}`. Map the identity marker into its verified provider property/field without discarding existing approved metadata. Reject conflicting field mappings. Preserve exact approved text; a provider rich-text format needs a verified reversible normalization.
- Native relation: `kind: relationship`, destination, `representation: native`, `nativeType`, native role names, `prerequisite` ID and `dependent` ID. Query both endpoints and reconcile the native direction; a reverse existing edge is a conflict, never permission to reverse it.
- Approved reference: `kind: relationship`, destination, `representation: reference`, `field`, `heading`, prerequisite and dependent IDs. Read the dependent item's current field; add only the missing approved prerequisite reference while preserving unrelated content. Read back the exact reference. A reference has no native blocker enforcement.

`probe` must independently fetch provider state, exhaust all applicable pages, and return a normalized receipt. A successful create response alone is never a readback. An item is found only by its exact stored marker or a previously verified ID **plus** full content/destination/parent/marker agreement. Same-title matches never establish identity. Relationships match exact endpoint IDs, representation, native type and direction. `create` performs only the requested missing approved action and returns any JSON acknowledgement; the runner always probes afterward, including after an error or timeout.

Every receipt has these fields and no arbitrary provider-response dump:

```json
{
  "operationKey": "<request operationKey>",
  "requestDigest": "<request requestDigest>",
  "phase": "readback",
  "status": "found",
  "observed": {"<exact normalized expected contract>": "..."},
  "remote": {"id": "<native item/relation ID or reference identity>", "url": "<reviewable URL>"},
  "evidence": {"reference": "<readback artifact/API reference>", "observedAt": "<timestamp>"}
}
```

| Status | Additional fields and effect |
| --- | --- |
| `found` | Exact `observed` equals request `expected`; `remote.id`/`url` required. Confirm the action and retain proof. |
| `absent` | `complete: true`, `retrySafe: true` required. Evidence must establish authoritative absence and safe retry, including any earlier attempt. An eventually consistent empty search or incomplete page is insufficient. |
| `unknown` | Incomplete or ambiguous result. Retain unconfirmed; no creation. |
| `conflict` | Marker/content/destination mismatch or unsupported mapping. Retain for reconciliation; no write. |
| `reverse` | Existing opposite native relation. Retain it and request approval for any correction; no write. |

The adapter is responsible for truthful readback evidence and native mapping. The CLI validates receipt structure and exact agreement; it cannot authenticate a fabricated receipt or approval. Reconcile transient failures with bounded retries through the same journal. `run` makes at most one create attempt per selected action per invocation. Exit codes: `0` success/complete, `2` invalid input or failed/mismatched readback, `3` valid but incomplete/blocked run. Partial completion and ambiguous results retain confirmed IDs and all events.

## Native MCP execution without an adapter

1. `next --draft ... --journal ...` emits the first unconfirmed request and its digest. Read provider state using the available tracker connector and translate the verified result to the receipt contract.
2. `receipt --draft ... --journal ... --action item:E --request-digest <digest> --file readback.json` records that result. A found result advances to the next action; a safe-absence result permits `begin`.
3. `begin --draft ... --journal ... --action item:E --request-digest <digest>` durably marks the action uncertain **before** calling the native creation tool with the exact request mapping. `begin` refuses any state except verified safe absence and emits the new attempt's request/digest.
4. Independently read back the native item/relation and record another receipt using that new digest. If the call times out or the session stops, do not call create again: repeat `next` and readback/receipt first. An uncertain result remains blocked until established found or safely absent; receipts from an earlier attempt are rejected.
5. `status --draft ... --journal ...` summarizes confirmed and unconfirmed actions. Hand off only verified links and explicitly name remaining work. No automatic rollback, deletion, reparenting, status change, or notification is supported.

## Local executable walkthrough

The [fixture adapter](../scripts/fixtures/tracker_adapter.py) is a local JSON file simulator, not a Jira/Linear client. From any directory, set `SKILL_ROOT` and a temporary `TASK_ROOT`, copy the example to `breakdown.json`, run validate/render, and create fixture-only approval evidence using its returned digest. Run prepare, then:

```bash
python3 "$SKILL_ROOT/scripts/backlog.py" run --draft "$TASK_ROOT/breakdown.json" --journal "$TASK_ROOT/backlog-journal.json" --adapter-json "[\"python3\",\"$SKILL_ROOT/scripts/fixtures/tracker_adapter.py\",\"$TASK_ROOT/fixture-tracker.json\"]" --limit 2
python3 "$SKILL_ROOT/scripts/backlog.py" run --draft "$TASK_ROOT/breakdown.json" --journal "$TASK_ROOT/backlog-journal.json" --adapter-json "[\"python3\",\"$SKILL_ROOT/scripts/fixtures/tracker_adapter.py\",\"$TASK_ROOT/fixture-tracker.json\"]" --limit 10
python3 -m unittest discover -s "$SKILL_ROOT/scripts" -p test_backlog.py -v
```

The first run exits 3 with a confirmed epic and first story; the second completes the second story and directed link. Tests also exercise cycles, changed approval/destination, reverse links, native receipts, uncertain outcomes, mismatched readbacks and a failed create response after a successful write. These are fixture validations, not evidence of live provider writes.
