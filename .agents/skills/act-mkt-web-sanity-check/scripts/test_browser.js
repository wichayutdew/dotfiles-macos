'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawn } = require('node:child_process');
const { chromium } = require('playwright'); // Missing dependency/browser is a hard failure, including CI.
const { fixtureServer } = require('./fixture-server');
const S = require('./support');
const J = require('./journey');
const SEO = require('./seo');
let server, browser, root;
test.before(async () => {
  root = fs.mkdtempSync(path.join(process.env.TEST_TMPDIR ?? os.tmpdir(), 'sanity-browser-'));
  server = await fixtureServer(); browser = await chromium.launch({ headless: true });
});
test.after(async () => { if (browser) await browser.close(); if (server) await server.close(); if (root) fs.rmSync(root, { recursive: true }); });
const input = (suite, scenario = 'ok', locale = 'en-US') => S.normalize({ activityId: '123', offerId: '456', cityId: '789', query: 'Fixture Bangkok', homeUrl: `${server.origin}/home?scenario=${scenario}&locale=${locale}`, url: `${server.origin}/${suite === 'seo' ? 'static/tour' : 'search'}?scenario=${scenario}&locale=${locale}`, locale, date: '2026-12-01', travellers: { adults: 2, children: 1 }, seoPolicy: { rendered: { indexable: false, minWords: 5, expectedSections: ['Highlights'] } } }, suite, { local: true });
async function run(suite, scenario, locale) {
  const c = input(suite, scenario, locale);
  const r = S.createRun(suite, [c], { output: root });
  const a = { id: 'fixture-1', startedAt: S.now(), checks: [], evidence: [], limitations: [] };
  r.cases[0].attempts.push(a);
  await J.journey(browser, suite, c, { 'local-fixture': true, timeout: 1200 }, r, a);
  S.writeRun(r);
  return { r, a };
}
test('real home UI search, same-tab and popup detail/offer/date/travellers/booking transitions', async () => {
  for (const scenario of ['ok', 'popup', 'collapsed', 'booking-delay', 'booking-modern', 'offer-title-delay']) {
    const { r, a } = await run('web', scenario);
    assert.equal(r.journeyStatus, 'PASS', JSON.stringify(a.checks));
    assert.equal(a.selection.travellers.adults, 2); assert.equal(a.selection.travellers.children, 1);
    assert.ok(a.evidence.some(e => e.kind === 'booking'));
    assert.ok(server.requests.includes('/home') && server.requests.includes('/search') && server.requests.includes('/detail') && server.requests.includes('/booking'));
  }
  assert.ok(!server.requests.includes('/FORBIDDEN-submit'));
});
test('negative identity/offer/group title/selector/booking boundaries never pass and preserve failure screenshot', async () => {
  for (const scenario of ['wrong-activity', 'wrong-offer', 'shared-title', 'missing-selector', 'wrong-booking']) {
    const { r, a } = await run('web', scenario);
    assert.notEqual(r.journeyStatus, 'PASS', scenario); assert.ok(a.error, scenario);
    assert.ok(a.evidence.some(e => e.kind === 'failure'), scenario);
  }
});
test('MSE requires first-landing exact expanded offer/highlight/viewport before interactions', async () => {
  const { r, a } = await run('mse', 'ok');
  assert.equal(r.journeyStatus, 'PASS', JSON.stringify(a.checks));
  assert.equal(r.auditStatus, 'BLOCKED');
  assert.match(a.prices.externalAccuracy.reason, /No external quote/);
  assert.equal(a.prices.search.offerId, null); assert.equal(a.prices.funnelConsistency[0].status, 'BLOCKED');
  assert.equal(a.prices.funnelConsistency[1].status, 'PASS');
  for (const scenario of ['no-highlight', 'collapsed', 'offscreen', 'wrong-offer', 'shared-title']) {
    const result = await run('mse', scenario);
    assert.notEqual(result.r.journeyStatus, 'PASS', scenario); assert.ok(result.a.evidence.some(e => e.kind === 'failure'));
    if (scenario === 'offscreen') { assert.ok(result.a.recovery); assert.ok(result.a.checks.some(c => c.id === 'booking-form' && c.status === 'PASS')); assert.ok(result.a.prices.booking); }
  }
});
test('real price mismatch fails while missing currency/tax context blocks audit', async () => {
  const mismatch = await run('mse', 'price-mismatch');
  assert.equal(mismatch.r.journeyStatus, 'PASS'); assert.equal(mismatch.r.auditStatus, 'FAIL');
  assert.equal(mismatch.a.prices.funnelConsistency[1].deltaMinor, 100);
  for (const scenario of ['price-ambiguous', 'missing-tax']) {
    const { r, a } = await run('mse', scenario);
    assert.equal(r.auditStatus, 'BLOCKED'); assert.equal(a.prices.funnelConsistency[1].status, 'BLOCKED');
  }
});
test('actual navigation initial/rendered SEO captures every JSON-LD block and English/Thai content without bootstrap/hidden/boilerplate', async () => {
  for (const locale of ['en-US', 'th-TH']) {
    const { r, a } = await run('seo', 'ok', locale);
    assert.equal(r.journeyStatus, 'PASS', JSON.stringify(a.checks)); assert.equal(r.auditStatus, 'PASS');
    assert.equal(a.seo.initial.title, 'Initial Tour'); assert.equal(a.seo.rendered.title, 'Rendered Tour');
    assert.ok(a.seo.differences.wordDelta > 0); assert.equal(a.seo.initial.jsonLd.length, 2);
    assert.ok(a.seo.rendered.jsonLd[0].nodes.some(n => n.id?.endsWith('#product')));
    for (const e of a.evidence.filter(e => e.path.endsWith('.html'))) {
      const text = fs.readFileSync(path.join(r.dir, e.path), 'utf8');
      for (const forbidden of ['NEVER_EXPORT_TOKEN','secret@example.com','HIDDEN_PRIVATE_TEXT','CSS_HIDDEN_TEXT','Navigation excluded','Footer excluded','<script']) assert.ok(!text.includes(forbidden), forbidden);
    }
  }
  const malformed = await run('seo', 'bad-jsonld');
  assert.equal(malformed.r.journeyStatus, 'PASS'); assert.equal(malformed.r.auditStatus, 'FAIL');
  assert.equal(malformed.a.seo.initial.jsonLd.length, 3); assert.equal(malformed.a.seo.initial.jsonLd[2].parsed, false);
});
test('hidden main root has empty text; missing policy stays unassessed', async () => {
  const page = await browser.newPage();
  try {
    await page.setContent('<main hidden>Never export hidden root text</main>');
    const snap = await page.evaluate(SEO.collectDom, {});
    assert.equal(snap.text, '');
    assert.equal(SEO.analyze(snap, 'en-US').policyStatus, 'UNASSESSED');
  } finally { await page.close(); }
});
function command(script, args, cwd, env) {
  return new Promise(resolve => {
    const child = spawn(process.execPath, [script, ...args], { cwd, env: { ...process.env, ...env } });
    let out = ''; child.stdout.on('data', b => { out += b; }); child.stderr.on('data', b => { out += b; });
    child.on('exit', code => resolve({ code, out }));
  });
}
test('each skill installs alone and runs real browser journey from unrelated cwd; reruns retain both bundles', async () => {
  const skillsRoot = path.resolve(__dirname, '../..');
  const unrelated = path.join(root, 'unrelated'); fs.mkdirSync(unrelated);
  for (const suite of ['web', 'mse', 'seo']) {
    const source = path.join(skillsRoot, `act-mkt-${suite}-sanity-check`);
    const installed = path.join(root, `installed-${suite}`); fs.cpSync(source, installed, { recursive: true });
    const output = path.join(root, `isolated-${suite}`);
    const args = [`--json=${JSON.stringify(input(suite))}`, `--output=${output}`, '--local-fixture', '--timeout=1500'];
    // Only Playwright dependency is shared. No repository or sibling modules are on NODE_PATH.
    const deps = path.dirname(path.dirname(require.resolve('playwright')));
    const result = await command(path.join(installed, 'check.js'), args, unrelated, { NODE_PATH: deps });
    assert.equal(result.code, suite === 'mse' ? 1 : 0, result.out);
    const dirs = fs.readdirSync(output);
    const report = JSON.parse(fs.readFileSync(path.join(output, dirs[0], 'run.json'), 'utf8'));
    assert.equal(report.journeyStatus, 'PASS', result.out); assert.equal(report.evidenceComplete, true);
    const again = await command(path.join(installed, 'check.js'), args, unrelated, { NODE_PATH: deps });
    assert.equal(again.code, result.code, again.out); assert.equal(fs.readdirSync(output).length, 2);
  }
});
test('active displayed currency corroborates symbols; conflicting/missing evidence cannot parse', async () => {
  const page = await browser.newPage();
  try {
    await page.setContent('<span data-selenium="currency-trigger-text">$</span><main>Total including taxes <span data-testid="activities-final-price">$ 10.00</span></main>');
    const c = input('mse');
    assert.equal((await J.price(page.locator('main'), 'offer', c)).currency, null);
    await page.evaluate(() => { window.bootstrapConfig = { currency: { code: 'USD', symbol: '$', displayCode: 'USD' } }; });
    const p = await J.price(page.locator('main'), 'offer', c);
    assert.equal(p.currency, 'USD'); assert.equal(p.minorUnits, 1000);
    await page.locator('[data-testid="activities-final-price"]').evaluate(el => { el.textContent = 'THB 10.00'; });
    assert.ok((await J.price(page.locator('main'), 'offer', c)).parseError);
  } finally { await page.close(); }
});
test('grouped leaf specification needs selected DOM state even when selected URL claims requested ID', async () => {
  const page = await browser.newPage();
  try {
    await page.setContent('<div data-testid="activities-available-option-card"><button data-testid="activities-available-option-card-time" aria-pressed="false">17:00</button><button data-testid="activities-available-option-card-time" aria-pressed="true">19:00</button></div>');
    const offer = { specifications: [{ key: 'time', value: '17:00' }], requiresSpecificationProof: true };
    await assert.rejects(J.specifications(page.locator('div'), offer, 'en-US', false), /not independently selected/);
    await page.locator('button').first().evaluate(el => { el.setAttribute('aria-pressed', 'true'); });
    assert.equal((await J.specifications(page.locator('div'), offer, 'en-US', false))[0].selected, true);
  } finally { await page.close(); }
});
test('legacy MSE discovery stays search-only, workers/experiment produce distinct attempts without resume', async () => {
  const skillsRoot = path.resolve(__dirname, '../..');
  const output = path.join(root, 'discovery-output');
  const before = server.requests.filter(x => x === '/booking').length;
  const result = await command(path.join(skillsRoot, 'act-mkt-mse-sanity-check/check.js'), [`--json=${JSON.stringify([input('mse'), input('mse')])}`, '--discover', '--workers=2', '--exp=ACTSO-1234', `--screenshot-dir=${output}`, '--local-fixture'], root);
  assert.equal(result.code, 1, result.out);
  const runDir = path.join(output, fs.readdirSync(output)[0]);
  const report = JSON.parse(fs.readFileSync(path.join(runDir, 'run.json'), 'utf8'));
  assert.equal(report.cases.length, 2); assert.ok(report.cases.every(c => c.attempts.length === 2));
  assert.ok(report.cases.every(c => c.attempts.every(a => a.discovery && !a.cardClicked)));
  assert.equal(server.requests.filter(x => x === '/booking').length, before);
  const csv = fs.readFileSync(path.join(runDir, 'mse-results.csv'), 'utf8');
  assert.ok(csv.startsWith('activity_id,offer_id,city_id,label,exp_side,pass,'));
});
test('selected specification proof waits for actual delayed React-style state update', async () => {
  const page = await browser.newPage();
  try {
    await page.setContent('<main><button data-testid="activities-available-option-card-time" aria-pressed="false" onclick="setTimeout(()=>this.setAttribute(\'aria-pressed\',\'true\'),100)">17:00</button></main>');
    const proof = await J.specifications(page.locator('main'), { specifications: [{ key: 'time', value: '17:00' }], requiresSpecificationProof: true }, 'en-US', true);
    assert.equal(proof[0].selected, true);
  } finally { await page.close(); }
});
test('observed modern final-price component captures raw total/currency/tax without currency picker', async () => {
  const page = await browser.newPage();
  try {
    await page.setContent('<div data-element-name="price-summary">Total with taxes &amp; fees<div data-testid="FinalPriceComponent">Total due<br>₫663,778</div></div>');
    const c = input('mse');
    const p = await J.price(page.locator('[data-element-name="price-summary"]'), 'booking', c);
    assert.equal(p.raw, '₫663,778'); assert.equal(p.currency, null); assert.ok(p.parseError);  assert.equal(p.taxes, 'included'); assert.equal(p.basis, 'total');
  } finally { await page.close(); }
});
test('modern English/Thai booking summaries verify actual counts/date; wrong counts/date cannot pass', async () => {
  for (const locale of ['en-US','th-TH']) {
    const { r, a } = await run('seo', 'booking-modern', locale);
    assert.equal(r.journeyStatus, 'PASS', JSON.stringify(a.checks));
    assert.deepEqual(a.bookingObservation.parsedTravellers, { adults: 2, children: 1 });
    assert.match(a.bookingObservation.dateYearEvidence, /year absent/);
  }
  for (const scenario of ['booking-modern-wrong-pax','booking-modern-wrong-date']) {
    const { r } = await run('web', scenario);
    assert.equal(r.journeyStatus, 'FAIL', scenario);
  }
});
test('exact-offer price capture waits for hydration and retains every ambiguous raw candidate', async () => {
  const page = await browser.newPage();
  try {
    await page.setContent('<main>Total including taxes<script>setTimeout(()=>document.querySelector("main").insertAdjacentHTML("beforeend",\'<span data-testid="activities-final-price">USD 10.00</span>\'),100)</script></main>');
    const hydrated = await J.price(page.locator('main'), 'offer', input('mse'));
    assert.equal(hydrated.minorUnits, 1000); assert.deepEqual(hydrated.rawCandidates, ['USD 10.00']);
    await page.locator('main').evaluate(el => el.insertAdjacentHTML('beforeend', '<span data-testid="activities-final-price">USD 11.00</span>'));
    const ambiguous = await J.price(page.locator('main'), 'offer', input('mse'));
    assert.deepEqual(ambiguous.rawCandidates, ['USD 10.00','USD 11.00']); assert.equal(ambiguous.minorUnits, undefined);
  } finally { await page.close(); }
});
test('non-time specification and group labels are exact rather than substring matches', async () => {
  const page = await browser.newPage();
  try {
    const spec = {specifications:[{key:'Package',value:'Standard'}],requiresSpecificationProof:true};
    await page.setContent('<main><fieldset data-testid="activities-offer-option-group"><legend>Package</legend><button data-testid="activities-offer-option-chip" aria-pressed="true">Standard Plus</button></fieldset></main>');
    await assert.rejects(J.specifications(page.locator('main'),spec,'en-US',false),/missing\/ambiguous/);
    await page.locator('button').evaluate(el=>{el.textContent=' Standard ';});
    assert.equal((await J.specifications(page.locator('main'),spec,'en-US',false))[0].selected,true);
    await page.locator('legend').evaluate(el=>{el.textContent='Package ( Pick 1 )';});
    assert.equal((await J.specifications(page.locator('main'),spec,'en-US',false))[0].selected,true);
    await page.locator('legend').evaluate(el=>{el.textContent='Package Upgrade';});
    await assert.rejects(J.specifications(page.locator('main'),spec,'en-US',false),/missing\/ambiguous/);
    await page.locator('legend').evaluate(el=>{el.textContent='ช่วงเวลา ( เลือก 1 รายการ )';});
    await page.locator('button').evaluate(el=>{el.textContent='17.00 น. - 19.00 น.';});
    assert.equal((await J.specifications(page.locator('main'),{specifications:[{key:'ช่วงเวลา',value:'17.00 น. - 19.00 น.'}]},'th-TH',false))[0].selected,true);
  } finally { await page.close(); }
});
test('booking selected leaf proof reads actual summary specification even with an equal group title', async () => {
  const page = await browser.newPage();
  try {
    await page.setContent('<main><p data-testid="product-detail-card-title">Buffet</p><div data-testid="product-description">Time Slot19:00</div></main>');
    const title = await page.locator('[data-testid="product-detail-card-title"]').innerText();
    const expected=[{key:'Time Slot',value:'17:00'}];
    assert.equal(J.bookingOfferMatches(title,'Buffet',expected,await page.locator('[data-testid="product-description"]').allTextContents()),false);
    await page.locator('[data-testid="product-description"]').evaluate(el=>{el.textContent='Time Slot17:00';});
    assert.equal(J.bookingOfferMatches(title,'Buffet',expected,await page.locator('[data-testid="product-description"]').allTextContents()),true);
  } finally { await page.close(); }
});
test('supplied MSE URL experiment sends distinct actual A/B navigation requests and records overrides', async () => {
  const original=input('mse').url+'&keep=original&expUser=old&expList=OLD=A';
  const c={...input('mse'),url:original};
  const output=path.join(root,'supplied-experiment');const before=server.requestUrls.length;
  const result=await command(path.resolve(__dirname,'../check.js').replace('act-mkt-web-sanity-check','act-mkt-mse-sanity-check'),[`--json=${JSON.stringify(c)}`,'--discover','--exp=ACTSO-1234','--exp-user=B',`--output=${output}`,'--local-fixture'],root);
  assert.equal(result.code,1,result.out);
  const requests=server.requestUrls.slice(before).map(url=>new URL(url,server.origin)).filter(u=>u.pathname==='/search');
  assert.equal(requests.length,2);assert.deepEqual(requests.map(u=>u.searchParams.get('expList')).sort(),['ACTSO-1234=A','ACTSO-1234=B']);
  assert.ok(requests.every(u=>u.searchParams.get('expUser')==='B'&&u.searchParams.get('keep')==='original'&&u.searchParams.get('locale')==='en-US'));
  const dir=path.join(output,fs.readdirSync(output)[0]);const report=JSON.parse(fs.readFileSync(path.join(dir,'run.json'),'utf8'));
  assert.equal(report.cases[0].input.url,original);assert.ok(report.cases[0].attempts.every(a=>a.requestOverride?.changedQuery.expUser.before==='old'&&a.requestOverride.effective==='unverified'&&!a.cardClicked));
  assert.match(fs.readFileSync(path.join(dir,'report.md'),'utf8'),/Deliberate request override/);
});
