'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { clean, html, publicUrl, now } = require('./support');
// Runs in the browser. Initial HTML is parsed inertly; it is never set as page content.
function collectDom({ initialHtml = null }) {
  const initial = initialHtml !== null;
  const doc = initial ? new DOMParser().parseFromString(initialHtml, 'text/html') : document;
  const all = (selector, scope = doc) => [...scope.querySelectorAll(selector)];
  const invisible = el => {
    for (let p = el; p; p = p.parentElement) {
      if (p.hidden || p.getAttribute('aria-hidden') === 'true' || /display\s*:\s*none|visibility\s*:\s*hidden/i.test(p.getAttribute('style') || '')) return true;
      if (!initial) { const s = getComputedStyle(p); if (s.display === 'none' || s.visibility === 'hidden') return true; }
    }
    return false;
  };
  const text = el => {
    if (!el || invisible(el)) return '';
    const clone = el.cloneNode(true);
    const orig = [el, ...all('*', el)], copies = [clone, ...all('*', clone)];
    orig.forEach((node, i) => { if (invisible(node) || node.matches('script,style,noscript,template,nav,header,footer,form,input,textarea,button,[role="navigation"],[data-testid*="review"],[data-element-name*="review"]')) copies[i].remove(); });
    return clone.textContent.replace(/\s+/g, ' ').trim();
  };
  const root = doc.querySelector('main,[role="main"],[data-prerender-name="activities-detail-page"],[data-testid="details-page"]');
  const meta = name => all(`meta[name="${name}"]`).map(x => x.content);
  const headings = root ? all('h1,h2,h3,h4,h5,h6', root).filter(x => !invisible(x)).map(x => ({ level: Number(x.tagName[1]), text: text(x) })) : [];
  const blocks = root ? all('p,li', root).filter(x => !invisible(x) && !x.closest('nav,header,footer,form,[data-testid*="review"],[data-element-name*="review"]')).map(text) : [];
  const sections = root ? all('section,[data-testid="activities-what-to-expect-container"],[data-testid="activities-additional-info-container"],[data-testid="activities-cancellation-container"],[data-testid="activities-introduction-summary-container"]', root).filter(x => !invisible(x)).map(x => ({ name: text(x.querySelector('h1,h2,h3,h4,h5,h6')) || x.id || x.getAttribute('data-testid') || 'unnamed', text: text(x) })) : [];
  return { documentUrl: location.href, capturedAt: new Date().toISOString(), lang: doc.documentElement.lang, contentScope: root?.getAttribute('data-testid') || root?.tagName || null, title: doc.title, description: meta('description'), robots: meta('robots'), canonical: all('link[rel="canonical"]').map(x => x.getAttribute('href')), hreflang: all('link[rel="alternate"][hreflang]').map(x => ({ locale: x.hreflang, url: x.getAttribute('href') })), headings, blocks, sections, text: text(root), jsonLdRaw: all('script[type="application/ld+json"]').map(x => x.textContent), visibility: initial ? 'HTML hidden attributes/inline styles only; external CSS and hydration unassessed' : 'rendered CSS visibility; public content only' };
}
function jsonLd(raw, index, documentUrl) {
  const result = { index, bytes: Buffer.byteLength(raw), sha256: crypto.createHash('sha256').update(raw).digest('hex'), parsed: false, nodes: [], contexts: [], checks: [] };
  let value;
  try { value = JSON.parse(raw); result.parsed = true; } catch { result.error = 'Invalid JSON syntax (raw script deliberately omitted)'; return result; }
  function visit(v, location = '$') {
    if (Array.isArray(v)) return v.forEach((x, i) => visit(x, `${location}[${i}]`));
    if (!v || typeof v !== 'object') return;
    if (v['@context']) result.contexts.push({ location, value: typeof v['@context'] === 'string' ? clean(v['@context']) : 'inline/array context observed; expansion unassessed' });
    if (v['@type'] || v['@id']) {
      const types = [].concat(v['@type'] ?? []);
      result.nodes.push({ location, types: types.map(clean), id: typeof v['@id'] === 'string' ? (() => { try { const u = new URL(v['@id'], documentUrl || 'https://www.agoda.com/'); return publicUrl(u.href) + clean(u.hash); } catch { return '[invalid ID]'; } })() : null, referenceOnly: Object.keys(v).length === 1 && !!v['@id'], assessed: types.includes('BreadcrumbList') ? 'Google breadcrumb required-field subset' : 'UNASSESSED type; syntax inventory only' });
      if (types.includes('BreadcrumbList')) {
        const items = v.itemListElement;
        const ok = Array.isArray(items) && items.length >= 2 && items.every((x, i) => x?.['@type'] === 'ListItem' && Number.isInteger(x.position) && x.position > 0 && typeof (x.name ?? x.item?.name) === 'string' && (x.name ?? x.item?.name).trim() && (i === items.length - 1 || typeof x.item === 'string' || typeof x.item?.['@id'] === 'string'));
        result.checks.push({ rule: 'breadcrumb-required-fields', status: ok ? 'PASS' : 'FAIL', location, source: 'https://developers.google.com/search/docs/appearance/structured-data/breadcrumb' });
      }
    }
    for (const [k, x] of Object.entries(v)) if (x && typeof x === 'object' && k !== '@context') visit(x, `${location}.${k}`);
  }
  visit(value);
  result.form = Array.isArray(value) ? 'array' : value && typeof value === 'object' ? (value['@graph'] ? '@graph' : 'object') : 'scalar';
  if (result.form === 'scalar') result.checks.push({ rule: 'JSON-LD-document-object-or-array', status: 'FAIL' });
  return result;
}
function analyze(snapshot, locale, policy = {}) {
  const result = { ...snapshot };
  result.jsonLd = snapshot.jsonLdRaw.map((raw, i) => jsonLd(raw, i, snapshot.documentUrl));
  result.documentUrl = publicUrl(snapshot.documentUrl); delete result.jsonLdRaw;
  result.text = clean(result.text); result.title = clean(result.title);
  result.headings = result.headings.map(h => ({ ...h, text: clean(h.text) }));
  result.blocks = result.blocks.map(clean); result.sections = result.sections.map(s => ({ name: clean(s.name), text: clean(s.text) }));
  const completeUrl = value => { try { return new URL(value, snapshot.documentUrl).href; } catch { return null; } };
  const canonicalUrls = snapshot.canonical.map(completeUrl);
  const resolve = value => { const url = completeUrl(value); return url ? publicUrl(url) : '[invalid URL]'; };
  result.canonical = result.canonical.map(resolve); result.hreflang = result.hreflang.map(h => ({ ...h, url: resolve(h.url) }));
  result.description = result.description.map(clean);
  const segmenter = new Intl.Segmenter(locale, { granularity: 'word' });
  const count = text => [...segmenter.segment(text)].filter(x => x.isWordLike).length;
  result.words = { count: count(result.text), algorithm: 'Intl.Segmenter/isWordLike', locale, node: process.version, icu: process.versions.icu };
  result.sections = result.sections.map(s => ({ ...s, words: count(s.text) }));
  const duplicates = result.blocks.filter((b, i, arr) => b && arr.indexOf(b) !== i);
  result.observations = { emptyMain: !result.text, h1Count: result.headings.filter(h => h.level === 1).length, emptyHeadings: result.headings.filter(h => !h.text), skippedHeadingLevels: result.headings.filter((h, i, a) => i > 0 && h.level > a[i - 1].level + 1), emptySections: result.sections.filter(s => !s.text).map(s => s.name), duplicateBlocks: [...new Set(duplicates)], placeholders: result.text.match(/lorem ipsum|\{\{[^}]+\}\}|coming soon|TODO|TBD/gi) || [] };
  result.policyChecks = [];
  const check = (rule, ok, expected, observed) => result.policyChecks.push({ rule, status: ok ? 'PASS' : 'FAIL', expected, observed });
  if (policy.minWords !== undefined) check('minWords', result.words.count >= policy.minWords, policy.minWords, result.words.count);
  for (const section of policy.expectedSections ?? []) check(`section:${section}`, result.sections.some(s => s.name === section && s.words > 0), section, result.sections.map(s => s.name));
  if (policy.canonical) {
    const expected = completeUrl(policy.canonical);
    check('canonical', canonicalUrls.length === 1 && canonicalUrls[0] !== null && canonicalUrls[0] === expected, resolve(policy.canonical), result.canonical);
    Object.assign(result.policyChecks.at(-1), { comparison: 'complete normalized URL before privacy redaction', expectedSha256: crypto.createHash('sha256').update(expected ?? '').digest('hex'), observedSha256: canonicalUrls.map(url => crypto.createHash('sha256').update(url ?? '').digest('hex')) });
  }
  if (policy.indexable !== undefined) {
    const noindex = result.robots.some(s => /(?:^|[,\s])(?:noindex|none)(?:$|[,\s])/i.test(s));
    check('indexability', !noindex === policy.indexable, policy.indexable, { noindex, robots: result.robots });
  }
  result.policyStatus = result.policyChecks.length ? result.policyChecks.some(c => c.status === 'FAIL') ? 'FAIL' : 'PASS' : 'UNASSESSED';
  result.structuredDataStatus = result.jsonLd.some(b => !b.parsed || b.checks.some(c => c.status === 'FAIL')) ? 'FAIL' : 'OBSERVED';
  return result;
}
function saveSnapshot(dir, prefix, snapshot) {
  const name = `${prefix}.html`;
  const markup = `<!doctype html><html lang="${html(snapshot.lang)}"><meta charset="utf-8"><title>${html(snapshot.title)}</title><body><main><h1>Sanitized content snapshot</h1><pre>${html(snapshot.text)}</pre>${snapshot.sections.map(s => `<section><h2>${html(s.name)}</h2><p>${html(s.text)}</p></section>`).join('')}</main></body></html>`;
  fs.writeFileSync(path.join(dir, name), markup);
  fs.writeFileSync(path.join(dir, `${prefix}.txt`), snapshot.text + '\n');
  return { kind: `${prefix}-sanitized-snapshot`, path: name };
}
async function audit(page, response, locale, policy, dir, prefix) {
  if (!response) throw new Error('No actual main navigation HTML response');
  if (!/text\/html/i.test(response.headers()['content-type'] ?? '')) throw new Error('Initial response is not HTML');
  const raw = await response.text();
  const initial = analyze(await page.evaluate(collectDom, { initialHtml: raw }), locale, policy?.initial ?? {});
  const rendered = analyze(await page.evaluate(collectDom, {}), locale, policy?.rendered ?? policy ?? {});
  const evidence = [saveSnapshot(dir, `${prefix}-initial`, initial), saveSnapshot(dir, `${prefix}-rendered`, rendered)];
  return { capturedAt: now(), initial, rendered, differences: { wordDelta: rendered.words.count - initial.words.count, titleChanged: initial.title !== rendered.title, contentChanged: initial.text !== rendered.text, jsonLdBlockDelta: rendered.jsonLd.length - initial.jsonLd.length }, policyStatus: [initial, rendered].some(s => s.policyStatus === 'FAIL') ? 'FAIL' : [initial, rendered].some(s => s.policyStatus === 'PASS') ? 'PASS' : 'UNASSESSED', syntaxStatus: [initial, rendered].some(s => s.structuredDataStatus === 'FAIL') ? 'FAIL' : 'OBSERVED', limitations: ['No universal word minimum. Unknown SEO policy remains unassessed.', 'JSON-LD inventory and breadcrumb field subset; no full schema, rich-result eligibility, ranking, robots.txt or HTTP-header certification.', 'Snapshots contain curated public main text/sections only; bootstrap scripts, forms, reviews, arbitrary attributes and raw JSON-LD are omitted.'], evidence };
}
module.exports = { collectDom, jsonLd, analyze, audit, saveSnapshot };
