'use strict';
const http = require('node:http');
// Synthetic application contract. No production requests, credentials, or purchase endpoint.
function client({ scenario, locale, suffix }) {
  let adults = 1, children = 0;
  function selected() {
    const u = new URL(location.href);
    u.searchParams.set('enrichedOfferId', '456'); u.searchParams.set('travelDate', '2026-12-01');
    u.searchParams.set('pax', `8_${adults},7_${children}`); history.replaceState({}, '', u);
  }
  function counter(kind, value) {
    return `<fieldset data-testid="${kind.toUpperCase()}-traveler-counter"><span>${kind}</span><button data-element-name="activities-${kind}-counter-minus">-</button><span role="status" id="${kind}">${value}</span><button data-element-name="activities-${kind}-counter-plus">+</button></fieldset>`;
  }
  fetch('/product.json?' + suffix).then(r => r.json()).then(() => {
    document.title = 'Rendered Tour';
    document.querySelector('section').insertAdjacentHTML('beforeend', '<p>' + (locale === 'th-TH' ? 'เที่ยวกรุงเทพกับครอบครัวและเพื่อน สนุกกับสถานที่ท่องเที่ยว' : 'Rendered words add useful activity information.') + '</p>');
    document.getElementById('offers').innerHTML = `<div data-testid="activities-available-option-card"><h3>Fixture Package</h3><button data-testid="activities-available-option-card-choose-button">Choose</button><div id="expanded" data-testid="booking-options" ${scenario === 'collapsed' ? 'hidden' : ''}><div data-testid="activities-popover-calendar"><span>${locale === 'th-TH' ? 'ธันวาคม' : 'December'}2026</span><table><tbody><tr><td role="gridcell"><button aria-label="${locale === 'th-TH' ? 'วันที่ 1 ธันวาคม ราคา 10 USD' : 'Date December 1, price 10 USD'}">1</button></td></tr></tbody></table></div>${counter('adult', adults)}${counter('child', children)}<div data-testid="booking-options-price-container">Total including taxes <span data-testid="activities-final-price">USD 10.00</span></div><button data-testid="${scenario === 'missing-selector' ? 'unknown-book' : 'activities-booking-options-book-button'}" id="book">Next step</button></div></div>`;
    document.querySelector('[data-testid="activities-available-option-card-choose-button"]').onclick = () => { document.getElementById('expanded').hidden = false; selected(); };
    const day = document.querySelector('[data-testid="activities-popover-calendar"] button');
    day.onclick = () => { day.parentElement.setAttribute('aria-selected', 'true'); selected(); };
    for (const kind of ['adult', 'child']) for (const sign of ['plus', 'minus']) {
      document.querySelector(`[data-element-name="activities-${kind}-counter-${sign}"]`).onclick = () => {
        const delta = sign === 'plus' ? 1 : -1;
        if (kind === 'adult') adults += delta; else children += delta;
        document.getElementById(kind).textContent = kind === 'adult' ? adults : children; selected();
      };
    }
    document.getElementById('book').onclick = () => { location.href = `/booking?${suffix}&adults=${adults}&children=${children}&travelDate=2026-12-01`; };
    if (scenario === 'offer-title-delay') { const h = document.querySelector('[data-testid="activities-available-option-card"] h3'); h.textContent = 'Loading package'; setTimeout(() => { h.textContent = 'Fixture Package'; }, 150); }
    if (scenario === 'offscreen') document.getElementById('offers').style.marginTop = '2000px';
    if (scenario !== 'collapsed') selected();
  });
}

