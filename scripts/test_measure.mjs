/** Console capture for the shared GA4 helper. Uses the existing gtag function only. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const analytics = readFileSync(new URL('../static/site-analytics.js', import.meta.url), 'utf8');
const measure = readFileSync(new URL('../assets/measure.js', import.meta.url), 'utf8');
const site = readFileSync(new URL('../assets/site.js', import.meta.url), 'utf8');
assert.doesNotMatch(measure, /googletagmanager|gtag\/js|document\.cookie/i);
assert.match(site, /agentSwipeMeasure\?\.search\(term, count\)/);
assert.match(site, /agentSwipeMeasure\?\.filterUsed\('access'/);
assert.match(site, /agentSwipeMeasure\?\.filterUsed\('section'/);
assert.match(site, /agentSwipeMeasure\?\.filterUsed\('sort'/);
assert.match(site, /agentSwipeMeasure\?\.filterUsed\('collection'/);
assert.match(site, /agentSwipeMeasure\?\.filterUsed\('saved'/);
assert.match(site, /agentSwipeMeasure\?\.snippetCopy\(/);
assert.match(site, /formName === 'suggest-resource'\) globalThis\.agentSwipeMeasure\?\.submitResource\(\)/);
assert.match(site, /formName === 'sponsorship'\) globalThis\.agentSwipeMeasure\?\.sponsorInquiry\(\)/);
assert.match(site, /track\('generate_lead',\{form_id:form\.getAttribute\('name'\) \|\| 'directory_contact'\}\)/);

function boot(href) {
  const listeners = {};
  const scripts = [];
  function remember(name, handler) {
    listeners[name] = listeners[name] || [];
    listeners[name].push(handler);
  }
  const document = {
    referrer: '',
    cookie: '',
    documentElement: {scrollHeight: 2000},
    createElement: () => ({setAttribute() {}, append() {}}),
    getElementById: id => id === 'resource-metadata' ? {textContent: '{}'} : null,
    head: {append(node) { if (node.src) scripts.push(node.src); }},
    body: {append() {}},
    addEventListener: remember,
  };
  const location = new URL(href);
  const window = {addEventListener() {}};
  const context = {window, document, location, navigator: {globalPrivacyControl: false}, localStorage: {getItem: () => 'granted', setItem() {}}, URL, innerHeight: 900, scrollY: 0, WeakSet, Date};
  vm.runInNewContext(analytics, context);
  vm.runInNewContext(measure, context);
  return {window, listeners, scripts, events: () => window.dataLayer.map(entry => Array.from(entry)).filter(entry => entry[0] === 'event')};
}

const page = boot('https://agentswipefile.com/collections/product-ui/');
assert.match(page.scripts[0], /G-BB0R42K5CP/);
const api = page.window.agentSwipeMeasure;
api.search('  email inspiration  ', 4);
api.search('private@example.com only', 0);
api.search('only@example.com', 2);
api.search('a'.repeat(140), 1);
api.filterUsed('access', 'mcp');
api.goalSelected('write an ad');
api.resourceOpen('mobbin', 'collection');
api.outboundClick('mobbin', 'mobbin.com', 'card', 'collection');
api.snippetCopy('mobbin');
api.submitResource();
api.sponsorInquiry();

const names = page.events().map(entry => entry[1]).filter(name => name !== 'page_view');
assert.equal(JSON.stringify(names), JSON.stringify(['search', 'zero_result_search', 'search', 'filter_used', 'goal_selected', 'resource_open', 'outbound_click', 'snippet_copy', 'submit_resource', 'sponsor_inquiry']));
const search = page.events().find(entry => entry[1] === 'search')[2];
assert.equal(search.search_term, 'email inspiration');
assert.equal(search.send_to, 'G-BB0R42K5CP');
const redacted = page.events().filter(entry => entry[1] === 'zero_result_search')[0][2];
assert.equal(redacted.search_term, 'only');
const capped = page.events().filter(entry => entry[1] === 'search')[1][2];
assert.equal(capped.search_term.length, 100);
assert.equal(page.events().find(entry => entry[1] === 'filter_used')[2].filter_name, 'access');
assert.equal(page.events().find(entry => entry[1] === 'filter_used')[2].value, 'mcp');
assert.equal(page.events().find(entry => entry[1] === 'goal_selected')[2].goal, 'write_an_ad');
assert.equal(page.events().find(entry => entry[1] === 'outbound_click')[2].link_domain, 'mobbin.com');
assert.equal(page.events().find(entry => entry[1] === 'submit_resource')[2].email, undefined);
for (const event of page.events()) assert.equal(JSON.stringify(event).includes('@'), false);

const anchor = (href, extra = {}) => ({
  href,
  dataset: extra.dataset || {},
  closest(selector) {
    if (selector === 'a[href]') return this;
    if (selector === '.resource-card' && extra.card) return {dataset: {resource: extra.card}};
    return null;
  },
});
page.listeners.click.at(-1)({target: {closest: selector => selector === 'a[href]' ? anchor('/resources/mobbin/') : null}});
page.listeners.click.at(-1)({target: {closest: selector => selector === 'a[href]' ? anchor('https://mobbin.com/browse?utm_source=agentswipefile&utm_content=mobbin', {card: 'mobbin'}) : null}});
const opened = page.events().filter(entry => entry[1] === 'resource_open').at(-1)[2];
assert.equal(opened.resource_id, 'mobbin');
assert.equal(opened.page, 'collection');
const outbound = page.events().filter(entry => entry[1] === 'outbound_click').at(-1)[2];
assert.equal(outbound.resource_id, 'mobbin');
assert.equal(outbound.link_domain, 'mobbin.com');
assert.equal(outbound.position, 'card');
assert.equal(outbound.page_type, 'collection');
const chooser = {value: 'landing-page', closest: () => chooser};
page.listeners.change.at(-1)({target: chooser});
assert.equal(page.events().filter(entry => entry[1] === 'goal_selected').at(-1)[2].goal, 'landing-page');

const capture = page.events()
  .filter(entry => entry[1] !== 'page_view')
  .map(entry => `gtag('event', '${entry[1]}', ${JSON.stringify(entry[2])})`)
  .join('\n');
console.log(capture);
console.log('GA4 helper events, search cap, email redaction, and click wiring passed.');
