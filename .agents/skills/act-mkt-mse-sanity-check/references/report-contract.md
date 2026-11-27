# Browser report and input contract

Each skill is independently installable. Its `check.js` imports only local `scripts/` and Node built-ins; Playwright is its sole package dependency. Node 22+ with full ICU and Playwright 1.58.2 Chromium are required. The small runtime files are intentionally duplicated across packages so a single-skill installation works.

## Inputs

Use `--json='<object or array>'`, `--file=/absolute/cases.json`, or single-case flags. MSE additionally accepts the legacy CSV order `activity_id,offer_id,city_id,cid,label`; the final two columns are optional. Quoted CSV cells work. JSON accepts camelCase or snake_case IDs. IDs are positive integers, not missing/null/"undefined". Unknown case fields are rejected.

JSON fields:

| Field | Meaning |
| --- | --- |
| `activityId`, `offerId` | Exact required activity and leaf offer IDs. No silent replacement. |
| `cityId`, `cid` | MSE city ID required; CID defaults to GTTD 1909882. TikTok Go uses 1945279. |
| `label` | Human label; never used as a filename. |
| `url` | Original MSE/static SEO URL; retained rather than rebuilt. HTTPS Agoda only. |
| `homeUrl`, `query`, `suggestion` | Web home URL, UI search text, optional exact suggestion text to choose. |
| `locale`, `currency` | Browser locale and requested currency; defaults en-US/USD. A requested currency is not displayed-currency evidence. |
| `date` | Optional ISO YYYY-MM-DD. Missing means select the first unambiguously dated available calendar button; report the selected date. Unavailable requested dates block. |
| `travellers` | `{ "adults": 1, "children": 0 }`; only adult/child counters supported. Other nonzero pax categories block. |
| `expectedPrice` | Optional external quote described below. Never fetched by the helper. |
| `toleranceMinor` | Optional explicit nonnegative integer minor-unit rounding allowance. Default zero. |
| `seoPolicy` | Optional initial/rendered policies described below. No universal SEO minimum. |
| `fixtureSource` | Public fixture provenance note. No credentials/personal data. |

External quote example (synthetic, not a live quote):

```json
{
  "amount": "10.00", "currency": "USD", "activityId": "123", "offerId": "456",
  "date": "2026-12-01", "travellers": { "adults": 1, "children": 0 },
  "basis": "total", "taxes": "included",
  "source": "https://www.tiktok.com/t/synthetic-fixture",
  "capturedAt": "2026-11-10T00:00:00Z"
}
```

Use a public nonsecret HTTP(S) provenance URL. External quotes may originate outside Agoda. Amounts use decimal strings with a dot; currencies use ISO codes. `basis` is total/per-person/from. No quote means **external accuracy unverified**. A search "from" amount or absent offer/date/pax/tax/basis/currency is NOT_COMPARABLE. Tax exclusions (including "not including taxes" and "ไม่รวมภาษี") take precedence over inclusion phrases. No FX conversion or inferred context. Original display text, parsed minor units, timestamp and context remain in `run.json`. An ambiguous `$`, multiple prices or excess currency precision cannot pass. Symbol-only prices require independently observed active bootstrap currency code, matching visible selected-currency UI and matching price symbol. Missing/conflicting evidence blocks rather than borrowing requested currency.

SEO policy example:

```json
{"initial":{"indexable":false},"rendered":{"indexable":false,"minWords":100,"expectedSections":["Highlights"],"canonical":"https://www.agoda.com/activities/detail/example"}}
```

Canonical equality compares the complete normalized URL, including all query parameters, before output privacy redaction. Redacted expected/observed values and SHA256 hashes preserve the verdict without exporting unknown query values. Those values are caller policy, not Agoda-wide rules. Missing policy is UNASSESSED. Counts use `Intl.Segmenter(locale, {granularity:'word'})` and `isWordLike`, with Node/ICU recorded. They are words, not LLM tokens or semantic-quality scores. Capture scopes main/role=main/detail/prerender content; nav/header/footer/forms/reviews/scripts/styles/hidden content are excluded. Initial HTML visibility only accounts for hidden attributes and inline styles; external CSS/hydration differences are stated. Every JSON-LD block gets a hash/byte count, parse result, object/array/@graph inventory, types, IDs and references. Only the documented Google breadcrumb required-field subset is checked; other schemas remain unassessed. This is not schema expansion, full rich-result validation or ranking certification.

## Outputs and verdicts

