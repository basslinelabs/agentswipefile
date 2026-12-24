/** Daily agent counters: bot family, coarse tool category, aggregates only. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {aggregate, botFamily, callerFamily, classifyToolCall, clampDays, emptyStats, loggedPath, recordRead, recordTool} from '../netlify/agent-measure.mjs';
import {createAgentReadHandler} from '../netlify/agent-reads.mjs';
import {handleStats} from '../netlify/functions/agent-stats.mjs';
import {handleMcp} from '../netlify/functions/mcp.mjs';

const NOW = new Date('2026-12-11T15:00:00Z');
const catalog = JSON.parse(readFileSync(new URL('../netlify/functions/catalog.json', import.meta.url), 'utf8'));

assert.equal(botFamily('Mozilla/5.0 (compatible; GPTBot/1.2; +https://openai.com/gptbot)'), 'GPTBot');
assert.equal(botFamily('Mozilla/5.0 ClaudeBot/1.0'), 'ClaudeBot');
assert.equal(botFamily('Mozilla/5.0 (compatible; PerplexityBot/1.0)'), 'PerplexityBot');
assert.equal(botFamily('Mozilla/5.0 (compatible; Googlebot/2.1; Google-Extended)'), 'Google-Extended');
assert.equal(botFamily('Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)'), 'Bingbot');
assert.equal(botFamily('Mozilla/5.0 (compatible; Googlebot/2.1)'), 'other');
assert.equal(botFamily('curl/8.7.1'), 'other');
assert.equal(botFamily('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15'), 'human');
assert.equal(botFamily(''), 'other');
assert.equal(callerFamily('Mozilla/5.0 Cursor/1.0'), 'Cursor');
assert.equal(callerFamily('claude-code/1.0'), 'Claude');
assert.equal(callerFamily('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15'), 'browser');
assert.equal(callerFamily('curl/8.7.1'), 'curl');

assert.equal(loggedPath('/llms.txt'), '/llms.txt');
assert.equal(loggedPath('/llms-full.txt'), '/llms-full.txt');
assert.equal(loggedPath('/catalog.json'), '/catalog.json');
assert.equal(loggedPath('/api/resources.json'), '/api/resources.json');
assert.equal(loggedPath('/api/categories.json'), '/api/categories.json');
assert.equal(loggedPath('/server.json'), '/server.json');
assert.equal(loggedPath('/mcp/'), '/mcp');
assert.equal(loggedPath('/resources/mobbin.md'), '/resources/mobbin.md');
assert.equal(loggedPath('/resources/mobbin/'), null);
assert.equal(loggedPath('/api/stats/agents'), null);
assert.equal(loggedPath('/llms.txt?email=a@b.com'), null);
assert.equal(loggedPath('/resources/a@b.com.md'), null);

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
await Promise.all(Array.from({length: 20}, () => recordRead(store, {
  path: '/llms.txt', family: 'GPTBot', status: 200, context: 'production', now: NOW, ip: '203.0.113.8', userAgent: 'Mozilla/5.0 (compatible; GPTBot/1.2)',
})));
await recordRead(store, {path: '/resources/mobbin.md', family: 'ClaudeBot', status: 200, context: 'deploy-preview', now: NOW});
await recordRead(store, {path: '/resources/mobbin/', family: 'human', status: 200, context: 'production', now: NOW});
await recordTool(store, {tool: 'search_resources', library: 'ads', kind: 'Ad research platform', context: 'production', caller: 'Cursor', results: 25, now: NOW, query: 'private@example.com secret query'});

const stored = JSON.stringify([...store.rows.values()]);
assert.equal(stored.includes('203.0.113.8'), false);
assert.equal(stored.includes('Mozilla'), false);
assert.equal(stored.includes('private@example.com'), false);
assert.equal(stored.includes('secret query'), false);

const stats = await aggregate(store, 28, NOW);
assert.equal(stats.days, 28);
assert.equal(stats.timezone, 'UTC');
assert.equal(stats.to, '2026-12-11');
assert.equal(stats.reads.find(row => row.path === '/llms.txt').count, 20);
assert.equal(stats.reads.find(row => row.family === 'ClaudeBot').path, '/resources/mobbin.md');
assert.equal(stats.tools[0].tool, 'search_resources');
assert.equal(stats.tools[0].library, 'ads');
assert.equal(stats.tools[0].kind, 'Ad research platform');
assert.equal(stats.tools[0].caller, 'Cursor');
assert.equal(stats.tools[0].count, 1);
assert.equal(stats.tools[0].results, 25);
assert.equal(stats.totals.reads, 21);
assert.equal(stats.totals.tools, 1);
assert.equal(stats.totals.results, 25);
assert.equal(stats.totals.cleanAgentReads, 0);
assert.equal(stats.totals.crawlerSweeps, 21);
assert.equal(JSON.stringify(stats).includes('@'), false);
assert.equal(clampDays('7'), 7);
assert.equal(clampDays('0'), 28);
assert.equal(clampDays('400'), 90);
assert.deepEqual(await aggregate(memoryStore(), 28, NOW).then(body => body.reads), []);

const mobbin = catalog.resources.find(row => row.id === 'mobbin');
const classified = classifyToolCall(catalog, 'search_resources', {query: 'private@example.com mobbin', category: 'ads'}, {results: [mobbin], total: 1, limit: 10});
assert.equal(classified.library, 'ads');
assert.equal(classified.count, 1);
assert.equal(classified.results, 1);
const many = classifyToolCall(catalog, 'search_resources', {category: 'ads'}, {results: catalog.resources.slice(0, 5), total: 25, limit: 25});
assert.equal(many.count, 1);
assert.equal(many.results, 25);
const cats = classifyToolCall(catalog, 'list_categories', {}, {categories: catalog.categories});
assert.equal(cats.count, 1);
assert.equal(cats.results, catalog.categories.length);
assert.equal(JSON.stringify(classified).includes('private@example.com'), false);
assert.equal(JSON.stringify(classified).includes('mobbin'), false);
const junk = classifyToolCall(catalog, 'search_resources', {query: 'free text', category: 'not a library'}, {results: [], total: 0});
assert.equal(junk.library, 'unspecified');
assert.equal(junk.kind, 'unspecified');
assert.equal(JSON.stringify(junk).includes('free text'), false);
const one = classifyToolCall(catalog, 'get_resource', {id: 'mobbin'}, {resource: mobbin});
assert.equal(one.library, mobbin.categories[0]);
assert.equal(one.kind, mobbin.kind);
assert.equal(one.count, 1);
const mixed = classifyToolCall(catalog, 'list_recent', {}, {results: catalog.resources.slice(0, 5)});
assert.equal(mixed.library === 'mixed' || mixed.library === 'unspecified' || catalog.categories.some(row => row.id === mixed.library), true);
assert.equal(JSON.stringify(mixed).includes(catalog.resources[0].description), false);

const seen = [];
const logged = await handleMcp(new Request('https://agentswipefile.com/mcp', {
  method: 'POST',
  headers: {'content-type': 'application/json', accept: 'application/json, text/event-stream'},
  body: JSON.stringify({jsonrpc: '2.0', id: 2, method: 'tools/call', params: {name: 'search_resources', arguments: {query: 'private@example.com', category: 'ads', limit: 3}}}),
}), {logSink: entry => seen.push(entry)});
assert.equal(logged.status, 200);
const mcpSource = readFileSync(new URL('../netlify/functions/mcp.mjs', import.meta.url), 'utf8');
assert.match(mcpSource, /note\('search_resources', \{category\}, payload\)/);
assert.doesNotMatch(mcpSource, /note\([^)\n]*\bquery\b/);

let fetches = 0;
const origin = new Response('catalog', {status: 200});
const reads = memoryStore();
const edge = createAgentReadHandler(() => reads);
const waited = [];
const context = {
  deploy: {context: 'deploy-preview'},
  async next() { fetches += 1; return origin; },
  waitUntil(job) { waited.push(job); },
};
const passed = await edge(new Request('https://deploy-preview-1--agentswipefile.netlify.app/llms.txt', {
  headers: {'user-agent': 'Mozilla/5.0 (compatible; GPTBot/1.2; +https://openai.com/gptbot)'},
}), context);
assert.equal(passed, origin);
assert.equal(fetches, 1);
await Promise.all(waited);
const edgeStats = await aggregate(reads, 1, new Date());
assert.equal(edgeStats.reads[0].family, 'GPTBot');
assert.equal(edgeStats.reads[0].path, '/llms.txt');
assert.equal(edgeStats.reads[0].context, 'deploy-preview');
assert.equal(JSON.stringify([...reads.rows.values()]).includes('GPTBot/1.2'), false);

const htmlContext = {deploy: {context: 'production'}, async next() { fetches += 1; return origin; }, waitUntil() {}};
const skipped = await edge(new Request('https://agentswipefile.com/resources/mobbin/'), htmlContext);
assert.equal(skipped, undefined);
assert.equal(fetches, 1);

const broken = createAgentReadHandler(() => { throw new Error('blobs unavailable'); });
const stillServed = await broken(new Request('https://agentswipefile.com/catalog.json', {headers: {'user-agent': 'curl/8.0'}}), {
  deploy: {context: 'dev'},
  async next() { return new Response('[]', {status: 200}); },
  waitUntil(job) { return job; },
});
assert.equal(stillServed.status, 200);
assert.equal(await stillServed.text(), '[]');

const http = await handleStats(new Request('https://agentswipefile.com/api/stats/agents?days=28'), {store, now: NOW});
assert.equal(http.status, 200);
assert.match(http.headers.get('cache-control'), /public/);
const body = await http.json();
assert.deepEqual(Object.keys(body).sort(), ['days', 'from', 'reads', 'timezone', 'to', 'tools', 'totals']);
assert.equal(body.totals.tools, 1);
assert.equal(body.tools[0].count, 1);
assert.equal(body.tools[0].results, 25);
assert.equal(body.reads.some(row => row.ip || row.userAgent || row.query), false);
assert.equal(JSON.stringify(body).includes('203.0.113'), false);
const denied = await handleStats(new Request('https://agentswipefile.com/api/stats/agents', {method: 'POST'}));
assert.equal(denied.status, 405);
const bare = await handleStats(new Request('https://agentswipefile.com/api/stats/agents?days=nope'), {store: memoryStore(), now: NOW});
assert.equal((await bare.json()).days, 28);
assert.deepEqual(emptyStats(28, NOW).totals, {reads: 0, tools: 0, results: 0, cleanAgentReads: 0, mcpErrors: 0, mcpEmpty: 0, crawlerSweeps: 0, readsByFamily: {}, toolsByName: {}, toolsByCaller: {}});

const noise = memoryStore();
await recordRead(noise, {path: '/resources/mobbin.md', family: 'human', status: 200, context: 'production', now: NOW});
await recordRead(noise, {path: '/api/resources.json', family: 'human', status: 200, context: 'production', now: NOW});
await recordRead(noise, {path: '/mcp', family: 'other', status: 405, context: 'production', now: NOW});
await recordRead(noise, {path: '/mcp', family: 'other', status: 400, context: 'production', now: NOW});
await recordRead(noise, {path: '/mcp', family: 'browser', status: 202, context: 'production', now: NOW});
await recordRead(noise, {path: '/resources/mobbin.md', family: 'GPTBot', status: 200, context: 'production', now: NOW});
await recordRead(noise, {path: '/catalog.json', family: 'other', status: 200, context: 'production', now: NOW});
for (let index = 0; index < 15; index += 1) {
  await recordRead(noise, {path: `/resources/sweep-${index}.md`, family: 'other', status: 200, context: 'production', now: NOW});
}
const split = await aggregate(noise, 1, NOW);
assert.equal(split.totals.reads, 22);
assert.equal(split.totals.cleanAgentReads, 2);
assert.equal(split.totals.mcpErrors, 2);
assert.equal(split.totals.mcpEmpty, 1);
assert.equal(split.totals.crawlerSweeps, 17);
assert.equal(split.reads.find(row => row.path === '/resources/mobbin.md' && row.family === 'human').kind, 'cleanAgentRead');
assert.equal(split.reads.find(row => row.status === 405).kind, 'mcpError');
assert.equal(split.reads.find(row => row.family === 'GPTBot').kind, 'crawlerSweep');
assert.equal(JSON.stringify(split).includes('Mozilla'), false);

console.log(JSON.stringify({reads: body.reads, tools: body.tools, totals: body.totals}, null, 2));
console.log('Agent read families, coarse tool categories, and daily aggregates passed.');
