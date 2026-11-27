# Worked examples

Use these investigation patterns; re-query the requested run. Historical counts are context, not current health evidence or proof that this skill passed a live test.

| Symptom | Example |
| --- | --- |
| Certified A/B counts differ | [CXP population reconciliation](#1-cxp-balanced-allocation-unequal-certification) |
| Reporting is empty after rollout | [Near me analytics freshness](#2-near-me-live-activity-analytics-still-immature) |
| Aggregate errors spike | [Near me traffic mix](#3-near-me-aggregate-errors-hide-a-traffic-mix-distinction) |
| Feature wins but another funnel loses | [Saved Activities configuration and leakage](#4-saved-activities-check-audience-and-cross-funnel-effects) |
| Booking results disagree with expectations | [Allocation-to-booking attribution](#5-booking-attribution-a-correct-looking-setting-can-hide-wrong-values) |
| Segment and overall effects disagree | [Simpson’s paradox](#6-segment-mix-overall-and-segment-effects-can-disagree) |

## 1. CXP: balanced allocation, unequal certification

**Source:** [Vasu’s investigation thread](https://booking.enterprise.slack.com/archives/C1QFYDD6Z/p1788160775642409), [run 1334655](https://calculon.agodadev.io/experiment/1075186/run/1334655).

- **Signal:** Vasu reported roughly 459k raw allocations per variant across 25 hours, but 65,286 A versus 61,942 B certified users.
- **Useful investigation:** compare raw allocation messages with certification and event coverage; retain users with null/unmatched certification. Split by platform and certification failure reason.
- **Reported finding:** the gap concentrated in users without FE Analytics records; named bot/scraper/untrusted-IP exclusions were balanced. These are source-reported results, not queries rerun for this reference.
- **Bounded conclusion:** the reported populations diverge after allocation. This does not by itself prove a defect in certification processing or identify the event-loss mechanism.
- **Next check:** use `dev-reconcile-experiment-populations` to validate a common allocation cohort, identity joins, clocks and maturity; then trace unmatched users through raw delivery and certification.
- **Trap:** B's higher events/session among certified users cannot rule out missing events among users who never became certified. The thread's closure is not proof of a resolved root cause.

**Example update:** “Reported raw allocation is balanced; certified coverage differs. A/B interpretation needs a reconciliation of the missing users before a product-effect decision.”

## 2. Near me: live activity, analytics still immature

**Source:** [run 1346773](https://calculon.agodadev.io/experiment/1083157/run/1346773). Observations below come from the 2026-11-25 investigation, around 07:11 UTC; the run page may now show later data.

- **Signal:** Calculon returned `no_result` and no allocation rows. Certified Activities events ended at 02:59:59.990 UTC, before the provisional 05:54–05:56 UTC rollout start.
- **Useful investigation:** inspect raw run milestones and timezone semantics; query a fresh certified-event aggregate with server `NOW()`. Record event cutoff separately from extraction time.
- **Observed:** the fresh aggregate confirmed the unchanged certified cutoff. A raw-stream query repeated identical execution metadata, so it was not evidence of fresh ingestion. Normal ingestion SLA remained unverified.
- **Independent telemetry:** 28 IP-origin selections and 28 redirect outcomes were observed cumulatively through the 07:00 bucket. Equal aggregate counts did not link individual journeys.
- **Bounded conclusion:** feature activity was visible; A/B allocation balance, tracking completeness and booking impact were unavailable. Empty reporting did not mean zero users.
- **Next check:** refresh the same cohort after the pipeline advances; investigate sustained delay against a verified SLA.

**Example update:** “Live fallback activity is visible. A/B analytics remain immature through the recorded cutoff; there is no conversion conclusion yet.”

## 3. Near me: aggregate errors hide a traffic-mix distinction

**Source:** same run; [Activities dashboard, investigation window](https://grafana.agodadev.io/d/Ol3cOYznz?from=1795588500000&to=1795590300000). Historical dashboard availability depends on retention.

- **Signal:** an aggregate mobile-search bucket showed 188 failures / 4,636 attempts (4.05%) around 06:45 UTC.
- **Useful investigation:** retain the aggregate view, then split HTTP status, mobile web/app webview and bot/nonbot/unknown. `isinternal=false` still includes bots.
- **Observed:** the focused mobile-web HTTP 429 results were classified bots. Across complete bucket labels 06:35–07:00 UTC, the nonbot mobile-web slice had 0 failures / 1,575 attempts; app webview had 12 / 8,526 and desktop 5 / 4,497.
- **Bounded conclusion:** classified-bot rate limiting explained the investigated spike. Bot labels can be wrong; unqueried traffic and experiment-specific effects remained unverified. These service metrics had no A/B attribution.
- **Next check:** compare matching baseline slices, inspect new signatures and correlate with verified treatment exposure before attribution.

**Example update:** “The investigated spike is concentrated in classified-bot 429s. No failures were observed in the checked nonbot mobile-web window; experiment causality remains unestablished.”

## 4. Saved Activities: check audience and cross-funnel effects

**Source:** [UNISAVE-308 analysis](https://agoda.atlassian.net/wiki/spaces/PTA/pages/2121335981), updated 2026-03-10.

- **Signal:** an app-only feature had an early impact segment configured for mobile web. A later run looked positive for Activities but negative for hotels.
- **Reported finding:** the analysis discarded the early segment results and reported a B-side leak exposing the saved-rooms tab. Another run exposed an unwanted error screen associated with navigation changes.
- **Useful investigation:** compare the actual segment predicate with the intended platform; inspect adverse funnels and user journeys even when the primary product improves.
- **Limit:** this is the author's investigation summary, not an independently reproduced causal analysis. Its later “likely noise” explanations should remain hypotheses.
- **Next check:** verify the configuration, reproduce the reported B-side journey, and track the fix in a distinct run. Avoid pooling restarts with different implementations.

**Example update:** “The initial segment did not represent the app audience. The later hotel loss needs a cross-funnel journey check before accepting the Activities gain.”

## 5. Booking attribution: a correct-looking setting can hide wrong values

**Source:** [inverted allocation-buffer investigation](https://agoda.atlassian.net/wiki/spaces/MachineLearning/pages/2835155029), updated 2026-10-21; [BBFF-2055 run 1337073](https://calculon.agodadev.io/experiment/1080494/run/1337073).

- **Signal:** the report describes a timing-default defect where the setup page looked correct but stored attribution values differed from the intended setting.
- **Reported finding:** for BBFF-2055, re-attribution and statistical recomputation changed the recommendation from TAKE to CONTINUE. The report links its analysis code and queries.
- **Useful investigation:** inspect the stored run configuration, allocation/booking clocks, boundary bookings and the exact decision metric; compare official and recomputed results.
- **Limit:** the recomputation was not a full Calculon rerun. Its analysis branch was unmerged at publication, with explicit exclusions for ongoing runs, some segments and metric types. Do not generalize its counts or correction coverage to today.
- **Next check:** establish whether the requested run is affected and whether an approved correction now exists before making a decision.

**Example update:** “The displayed setting alone does not validate booking attribution. This run needs its stored timing values and corrected decision metric checked.”

## 6. Segment mix: overall and segment effects can disagree

**Source:** [documented Simpson’s paradox example](https://agoda.atlassian.net/wiki/spaces/MachineLearning/pages/310057398), run 1185795, published 2021-08-23.

- **Signal:** the source's booking/user table shows B versus A at approximately −0.39% in the impact segment and −0.24% outside it, yet +0.19% overall.
- **Useful investigation:** recompute rates from counts, reconcile segment totals to overall, and inspect A/B population weights and qualification rules. Combined rates are weighted by each arm's own population mix.
- **Limit:** these are descriptive effects, not significance or a win decision. The table alone does not establish why the mix differs or whether segment membership was treatment-dependent. Its historical frequency estimate is not a current guarantee.
- **Next check:** validate pre-treatment eligibility, assignment balance and the planned estimand before interpreting subgroup effects or changing the decision rule.

**Example update:** “The overall and segment effects have opposite signs. Reconcile the population mix and segment definition before interpreting this as a product gain.”
