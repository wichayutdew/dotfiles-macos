---
name: act-mkt-seo-sanity-check
description: Use when auditing an Activities static SEO detail URL for actual initial HTML versus rendered main content, metadata, headings, JSON-LD and English/Thai word observations, then checking exact offer selection through the booking form.
compatibility: Requires Node.js 22+, full ICU, Playwright 1.58.2 Chromium and network access to the public target.
---

# Activities SEO Sanity Check

Capture the actual main-navigation HTML response and rendered public main content before continuing detail/offer/date/travellers to the actual booking form. Report journey and SEO outcomes separately. Never submit a booking.

Set `SKILL_DIR` to the absolute installed directory containing this file. No sibling skill installation is required.

```bash
npm install --prefix "$SKILL_DIR" --ignore-scripts
node "$SKILL_DIR/node_modules/playwright/cli.js" install chromium
node "$SKILL_DIR/check.js" --file=/absolute/seo-cases.json \
  --output=/absolute/private/seo-runs
```

Use an actual supplied/discovered static SEO URL and exact activity/offer IDs. [Example JSON](examples/case.json) is synthetic and must be replaced. Each case accepts locale, requested currency/date/adult-child quantities, and optional `seoPolicy.initial`/`seoPolicy.rendered` with `indexable`, `canonical`, `minWords` and `expectedSections`. English and Thai counts use locale word segmentation, not whitespace or LLM tokens. Missing policy is UNASSESSED; no universal word minimum or content-quality score is invented.

Capture title/description/canonical/robots/hreflang, heading hierarchy, sections, empty/duplicate/placeholder findings, every JSON-LD parse result (arrays/@graph included) and initial/rendered differences. JSON-LD inventory and a documented breadcrumb required-field subset do not certify all schemas or Google rich results. Failed journey steps do not erase captured audit observations.

Outputs: versioned `run.json`, `report.md`, curated sanitized initial/rendered `.html`/`.txt` snapshots and checkpoint/failure screenshots. Raw bootstrap scripts, raw JSON-LD, arbitrary attributes, forms/reviews and credentials are not exported. See [complete contract and limitations](references/report-contract.md).

Options: `--json`, `--file`, `--activity-id`, `--offer-id`, `--url`, `--date`, `--adults`, `--children`, `--locale`, `--currency`, `--headed`, `--workers=1..8`, `--timeout=15000`, `--navigation-timeout=45000`. `--local-fixture` permits loopback HTTP only for tests. Return observations, explicit policy checks, journey verdict, evidence paths and unresolved deployment/SEO policy. Never claim live success from local fixtures. Inspect evidence before sharing; no login, coupon claim, personal fields or booking submission.
