# Validate the report

Check the current draft against the request and latest feedback. Run the [report check](../references/calculation-inputs.md#report-check) with the chosen template; supplied/adapted templates take precedence:

```bash
python3 scripts/investigation-tools.py report <report.md> --template <rfc|investigation|custom> [--headings <headings.json>] [--evidence <proof.json>]
```

The command checks structure, local links and provenance fields. Review claim truth, citation support/freshness, executed evidence, material question coverage and limitations yourself. Name unanswered questions and distinguish observations, inferences, assumptions, recommendations and unknowns.

For RFCs, check the design, failure paths and rollout decisions against the [template](../generic/rfc.md). Run `python3 scripts/investigation-tools.py calculate <input.json>` for supported traffic, capacity or storage estimates. Verify deployment, exposure and measured inputs under [traffic evidence](../generic/traffic-evidence.md). For other numeric claims, recompute from the source data at the stated grain and cutoff.

Preserve user edits and finalized contracts; invent no measurements, APIs, decisions or approvals. Label proposed monitoring. Fix evidence gaps through research, then present the report. Passing checks is not acceptance.
