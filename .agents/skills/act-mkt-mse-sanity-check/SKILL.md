---
name: act-mkt-mse-sanity-check
description: Use when validating MSE, GTTD or TikTok Go landing links, exact activity highlight and first-landing offer expansion/viewport, booking progression, or quoted-price accuracy and funnel price consistency.
compatibility: Requires Node.js 22+, full ICU, Playwright 1.58.2 Chromium and network access to the public target.
---

# MSE Landing and Price Sanity Check

Verify the requested search card/highlight and the independently identified exact offer's expanded first-landing viewport before clicking, scrolling or changing selections. Continue through date/travellers to the actual booking form; never submit. Capture raw prices/context at search, exact offer and booking. Missing external quote means external accuracy **unverified**, even when internal prices agree.

Set `SKILL_DIR` to this absolute installed skill directory. It runs alone.

```bash
npm install --prefix "$SKILL_DIR" --ignore-scripts
node "$SKILL_DIR/node_modules/playwright/cli.js" install chromium
node "$SKILL_DIR/check.js" --activity-id=123 --offer-id=456 --city-id=789 \
  --output=/absolute/private/mse-runs
node "$SKILL_DIR/check.js" --file=/absolute/cases.csv --screenshot-dir=/absolute/private/mse-runs
node "$SKILL_DIR/check.js" --json='[{"activityId":123,"offerId":456,"cityId":789,"cid":"1945279"}]' \
  --locale=th-TH --output=/absolute/private/mse-runs
```

These are synthetic fixtures. Use actual verified IDs or original supplied `url` in JSON. CSV preserves `activity_id,offer_id,city_id[,cid,label]`; JSON accepts camelCase/snake_case IDs and single objects/arrays. GTTD CID defaults to 1909882; TikTok Go CID is 1945279. No IDs stringify to "undefined". All reruns create new bundles, including previous failures; no implicit CSV resume.

Options: `--cid`, `--locale`, `--currency`, `--domain`, `--headed`, `--workers=1..8`, `--timeout=15000`, `--navigation-timeout=45000`, `--output`, and legacy `--screenshot-dir` (default `./mse-screenshots`). `--exp=ACTSO-1234 --exp-user=A` requests both sides, defaulting generated links to hkg.agoda.com. Effective variant remains unverified. With a supplied URL, explicit experiment mode preserves its host/path/locale and other query parameters, overrides `expUser`/`expList` for distinct A/B requests, and records the original URL plus each override. Without experiment mode the supplied URL remains unchanged. `--discover` records only search diagnostics and returns an incomplete journey; it never advances to booking. `--local-fixture` is only for loopback tests.

Reports: versioned `run.json`/`report.md`, screenshots, and `mse-results.csv`. Old columns retain order, including `search_url` and optional `exp_side`; journey/audit/attempt columns append. Search "from" prices, missing tax/basis/date/pax/offer/currency and ambiguous symbols are noncomparable. No inferred quote, FX conversion, arbitrary percentage or false accuracy PASS.

Read [input, external quote and report rules](references/report-contract.md); [synthetic case](examples/case.json). Use a sourced/timestamped expectedPrice object for external accuracy. Return separate journey, funnel consistency and external accuracy outcomes with every attempted case. Inspect evidence before sharing; no login, coupon claim, personal fields or booking submission.
