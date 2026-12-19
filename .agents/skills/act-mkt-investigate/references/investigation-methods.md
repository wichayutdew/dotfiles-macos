# Investigation methods

Use the section that answers the question. The examples are illustrative.

## Incident timeline and causal test

1. Fix the affected window and timezone, first observed symptom, expected result and affected surface. Verify the configuration, build and rollout that were serving then. Use a comparable healthy request, interval or variant as a control.
2. Trace the same logical operation through input, execution, output and observed user result. Start with a bounded read-only query for the service, time interval and error signature. Record filters, units, row limit, sampling and retention. Narrow the search to a correlation key or the first divergent stage. Distinguish a truncated or inaccessible query from an observed zero.
3. For each candidate cause, name the observation it predicts and a control that would refute it. For example, a failed export and a delayed log collector both produce missing completion logs. Inspect the durable output for the same run and check a healthy run through the same collector. Record what the comparison rules out, the affected scope and any residual gap.

## Counts, funnels and experiments

Write down the unit for each count, inclusion rule, assignment window, event window and ingestion cutoff. Freeze the cohort at its authoritative entry point. Keep every eligible key while joining outcomes, including unmatched, duplicate and conflicting records. Distinguish independent observations from actual prerequisites. Classify mutually exclusive outcomes and check that they sum to the cohort before interpreting a difference. Compute each rate on its declared denominator and compare arms at the same maturity.

For example, 20 of 100 assigned accounts completed in control. In treatment, telemetry matches 60 of 100 assigned accounts and shows that 18 of those 60 completed. The matched completion rate is 30%, while only 18 completions per 100 assigned are known. Reconcile the other 40 against independent completion records after the event lag before estimating the change. A case reproduced on today's build still needs evidence of historical exposure.

When each unit should have one terminal outcome and both inputs use the same eligibility, event window and ingestion cutoff, the optional [cohort helper](../scripts/cohort-outcomes.py) counts unique units and terminal observations locally. Supply UTF-8 CSVs with exact headers `unit,group` and `unit,outcome`, stable unit keys, nonidentifying group labels and outcomes `success` or `failure`. Run from the skill directory.

```bash
python3 scripts/cohort-outcomes.py --cohort cohort.csv --events outcomes.csv
```

Each eligible unit is success-only, failure-only, conflicting or unobserved. Identical repeated observations and event rows outside the cohort are counted separately. Cross-group assignments require an explicit cohort decision before running. The JSON contains group counts. The investigator establishes attribution, window maturity and the meaning of missing observations.

## Deciding whether an experiment is ready

Separate data health from the rollout decision. Confirm the planned allocation, actual exposure, primary outcome, guardrails, observation horizon and outcome lag. Report arm counts, effect and uncertainty with the method chosen for the experiment. For a fixed-horizon design, an interim favorable result can justify an instrumentation check, but the planned analysis time still governs the decision. For a sequential design, apply its specified stopping boundary. Explain selection or repeated looks when the original decision rule is unknown. Record the owner's actual rollout choice separately from the analysis.

## Comparing generated or localized content

- Define the decision and sampling unit. Pick high-volume items for impact checks. For population claims, sample within meaningful strata, keep a reproducible selection and record the population weights. Use the same items, input revision, locale and extraction surface across variants.
- For an offline candidate, pin the input, generation settings, scoring revision and rubric. Compare the candidate with the baseline and independent source facts. For a live comparison, inspect the served response or rendered content, including moved or collapsed sections. Reserve delivery claims for the observed live surface. Distinguish a missing output, failed extraction, truncated input and a paired score. Review concrete examples from both tails against independent source facts or language expertise.
- Report expected, retrieved, paired and missing counts for each locale and stratum alongside paired changes by rubric dimension. For instance, if two of ten treatment outputs are absent, report eight pairs and two missing with reasons. A fidelity gain among those eight cannot establish coverage for the missing two. Weight strata only when the selection and coverage support that estimate.

## Evidence chronology and handoff

A decision record or timestamped transcript can establish who agreed to what. Verify implementation in the relevant revision and operational results in the corresponding execution window. When sources conflict, retain their dates, scopes and the unresolved difference. Hand off the observed symptom, affected scope, supported cause, action actually taken, proof of recovery and the next check with its owner if known. Label a proposed mitigation and any missing recovery observation explicitly.
