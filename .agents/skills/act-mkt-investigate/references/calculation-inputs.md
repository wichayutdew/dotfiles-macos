# Calculation and report input contracts

Run `python3 scripts/investigation-tools.py calculate <input.json>` from the skill root, or use the script's absolute path from any directory. It reads files and prints JSON; no network or writes. Exit `0` means valid input, `1` invalid data, `2` CLI usage error. Requires Python 3.10+ standard library. Resolve evidence paths relative to their input/manifest file, never the shell directory.

Input is `{"schema_version": 1, "traffic": {...}, "capacity": {...}, "storage": {...}}`; include only applicable modules. Unknown fields, invalid units and nonfinite numbers fail. Use JSON `null` for supported unknown quantities. Each module requires the provenance object below. The commands verify structure and arithmetic, not whether inputs or claims are true.

## Provenance

```json
{
  "status": "modeled",
  "source": "verified source/emitter revision or measurement reference",
  "selection": "exact route, action, deployment, population and filters",
  "query": null,
  "result_path": null,
  "executed_at": null,
  "assumptions": ["Explicit conditional model assumption"],
  "limitations": [],
  "visual": "local/unpublished; no verified graph"
}
```

All fields are required. `status` is `measured`, `derived`, `modeled`, `unavailable` or `failed`. Measured evidence requires the actual query string, an existing raw result file and execution timestamp; modeled evidence requires assumptions. Unavailable/failed records require limitations and cannot supply traffic calculations. Preserve warnings, returned coverage and missing-data reasons in limitations. Never relabel a model as measured to satisfy validation.

All windows are `{"start":"2026-11-30T00:00:00Z","end":"2026-11-30T00:02:00Z"}` with explicit UTC offsets and end after start. Windows and buckets are half-open intervals `[start,end)`.

## Traffic

```json
{
  "window": {"start":"2026-11-30T00:00:00Z","end":"2026-11-30T00:02:00Z"},
  "step_seconds": 60,
  "unit": "count",
  "quantity": "requests",
  "missing": "unknown",
  "series_disjoint": true,
  "series": [{"id":"production-region-a", "buckets":[
    {"start":"2026-11-30T00:00:00Z","end":"2026-11-30T00:01:00Z","value":120},
    {"start":"2026-11-30T00:01:00Z","end":"2026-11-30T00:02:00Z","value":0}
  ]}],
  "provenance": {"status":"modeled","source":"worked example","selection":"one disjoint series","query":null,"result_path":null,"executed_at":null,"assumptions":["Illustrative complete buckets"],"limitations":[],"visual":"none"}
}
```

Supply non-overlapping, aligned bucket totals (`count`) or bucket-average rates (`count/second`, `count/minute`), never cumulative counters, instantaneous samples or overlapping lookback counts. Verify metric semantics and disjoint populations before setting `series_disjoint: true`. Fractional totals are supported for estimates from integrated rates; `quantity` names what was counted.

The command normalizes rates, sums aligned series before finding their combined peak, and divides totals by the full window. A null/absent bucket is unknown: `missing: "reject"` fails; `"unknown"` returns partial observed totals, coverage and a peak lower bound, with final total/average/peak null. Explicit observed zero is valid. The peak is a bucket-average rate, not an instantaneous peak. Preserve the complete JSON output beside the report.

## Capacity

Required fields:

| Fields | Meaning |
| --- | --- |
| `window`, `unit`, `provenance` | Exposure window; unit exactly `requests/second`; modeled provenance |
| `baseline_average`, `baseline_peak` | Existing rates, or null |
| `eligible_actions`, `eligible_peak_actions_per_second` | Eligible actions over the window and peak action rate, or null |
| `exposure`, `requests_per_action` | Exposure in `[0,1]`; effective requests per action after batching, cache, fan-out and retries, each applied once |
| `throughput_per_pod` | Comparable sustainable RPS at target latency; positive or null |
| `headroom_fraction` | Capacity reserve in `[0,1)`, applied once; not an extra multiplier on forecast demand |
| `minimum_pods`, `current_pods`, `maximum_pods` | Nonnegative integer availability floor, current replicas and autoscaler ceiling |

Run separate models for initial and full eligible exposure, and for each deployment. Required pods are rounded up after reserve, then bounded below by the availability floor. Unknown demand/throughput leaves dependent estimates null. The forecast peak conservatively adds baseline and incremental peaks; it does not establish a jointly observed peak. Keep measurement comparability and assumptions in the report.

## Storage

Required fields: `window` (retained new-record period), `unit: "bytes"`, `retained_records` (integer or null), `bytes_per_record` (including indexes, or null), `backfill` (list of `{start,end,bytes}`), `free_bytes` (or null), `reserve_fraction` in `[0,1)`, and modeled `provenance`.

Backfill periods must be mutually disjoint and outside the new-record period; supply only records retained at the forecast horizon. The command rejects temporal overlap rather than guessing deduplication. It adds retained record bytes and backfill once, compares against free space after reserve, and reports both additional usable and raw bytes, rounding raw expansion up. A read-only path needs a justified zero-record assumption and still needs a database request-load assessment.

## Report check

```bash
python3 scripts/investigation-tools.py report /task/report.md --template rfc --evidence /task/proof.json
python3 scripts/investigation-tools.py report /task/report.md --template custom --headings /task/headings.json
```

`rfc` checks the canonical ten H2 headings in order; `investigation` checks the supplied explanation template. Use `custom` for adapted/user templates; add `--headings` with the user's ordered JSON string list when fixed headings apply. Overrides replace defaults. Checks ignore fenced examples, validate inline local Markdown links and optional `:line` anchors, and leave external links and semantic claims to the agent.

The optional evidence manifest is a JSON list of `{claim, quantity, unit, window, provenance}` records; strings must be nonempty and windows/provenance follow this contract. Use it for applicable numeric claims. Validation cannot establish that every numeric claim has a record, that queries executed successfully, or that linked evidence supports the claim; review those directly.
