'use strict';
const path = require('node:path');
const S = require('./support');
const SEO = require('./seo');
const testid = x => `[data-testid="${x}"]`;
const element = x => `[data-element-name="${x}"]`;
const T = { title: testid('details-title'), offers: testid('activities-available-option-card'), expanded: testid('booking-options'), choose: testid('activities-available-option-card-choose-button'), book: `${testid('activities-booking-options-book-button')},${element('activities-booking-options-book-button')}`, booking: '[data-component="BookingPageHeader"]' };
function walk(value, fn) {
  if (!value || typeof value !== 'object') return;
  fn(value);
  for (const v of Object.values(value)) if (v && typeof v === 'object') walk(v, fn);
}
// Keep only public product identity, never whole response/bootstrap bodies.
function products(value, source) {
  const offers = [], groups = [], activities = [];
  walk(value, o => {
    if (o.offerGroupDetailsReference && typeof o.offerGroupTitle === 'string') groups.push({ ref: String(o.offerGroupDetailsReference), title: S.clean(o.offerGroupTitle) });
    if (o.offerId && o.activityId && o.offerGroupDetailRef) {
      const leaves = o.enrichedOfferOption?.length ? o.enrichedOfferOption : [o];
      for (const leaf of leaves) offers.push({ offerId: String(leaf.offerId ?? o.offerId), activityId: String(o.activityId), ref: String(o.offerGroupDetailRef), specifications: (leaf.specification ?? []).map(x => ({ key: S.clean(x.key), value: S.clean(x.specification) })), source });
    }
    // GraphQL activityWithContent keeps identity and content in sibling fields.
    const activityId = o.masterActivityId ?? o.activityRepresentativeInfo?.activityId ?? o.activityId;
    const provider = o.content?.detail?.offerDetails?.[0]?.supplierInfo?.providerName;
    const title = o.content?.activity?.title ?? o.title ?? o.activityName;
    if (activityId && typeof title === 'string') activities.push({ activityId: String(activityId), title: S.clean(provider ? `${title} - ${provider}` : title), source });
  });
  return { offers, groups, activities };
}
function uniqueOffer(records, activityId, offerId) {
  const groups = records.flatMap(r => r.groups);
  const offers = records.flatMap(r => r.offers).map(o => ({ ...o, title: groups.findLast(g => g.ref === o.ref)?.title }));
  const target = offers.filter(o => o.activityId === activityId && o.offerId === offerId && o.title);
  S.assert(target.length, 'Requested offer has no observed public response identity/title mapping');
  const titles = [...new Set(target.map(o => o.title))];
  S.assert(titles.length === 1, 'Ambiguous offer titles across responses');
  const candidate = target.at(-1);
  const signature = o => JSON.stringify((o.specifications ?? []).map(s => [s.key, s.value]).sort());
  const siblings = offers.filter(o => o.activityId === activityId && o.title === titles[0] && o.offerId !== offerId);
  if (siblings.length) {
    S.assert(candidate.specifications?.length && candidate.specifications.every(s => s.key && s.value) && !siblings.some(o => signature(o) === signature(candidate)), 'Shared offer group title cannot prove exact leaf offer');
    S.assert(new Set(target.map(signature)).size === 1, 'Requested leaf has ambiguous variant specifications');
    candidate.requiresSpecificationProof = true;
  }
  return candidate;
}
function observe(context) {
  const records = [], navigations = [], pending = new Set(), pages = new WeakMap();
  let nextPageId = 1;
  const attach = page => {
    pages.set(page, nextPageId++);
    page.on('response', response => {
    const documentUrl = S.publicUrl(page.url());
    if (response.request().isNavigationRequest() && response.frame() === page.mainFrame()) {
      const redirects = [];
      for (let request = response.request(); request; request = request.redirectedFrom()) redirects.unshift(S.publicUrl(request.url()));
      navigations.push({ url: S.publicUrl(response.url()), status: response.status(), redirects, at: S.now() });
    }
    if (!/json/i.test(response.headers()['content-type'] ?? '') || !/^(?:([a-z0-9-]+\.)*agoda\.com|127\.0\.0\.1|localhost)$/.test(new URL(response.url()).hostname)) return;
    const promise = (async () => {
      if (Number(response.headers()['content-length'] ?? 0) > 5e6) return;
      try { records.push({ ...products(await response.json(), S.publicUrl(response.url())), documentUrl, pageId: pages.get(page) }); } catch { /* Non-product/aborted JSON response. */ }
    })();
    pending.add(promise); promise.finally(() => pending.delete(promise));
    });
  };
  context.on('page', attach);
  return { records, navigations, forPage(page) { return records.filter(r => r.pageId === pages.get(page) && new URL(r.documentUrl).pathname === new URL(page.url()).pathname); }, async settle() { await Promise.all([...pending]); } };
}
async function textOne(locator, name) {
  const visible = locator.filter({ visible: true });
  await visible.first().waitFor({ state: 'visible' });
  S.assert(await visible.count() === 1, `${name}: expected one visible element`);
  return S.clean((await visible.innerText()).replace(/\s+/g, ' ').trim());
}
async function clickNavigation(page, locator, destination) {
  const context = page.context();
  let popup;
  const listener = p => { popup = p; };
  context.on('page', listener);
  try {
    await locator.click();
    // Popup and same-tab navigation share the same destination assertion.
    for (let i = 0; i < 100; i++) {
      const current = popup ?? page;
      if (await current.locator(destination).first().isVisible().catch(() => false)) return current;
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    throw new Error(`Destination selector not visible: ${destination}`);
  } finally { context.off('page', listener); }
}
function buildMSEUrl(c, f, side) {
  if (c.url && !(f.exp && side)) return c.url;
  const domain = f.domain ?? (f.exp ? 'hkg.agoda.com' : 'www.agoda.com');
  const u = new URL(c.url ?? `https://${domain}/activities/search`);
  if (!c.url) u.search = new URLSearchParams({ cityId: c.cityId, selectedActivity: c.activityId, mseOfferId: c.offerId, cid: c.cid, currency: c.currency });
  if (f.exp && side) { u.searchParams.set('expUser', f['exp-user'] ?? 'A'); u.searchParams.set('expList', `${f.exp}=${side}`); }
  return S.safeUrl(u.href, { local: f['local-fixture'] === true });
}
async function viewport(locator) {
  return locator.evaluate(el => { const r = el.getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height, viewportWidth: innerWidth, viewportHeight: innerHeight, intersects: r.width > 0 && r.height > 0 && r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth }; });
}
function contextText(raw) {
  const date = raw.match(/\b\d{4}-\d{2}-\d{2}\b/)?.[0] ?? null;
  const adult = raw.match(/(\d+)\s*(?:adults?|ผู้ใหญ่)/i)?.[1];
  const child = raw.match(/(\d+)\s*(?:children|child|เด็ก)/i)?.[1];
  return { date, travellers: adult !== undefined && child !== undefined ? { adults: Number(adult), children: Number(child) } : null, basis: /(?:\bfrom\b|เริ่มต้น)/i.test(raw) ? 'from' : /(?:\btotal\b|ราคารวม|รวมทั้งหมด)/i.test(raw) ? 'total' : /per person|ต่อคน/i.test(raw) ? 'per-person' : null, taxes: /(?:not\s+(?:including|inclusive of)|excluding|exclusive of|without)\s+(?:tax|taxes)|ไม่รวมภาษี/i.test(raw) ? 'excluded' : /including (?:tax|taxes)|inclusive of (?:tax|taxes)|with taxes(?: & fees)?|รวมภาษี/i.test(raw) ? 'included' : null };
}
async function currencyEvidence(page, raw) {
  const codes = [...new Set((raw.match(/\b[A-Z]{3}\b/g) ?? []).filter(x => Intl.supportedValuesOf('currency').includes(x)))];
  const active = await page.evaluate(() => { const c = window.bootstrapConfig?.currency; return c ? { code: c.code, symbol: c.symbol, displayCode: c.displayCode } : null; });
  const selected = await page.locator('[data-selenium="currency-container-selected-currency"],[data-selenium="currency-trigger-text"]').filter({ visible: true }).allTextContents();
  const ui = [...new Set(selected.map(x => x.trim()).filter(Boolean))];
  const corroborated = active && Intl.supportedValuesOf('currency').includes(active.code) && ui.length === 1 && [active.code, active.symbol, active.displayCode].includes(ui[0]);
  if (codes.length === 1) return { code: codes[0], source: 'displayed ISO currency', conflict: corroborated && active.code !== codes[0] };
  if (codes.length === 0 && corroborated && [active.symbol, active.displayCode].some(s => s && raw.includes(s))) return { ...active, selectedUi: ui[0], source: 'observed active-currency bootstrap code corroborated by visible currency UI and price symbol' };
  return { code: null, source: 'unverified displayed currency' };
}
async function price(scope, stage, c, observedContext = {}) {
  const container = scope.locator(`${testid('activities-final-price')},${element('detail-card-price')}`).filter({ visible: true });
  if (stage === 'offer' && await container.count() === 0) await container.first().waitFor({ state: 'visible', timeout: 3000 }).catch(() => {});
  const rawCandidates = (await container.allTextContents()).map(S.clean);
  let raw = rawCandidates.length === 1 ? rawCandidates[0] : '';
  let rawContainer = null;
  if (!raw && stage === 'booking') {
    const final = scope.locator(testid('FinalPriceComponent')).filter({ visible: true });
    if (await final.count() === 1) { rawContainer = await final.innerText(); raw = rawContainer.replace(/^(?:Total due|จำนวนเงินทั้งหมดที่ต้องชำระ)\s*/i, '').trim(); }
  }
  const nearby = S.clean(await scope.innerText());
  const currencyProof = await currencyEvidence(scope.page(), raw);
  const currency = currencyProof.code;
  const observed = { ...contextText(nearby), ...observedContext };
  const p = { stage, raw: S.clean(raw), rawCandidates, rawContainer: rawContainer ? S.clean(rawContainer) : null, currency, currencyProof, activityId: c.activityId, offerId: stage === 'search' ? null : c.offerId, ...observed, capturedAt: S.now(), source: 'visible scoped DOM; missing context is not inferred from requested input' };
  try {
    S.assert(currency && !currencyProof.conflict, 'No unambiguous corroborated displayed currency');
    let number = raw;
    for (const symbol of [currencyProof.displayCode, currencyProof.symbol].filter(Boolean).sort((a, b) => b.length - a.length)) number = number.replace(symbol, currency);
    Object.assign(p, S.minor(number, currency, c.locale));
  } catch (e) { p.parseError = e.message; }
  return p;
}
function calendarDate(label, locale, calendarText) {
  const iso = label.match(/\d{4}-\d{2}-\d{2}/)?.[0];
  if (iso && Number.isFinite(Date.parse(iso))) return iso;
  const yearText = calendarText.match(/(?:^|\D)(20\d{2}|25\d{2})(?=\D|$)/)?.[1];
  if (!yearText) return null; // Month/day-only labels need an observed calendar year.
  const year = Number(yearText) > 2400 ? Number(yearText) - 543 : Number(yearText);
  const normalize = x => x.toLocaleLowerCase(locale).replace(/[\s.,]+/g, '');
  const token = normalize(label);
  for (let month = 0; month < 12; month++) for (let day = 1; day <= 31; day++) {
    const date = new Date(Date.UTC(year, month, day));
    if (date.getUTCMonth() !== month) continue;
    const formatted = new Intl.DateTimeFormat(locale, { month: 'long', day: 'numeric', timeZone: 'UTC' }).format(date);
    const fragment = normalize(formatted).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    if (new RegExp(`(^|[^0-9])${fragment}([^0-9]|$)`).test(token)) return date.toISOString().slice(0, 10);
  }
  return null;
}
function bookingDate(text, expected, locale, bookingUrl) {
  const iso = text.match(/\d{4}-\d{2}-\d{2}/)?.[0];
  if (iso) return iso;
  const normal = x => x.toLocaleLowerCase(locale).replace(/\s+ที่\s+(?=\d)/g, ' ').replace(/[\s.,]+/g, '');
  const actual = normal(text);
  for (const calendar of ['gregory', undefined]) for (const month of ['short', 'long', 'numeric', '2-digit']) {
    const expectedText = new Intl.DateTimeFormat(locale, { year: 'numeric', month, day: 'numeric', timeZone: 'UTC', calendar }).format(new Date(expected));
    if (actual === normal(expectedText)) return expected;
  }
  if (bookingUrl && new URL(bookingUrl).searchParams.get('travelDate') === expected) {
    const formatters = [];
    for (const useLocale of [locale, locale.toLowerCase().startsWith('en') ? 'en-GB' : locale]) for (const month of ['short','long']) for (const weekday of (locale.toLowerCase().startsWith('th') ? ['short','narrow'] : ['short'])) formatters.push(new Intl.DateTimeFormat(useLocale, { weekday, month, day: 'numeric', timeZone: 'UTC' }));
    const matches = date => formatters.some(formatter => actual === normal(formatter.format(date)));
    if (matches(new Date(expected))) return expected;
    // Decode a different visible date too, so an observed mismatch fails rather than becoming missing data.
    const year = Number(expected.slice(0, 4));
    for (let day = 0; day < 366; day++) {
      const candidate = new Date(Date.UTC(year, 0, 1 + day));
      if (candidate.getUTCFullYear() === year && matches(candidate)) return candidate.toISOString().slice(0, 10);
    }
  }
  return null;
}
async function selectDate(page, card, c) {
  if (!(await card.locator(`${testid('activities-popover-calendar')},#active-day`).first().isVisible())) {
    const more = card.locator(`${testid('activities-see-other-dates-textlink')},${testid('activities-more-dates-button')},${element('activities-booking-options-change-date')}`).filter({ visible: true });
    S.assert(await more.count() === 1, 'Date calendar entry is absent or ambiguous'); await more.click();
  }
  const buttons = card.locator('button[id="active-day"], button:has(#active-day), [role="gridcell"] button:not([disabled])').filter({ visible: true });
  let selected;
  for (let month = 0; month < 4 && !selected; month++) {
    for (let i = 0; i < await buttons.count(); i++) {
      const button = buttons.nth(i);
      if (!(await button.isEnabled())) continue;
      const label = (await button.getAttribute('aria-label')) ?? (await button.locator('..').getAttribute('aria-label')) ?? '';
      const calendar = card.locator(testid('activities-popover-calendar')).filter({ visible: true });
      const date = calendarDate(label, c.locale, await calendar.count() === 1 ? await calendar.innerText() : await card.innerText());
      if (date && (!c.date || date === c.date)) {
        await button.click();
        await button.evaluate(el => new Promise((resolve, reject) => {
          const end = Date.now() + 2000;
          const check = () => { const cell = el.closest('[role="gridcell"]'); if (el.getAttribute('aria-selected') === 'true' || el.getAttribute('aria-pressed') === 'true' || el.getAttribute('data-selected') === 'true' || cell?.getAttribute('aria-selected') === 'true' || cell?.getAttribute('data-selected') === 'true') resolve(true); else if (Date.now() > end) reject(new Error('Clicked date not confirmed selected in calendar DOM')); else setTimeout(check, 50); }; check();
        }));
        selected = { date, label: S.clean(label), uiSelected: true }; break;
      }
    }
    if (!selected && c.date) { const next = card.locator('#next-month-nav').filter({ visible: true }); if (await next.count() !== 1) break; await next.click(); }
    else if (!selected) break;
  }
  S.assert(selected, 'Requested/unambiguous available date not found; no silent date substitution');
  return selected;
}
function labelPattern(text) {
  return text.trim().split(/\s+/).map(x => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('\\s+');
}
function exactLabel(text) {
  return new RegExp(`^\\s*${labelPattern(text)}\\s*$`, 'u');
}
async function specifications(card, offer, locale, interact) {
  const observations = [];
  for (const spec of offer.specifications ?? []) {
    let control;
    if (spec.key.toLowerCase() === 'time') {
      const names = [spec.value];
      if (/^\d{1,2}:\d{2}$/.test(spec.value)) {
        const [hours, minutes] = spec.value.split(':').map(Number);
        names.push(new Intl.DateTimeFormat(locale, { hour: 'numeric', minute: '2-digit', hour12: true, timeZone: 'UTC' }).format(new Date(Date.UTC(2026, 0, 1, hours, minutes))));
      }
      control = card.locator(testid('activities-available-option-card-time')).filter({ hasText: new RegExp(`^(?:${names.map(x => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})$`, 'i') }).filter({ visible: true });
    } else {
      const groupLabel = new RegExp(`^\\s*${labelPattern(spec.key)}(?:\\s*\\(\\s*(?:Pick\\s+1|เลือก\\s*1\\s*รายการ)\\s*\\))?\\s*$`, 'u');
      const group = card.locator(testid('activities-offer-option-group')).filter({ has: card.page().locator('legend').filter({ hasText: groupLabel }) });
      control = group.locator(`${testid('activities-offer-option-radio-button')},${testid('activities-offer-option-chip')}`).filter({ hasText: exactLabel(spec.value) }).filter({ visible: true });
    }
    S.assert(await control.count() === 1, 'Exact leaf specification control is missing/ambiguous');
    if (interact) await control.click();
    let selected = false;
    for (let settle = 0; settle < 40 && !selected; settle++) {
      selected = await control.evaluate(el => el.getAttribute('aria-pressed') === 'true' || el.getAttribute('aria-checked') === 'true' || el.matches('input:checked') || !!el.querySelector('input:checked,[aria-checked="true"]'));
      if (!selected) await new Promise(resolve => setTimeout(resolve, 50));
    }
    S.assert(selected, 'Exact leaf specification is not independently selected in rendered UI');
    observations.push({ ...spec, selected });
  }
  S.assert(!offer.requiresSpecificationProof || observations.length > 0, 'Grouped leaf identity lacks selected specification proof');
  return observations;
}
async function selectTravellers(card, c) {
  const result = {};
  for (const [kind, wanted] of [['adult', c.travellers.adults], ['child', c.travellers.children]]) {
    const counter = card.locator(`[data-testid="${kind}-traveler-counter" i]`).filter({ visible: true });
    if (await counter.count() === 0 && wanted === 0) { result[kind === 'adult' ? 'adults' : 'children'] = 0; continue; }
    await counter.first().waitFor({ state: 'visible' });
    S.assert(await counter.count() === 1, `Missing/ambiguous ${kind} counter`);
    const read = async () => Number(await textOne(counter.locator('[role="status"]'), `${kind} quantity`));
    let value = await read();
    for (let attempts = 0; value !== wanted && attempts < 20; attempts++) {
      S.assert(Number.isInteger(value), `Unreadable ${kind} quantity`);
      await counter.locator(element(`activities-${kind}-counter-${value < wanted ? 'plus' : 'minus'}`)).click();
      value = await read();
    }
    S.assert(value === wanted, `Selected ${kind} quantity mismatch`);
    result[kind === 'adult' ? 'adults' : 'children'] = value;
  }
  return result;
}
function bookingPaxRows(rows) {
  const result = { adults: 0, children: 0 }, seen = new Set();
  for (const row of rows) {
    const kind = /^(adult|adults|ผู้ใหญ่)$/i.test(row.label.trim()) ? 'adults' : /^(child|children|เด็ก)$/i.test(row.label.trim()) ? 'children' : null;
    if (!kind || seen.has(kind) || !/^\d+$/.test(row.quantity)) return null;
    seen.add(kind); result[kind] = Number(row.quantity);
  }
  return seen.has('adults') ? result : null;
}
function bookingOfferMatches(actual, expected, specifications, descriptionRows) {
  const specs = specifications ?? [];
  // Group-title equality cannot establish which leaf specification reached booking.
  const proved = specs.every(spec => descriptionRows.some(row => new RegExp(`^\\s*${labelPattern(spec.key)}\\s*${labelPattern(spec.value)}\\s*$`, 'u').test(row)));
  if (!proved) return false;
  if (actual === expected) return true;
  return specs.some(spec => expected.endsWith(` (${spec.value})`) && actual === expected.slice(0, -(` (${spec.value})`.length)));
}
function selectedPax(raw) {
  const result = { adults: 0, children: 0 }, seen = new Set();
  for (const pair of raw.split(',').filter(Boolean)) {
    const m = pair.match(/^(?:(adult|child)_)?(8|7)_(\d+)$/i);
    if (!m || seen.has(m[2]) || (m[1] && m[1].toLowerCase() !== (m[2] === '8' ? 'adult' : 'child'))) return null;
    seen.add(m[2]); result[m[2] === '8' ? 'adults' : 'children'] = Number(m[3]);
  }
  return seen.has('8') ? result : null;
}
function updatePrices(attempt, c) {
  const p = attempt.prices;
  const comparison = (a, b) => p[a] && p[b] ? { from: a, to: b, ...S.compare(p[a], p[b], c.toleranceMinor) } : { from: a, to: b, status: 'NOT_RUN', reason: 'Stage observation not reached' };
  p.funnelConsistency = [comparison('search', 'offer'), comparison('offer', 'booking')];
  p.externalComparisons = Object.fromEntries(['search','offer','booking'].map(stage => [stage, p.quote ? comparison('quote', stage) : { status: 'BLOCKED', reason: 'No external quote; external price accuracy unverified' }]));
  p.externalAccuracy = p.externalComparisons.booking;
  const statuses = [...p.funnelConsistency, ...Object.values(p.externalComparisons)].map(x => x.status);
  attempt.auditStatus = statuses.includes('FAIL') ? 'FAIL' : statuses.every(s => s === 'PASS') ? 'PASS' : 'BLOCKED';
}
async function journey(browser, suite, c, f, run, attempt) {
  const context = await browser.newContext({ locale: c.locale, viewport: run.runtime.viewport });
  const observer = observe(context);
  let page;
  let currentCheck = 'entry';
  if (suite === 'mse') attempt.prices = { quote: c.expectedPrice ? { ...c.expectedPrice, raw: String(c.expectedPrice.amount), ...S.minor(String(c.expectedPrice.amount), c.expectedPrice.currency, 'en-US') } : null, search: null, offer: null, booking: null, funnelConsistency: [{ status: 'NOT_RUN' }], externalAccuracy: { status: 'BLOCKED', reason: c.expectedPrice ? 'Quote supplied; booking observation not reached' : 'No external quote; external price accuracy unverified' } };
  const add = (id, observed) => { attempt.checks.push({ id, status: 'PASS', observed }); };
  const screenshot = async kind => {
    const name = `${attempt.id}-${kind}-${attempt.evidence.filter(e => e.kind === kind).length + 1}.png`;
    try {
      // Mask forms, reviews and account UI; no account or traveller fields are entered.
      await page.screenshot({ path: path.join(run.dir, name), mask: [page.locator('input,textarea,[data-testid*="review"],[data-element-name*="review"],[data-element-name*="account"]')] });
      attempt.evidence.push({ kind, path: name });
    } catch (e) { attempt.limitations.push(`Screenshot unavailable: ${S.clean(e.message.split('\n')[0])}`); }
  };
  try {
    page = await context.newPage(); page.setDefaultTimeout(Number(f.timeout ?? 15000));
    const url = suite === 'web' ? c.homeUrl ?? `https://www.agoda.com/${c.locale.toLowerCase()}/activities` : suite === 'mse' ? buildMSEUrl(c, f, attempt.expSide) : c.url;
    S.safeUrl(url, { local: f['local-fixture'] === true });
    if (suite === 'mse' && c.url && f.exp && attempt.expSide) {
      const original = new URL(c.url), requested = new URL(url);
      attempt.requestOverride = { reason: 'explicit --exp side override', originalUrl: S.publicUrl(c.url), requestedUrl: S.publicUrl(url), changedQuery: Object.fromEntries(['expUser','expList'].map(key => [key, { before: original.searchParams.get(key), after: requested.searchParams.get(key) }])), effective: 'unverified' };
    }
    attempt.searchUrl = S.publicUrl(url);
    const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: Number(f['navigation-timeout'] ?? 45000) });
    const redirects = [];
    for (let request = response?.request(); request; request = request.redirectedFrom()) redirects.unshift(S.publicUrl(request.url()));
    attempt.navigation = { requestedUrl: S.publicUrl(url), finalUrl: S.publicUrl(page.url()), status: response?.status(), redirects, at: S.now() };
    S.assert(response && response.status() >= 200 && response.status() < 400, `Navigation HTTP ${response?.status() ?? 'unavailable'}`);
    add('entry', attempt.navigation);
    if (suite === 'web') {
      currentCheck = 'ui-search';
      const input = page.locator('input[data-element-name="activities-landing-text-input"],[data-element-name="activities-landing-text-input"] input,[data-testid="activities-landing-text-input"] input').filter({ visible: true });
      await input.first().waitFor({ state: 'visible' });
      await input.fill(c.query);
      const suggestions = page.locator(element('activities-overlay-text-search-result-item')).filter({ visible: true });
      if (c.suggestion) await suggestions.filter({ hasText: c.suggestion }).click();
      else if (await suggestions.count() === 1) await suggestions.click();
      await page.locator(element('activities-landing-search-button')).click();
      await page.locator('[data-activity-id]').first().waitFor({ state: 'visible' });
      add('ui-search', { query: S.clean(c.query), url: S.publicUrl(page.url()), method: 'home input and search button' });
    }
    let searchPrice;
    if (suite !== 'seo') {
      if (suite === 'mse' && f.discover) {
        await screenshot('discovery');
        attempt.discovery = await page.locator('[data-activity-id]').evaluateAll(els => els.slice(0, 20).map(el => ({ activityId: el.getAttribute('data-activity-id'), hasWrapper: !!el.querySelector('[data-testid="activities-card-wrapper"]') })));
        attempt.limitations.push('Discovery only; no booking progression or journey verdict.');
        return;
      }
      currentCheck = 'search-card';
      const card = page.locator(`[data-element-name="activities-card-content"][data-activity-id="${c.activityId}"]`).filter({ visible: true });
      await card.waitFor({ state: 'visible' });
      S.assert(await card.count() === 1, 'Requested activity card missing/ambiguous');
      add('search-card', { activityId: c.activityId, href: S.publicUrl(await card.getAttribute('href') ? new URL(await card.getAttribute('href'), page.url()).href : page.url()) });
      await screenshot('search');
      if (suite === 'mse') {
        currentCheck = 'highlight';
        const highlighted = await card.evaluate(el => el.classList.contains('border-product-primary-strong') || [...el.querySelectorAll('[data-testid="activities-card-wrapper"]')].some(x => x.classList.contains('border-product-primary-strong')) || [...el.querySelectorAll('[data-testid="activities-card-highlight-banner"]')].some(x => { const r = x.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(x).visibility !== 'hidden'; }));
        S.assert(highlighted, 'Requested MSE card is not highlighted'); add('highlight', { highlighted });
      }
      searchPrice = await price(card, 'search', c);
      if (suite === 'mse') { attempt.prices.search = searchPrice; updatePrices(attempt, c); }
      currentCheck = 'detail-identity';
      page = await clickNavigation(page, card, T.title); attempt.cardClicked = true; page.setDefaultTimeout(Number(f.timeout ?? 15000));
    }
    if (suite === 'seo') {
      currentCheck = 'seo-capture';
      await page.locator(T.title).waitFor({ state: 'visible' });
      await page.locator(T.offers).first().waitFor({ state: 'visible' });
      const seo = await SEO.audit(page, response, c.locale, c.seoPolicy, run.dir, attempt.id);
      attempt.evidence.push(...seo.evidence); delete seo.evidence;
      attempt.seo = seo;
      S.assert(seo.initial.contentScope && seo.rendered.contentScope, 'Missing main-content scope in initial/rendered document');
      attempt.auditStatus = seo.syntaxStatus === 'FAIL' || seo.policyStatus === 'FAIL' ? 'FAIL' : seo.policyStatus === 'PASS' ? 'PASS' : 'BLOCKED';
      add('seo-capture', { initialWords: seo.initial.words.count, renderedWords: seo.rendered.words.count, policy: seo.policyStatus });
    }
    currentCheck = 'detail-identity';
    await page.locator(T.title).waitFor({ state: 'visible' });
    await page.locator(T.offers).first().waitFor({ state: 'visible' });
    await observer.settle(page);
    attempt.detailLoaded = true;
    const identities = observer.forPage(page).flatMap(r => r.activities).filter(a => a.activityId === c.activityId);
    S.assert(identities.length > 0, 'Detail activity ID/title not independently observed in response/bootstrap');
    await page.waitForFunction(({ selector, titles }) => [...document.querySelectorAll(selector)].some(el => titles.includes(el.textContent.replace(/\s+/g, ' ').trim())), { selector: T.title, titles: identities.map(a => a.title.replace(/\s+/g, ' ').trim()) }, { timeout: Number(f.timeout ?? 15000) });
    const title = await textOne(page.locator(T.title), 'detail title');
    const activities = identities.filter(a => a.title.trim() === title);
    add('detail-identity', { activityId: c.activityId, title, source: activities.at(-1).source });
    currentCheck = 'offer-identity';
    const offer = uniqueOffer(observer.forPage(page), c.activityId, c.offerId);
    const cards = page.locator(T.offers).filter({ has: page.getByRole('heading', { name: offer.title, exact: true }) }).filter({ visible: true });
    await cards.first().waitFor({ state: 'visible' });
    S.assert(await cards.count() === 1, 'Exact response offer title does not map to one rendered offer card');
    const card = cards;
    attempt.offerIdentity = offer;
    if (suite === 'mse') {
      currentCheck = 'first-landing';
      // Capture before click/scroll/selection. Generic expanded controls do not count.
      const expanded = card.locator(T.expanded).filter({ visible: true });
      S.assert(await expanded.count() === 1, 'Requested exact offer is not auto-expanded on first landing');
      // Allow the application's own initial auto-scroll to settle; never scroll/click here.
      for (let settle = 0; settle < 10 && !(await viewport(expanded)).intersects; settle++) await new Promise(resolve => setTimeout(resolve, 200));
      const bounds = await viewport(expanded);
      attempt.firstLanding = { capturedAt: S.now(), bounds, offer, passiveSettleMaxMs: 2000, agentInteraction: 'none' };
      await screenshot('first-landing');
      const selected = new URL(page.url()).searchParams.get('enrichedOfferId');
      S.assert(!selected || selected === c.offerId, 'Observed application selection disagrees with requested leaf offer');
      const selectedSpecifications = await specifications(card, offer, c.locale, false);
      const landing = { offer, bounds, selectedSpecifications, selectedLeaf: selected, proof: 'unique response leaf/title and its rendered expanded card; URL corroboration only' };
      if (bounds.intersects) add('first-landing', landing);
      else {
        attempt.checks.push({ id: 'first-landing', status: 'FAIL', observed: landing, reason: 'Requested expanded offer is outside settled first-landing viewport' });
        await screenshot('failure');
        attempt.recovery = 'Original viewport failure retained. Exact leaf identity proved; continuing ordinary UI selections for independent booking/price diagnostics after first-landing evidence.';
      }
    } else if (!(await card.locator(T.expanded).isVisible())) {
      await card.locator(T.choose).click();
    }
    currentCheck = 'offer-identity';
    S.assert(await card.locator(T.expanded).isVisible(), 'Exact requested offer is not expanded');
    const selectedSpecifications = await specifications(card, offer, c.locale, suite !== 'mse');
    add('offer-identity', { ...offer, selectedSpecifications });
    currentCheck = 'selection';
    const date = await selectDate(page, card, c);
    const travellers = await selectTravellers(card, c);
    await specifications(card, offer, c.locale, suite !== 'mse');
    const selected = new URL(page.url()).searchParams;
    const pax = selected.has('pax') ? selectedPax(selected.get('pax')) : null;
    attempt.selection = { offerId: c.offerId, date: date.date, dateLabel: date.label, dateUiSelected: date.uiSelected, travellers, selectedUrl: S.publicUrl(page.url()), requestedDate: c.date ?? 'first available', paxQuery: selected.get('pax'), parsedPax: pax };
    S.assert((!selected.has('enrichedOfferId') || selected.get('enrichedOfferId') === c.offerId) && (!selected.has('travelDate') || selected.get('travelDate') === date.date), 'Application selection URL disagrees with observed UI offer/date');
    S.assert(!selected.has('pax') || (pax && pax.adults === travellers.adults && pax.children === travellers.children), 'Application pax selection disagrees with observed adult/child counters');
    add('selection', attempt.selection);
    const update = card.locator(testid('activities-booking-options-update-button')).filter({ visible: true });
    if (await update.count() === 1) { await update.click(); await update.waitFor({ state: 'hidden' }); }
    const offerPrice = await price(card.locator(T.expanded), 'offer', c, { date: date.date, travellers });
    if (suite === 'mse') { attempt.prices.offer = offerPrice; updatePrices(attempt, c); }
    await screenshot('selected');
    currentCheck = 'booking-form';
    page = await clickNavigation(page, card.locator(T.book).filter({ visible: true }), T.booking);
    // Both the inspected legacy summary and the observed package-card layout are supported.
    const modern = page.locator(testid('product-detail-card')).filter({ visible: true });
    await page.locator(element('activity-title')).filter({ visible: true }).first().waitFor({ state: 'visible', timeout: 15000 });
    const activityTitle = await textOne(page.locator(element('activity-title')), 'booking activity title');
    let offerTitle, dateText, paxText, bookingPax, descriptionRows = [];
    if (await modern.count() === 1) {
      offerTitle = await textOne(modern.locator(testid('product-detail-card-title')), 'booking offer title');
      dateText = (await modern.innerText()).split('\n').map(x => x.trim()).filter(Boolean)[0];
      const rows = await modern.locator(testid('product-message-grid-row')).evaluateAll(els => els.map(el => ({ quantity: el.querySelector('[data-testid="product-message-leading"]')?.textContent.trim() ?? '', label: el.querySelector('[data-testid="product-message-cell"]')?.textContent.trim() ?? '' })));
      bookingPax = bookingPaxRows(rows); paxText = rows.map(r => `${r.quantity} × ${r.label}`).join(', ');
      descriptionRows = await modern.locator(testid('product-description')).allTextContents();
    } else {
      offerTitle = await textOne(page.locator(element('offer-title')), 'booking offer title');
      dateText = await textOne(page.locator(element('activity-date')), 'booking travel date');
      paxText = await textOne(page.locator(element('activities-booking-details-noOfParticipants')), 'booking travellers');
      bookingPax = contextText(paxText).travellers;
    }
    const dateIso = bookingDate(dateText, date.date, c.locale, page.url());
    attempt.bookingObservation = { activityTitle, offerTitle, dateText, paxText, descriptionRows: descriptionRows.map(S.clean), parsedDate: dateIso, parsedTravellers: bookingPax, dateYearEvidence: /\b(?:20\d{2}|25\d{2})\b/.test(dateText) ? 'visible summary year' : 'selected calendar UI full date + app-generated booking navigation travelDate + matching visible weekday/month/day; year absent from summary' };
    S.assert(identities.some(a => a.title.trim() === activityTitle), 'Booking activity identity mismatch');
    S.assert(bookingOfferMatches(offerTitle, offer.title, offer.specifications, descriptionRows), 'Booking offer identity mismatch');
    S.assert(dateIso, 'Booking date unreadable');
    S.assert(dateIso === date.date, 'Booking date mismatch');
    S.assert(bookingPax, 'Booking travellers unreadable');
    S.assert(bookingPax.adults === travellers.adults && bookingPax.children === travellers.children, 'Booking traveller quantities mismatch');
    add('booking-form', { activityTitle, offerTitle, dateText, paxText, destination: S.publicUrl(page.url()), submission: 'never clicked' });
    await screenshot('booking');
    if (suite === 'mse') {
      const summaryPrice = page.locator(element('price-summary')).filter({ visible: true });
      const bookingPrice = await price(await summaryPrice.count() === 1 ? summaryPrice : page.locator('body'), 'booking', c, { date: dateIso, travellers: bookingPax });
      attempt.prices.booking = bookingPrice;
      updatePrices(attempt, c);
      if (attempt.auditStatus === 'FAIL') await screenshot('failure');
    }
    if (suite === 'seo' && attempt.auditStatus === 'FAIL') await screenshot('failure');
  } catch (error) {
    const msg = S.clean(error.message.split('\n')[0]);
    const blocked = /Timeout|net::|browser|Navigation HTTP (?:403|429|5\d\d)|unavailable|not independently observed|no observed|unreadable|not found|Missing\/ambiguous|missing\/ambiguous|No unambiguous/i.test(msg);
    attempt.error = msg;
    attempt.checks.push({ id: currentCheck, status: blocked ? 'BLOCKED' : 'FAIL', reason: msg });
    if (page) await screenshot('failure');
  } finally {
    if (suite === 'mse') updatePrices(attempt, c);
    attempt.navigations = observer.navigations;
    attempt.finalUrl = page ? S.publicUrl(page.url()) : '';
    attempt.endedAt = S.now();
    for (const id of S.required(suite)) if (!attempt.checks.some(c => c.id === id)) attempt.checks.push({ id, status: 'NOT_RUN', reason: 'Earlier required check failed or blocked' });
    await context.close();
  }
}
async function main(suite, argv = process.argv.slice(2)) {
  const f = S.flags(argv);
  if (f.help) { console.log(`${suite} sanity: --json=<cases> or --file=<cases.json|csv> or --activity-id=ID --offer-id=ID [--city-id=ID] [--query=text|--url=https://...] --output=/private/runs [--headed] [--timeout=15000]. See local SKILL.md.`); return; }
  const cases = S.loadCases(f, suite);
  const run = S.createRun(suite, cases, f);
  let browser;
  const interrupt = () => { run.interrupted = true; if (browser) browser.close().catch(() => {}); };
  process.once('SIGINT', interrupt); process.once('SIGTERM', interrupt);
  try {
    const { chromium } = require('playwright');
    browser = await chromium.launch({ headless: !f.headed });
    run.runtime.browserVersion = browser.version();
    const sides = suite === 'mse' && f.exp ? ['A', 'B'] : [null];
    const work = run.cases.flatMap(c => sides.map(side => ({ c, side })));
    let next = 0;
    const workers = Number(f.workers ?? 1);
    S.assert(Number.isInteger(workers) && workers >= 1 && workers <= 8, 'workers must be 1..8');
    await Promise.all(Array.from({ length: Math.min(workers, work.length) }, async () => {
      while (next < work.length && !run.interrupted) {
        const { c, side } = work[next++];
        const attempt = { id: `${c.id}-${side ?? 'base'}-${c.attempts.length + 1}`, startedAt: S.now(), expSide: side, checks: [], evidence: [], limitations: ['Application deployment SHA unverified.'] };
        c.attempts.push(attempt);
        await journey(browser, suite, c.input, f, run, attempt);
        S.writeRun(run);
      }
    }));
  } catch (error) { run.setupError = S.clean(error.message.split('\n')[0]); }
  finally { if (browser) await browser.close(); process.off('SIGINT', interrupt); process.off('SIGTERM', interrupt); S.writeRun(run); }
  console.log(`${run.status}: ${run.dir}/report.md`);
  if (run.status !== 'PASS') process.exitCode = 1;
  return run;
}
module.exports = { T, products, uniqueOffer, buildMSEUrl, contextText, currencyEvidence, specifications, calendarDate, bookingDate, price, selectDate, selectTravellers, bookingPaxRows, bookingOfferMatches, selectedPax, updatePrices, journey, main };
