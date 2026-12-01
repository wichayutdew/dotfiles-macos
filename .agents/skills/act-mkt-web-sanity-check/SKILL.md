---
name: act-mkt-web-sanity-check
description: Use when validating the Activities desktop web happy path from home UI search through exact activity, offer, date and travellers to the actual booking form, with reproducible screenshots and reports.
compatibility: Requires Node.js 22+, full ICU, Playwright 1.58.2 Chromium and network access to the public target.
---

# Activities Web Sanity Check

Run the home UI search, click the exact activity, select the exact offer/date/adult-child quantities, and verify the actual booking form. Stop before submission. Missing identity, selectors or evidence cannot pass.

Set `SKILL_DIR` to the absolute installed directory containing this file. Install this skill alone; no sibling skill is required.

```bash
npm install --prefix "$SKILL_DIR" --ignore-scripts
node "$SKILL_DIR/node_modules/playwright/cli.js" install chromium
node "$SKILL_DIR/check.js" --help
node "$SKILL_DIR/check.js" \
  --activity-id=123 --offer-id=456 --query=Bangkok \
  --home-url=https://www.agoda.com/activities \
  --date=2026-12-01 --adults=1 --children=0 \
  --output=/absolute/private/web-runs
```

IDs/dates above are synthetic. Obtain explicit public activity/offer fixtures before a live run; never substitute requested IDs. For Thai set `--locale=th-TH` and the actual Thai home URL. Use `--json`/`--file` for richer cases; see the [synthetic input](examples/case.json) and [full input/report contract](references/report-contract.md).

A run creates versioned `run.json`, `report.md` and checkpoint/failure screenshots. Journey and audit statuses remain separate. The browser is anonymous and closes in finally. `--headed`, `--workers=1..8`, `--timeout=15000`, `--navigation-timeout=45000`, `--locale=en-US` and `--currency=USD` are supported. `--local-fixture` permits loopback HTTP for local testing only.

Return the run report path, journey verdict, blocked checks and limitations. Do not describe fixture-test success as live application success or deployment sign-off. Inspect evidence before sharing. Never log in, enter personal/contact/payment fields, claim coupons or submit a booking.
