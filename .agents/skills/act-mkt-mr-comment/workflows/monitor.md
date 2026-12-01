# Stage: monitor

Enter only for explicit babysitting after no-action planning or verified delivery. Follow the requested endpoint in the same checkpoint. Default readiness requires current-revision checks/reviews, no merge conflict and no required feedback/proof outstanding; a nonblocking nit may remain.

1. Fetch each selected review into a new observation directory with `bash scripts/fetch-mr.sh <url> <out>`; run `python3 scripts/review_snapshot.py delta <previous-snapshot.json> <current-snapshot.json>`. Assess changes against confirmed action IDs and the endpoint. Merged entries reach their merge endpoint; record closed/superseded entries and any coverage gap separately.
2. Revalidate affected checks/approval after revision, target or dependency movement. Compare descendants with actual same-repository bases or relevant cross-repository contracts/deployments. Request authorized re-review or provide a local handoff; upstream movement alone does not authorize branch rewrites.
3. Route actionable feedback, failed checks or conflicts to fetch/plan. Reuse valid approval and reconcile uncertain writes. If awaiting CI/review, prefer external-event callbacks, otherwise bounded polling; refresh on continuation. Keep independent reviews moving and checkpoint before pausing.
4. At the endpoint, refresh once more and provide acceptance evidence: selected story MRs/behavior/dependencies, or epic criteria mapped to covering stories/MRs. Mark deployment, app-release, flag and experiment prerequisites verified, pending or blocked. The user decides launch.

`refresh`: actionable changes. `handoff`: pending progress. `done`: observed endpoint or user cancellation. `blocked`: concrete access/authority/delivery blocker after independent work is exhausted. Preserve unmet criteria and reasons.
