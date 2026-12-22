# On-call walkthrough

The bundled acceptance CLI checks two record shapes. The client on-call shape covers component selection, navigation, service calls and dependency health. An A/B diagnostic table uses `"profile": "diagnostic"` and the runtime evidence described below. For other dashboards, apply the [export checks](grafana-export.md#validate-the-result) to the accepted requirements. For a bounded edit, reuse the matching profile record if one exists and refresh the affected evidence at the final digest.

## Client on-call dashboard

During design, capture one concrete incident and the ordered path a responder follows from the symptom to the failing boundary. Each stage names the visible control, the evidence it must show, how to read it and the next action. Per-component paths stay in that workflow. They do not become extra top-level inventory rows.

Before handoff, check the generated JSON against the approved section order. An example feature investigation uses these top-level rows:

1. Overall health
2. Reveal rate
3. Navigation
4. Client calls to server
5. Server health

Another dashboard uses its own approved order. The check fails when a row is added, removed or retitled, and when a panel title contains an internal id.

Walk the incident on a rendered preview or an authorized target. Select one component with a human-readable multi-select. The selected source page, client id and context come from the mapping. Selected whitelabel, platform, data center and environment flow into the queries that apply them. A multi-selection is the union of those exact tuples. An unmapped choice returns an explicit gap and does not fall back to shared traffic. A mapping fixture that reuses one context for different callers must not return the other caller's pair.

Navigation distinguishes clicks, visits by source and destination, and confirmed render. Client attempts stay separate from server receipts. Every required dependency, including Yoda and LLAMA when they are in scope, has verified telemetry, explicitly shared telemetry, or a named gap and the next trace.

For a dashboard with server health, add `serverHealth` to the acceptance record. Include one entry per planned service with its exported panel titles. Use `query` for measured success rate and mean latency, `request` for measured request percentiles, and `gap` with a visible reason when a measurement is unavailable. For a legend fallback, include `legendCalc` and `legendPopulation`. Example:

```json
{
  "serverHealth": [{
    "service": "Activity Search",
    "signals": {
      "success rate": {"title": "Activity Search · success rate", "source": "query"},
      "mean latency": {"title": "Activity Search · mean latency", "source": "query"},
      "p95 latency": {"title": "Activity Search · mean latency", "source": "gap", "reason": "Request P95 unavailable", "legendCalc": "p95", "legendPopulation": "interval averages in visible range"},
      "p99 latency": {"title": "Activity Search · mean latency", "source": "gap", "reason": "Request P99 unavailable", "legendCalc": "p99", "legendPopulation": "interval averages in visible range"}
    }
  }]
}
```

Record visual inspection and runtime verification as separate results. If the target cannot be rendered, keep the best verified preview and name the import and interaction checks that remain. Architecture is a Mermaid diagram or a picture of the selected request path and its trace points. Titles use operator language, widths stay scannable, and table legends say whether a percentile is over requests or over interval aggregates.

## Runtime evidence for either profile

A runtime-ready claim names the final export digest, the Grafana surface, panel and variable status, the replayed query, and the observed result class. Explore-only proof, a stale digest, a panel or variable error, or a SELECT that changed after replay fails. Partitioned warehouse evidence covers milliseconds-to-seconds conversion, an hour boundary, and midnight in the configured timezone. A sentinel partition taken from a real selected date fails. Empty valid results, resource limits, and query errors stay distinct. The five-section on-call example keeps those scoped checks. A diagram passes only when its format renders in the target. An HTML page does not satisfy a Grafana JSON deliverable.

The diagnostic table may have no alerts. Include both arms' eligible counts, the attributed difference and reproduction settings. Distinguish zero outcomes among eligible units from unassigned events. Run the helper from the skill directory for either supported profile.

```bash
python3 scripts/dashboard_acceptance.py check --record <walkthrough.json>
```
