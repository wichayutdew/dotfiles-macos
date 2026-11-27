# Assessment criteria

Read for experiment-quality reviews or interpretation of mature A/B results. Assess each dimension as supported, concerning, or unknown, with the evidence and consequence. Avoid inventing a universal numerical quality score.

## Experiment design

| Dimension | Questions that change the assessment |
| --- | --- |
| Hypothesis and estimand | What treatment changes, for whom, and which outcome should move? Does the direction match improvement, noninferiority, or equivalence? What practical effect matters? |
| Assignment and exposure | Is the unit a user, member, session, device, or another key? Is assignment sticky? Do web/app identities differ? Is the treatment actually served, and could concurrent flags or builds change exposure? |
| Audience and qualification | Does eligibility include the intended feature entry paths? Could the treatment change the event used to qualify the impact segment? A treatment-dependent segment can produce selection bias; retain an intention-to-treat view when supported. |
| Metric contract | What exactly is counted: events, distinct keys, bookers, bookings, revenue? What are the denominator, clock, attribution window, recovery/exclusion rules, and direction? Is the primary outcome defined before results are inspected? |
| Sensitivity and duration | Are expected traffic, outcome frequency, minimum detectable effect, power, and minimum duration adequate? Are time-of-day/week effects and delayed bookings/cancellations observed? Missing inputs mean unknown power, not automatically poor power. |
| Guardrails and decision rule | Which error, latency, abandonment, conversion, cancellation, and financial limits matter? Is the analysis sequential or fixed horizon? Are stopping and success criteria configured and coherent? |

Check metric/segment configuration against raw predicates rather than labels. A “search users” impact segment is not automatically “Near me clickers.” Broad eligibility can dilute treatment effects without proving instrumentation is wrong. A low platform score can reflect missing metadata; inspect its rubric if available before interpreting it.

## Data and statistics

- **Allocation balance:** use raw allocation units and the configured expected ratio, including ramp/targeting/time strata when needed. An imbalance in certified or impact-qualified users is not automatically a sample-ratio mismatch at randomization. Verify processing maturity and repeat assignment handling before a test. State the statistical method and assumptions used.
- **Coverage:** compare compatible A/B allocation cohorts with observed raw events, certified reporting and independently processed membership. Keep recovery paths, null identities and unmatched keys visible. A gap is descriptive until a mechanism is linked to exposure and outcome.
- **Effects:** report absolute and relative changes with counts, denominators and uncertainty. A zero denominator gives an undefined rate. Do not substitute row counts for distinct-user conversion or treat an eventor as a booking.
- **Repeated looks:** respect the platform's analysis method and decision thresholds. Exploratory subgroup metrics and multiple comparisons require caution; do not promote a nominally significant slice into the experiment winner.
- **Flat/equivalence:** a confidence interval spanning zero does not prove equivalence. Compare with a prespecified acceptable margin using the appropriate procedure. For improvement tests, no significance is not proof of no effect.
- **Safety:** a confirmed severe outage can warrant a stop recommendation before experiment significance. Conversely, low broad error rates do not validate a broken feature-specific path or missing analytics.

## Production comparison

Use complete, equally defined intervals or explicit rates when durations differ. State bucket alignment and exclude or label the partial bucket. Refresh prior windows when the source backfills; preserve the original report and explain revisions.

Stratify anomalies by device, mobile browser versus app webview, origin/region, endpoint/status/error signature, and bot classification when these fields exist. Keep unknown classifications. Classified-bot rate-limiting can explain an aggregate spike; it does not prove that every automated client was correctly classified or that humans could not be affected outside the checked slice.

Count failures over total comparable attempts. Latency describes observed requests and can hide missing/abandoned attempts. Show pre-existing signatures and frequency changes. A new error after rollout is not sufficient to attribute it to the experiment; a pre-existing error is not sufficient to dismiss a new increase.

## Decision output

Keep these conclusions independent:

- **Production:** regression observed / no regression observed in stated scope / insufficient coverage.
- **Data:** usable through stated cutoff / immature / integrity concern / unavailable.
- **Design:** supported / specific concerns / missing information.
- **Decision:** continue collecting / investigate / recommend intervention / ready for planned evaluation, with reasoning.

Use the experiment's actual guardrails and verified ingestion SLA. If none are available, give descriptive evidence and identify missing decision inputs instead of inventing stop thresholds, data-delay limits, or causal confidence.
