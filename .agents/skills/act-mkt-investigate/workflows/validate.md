# Validate the report

Check the current draft against the request and latest feedback. Run the [report check](../references/calculation-inputs.md#report-check) with the chosen template; supplied/adapted templates take precedence:

```bash
python3 scripts/investigation-tools.py report <report.md> --template <rfc|investigation|custom> [--headings <headings.json>] [--evidence <proof.json>]
```

The command checks structure, local links and provenance fields. Review claim truth, citation support/freshness, executed evidence, material question coverage and limitations yourself. Name unanswered questions and distinguish observations, inferences, assumptions, recommendations and unknowns.

For RFCs, review the design, eligibility/trust/access boundaries, failure/latency paths and rollout/rollback reasoning against the [template](../generic/rfc.md). For numeric claims, run `python3 scripts/investigation-tools.py calculate <input.json>` per deployment and initial/full exposure. Check measured inputs, model assumptions and missing data under [traffic evidence](../generic/traffic-evidence.md); justify no storage impact or state required changes/timing and measurements still needed.

Preserve user edits and finalized contracts; invent no measurements, APIs, decisions or approvals. Label proposed monitoring. Fix evidence gaps through research, then present the report. Passing checks is not acceptance.