Pass `--output=/absolute/private/runs` outside the installed skill. MSE preserves `--screenshot-dir` and its legacy default `./mse-screenshots`; prefer an explicit private output outside source. Each invocation creates a fresh timestamp/random run directory, so prior labels/failures are never skipped or overwritten. Cases use isolated anonymous contexts. `--workers=1..8` controls case concurrency. `--exp=ACTSO-1234 --exp-user=A` runs both requested sides and defaults generated links to hkg.agoda.com; a supplied URL keeps its host/path/locale and other query parameters, while the explicitly requested `expUser` and `expList` are replaced for each A/B side. The original URL remains in the case input and each attempt records the deliberate override. Without `--exp`, the supplied URL remains unchanged. Effective assignment is unverified.

`run.json` has `schemaVersion:1`, run/case IDs, runtime, target/input, required case IDs, all attempts/checks, timestamps, navigation redirects/status/final URL, separate journey/audit statuses and evidence references. `report.md` presents those observations. MSE also writes `mse-results.csv`, preserving the old column order (including optional `exp_side`) and appending journey/audit/attempt fields. Outputs escape HTML/Markdown/CSV; CSV formula cells are neutralized.

PASS requires every required journey check, a passing applicable audit, and real evidence. FAIL is an observed failed assertion/audit; BLOCKED means required data/access/selector/evidence is incomplete. Later checks are NOT_RUN after an earlier block. A successful latest attempt leaves `historicalFailure:true` when an older attempt failed; separate invocation directories retain all previous attempts. Exit is nonzero on failure or incompleteness. No external quote and no SEO policy can therefore leave a successful journey with a BLOCKED overall audit.

Failure screenshots are taken before context cleanup. Search, first landing (MSE), selection and actual booking form checkpoints have screenshots. Screenshot failure makes evidence incomplete. Navigation/browser setup errors yield partial reports; SIGINT/SIGTERM close the browser and attempt to preserve results. A genuine settled MSE viewport failure remains FAIL with original media. After exact leaf/specification identity is proved, later ordinary UI selection/booking/price diagnostics may continue and are labelled recovery. There are no automatic production retries. Rerun explicitly to retain a new bundle.

Snapshots are curated, escaped public main text/sections, never raw HTML/bootstrap/global state or arbitrary scripts. Raw JSON-LD is omitted; inventory retains structural findings. Screenshots mask inputs, reviews and account elements. Inspect private evidence before sharing; never run authenticated contexts or enter personal/contact/payment data. No login, coupon claim, booking submission, purchase or account mutation is performed. Never click `BookingDetail-submit-button`.

## Source contract and limits

Selectors were inspected in activities-web a3427a8256e1eeb9232abc8325e4d6216ee73f9f: HomePageSelector.ts, SearchSelector.ts, DetailSelector.ts, BookingFormSelector.ts, OfferCard.tsx, OfferCardContainer.tsx, PriceWithPrefix.tsx, getPax.ts and offerOptionParameters.ts. This does not prove deployed application revision.

Offer identity needs observed public response/bootstrap leaf `offerId`/`activityId`, the source `offerGroupDetailRef`/`offerGroupDetailsReference` title join, and one exact rendered offer heading/card. Shared group titles across leaf IDs need a unique response specification and independently selected exact-label time/radio/chip DOM (Standard Plus never satisfies Standard); missing or ambiguous specifications block. The observed application `enrichedOfferId`/travelDate/pax selection, when maintained by the application, corroborates UI state; any present disagreement fails; supplied URL alone and invented `data-offer-id` do not prove identity. Application layouts without this independently observed mapping block. Calendar month/day labels need an observed year and the clicked day must become selected in the calendar DOM; English/Thai formatted booking dates are checked against the selected date. Legacy numeric and observed prefixed adult/child pax URLs are validated strictly. Other layouts/pax types are explicitly incomplete, not broadened with generic text clicks.

References: [Playwright Page](https://playwright.dev/docs/api/class-page), [ECMA-402 Segmenter](https://tc39.es/ecma402/#segmenter-objects), [JSON-LD 1.1](https://www.w3.org/TR/json-ld11/), [Google breadcrumb fields](https://developers.google.com/search/docs/appearance/structured-data/breadcrumb#list-item).

## Observed package booking summary

The deployed package layout also uses `product-detail-card`, `product-detail-card-title`, rendered `product-message-grid-row` quantities/categories and `FinalPriceComponent`. Absent zero-child rows mean zero only when all rendered passenger-category rows are understood. Unknown categories remain incomplete. Every provided selected specification must be independently present as an exact key/value row in the booking summary, even when offer group titles are equal. Offer titles may omit only a selected specification suffix that is independently present in the booking summary.

A short booking date needs the selected full calendar date, the application-generated booking navigation `travelDate`, and a matching visible locale weekday/month/day. The report states that the summary omits the year; this proves UI continuity, not independent backend-year certification. A present conflicting date or quantity fails. Booking currency remains unverified when the public summary provides only an ambiguous symbol and no independently observed active-currency code/context; raw final amount and tax/basis text are still retained. No requested currency is copied into that observation.
