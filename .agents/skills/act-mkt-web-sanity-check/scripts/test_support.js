'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const S = require('./support');
const J = require('./journey');
const SEO = require('./seo');
const base = { activityId: 123, offerId: 456, cityId: 789, query: 'Bangkok' };
const tmp = () => fs.mkdtempSync(path.join(process.env.TEST_TMPDIR ?? os.tmpdir(), 'sanity-unit-'));
test('case boundaries reject missing IDs, unknown secrets, unsafe URLs; legacy JSON/CSV canonicalize', () => {
  assert.throws(() => S.normalize({ offerId: 1 }, 'mse'), /activityId/);
  assert.throws(() => S.normalize({ ...base, password: 'hidden' }, 'mse'), /Unknown/);
  assert.throws(() => S.normalize({ ...base, url: 'https://example.com/' }, 'mse'), /Only HTTPS/);
  assert.throws(() => S.safeUrl('https://u:p@www.agoda.com/'), /credentials/);
  assert.throws(() => S.safeUrl('https://www.agoda.com/?token=secret'), /Sensitive/);
  assert.throws(() => S.normalize({ ...base, date: '2026-02-30' }, 'mse'), /date/);
  assert.equal(S.loadCases({ json: JSON.stringify(base) }, 'mse')[0].offerId, '456');
  const dir = tmp();
  try {
    const file = path.join(dir, 'legacy.csv'); fs.writeFileSync(file, 'activity_id,offer_id,city_id,cid,label\n123,456,789,1945279,"with, comma"\n');
    assert.equal(S.loadCases({ file }, 'mse')[0].label, 'with, comma');
    assert.equal(S.loadCases({ file }, 'mse')[0].cid, '1945279');
  } finally { fs.rmSync(dir, { recursive: true }); }
});
test('external quotes accept Google/TikTok provenance, normalize context and reject incomplete context', () => {
  const expectedPrice = { amount: '10.00', currency: 'USD', activityId: 123, offerId: 456, date: '2026-12-01', travellers: { adults: 1, children: 0 }, basis: 'total', taxes: 'included', source: 'https://www.tiktok.com/t/Z-fixture', capturedAt: '2026-11-10T00:00:00Z' };
  const c = S.normalize({ ...base, expectedPrice }, 'mse');
  assert.equal(c.expectedPrice.offerId, '456');
  assert.throws(() => S.normalize({ ...base, expectedPrice: { ...expectedPrice, travellers: { adults: -1, children: 0 } } }, 'mse'), /travellers/);
  assert.throws(() => S.normalize({ ...base, expectedPrice: { ...expectedPrice, password: 'secret' } }, 'mse'), /Unknown quote/);
});
test('currency parsing preserves zero and exact ISO precision without rounding', () => {
  assert.deepEqual(S.minor('USD 0.00', 'USD', 'en-US'), { minorUnits: 0, precision: 2 });
  assert.equal(S.minor('JPY 1,234', 'JPY', 'en-US').minorUnits, 1234);
  assert.equal(S.minor('KWD 1.234', 'KWD', 'en-US').minorUnits, 1234);
  assert.equal(S.minor('1.234,56 EUR', 'EUR', 'de-DE').minorUnits, 123456);
  assert.equal(S.minor('1\u202f234,56 EUR', 'EUR', 'fr-FR').minorUnits, 123456);
  for (const raw of ['1.234 USD', 'from USD 1.00', 'USD 1-2', '12,34 USD', '-1 USD']) assert.throws(() => S.minor(raw, 'USD', 'en-US'), raw);
  assert.throws(() => S.minor('JPY 1.00', 'JPY', 'en-US'), /precision/);
});
test('price comparability never fills missing context; mismatch is exact minor units', () => {
  const p = { minorUnits: 1000, currency: 'USD', activityId: '123', offerId: '456', date: '2026-12-01', travellers: { adults: 1, children: 0 }, basis: 'total', taxes: 'included' };
  assert.equal(S.compare(p, { ...p }).status, 'PASS');
  assert.equal(S.compare(p, { ...p, minorUnits: 1001 }).status, 'FAIL');
  assert.equal(S.compare(p, { ...p, minorUnits: 1001 }, 1).status, 'PASS');
  for (const other of [{ ...p, offerId: '457' }, { ...p, basis: 'from' }, { ...p, taxes: null }, { ...p, currency: 'THB' }, { ...p, travellers: null }, { ...p, minorUnits: null }]) assert.equal(S.compare(p, other).status, 'BLOCKED');
});
test('leaf identity rejects response group/title ambiguity even with requested offer present', () => {
  const data = { offers: [{ activityId: 123, offerId: 456, offerGroupDetailRef: 'a' }], offerGroupDetails: [{ offerGroupDetailsReference: 'a', offerGroupTitle: 'Exact package' }] };
  assert.equal(J.uniqueOffer([J.products(data, 'fixture')], '123', '456').title, 'Exact package');
  data.offers.push({ activityId: 123, offerId: 457, offerGroupDetailRef: 'a', date: '2026-12-02', variant: 'other' });
  assert.throws(() => J.uniqueOffer([J.products(data, 'fixture')], '123', '456'), /exact leaf/);
});
test('report verdict requires every case/check/evidence, preserves failure history, safe legacy CSV order', () => {
  const dir = tmp();
  try {
    const run = S.createRun('mse', [S.normalize(base, 'mse')], { output: dir });
    const file = 'screen.png'; fs.writeFileSync(path.join(run.dir, file), Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jB1kAAAAASUVORK5CYII=', 'base64'));
    const checks = S.required('mse').map(id => ({ id, status: 'PASS' }));
    run.cases[0].attempts.push({ id: 'first', checks: [{ id: 'highlight', status: 'FAIL' }], evidence: [{ kind: 'failure', path: file }], auditStatus: 'BLOCKED', error: 'wrong highlight' });
    run.cases[0].attempts.push({ id: 'second', checks, evidence: ['search','first-landing','selected','booking'].map(kind => ({ kind, path: file })), auditStatus: 'PASS' });
    assert.equal(S.writeRun(run), 'PASS'); assert.equal(run.historicalFailure, true);
    assert.equal(fs.readFileSync(path.join(run.dir, 'mse-results.csv'), 'utf8').split('\n')[0], S.LEGACY + ',journey_status,audit_status,attempt_id');
    run.cases[0].attempts[0].evidence[0].path = '../screen.png';
    assert.equal(S.writeRun(run), 'BLOCKED'); assert.equal(run.evidenceComplete, false);
    assert.equal(S.verdict(checks.slice(1), S.required('mse')), 'BLOCKED');
    assert.ok(S.csvCell('=HYPERLINK("x")').startsWith('"\'')); assert.equal(S.html('<script>'), '&lt;script&gt;');
    assert.ok(!S.clean('person@example.com token=abc').includes('person@example.com'));
  } finally { fs.rmSync(dir, { recursive: true }); }
});
test('SEO parses every block and graph reference, segments English/Thai, reports policy separately', () => {
  const graph = { '@context': 'https://schema.org', '@graph': [{ '@id': '#product', '@type': 'Product', name: 'Safe product', offers: { '@id': '#offer' } }, { '@id': '#offer', '@type': 'Offer' }] };
  const block = SEO.jsonLd(JSON.stringify(graph), 0, 'https://www.agoda.com/activities/detail/123');
  assert.equal(block.nodes.length, 3); assert.ok(block.nodes[0].id.endsWith('#product')); assert.equal(block.contexts.length, 1);
  const snapshot = { documentUrl: 'https://www.agoda.com/activities/detail/123', title: 'Tour', text: 'เที่ยวกรุงเทพกับครอบครัวและเพื่อน', jsonLdRaw: [JSON.stringify(graph), '{bad'], headings: [{ level: 1, text: 'Tour' }, { level: 3, text: '' }], sections: [{ name: 'Highlights', text: 'A useful tour' }], blocks: ['Repeat', 'Repeat'], canonical: ['https://www.agoda.com/activities/detail/123'], hreflang: [], robots: ['noindex'], description: [] };
  const result = SEO.analyze(snapshot, 'th-TH', { indexable: false });
  assert.ok(result.words.count > 1); assert.equal(result.policyStatus, 'PASS'); assert.equal(result.structuredDataStatus, 'FAIL'); assert.equal(result.jsonLd.length, 2); assert.deepEqual(result.observations.duplicateBlocks, ['Repeat']);
  assert.equal(SEO.analyze({ ...snapshot, text: 'One two three.', jsonLdRaw: [] }, 'en-US').words.count, 3);
  assert.equal(SEO.analyze(snapshot, 'en-US').policyStatus, 'UNASSESSED');
});
test('calendar year and localized booking date are independently readable; no assumed current year', () => {
  assert.equal(J.calendarDate('Date December 1, price 10 USD', 'en-US', 'December 2026'), '2026-12-01');
  assert.equal(J.calendarDate('Date December 1, price 10 USD', 'en-US', 'December'), null);
  assert.equal(J.calendarDate('Date 1 ธันวาคม, price 10 THB', 'th-TH', 'ธันวาคม 2569'), '2026-12-01');
  assert.equal(J.bookingDate('1 ธันวาคม 2569', '2026-12-01', 'th-TH'), '2026-12-01');
  assert.equal(J.bookingDate('2 ธันวาคม 2569', '2026-12-01', 'th-TH'), null);
  const b = SEO.jsonLd(JSON.stringify({ '@type': 'BreadcrumbList', itemListElement: [{ '@type': 'ListItem', position: 1, item: { '@id': 'https://www.agoda.com/', name: 'Home' } }, { '@type': 'ListItem', position: 2, name: 'Tour' }] }), 0);
  assert.equal(b.checks[0].status, 'PASS');
});
test('actual GraphQL sibling identity and grouped enriched leaves retain exact specifications', () => {
  const records = J.products({ data: { details: { result: { activity: { masterActivityId: 123, activityRepresentativeInfo: { activityId: 123 }, content: { activity: { title: 'Graph Tour' }, detail: { offerGroupDetails: [{ offerGroupDetailsReference: 'group', offerGroupTitle: 'Grouped package' }] } } } } }, availability: { result: { activity: { offerPricing: { offers: [{ activityId: 123, offerId: 456, offerGroupDetailRef: 'group', enrichedOfferOption: [{ offerId: 456, specification: [{ key: 'time', specification: '17:00' }] }, { offerId: 457, specification: [{ key: 'time', specification: '19:00' }] }] }] } } } } } }, 'observed-fixture-response');
  assert.equal(records.activities[0].title, 'Graph Tour');
  assert.equal(records.offers.length, 2);
  const leaf = J.uniqueOffer([records], '123', '456');
  assert.equal(leaf.requiresSpecificationProof, true); assert.equal(leaf.specifications[0].value, '17:00');
  const u = new URL(J.buildMSEUrl(S.normalize(base, 'mse'), { exp: 'ACTSO-1234' }, 'B'));
  assert.equal(u.hostname, 'hkg.agoda.com'); assert.equal(u.searchParams.get('expList'), 'ACTSO-1234=B');
  const supplied = { url: 'https://www.agoda.com/th-th/activities/search?cid=1945279&keep=original&expList=OLD=A' };
  assert.equal(J.buildMSEUrl(supplied, {}, null), supplied.url);
  const a = new URL(J.buildMSEUrl(supplied, { exp: 'ACTSO-1234' }, 'A'));
  const b = new URL(J.buildMSEUrl(supplied, { exp: 'ACTSO-1234' }, 'B'));
  assert.notEqual(a.href, b.href); assert.equal(a.pathname, '/th-th/activities/search'); assert.equal(a.searchParams.get('keep'), 'original');
  assert.equal(a.searchParams.get('expList'), 'ACTSO-1234=A'); assert.equal(b.searchParams.get('expList'), 'ACTSO-1234=B');
  assert.equal(supplied.url, 'https://www.agoda.com/th-th/activities/search?cid=1945279&keep=original&expList=OLD=A');
});
test('required experiment side cannot disappear behind a passing side and screenshots cannot be forged by filename', () => {
  const dir = tmp();
  try {
    const run = S.createRun('mse', [S.normalize(base, 'mse')], { output: dir, exp: 'ACTSO-1234' });
    fs.writeFileSync(path.join(run.dir, 'fake.png'), 'not an image');
    run.cases[0].attempts.push({ id: 'A', expSide: 'A', checks: S.required('mse').map(id => ({ id, status: 'PASS' })), evidence: ['search','first-landing','selected','booking'].map(kind => ({ kind, path: 'fake.png' })), auditStatus: 'PASS' });
    assert.equal(S.writeRun(run), 'BLOCKED'); assert.equal(run.evidenceComplete, false);
    run.cases[0].attempts.push({ id: 'B', expSide: 'B', checks: [{ id: 'highlight', status: 'FAIL' }], evidence: [], auditStatus: 'BLOCKED' });
    assert.equal(S.writeRun(run), 'FAIL');
    const rows = fs.readFileSync(path.join(run.dir, 'mse-results.csv'), 'utf8').split('\n');
    assert.ok(rows[2].includes('"false"')); // Historical failed side is never marked pass from latest case state.
  } finally { fs.rmSync(dir, { recursive: true }); }
});
test('Thai calendar accessibility labels retain date identity with localized prefixes and prices', () => {
  assert.equal(J.calendarDate('วันที่ 11 พฤศจิกายน ราคา 1,234 THB', 'th-TH', 'พฤศจิกายน 2569'), '2026-11-11');
  assert.equal(J.calendarDate('วันที่ 1 พฤศจิกายน ราคา 1,234 THB', 'th-TH', 'พฤศจิกายน 2569'), '2026-11-01');
});
test('legacy and deployed prefixed pax formats agree with observed category IDs and quantities', () => {
  assert.deepEqual(J.selectedPax('8_1,7_0'), { adults: 1, children: 0 });
  assert.deepEqual(J.selectedPax('adult_8_2,child_7_1'), { adults: 2, children: 1 });
  assert.deepEqual(J.selectedPax('adult_8_1'), { adults: 1, children: 0 });
  for (const raw of ['adult_7_1','child_8_1','adult_8_1,adult_8_2','person_9_1','undefined','8_-1']) assert.equal(J.selectedPax(raw), null, raw);
});
test('observed modern booking summary verifies short dates, omitted zero-child rows and only selected-spec suffix', () => {
  const url = 'https://www.agoda.com/packages/book?travelDate=2026-11-11';
  assert.equal(J.bookingDate('Wed, 11 Nov', '2026-11-11', 'en-US', url), '2026-11-11');
  assert.equal(J.bookingDate('พ., 11 พ.ย.', '2026-11-11', 'th-TH', url), '2026-11-11');
  assert.equal(J.bookingDate('พ. ที่ 11 พ.ย.', '2026-11-11', 'th-TH', url), '2026-11-11');
  assert.equal(J.bookingDate('Wed, 11 Nov', '2026-11-11', 'en-US'), null);
  assert.equal(J.bookingDate('Thu, 12 Nov', '2026-11-11', 'en-US', url), '2026-11-12');
  assert.deepEqual(J.bookingPaxRows([{ quantity: '1', label: 'Adult' }]), { adults: 1, children: 0 });
  assert.deepEqual(J.bookingPaxRows([{ quantity: '2', label: 'ผู้ใหญ่' }, { quantity: '1', label: 'เด็ก' }]), { adults: 2, children: 1 });
  assert.equal(J.bookingPaxRows([{ quantity: '1', label: 'Senior' }]), null);
  const spec = [{ key: 'Time Slot', value: '17:00-19:00' }];
  assert.equal(J.bookingOfferMatches('Buffet', 'Buffet (17:00-19:00)', spec, ['Time Slot17:00-19:00']), true);
  assert.equal(J.bookingOfferMatches('Buffet', 'Buffet (17:00-19:00)', spec, ['Time Slot19:15-21:15']), false);
});
test('tax exclusions cannot compare as tax-inclusive prices in English or Thai', () => {
  for (const text of ['Total not including taxes','Total excluding taxes','Total not inclusive of taxes','ราคารวม ไม่รวมภาษี']) assert.equal(J.contextText(text).taxes, 'excluded', text);
  for (const text of ['Total including taxes','Total with taxes & fees','ราคารวม รวมภาษี']) assert.equal(J.contextText(text).taxes, 'included', text);
  const base = { activityId:'123', offerId:'456', date:'2026-12-01', travellers:{adults:1,children:0}, currency:'USD', basis:'total', minorUnits:1000 };
  assert.equal(S.compare({...base,taxes:'included'}, {...base,taxes:J.contextText('Total not including taxes').taxes}).status, 'BLOCKED');
});
test('equal booking group titles still require every exact selected specification', () => {
  const specs = [{key:'time',value:'17:00'}];
  assert.equal(J.bookingOfferMatches('Buffet','Buffet',specs,['time19:00']), false);
  assert.equal(J.bookingOfferMatches('Buffet','Buffet',specs,[]), false);
  assert.equal(J.bookingOfferMatches('Buffet','Buffet',specs,['time17:00-19:00']), false);
  assert.equal(J.bookingOfferMatches('Buffet','Buffet',specs,['time17:00']), true);
  assert.equal(J.bookingOfferMatches('Buffet','Buffet',[{key:'Package',value:'Standard'}],['PackageStandard Plus']), false);
  assert.equal(J.bookingOfferMatches('Buffet','Buffet',[...specs,{key:'Package',value:'Standard'}],['time17:00']), false);
  assert.equal(J.bookingOfferMatches('บุฟเฟ่ต์','บุฟเฟ่ต์',[{key:'ช่วงเวลา',value:'17.00 น. - 19.00 น.'}],['ช่วงเวลา17.00 น. - 19.00 น.']), true);
});
test('canonical assertions compare full normalized URL before redaction, including private query differences', () => {
  const base = 'https://www.agoda.com/activities/detail/123';
  const snapshot = {documentUrl:base,title:'Tour',text:'Tour',headings:[],sections:[],blocks:[],robots:[],description:[],hreflang:[],jsonLdRaw:[],canonical:[base+'?unexpected=observed-canary']};
  const mismatched = SEO.analyze(snapshot,'en-US',{canonical:base});
  assert.equal(mismatched.policyStatus,'FAIL'); assert.equal(mismatched.policyChecks[0].status,'FAIL');
  assert.equal(JSON.stringify(mismatched).includes('observed-canary'),false);
  assert.notEqual(mismatched.policyChecks[0].expectedSha256,mismatched.policyChecks[0].observedSha256[0]);
  const exact = SEO.analyze({...snapshot,canonical:[base+'?campaign=expected-canary']},'en-US',{canonical:base+'?campaign=expected-canary'});
  assert.equal(exact.policyStatus,'PASS'); assert.equal(JSON.stringify(exact).includes('expected-canary'),false);
  assert.equal(SEO.analyze({...snapshot,canonical:['/activities/detail/123']},'en-US',{canonical:base}).policyStatus,'PASS');
  const dir=tmp();
  try {
    const c=S.normalize({activityId:123,offerId:456,url:base,seoPolicy:{canonical:base+'?campaign=expected-canary'}},'seo');
    const run=S.createRun('seo',[c],{output:dir});S.writeRun(run);
    assert.equal(fs.readFileSync(path.join(run.dir,'run.json'),'utf8').includes('expected-canary'),false);
  } finally { fs.rmSync(dir,{recursive:true}); }
});
