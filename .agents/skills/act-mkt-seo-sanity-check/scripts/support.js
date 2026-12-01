'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const now = () => new Date().toISOString();
const assert = (ok, message) => { if (!ok) throw new Error(message); };
function flags(argv) {
  const result = {};
  for (const arg of argv) {
    assert(arg.startsWith('--'), `Expected --name=value: ${arg}`);
    const at = arg.indexOf('=');
    result[arg.slice(2, at < 0 ? undefined : at)] = at < 0 ? true : arg.slice(at + 1);
  }
  return result;
}
function id(value, name) {
  const s = String(value ?? '');
  assert(/^[1-9]\d*$/.test(s), `${name} must be a positive integer ID`);
  return s;
}
function safeUrl(value, { local = false } = {}) {
  const u = new URL(value);
  const loopback = ['127.0.0.1', 'localhost', '[::1]'].includes(u.hostname);
  assert(!u.username && !u.password, 'URL credentials are forbidden');
  assert((u.protocol === 'https:' && /(^|\.)agoda\.com$/.test(u.hostname)) || (local && loopback && u.protocol === 'http:'), 'Only HTTPS Agoda URLs (or explicit local fixtures) are supported');
  for (const k of u.searchParams.keys()) assert(!/token|auth|password|email|session|secret|key/i.test(k), `Sensitive URL parameter forbidden: ${k}`);
  return u.href;
}
function publicUrl(value) {
  try {
    const u = new URL(value);
    u.username = ''; u.password = ''; u.hash = '';
    for (const key of [...u.searchParams.keys()]) if (!/^(activityid|selectedactivity|mseofferid|cityid|cid|currency|locale|traveldate|pax|enrichedofferid|offeroptionid|explist|expuser|q|scenario)$/i.test(key)) u.searchParams.delete(key);
    return u.href;
  } catch { return '[invalid URL]'; }
}
function clean(value) {
  return String(value ?? '').replace(/[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}/g, '[email redacted]')
    .replace(/\b(?:bearer\s+\S+|(?:token|password|secret|authorization|sessionid)\s*[:=]\s*[^\s<]+)/gi, '[secret redacted]')
    .replace(/\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b/g, '[token redacted]');
}
const html = value => clean(value).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const md = value => clean(value).replace(/[\\`|\[\]<>*_]/g, c => `\\${c}`).replace(/[\r\n]+/g, ' ');
function csvCell(value) {
  let s = clean(value).replace(/[\r\n]+/g, ' ');
  if (/^[=+\-@]/.test(s.trimStart())) s = `'${s}`;
  return `"${s.replace(/"/g, '""')}"`;
}
function csvParse(text) {
  const rows = []; let row = [], cell = '', quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (c === '"') { if (quoted && text[i + 1] === '"') { cell += '"'; i++; } else { quoted = !quoted; } }
    else if (!quoted && (c === ',' || c === '\n')) { row.push(cell.trim()); cell = ''; if (c === '\n') { if (row.some(Boolean)) rows.push(row); row = []; } }
    else if (c !== '\r') cell += c;
  }
  assert(!quoted, 'Unterminated CSV quote');
  row.push(cell.trim()); if (row.some(Boolean)) rows.push(row);
  return rows;
}
function normalize(input, suite, opts = {}) {
  assert(input && typeof input === 'object' && !Array.isArray(input), 'Case must be an object');
  const allowed = ['activityId','activity_id','offerId','offer_id','cityId','city_id','cid','label','locale','currency','travellers','date','url','homeUrl','query','suggestion','expectedPrice','toleranceMinor','seoPolicy','fixtureSource'];
  assert(Object.keys(input).every(k => allowed.includes(k)), 'Unknown case field; credentials/personal fields are not accepted');
  const c = { ...input };
  for (const key of ['activityId', 'offerId', 'cityId']) c[key] = input[key] ?? input[key.replace(/[A-Z]/g, x => `_${x.toLowerCase()}`)];
  c.activityId = id(c.activityId, 'activityId');
  c.offerId = id(c.offerId, 'offerId');
  if (suite === 'mse') c.cityId = id(c.cityId, 'cityId');
  c.cid = id(c.cid ?? opts.cid ?? '1909882', 'cid');
  c.label = String(c.label ?? `${c.activityId}-${c.offerId}`);
  assert(c.label.length > 0 && c.label.length < 160 && !/[\x00-\x1f]/.test(c.label), 'Invalid label');
  c.locale = c.locale ?? opts.locale ?? 'en-US';
  new Intl.Segmenter(c.locale, { granularity: 'word' });
  c.currency = c.currency ?? opts.currency ?? 'USD';
  assert(Intl.supportedValuesOf('currency').includes(c.currency), 'Unsupported ISO currency');
  c.travellers = c.travellers ?? { adults: 1, children: 0 };
  assert(Object.keys(c.travellers).every(k => ['adults','children'].includes(k)), 'Only adult/child quantities are accepted');
  if (c.toleranceMinor !== undefined) assert(Number.isSafeInteger(c.toleranceMinor) && c.toleranceMinor >= 0, 'Invalid rounding tolerance');
  function policy(p) {
    assert(p && typeof p === 'object' && !Array.isArray(p) && Object.keys(p).every(k => ['initial','rendered','minWords','expectedSections','canonical','indexable'].includes(k)), 'Invalid SEO policy');
    for (const key of ['initial','rendered']) if (p[key]) policy(p[key]);
    if (p.minWords !== undefined) assert(Number.isInteger(p.minWords) && p.minWords >= 0, 'Invalid minWords');
    if (p.expectedSections) assert(Array.isArray(p.expectedSections) && p.expectedSections.every(x => typeof x === 'string'), 'Invalid expectedSections');
    if (p.canonical) p.canonical = safeUrl(p.canonical, opts);
    if (p.indexable !== undefined) assert(typeof p.indexable === 'boolean', 'Invalid indexability policy');
  }
  if (c.seoPolicy) policy(c.seoPolicy);
  assert(Number.isInteger(c.travellers.adults) && c.travellers.adults >= 1 && c.travellers.adults <= 20 && Number.isInteger(c.travellers.children) && c.travellers.children >= 0 && c.travellers.children <= 20, 'Invalid traveller quantities');
  if (c.date) assert(/^\d{4}-\d{2}-\d{2}$/.test(c.date) && new Date(c.date).toISOString().slice(0, 10) === c.date, 'Invalid travel date');
  if (c.url) c.url = safeUrl(c.url, opts);
  if (c.homeUrl) c.homeUrl = safeUrl(c.homeUrl, opts);
  if (suite === 'web') assert(typeof c.query === 'string' && c.query.trim(), 'Web requires a UI search query');
  if (suite === 'seo') assert(c.url, 'SEO requires an actual static detail URL');
  if (c.expectedPrice) {
    const q = c.expectedPrice;
    assert(q.source && q.capturedAt && Number.isFinite(Date.parse(q.capturedAt)), 'Quote needs source and capturedAt');
    const source = new URL(q.source);
    assert(['http:', 'https:'].includes(source.protocol) && !source.username && !source.password && ![...source.searchParams.keys()].some(k => /token|auth|password|email|session|secret|key/i.test(k)), 'Invalid external quote provenance URL');
    q.activityId = id(q.activityId, 'quote activityId'); q.offerId = id(q.offerId, 'quote offerId');
    assert(/^\d{4}-\d{2}-\d{2}$/.test(q.date) && new Date(q.date).toISOString().slice(0, 10) === q.date, 'Invalid quote date');
    assert(q.travellers && Object.keys(q.travellers).every(k => ['adults','children'].includes(k)), 'Unknown quote traveller field');
    assert(Number.isInteger(q.travellers?.adults) && q.travellers.adults >= 1 && Number.isInteger(q.travellers?.children) && q.travellers.children >= 0, 'Invalid quote travellers');
    assert(Object.keys(q).every(k => ['amount','currency','basis','taxes','activityId','offerId','date','travellers','source','capturedAt'].includes(k)), 'Unknown quote field');
    assert(q.amount !== undefined && q.currency && q.basis && q.taxes && q.date && q.travellers && q.offerId && q.activityId, 'Quote needs amount/currency/basis/taxes/activity/offer/date/travellers');
    assert(['total', 'per-person', 'from'].includes(q.basis), 'Unknown quote basis');
    minor(String(q.amount), q.currency, 'en-US');
  }
  return c;
}
function loadCases(f, suite) {
  let rows;
  if (f.json) rows = JSON.parse(f.json);
  else if (f.file) {
    const text = fs.readFileSync(f.file, 'utf8');
    if (/^[\s]*[\[{]/.test(text)) rows = JSON.parse(text);
    else {
      const csv = csvParse(text); const header = csv[0]?.[0] === 'activity_id' ? csv.shift() : ['activity_id', 'offer_id', 'city_id', 'cid', 'label'];
      rows = csv.map(row => Object.fromEntries(header.map((key, i) => [key, row[i] || undefined])));
    }
  } else rows = { activityId: f['activity-id'], offerId: f['offer-id'], cityId: f['city-id'], url: f.url, homeUrl: f['home-url'], query: f.query, date: f.date, travellers: { adults: Number(f.adults ?? 1), children: Number(f.children ?? 0) } };
  const opts = { ...f, local: f['local-fixture'] === true };
  rows = (Array.isArray(rows) ? rows : [rows]).map(c => normalize(c, suite, opts));
  assert(rows.length > 0, 'No cases');
  return rows;
}
function minor(raw, currency, locale) {
  assert(Intl.supportedValuesOf('currency').includes(currency), 'Unknown currency');
  const nf = new Intl.NumberFormat(locale, { style: 'currency', currency });
  const precision = nf.resolvedOptions().maximumFractionDigits;
  const parts = new Intl.NumberFormat(locale).formatToParts(12345.6);
  const group = parts.find(p => p.type === 'group')?.value;
  const decimal = parts.find(p => p.type === 'decimal')?.value ?? '.';
  let s = String(raw).trim();
  // Only a single amount is accepted; no "from", ranges, points, or implicit rounding.
  assert(!/[+\-]/.test(s), 'Negative or signed price');
  const symbol = nf.formatToParts(1).find(p => p.type === 'currency')?.value;
  s = s.replace(currency, '').replace(symbol, '').trim();
  assert(!/[A-Za-z฿$€£¥]/.test(s), 'Ambiguous price text');
  const digits = new Intl.NumberFormat(locale, { useGrouping: false });
  for (let i = 0; i < 10; i++) s = s.split(digits.format(i)).join(String(i));
  const [whole, fraction, ...extra] = s.split(decimal);
  assert(extra.length === 0 && fraction !== '', 'Invalid decimal price');
  let integer = whole;
  if (group && whole.includes(group)) {
    const chunks = whole.split(group);
    assert(/^\d{1,3}$/.test(chunks[0]) && chunks.slice(1).every(x => /^\d{3}$/.test(x)), 'Invalid grouping');
    integer = chunks.join('');
  }
  assert(/^\d+$/.test(integer) && (fraction === undefined || /^\d+$/.test(fraction)), 'Invalid numeric price');
  assert((fraction?.length ?? 0) <= precision, 'Price exceeds currency precision');
  const n = BigInt(integer) * (10n ** BigInt(precision)) + BigInt((fraction ?? '').padEnd(precision, '0') || '0');
  assert(n <= BigInt(Number.MAX_SAFE_INTEGER), 'Price too large');
  return { minorUnits: Number(n), precision };
}
function compare(a, b, tolerance = 0) {
  assert(Number.isSafeInteger(tolerance) && tolerance >= 0, 'Tolerance must be nonnegative minor units');
  const keys = ['activityId', 'offerId', 'date', 'currency', 'basis', 'taxes'];
  const reasons = keys.filter(k => !a?.[k] || !b?.[k] || a[k] !== b[k]);
  if (!a?.travellers || !b?.travellers || a.travellers.adults !== b.travellers.adults || a.travellers.children !== b.travellers.children) reasons.push('travellers');
  if (a?.basis === 'from' || b?.basis === 'from') reasons.push('from price');
  if (!Number.isSafeInteger(a?.minorUnits) || !Number.isSafeInteger(b?.minorUnits)) reasons.push('amount');
  if (reasons.length) return { status: 'BLOCKED', reason: `NOT_COMPARABLE: ${reasons.join(', ')}` };
  const deltaMinor = b.minorUnits - a.minorUnits;
  return { status: Math.abs(deltaMinor) <= tolerance ? 'PASS' : 'FAIL', deltaMinor, toleranceMinor: tolerance };
}
const required = suite => suite === 'web' ? ['entry', 'ui-search', 'search-card', 'detail-identity', 'offer-identity', 'selection', 'booking-form'] : suite === 'mse' ? ['entry', 'search-card', 'highlight', 'detail-identity', 'first-landing', 'offer-identity', 'selection', 'booking-form'] : ['entry', 'seo-capture', 'detail-identity', 'offer-identity', 'selection', 'booking-form'];
function verdict(checks, ids) {
  if (ids.some(id => checks.find(c => c.id === id)?.status === 'FAIL')) return 'FAIL';
  if (ids.every(id => checks.find(c => c.id === id)?.status === 'PASS')) return 'PASS';
  return 'BLOCKED';
}
function createRun(suite, cases, f) {
  const destination = f.output ?? f['screenshot-dir'] ?? (suite === 'mse' ? './mse-screenshots' : null);
  assert(typeof destination === 'string', 'Explicit --output=/absolute/private/directory required');
  const root = path.resolve(destination);
  const skillRoot = path.resolve(__dirname, '..');
  assert(root !== skillRoot && !root.startsWith(skillRoot + path.sep), 'Output must be outside installed skill');
  fs.mkdirSync(root, { recursive: true });
  const runId = `${new Date().toISOString().replace(/[:.]/g, '-')}-${crypto.randomBytes(4).toString('hex')}`;
  const dir = path.join(root, runId); fs.mkdirSync(dir);
  return { schemaVersion: 1, runId, suite, startedAt: now(), deployment: 'unverified', runtime: { helperHashes: Object.fromEntries(['support.js','journey.js','seo.js'].map(name => [name, crypto.createHash('sha256').update(fs.readFileSync(path.join(__dirname,name))).digest('hex')])), node: process.version, icu: process.versions.icu, browser: 'Chromium', viewport: { width: 1440, height: 1000 } }, requiredCaseIds: cases.map((_, i) => `case-${i + 1}`), requiredSides: suite === 'mse' && f.exp ? ['A','B'] : ['base'], requestedExperiment: f.exp ? { id: f.exp, bucket: f['exp-user'] ?? 'A', effective: 'unverified' } : null, cases: cases.map((input, i) => ({ id: `case-${i + 1}`, input, attempts: [] })), dir };
}
const LEGACY = 'activity_id,offer_id,city_id,label,pass,search_loaded,card_found,card_highlighted,card_clicked,detail_loaded,expanded_count,in_viewport,search_url,final_url,error';
function writeRun(run) {
  run.endedAt = now();
  for (const c of run.cases) {
    const sides = run.requiredSides ?? ['base'];
    const latest = sides.map(side => c.attempts.filter(a => (a.expSide ?? 'base') === side).at(-1));
    const aggregate = statuses => statuses.includes('FAIL') ? 'FAIL' : statuses.every(s => ['PASS','N/A'].includes(s)) ? (run.suite === 'web' ? 'N/A' : 'PASS') : 'BLOCKED';
    const journeys = latest.map(a => a ? verdict(a.checks, required(run.suite)) : 'NOT_RUN');
    c.journeyStatus = journeys.includes('FAIL') ? 'FAIL' : journeys.every(s => s === 'PASS') ? 'PASS' : c.attempts.length ? 'BLOCKED' : 'NOT_RUN';
    c.latestAttempts = latest.filter(Boolean).map(a => a.id);
    c.historicalFailure = c.attempts.some(x => x.checks.some(check => check.status === 'FAIL') || x.auditStatus === 'FAIL');
    c.auditStatus = aggregate(latest.map(a => a?.auditStatus ?? (run.suite === 'web' && a ? 'N/A' : 'BLOCKED')));
  }
  run.journeyStatus = run.cases.some(c => c.journeyStatus === 'FAIL') ? 'FAIL' : run.cases.every(c => c.journeyStatus === 'PASS') ? 'PASS' : 'BLOCKED';
  run.auditStatus = run.suite === 'web' ? 'N/A' : run.cases.some(c => c.auditStatus === 'FAIL') ? 'FAIL' : run.cases.every(c => c.auditStatus === 'PASS') ? 'PASS' : 'BLOCKED';
  run.historicalFailure = run.cases.some(c => c.historicalFailure);
  const evidenceOk = e => {
    if (typeof e.path !== 'string' || path.isAbsolute(e.path) || e.path.split(/[\\/]/).includes('..')) return false;
    const file = path.join(run.dir, e.path);
    if (!fs.existsSync(file) || !fs.realpathSync(file).startsWith(fs.realpathSync(run.dir) + path.sep) || !fs.statSync(file).isFile() || fs.statSync(file).size === 0) return false;
    return !e.path.endsWith('.png') || fs.readFileSync(file).subarray(0, 8).equals(Buffer.from([137,80,78,71,13,10,26,10]));
  };
  const checkpoints = { 'search-card': 'search', 'first-landing': 'first-landing', selection: 'selected', 'booking-form': 'booking' };
  run.evidenceComplete = run.cases.every(c => c.attempts.length && c.attempts.every(a => {
    const image = kind => a.evidence.some(e => e.kind === kind && e.path.endsWith('.png') && evidenceOk(e));
    const failure = a.error || a.auditStatus === 'FAIL' || a.checks.some(x => x.status === 'FAIL');
    return a.evidence.length > 0 && (!failure || image('failure')) && a.evidence.every(evidenceOk)
      && Object.entries(checkpoints).every(([check, kind]) => !a.checks.some(x => x.id === check && x.status === 'PASS') || image(kind))
      && (!a.checks.some(x => x.id === 'seo-capture' && x.status === 'PASS') || ['initial','rendered'].every(kind => a.evidence.some(e => e.kind.endsWith(`-${kind}-sanitized-snapshot`) && evidenceOk(e))));
  }));
  run.status = run.journeyStatus === 'FAIL' || run.auditStatus === 'FAIL' ? 'FAIL' : run.journeyStatus === 'PASS' && ['PASS', 'N/A'].includes(run.auditStatus) && run.evidenceComplete ? 'PASS' : 'BLOCKED';
  const copy = { ...run }; delete copy.dir;
  fs.writeFileSync(path.join(run.dir, 'run.json'), JSON.stringify(copy, (key, value) => typeof value === 'string' ? clean(key === 'canonical' ? publicUrl(value) : value) : value, 2) + '\n');
  const lines = [`# ${run.suite.toUpperCase()} sanity report`, '', `Run: ${run.runId}`, '', `Overall: **${run.status}**; journey: ${run.journeyStatus}; audit: ${run.auditStatus}; evidence complete: ${run.evidenceComplete}.`, '', `Historical observed failure: ${run.historicalFailure}. Latest outcomes do not erase earlier failures.`, '', 'Deployment unverified. No booking submission. Requested experiments are not proven effective.', '', '| Case | Attempt | Journey | Audit | Error |', '| --- | --- | --- | --- | --- |'];
  for (const c of run.cases) for (const a of c.attempts) {
    lines.push(`| ${md(c.input.label)} | ${md(a.id)} | ${verdict(a.checks, required(run.suite))} | ${a.auditStatus ?? 'N/A'} | ${md(a.error ?? '')} |`);
  }
  for (const c of run.cases) for (const a of c.attempts) {
    lines.push('', `## ${md(c.input.label)} / ${md(a.id)}`, '', `Target: ${md(c.input.url ?? c.input.homeUrl ?? 'generated URL')}`, '', '| Check | Status | Observation |', '| --- | --- | --- |');
    for (const check of a.checks) lines.push(`| ${check.id} | ${check.status} | ${md(JSON.stringify(check.observed ?? check.reason ?? ''))} |`);
    lines.push('', 'Evidence: ' + a.evidence.map(e => `[${e.kind}](${e.path})`).join(', '));
    if (a.requestOverride) lines.push('', 'Deliberate request override:', '', '```json', JSON.stringify(a.requestOverride, null, 2), '```');
    if (a.recovery) lines.push('', md(a.recovery));
    if (a.prices) lines.push('', 'Price observations and comparison context:', '', '```json', JSON.stringify(a.prices, null, 2), '```');
    if (a.seo) lines.push('', 'SEO observations and explicit policy checks:', '', '```json', JSON.stringify(a.seo, null, 2), '```');
    for (const limitation of a.limitations ?? []) lines.push('', md(limitation));
  }
  fs.writeFileSync(path.join(run.dir, 'report.md'), lines.join('\n') + '\n');
  if (run.suite === 'mse') {
    const exp = !!run.requestedExperiment;
    const header = LEGACY.replace(',pass,', exp ? ',exp_side,pass,' : ',pass,') + ',journey_status,audit_status,attempt_id\n';
    const rows = run.cases.flatMap(c => c.attempts.map(a => {
      const has = k => a.checks.some(x => x.id === k && x.status === 'PASS');
      const vals = [c.input.activityId, c.input.offerId, c.input.cityId, c.input.label];
      if (exp) vals.push(a.expSide);
      vals.push(verdict(a.checks, required('mse')) === 'PASS' && a.auditStatus === 'PASS', has('entry'), has('search-card'), has('highlight'), a.cardClicked ?? false, a.detailLoaded ?? false, has('first-landing') ? 1 : 0, has('first-landing'), a.searchUrl ?? '', a.finalUrl ?? '', a.error ?? '', verdict(a.checks, required('mse')), a.auditStatus, a.id);
      return vals.map(csvCell).join(',');
    }));
    fs.writeFileSync(path.join(run.dir, 'mse-results.csv'), header + rows.join('\n') + '\n');
  }
  return run.status;
}
module.exports = { now, assert, flags, id, safeUrl, publicUrl, clean, html, md, csvCell, csvParse, normalize, loadCases, minor, compare, required, verdict, createRun, writeRun, LEGACY };
