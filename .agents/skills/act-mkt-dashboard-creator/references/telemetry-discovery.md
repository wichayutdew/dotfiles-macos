# Telemetry discovery

Use the full matrix when discovering telemetry across operational metrics, logs, client events and business outcomes. For a known-source edit, use the accepted query and probe only the source or boundary affected. A new question confined to one source can record its query, result, freshness and scope directly. The helper below expects all five families and applies only to the full matrix.

Keep discovery probes read-only and bounded. For the full matrix, record one row per family:

| Family | What to look for |
| --- | --- |
| WhiteFalcon PromQL | Grafana operational metrics for the feature and its dependencies. |
| Log Kestrel/Loki | Request and error logs that explain a failed boundary. |
| Intraday FE Analytics | Recent client events and their known lag. |
| Completed FE Analytics | Historical client events used for trends. |
| Domain messaging or reporting | Warehouse or reporting tables that describe the business outcome. |

Each family needs a query receipt or a specific reason. A receipt names the query, whether it ran in Grafana or SQL Lab, the observed lag and the join quality. A reason is either missing access or a concrete applicability limit. "Check later" is not a reason.

Separate dashboard readiness from alert readiness. A signal can be charted before it is safe to alert. An intraday sample does not certify alert latency and does not certify a linked user outcome.

Record three lists in the discovery notes:

- `alertable`: signals that can drive an alert with the observed freshness.
- `syntheticJourneys`: paths that need a synthetic or replayed journey because production traffic does not prove them.
- `gaps`: measurements that remain unverified, with the next source to try.

```bash
python3 scripts/telemetry_discovery.py check --record <discovery.json>
```
