/** Cookieless pageview and outbound-click aggregates. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createPageviewHandler} from '../netlify/pageviews.mjs';
import {handleClick} from '../netlify/functions/traffic-click.mjs';
import {handleTrafficStats} from '../netlify/functions/traffic-stats.mjs';
import {aggregateTraffic, cleanDomain, cleanSlug, emptyTraffic, loggedPagePath, recordClick, recordPage, referrerDomain, slugFromHost} from '../netlify/traffic-measure.mjs';

const NOW = new Date('2026-12-11T15:00:00Z');

assert.equal(loggedPagePath('/'), '/');
assert.equal(loggedPagePath('/agents/'), '/agents');
assert.equal(loggedPagePath('/resources/mobbin/'), '/resources/mobbin');
assert.equal(loggedPagePath('/privacy/?email=a@b.com'), '/privacy');
assert.equal(loggedPagePath('/llms.txt'), null);
assert.equal(loggedPagePath('/api/stats/traffic'), null);
assert.equal(loggedPagePath('/resources/a@b.com/'), null);
assert.equal(referrerDomain(''), 'direct');
assert.equal(referrerDomain('https://www.google.com/search?q=private@example.com'), 'google.com');
assert.equal(referrerDomain('https://agentswipefile.com/agents/?q=secret'), 'internal');
assert.equal(referrerDomain('https://news.ycombinator.com/item?id=1'), 'news.ycombinator.com');
assert.equal(cleanSlug('glama-ai'), 'glama-ai');
assert.equal(cleanSlug('unknown slug'), null);
assert.equal(cleanDomain('www.glama.ai'), 'glama.ai');
assert.equal(cleanDomain('https://glama.ai/path'), null);
assert.equal(slugFromHost('glama.ai'), 'glama-ai');

function memoryStore() {
  let serial = 0;
  const rows = new Map();
  return {
    rows,
    async getWithMetadata(key) {
      const row = rows.get(key);
      return row ? {data: structuredClone(row.data), etag: row.etag} : null;
    },
    async setJSON(key, data, options = {}) {
      const row = rows.get(key);
      if (options.onlyIfNew && row) return {modified: false};
      if (options.onlyIfMatch && (!row || row.etag !== options.onlyIfMatch)) return {modified: false};
      serial += 1;
      const etag = String(serial);
      rows.set(key, {data: structuredClone(data), etag});
      return {modified: true, etag};
    },
  };
}

const store = memoryStore();
await recordPage(store, {path: '/agents/', referrer: 'google.com', context: 'production', now: NOW, ip: '203.0.113.8', userAgent: 'Mozilla/5.0', cookie: 'sid=secret'});
await recordPage(store, {path: '/agents/', referrer: 'google.com', context: 'production', now: NOW});
await recordPage(store, {path: '/resources/mobbin/', referrer: 'direct', context: 'production', now: NOW});
await recordClick(store, {slug: 'mobbin', domain: 'mobbin.com', context: 'production', now: NOW, href: 'https://mobbin.com/?email=a@b.com'});
await recordClick(store, {slug: 'glama-ai', domain: 'glama.ai', context: 'production', now: NOW});
await recordClick(store, {slug: 'unknown slug', domain: 'glama.ai', context: 'production', now: NOW});

const stored = JSON.stringify([...store.rows.values()]);
assert.equal(stored.includes('203.0.113.8'), false);
assert.equal(stored.includes('Mozilla'), false);
assert.equal(stored.includes('sid=secret'), false);
assert.equal(stored.includes('private@example.com'), false);
assert.equal(stored.includes('a@b.com'), false);
assert.equal(stored.includes('?'), false);

const stats = await aggregateTraffic(store, 28, NOW);
assert.equal(stats.totals.pageviews, 3);
assert.equal(stats.totals.outboundClicks, 2);
assert.equal(stats.topPaths[0].path, '/agents');
assert.equal(stats.topPaths[0].count, 2);
assert.equal(stats.topReferrers.find(row => row.domain === 'google.com').count, 2);
assert.equal(stats.topOutbound.find(row => row.slug === 'glama-ai').domain, 'glama.ai');
assert.equal(JSON.stringify(stats).includes('@'), false);

let fetches = 0;
const origin = new Response('<html></html>', {status: 200, headers: {'content-type': 'text/html; charset=utf-8'}});
const pages = memoryStore();
const edge = createPageviewHandler(() => pages);
const waited = [];
const context = {
  deploy: {context: 'production'},
  async next() { fetches += 1; return origin; },
  waitUntil(job) { waited.push(job); },
};
const passed = await edge(new Request('https://agentswipefile.com/agents/?utm_source=test', {
  headers: {
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15',
    referer: 'https://www.google.com/search?q=swipe+file',
    cookie: 'bassline-analytics-consent-v1=denied',
  },
}), context);
assert.equal(passed, origin);
assert.equal(fetches, 1);
await Promise.all(waited);
const edgeStats = await aggregateTraffic(pages, 1, new Date());
assert.equal(edgeStats.totals.pageviews, 1);
assert.equal(edgeStats.topPaths[0].path, '/agents');
assert.equal(edgeStats.topReferrers[0].domain, 'google.com');
assert.equal(JSON.stringify([...pages.rows.values()]).includes('utm_source'), false);
assert.equal(JSON.stringify([...pages.rows.values()]).includes('denied'), false);

const botWait = [];
await edge(new Request('https://agentswipefile.com/agents/', {
  headers: {'user-agent': 'Mozilla/5.0 (compatible; GPTBot/1.2; +https://openai.com/gptbot)'},
}), {...context, waitUntil(job) { botWait.push(job); }});
await Promise.all(botWait);
assert.equal((await aggregateTraffic(pages, 1, new Date())).totals.pageviews, 1);

const skipped = await edge(new Request('https://agentswipefile.com/llms.txt', {
  headers: {'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15'},
}), context);
assert.equal(skipped, undefined);

const clicks = memoryStore();
const posted = await handleClick(new Request('https://agentswipefile.com/api/stats/click', {
  method: 'POST',
  headers: {'content-type': 'application/json', cookie: 'sid=secret'},
  body: JSON.stringify({slug: 'glama-ai', domain: 'glama.ai', href: 'https://glama.ai/?email=a@b.com', ip: '203.0.113.8'}),
}), {store: clicks, context: 'production', now: NOW});
assert.equal(posted.status, 204);
const bad = await handleClick(new Request('https://agentswipefile.com/api/stats/click', {
  method: 'POST',
  headers: {'content-type': 'application/json'},
  body: JSON.stringify({slug: 'unknown slug', domain: 'glama.ai'}),
}), {store: clicks, now: NOW});
assert.equal(bad.status, 400);
const clickStats = await aggregateTraffic(clicks, 1, NOW);
assert.equal(clickStats.totals.outboundClicks, 1);
assert.equal(clickStats.topOutbound[0].slug, 'glama-ai');
assert.equal(JSON.stringify([...clicks.rows.values()]).includes('203.0.113.8'), false);
assert.equal(JSON.stringify([...clicks.rows.values()]).includes('a@b.com'), false);

const http = await handleTrafficStats(new Request('https://agentswipefile.com/api/stats/traffic?days=28'), {store, now: NOW});
assert.equal(http.status, 200);
assert.match(http.headers.get('cache-control'), /public/);
const body = await http.json();
assert.deepEqual(Object.keys(body).sort(), ['days', 'from', 'timezone', 'to', 'topOutbound', 'topPaths', 'topReferrers', 'totals']);
assert.equal(body.totals.pageviews, 3);
assert.equal(body.totals.outboundClicks, 2);
const denied = await handleTrafficStats(new Request('https://agentswipefile.com/api/stats/traffic', {method: 'POST'}));
assert.equal(denied.status, 405);
assert.deepEqual(emptyTraffic(28, NOW).totals, {pageviews: 0, outboundClicks: 0});

const measure = readFileSync(new URL('../assets/measure.js', import.meta.url), 'utf8');
assert.match(measure, /\/api\/stats\/click/);
assert.match(measure, /credentials: 'omit'/);
assert.doesNotMatch(measure, /localStorage|document\.cookie/);
const analytics = readFileSync(new URL('../static/site-analytics.js', import.meta.url), 'utf8');
assert.match(analytics, /bassline-analytics-consent-v1/);
assert.doesNotMatch(analytics, /resource_outbound_click/);

console.log(JSON.stringify(body, null, 2));
console.log('Cookieless pageviews, referrer domains, and outbound clicks passed.');
