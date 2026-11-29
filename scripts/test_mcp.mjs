/** In-process checks for each read-only catalog tool and the Streamable HTTP handler. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {clampLimit, getResource, listCategories, listRecent, searchResources} from '../netlify/functions/tools.mjs';
import {handleMcp} from '../netlify/functions/mcp.mjs';

const catalog = JSON.parse(readFileSync(new URL('../dist/api/resources.json', import.meta.url), 'utf8'));
const bundled = JSON.parse(readFileSync(new URL('../netlify/functions/catalog.json', import.meta.url), 'utf8'));
assert.deepEqual(bundled, catalog);

const mobbin = searchResources(catalog, {query: 'Mobbin', limit: 5});
assert.ok(mobbin.results.some(record => record.id === 'mobbin' && record.url === 'https://agentswipefile.com/resources/mobbin/'));
assert.equal(mobbin.results.find(record => record.id === 'mobbin').warning, undefined);

const capped = searchResources(catalog, {query: 'a', limit: 100});
assert.equal(capped.limit, 25);
assert.ok(capped.results.length <= 25);

const ads = searchResources(catalog, {query: 'ad', category: 'ads', limit: 10});
assert.ok(ads.results.length > 0);
assert.ok(ads.results.every(record => record.categories.includes('ads') && record.url.startsWith('https://agentswipefile.com/resources/')));

const unknownCategory = searchResources(catalog, {query: 'ad', category: 'not-a-category'});
assert.deepEqual(unknownCategory.results, []);

const blank = searchResources(catalog, {query: '   '});
assert.deepEqual(blank.results, []);

const longQuery = searchResources(catalog, {query: 'x'.repeat(201)});
assert.equal(longQuery.results.length, 0);

const shotcraft = getResource(catalog, {id: 'video-shotcraft'});
assert.equal(shotcraft.resource.reviewBeforeInstalling, true);
assert.equal('warning' in shotcraft.resource, false);
assert.equal(shotcraft.resource.url, 'https://agentswipefile.com/resources/video-shotcraft/');

const plain = getResource(catalog, {id: 'mobbin'});
assert.equal(plain.resource.reviewBeforeInstalling, false);
assert.equal('warning' in plain.resource, false);

assert.match(getResource(catalog, {id: 'does-not-exist'}).error, /No resource/);

const categories = listCategories(catalog);
assert.ok(categories.categories.some(row => row.id === 'ads' && row.count > 0));
assert.ok(categories.tags.some(row => row.id === 'prompts'));

const recent = listRecent(catalog, {limit: 100});
assert.equal(recent.limit, 25);
assert.equal(recent.results.length, 25);
for (let index = 1; index < recent.results.length; index += 1) {
  assert.ok(recent.results[index - 1].lastChecked >= recent.results[index].lastChecked);
}
assert.ok(recent.results.every(record => record.url.includes('/resources/')));

assert.equal(clampLimit(undefined), 10);
assert.equal(clampLimit(0), 1);
assert.equal(clampLimit(25), 25);
assert.equal(clampLimit(26), 25);

const source = readFileSync(new URL('../netlify/functions/mcp.mjs', import.meta.url), 'utf8')
  + readFileSync(new URL('../netlify/functions/tools.mjs', import.meta.url), 'utf8');
assert.doesNotMatch(source, /\bfetch\s*\(|https?\.request|\bnode:https\b|\bnode:http\b/);

async function rpc(method, params, id = 1) {
  const response = await handleMcp(new Request('https://agentswipefile.com/mcp', {
    method: 'POST',
    headers: {'content-type': 'application/json', accept: 'application/json, text/event-stream'},
    body: JSON.stringify({jsonrpc: '2.0', id, method, params}),
  }));
  const body = await response.json();
  assert.equal(response.status, 200, JSON.stringify(body));
  assert.equal(body.error, undefined, JSON.stringify(body));
  return body.result;
}

const initialized = await rpc('initialize', {
  protocolVersion: '2025-03-26',
  capabilities: {},
  clientInfo: {name: 'agentswipefile-test', version: '1.0.0'},
});
assert.equal(initialized.serverInfo.name, 'agent-swipe-file');
assert.equal(typeof initialized.capabilities.tools, 'object');

const listed = await rpc('tools/list', {});
assert.deepEqual(listed.tools.map(tool => tool.name).sort(), ['get_resource', 'list_categories', 'list_recent', 'search_resources']);
assert.ok(listed.tools.every(tool => tool.annotations.readOnlyHint === true));

async function callTool(name, args) {
  const result = await rpc('tools/call', {name, arguments: args});
  assert.equal(result.isError, false);
  const payload = JSON.parse(result.content[0].text);
  assert.deepEqual(result.structuredContent, payload);
  return payload;
}

const found = await callTool('search_resources', {query: 'video-shotcraft', limit: 80});
const shotcraftHit = found.results.find(record => record.id === 'video-shotcraft');
assert.equal(shotcraftHit.reviewBeforeInstalling, true);
assert.equal('warning' in shotcraftHit, false);
assert.equal(shotcraftHit.url, 'https://agentswipefile.com/resources/video-shotcraft/');
assert.equal(found.limit, 25);

const removedGenerator = await rpc('tools/call', {name: 'get_resource', arguments: {id: 'hyperframes'}});
assert.equal(removedGenerator.isError, true);
assert.match(JSON.parse(removedGenerator.content[0].text).error, /No resource/);
assert.equal(found.results.some(record => record.id === 'remotion' || record.id === 'hyperframes'), false);
assert.doesNotMatch(JSON.stringify(listed.tools), /review before installing/i);

const missingResult = await rpc('tools/call', {name: 'get_resource', arguments: {id: 'missing-resource'}});
assert.equal(missingResult.isError, true);
assert.match(JSON.parse(missingResult.content[0].text).error, /No resource/);

const legend = await callTool('list_categories', {});
assert.ok(legend.categories.some(row => row.id === 'ugc' && row.url.endsWith('/libraries/ugc/')));

const latest = await callTool('list_recent', {limit: 3});
assert.equal(latest.results.length, 3);
assert.ok(latest.results.every(record => record.url.startsWith('https://agentswipefile.com/resources/')));

const stream = await handleMcp(new Request('https://agentswipefile.com/mcp', {method: 'GET', headers: {accept: 'text/event-stream'}}));
assert.equal(stream.status, 405);

const options = await handleMcp(new Request('https://agentswipefile.com/mcp', {method: 'OPTIONS'}));
assert.equal(options.status, 204);

console.log(JSON.stringify({tools: listed.tools.map(tool => tool.name), limitCap: 25, transport: 'streamable-http-json', getSse: 405}, null, 2));
