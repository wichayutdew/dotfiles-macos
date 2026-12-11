# On-call walkthrough

During design, capture one concrete incident and the ordered path a responder follows from the symptom to the failing boundary. Each stage names the visible control, the evidence it must show, how to read it and the next action. Per-component paths stay in that workflow. They do not become extra top-level inventory rows.

Before handoff, check the generated JSON against the approved section order. For the ACTB-3031 profile the top-level rows are exactly:

1. Overall health
2. Reveal rate
3. Navigation
4. Client calls to server
5. Server health

Another dashboard uses its own approved order. The check fails when a row is added, removed or retitled, and when a panel title contains an internal id.

Walk the incident on a rendered preview or an authorized target. Select one component with a human-readable multi-select. The selected source page, client id and context come from the mapping. Selected whitelabel, platform, data center and environment flow into the queries that apply them. A multi-selection is the union of those exact tuples. An unmapped choice returns an explicit gap and does not fall back to shared traffic. A mapping fixture that reuses one context for different callers must not return the other caller's pair.

Navigation distinguishes clicks, visits by source and destination, and confirmed render. Client attempts stay separate from server receipts. Every required dependency, including Yoda and LLAMA when they are in scope, has verified telemetry, explicitly shared telemetry, or a named gap and the next trace.

Record visual inspection and runtime verification as separate results. If the target cannot be rendered, keep the best verified preview and name the import and interaction checks that remain. Architecture is a Mermaid diagram or a picture of the selected request path and its trace points. Titles use operator language, widths stay scannable, and table legends say whether a percentile is over requests or over interval aggregates.

```bash
python3 scripts/dashboard_acceptance.py check --record <walkthrough.json>
```