async function fixtureServer() {
  const requests = [], requestUrls = [];
  const server = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://127.0.0.1'); requests.push(u.pathname); requestUrls.push(req.url);
    const scenario = u.searchParams.get('scenario') ?? 'ok';
    const locale = u.searchParams.get('locale') ?? 'en-US';
    const suffix = `scenario=${scenario}&locale=${locale}`;
    res.setHeader('content-type', 'text/html; charset=utf-8');
    const wrap = (body, extra = '') => `<!doctype html><html lang="${locale}"><head><title>Initial Tour</title><meta name="description" content="Public tour description"><meta name="robots" content="noindex"><link rel="canonical" href="/static/tour"><link rel="alternate" hreflang="th-TH" href="/static/tour?locale=th-TH">${extra}</head><body><nav>Navigation excluded</nav>${body}<footer>Footer excluded</footer></body></html>`;
    if (u.pathname === '/home') return res.end(wrap(`<div data-element-name="activities-landing-text-input" data-testid="activities-landing-text-input"><input></div><button data-element-name="activities-landing-search-button" onclick="location.href='/search?${suffix}'">Search</button>`));
    if (u.pathname === '/search') return res.end(wrap(`<main data-testid="activities-search-page"><a data-element-name="activities-card-content" data-activity-id="123" href="/detail?${suffix}&enrichedOfferId=456" ${scenario === 'popup' ? 'target="_blank"' : ''}><div data-testid="activities-card-wrapper" class="${scenario === 'no-highlight' ? '' : 'border-product-primary-strong'}"><h3 data-element-name="activities-card-title">Fixture Tour</h3><div data-testid="activities-price"><span data-testid="activities-price-prefix">From</span><span data-testid="activities-final-price">USD 10.00</span></div></div></a></main><script>fetch('/search-product.json')</script>`));
    if (u.pathname === '/search-product.json') { res.setHeader('content-type', 'application/json'); return res.end(JSON.stringify({ activityId: 123, title: 'Fixture Tour' })); }
    if (u.pathname === '/product.json') {
      res.setHeader('content-type', 'application/json');
      return res.end(JSON.stringify({ detail: { activityId: scenario === 'wrong-activity' ? 999 : 123, title: 'Fixture Tour', offerGroupDetails: [{ offerGroupDetailsReference: 'group', offerGroupTitle: 'Fixture Package' }] }, offers: [{ activityId: 123, offerId: scenario === 'wrong-offer' ? 999 : 456, offerGroupDetailRef: 'group' }, ...(scenario === 'shared-title' ? [{ activityId: 123, offerId: 457, offerGroupDetailRef: 'group', date: '2026-12-02', variant: 'other' }] : [])] }));
    }
    if (u.pathname === '/detail' || u.pathname === '/static/tour') {
      const hidden = scenario === 'hidden-main' ? 'hidden' : '';
      const jsonLd = `<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Product","@id":"#product","name":"Fixture Tour","offers":{"@id":"#offer"}},{"@type":"Offer","@id":"#offer"}]}</script><script type="application/ld+json">[{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://www.agoda.com/"},{"@type":"ListItem","position":2,"name":"Tour"}]}]</script>${scenario === 'bad-jsonld' ? '<script type="application/ld+json">{bad</script>' : ''}`;
      const extra = `${jsonLd}<script>window.secretBootstrap={token:'NEVER_EXPORT_TOKEN',email:'secret@example.com'};</script>`;
      return res.end(wrap(`<main data-testid="details-page" ${hidden}><h1 data-testid="details-title">Fixture Tour</h1><section data-testid="activities-introduction-summary-container"><h2>Highlights</h2><p>Initial public content.</p><p hidden>HIDDEN_PRIVATE_TEXT</p><p style="display:none">CSS_HIDDEN_TEXT</p></section><div id="offers"></div></main><script>(${client.toString()})(${JSON.stringify({ scenario, locale, suffix })});</script>`, extra));
    }
    if (u.pathname === '/booking') {
      if (scenario === 'booking-http') { res.statusCode = 503; return res.end(wrap('<main>Temporarily unavailable</main>')); }
      if (scenario.startsWith('booking-modern')) {
        const adult = Number(u.searchParams.get('adults')) + (scenario === 'booking-modern-wrong-pax' ? 1 : 0);
        const child = Number(u.searchParams.get('children'));
        const date = scenario === 'booking-modern-wrong-date' ? 'Wed, 2 Dec' : locale === 'th-TH' ? 'อ. ที่ 1 ธ.ค.' : 'Tue, 1 Dec';
        const row = (quantity, label) => `<div data-testid="product-message-grid-row"><span data-testid="product-message-leading">${quantity}</span>×<span data-testid="product-message-cell">${label}</span></div>`;
        return res.end(wrap(`<div data-component="BookingPageHeader">Booking</div><span data-element-name="activity-title">Fixture Tour</span><div data-testid="product-detail-card"><div>${date}</div><p data-testid="product-detail-card-title">Fixture Package</p><div data-testid="product-description">${row(adult, locale === 'th-TH' ? 'ผู้ใหญ่' : 'Adult')}${child ? row(child, locale === 'th-TH' ? 'เด็ก' : 'Child') : ''}</div></div><div data-element-name="price-summary">Total with taxes &amp; fees<div data-testid="FinalPriceComponent">Total due<br>USD 10.00</div></div><input name="email"><button data-element-name="BookingDetail-submit-button">Submit</button>`));
      }
      const amount = scenario === 'price-mismatch' ? '11.00' : '10.00';
      const currency = scenario === 'price-ambiguous' ? '$' : 'USD';
      return res.end(wrap(`<div data-component="BookingPageHeader">Booking form</div><main id="booking-fields" ${scenario === 'booking-delay' ? 'hidden' : ''}><h1 data-element-name="activity-title">${scenario === 'wrong-booking' ? 'Other Tour' : 'Fixture Tour'}</h1><h2 data-element-name="offer-title">Fixture Package</h2><p data-element-name="activity-date">2026-12-01</p><p data-element-name="activities-booking-details-noOfParticipants">${u.searchParams.get('adults')} adults, ${u.searchParams.get('children')} children</p><p>Total ${scenario === 'missing-tax' ? '' : 'including taxes'} <span data-element-name="detail-card-price">${currency} ${amount}</span></p><input name="email"><button data-element-name="BookingDetail-submit-button" onclick="fetch('/FORBIDDEN-submit')">Submit booking</button></main>${scenario === 'booking-delay' ? '<script>setTimeout(()=>document.getElementById("booking-fields").hidden=false,150)</script>' : ''}`));
    }
    res.statusCode = 404; res.end('Not found');
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  return { origin: `http://127.0.0.1:${server.address().port}`, requests, requestUrls, close: () => new Promise(resolve => server.close(resolve)) };
}
module.exports = { fixtureServer };
