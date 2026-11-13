/** Key file is copied into dist, and the ping refuses every non-production context. */
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {
  chunkUrls,
  hostnameOf,
  main,
  postIndexNow,
  readKey,
  sitemapUrls,
  submissionAllowed,
  submit,
} from './indexnow.mjs';

process.env.INDEXNOW_OFFLINE = '1';

const root = new URL('..', import.meta.url);
const rootPath = root.pathname;
const dist = new URL('../dist/', import.meta.url).pathname;
const script = new URL('./indexnow.mjs', import.meta.url).pathname;
const keyName = readdirSync(new URL('../static/', import.meta.url)).find(name => /^[0-9a-f]{32}\.txt$/.test(name));
assert.ok(keyName, 'static IndexNow key file');
const key = keyName.slice(0, -4);
const sourceBody = readFileSync(new URL(`../static/${keyName}`, import.meta.url), 'utf8');
const distBody = readFileSync(new URL(`../dist/${keyName}`, import.meta.url), 'utf8');
assert.equal(sourceBody, key);
assert.equal(distBody, key);
assert.equal(Buffer.byteLength(sourceBody), 32);
assert.equal(readKey(new URL('../static/', import.meta.url).pathname).key, key);
assert.equal(readKey(dist).filename, keyName);

const toml = readFileSync(new URL('../netlify.toml', import.meta.url), 'utf8');
assert.match(toml, /command = "npm run build"/);
assert.match(toml, /package = "\/plugins\/netlify-plugin-indexnow"/);
const plugin = readFileSync(new URL('../plugins/netlify-plugin-indexnow/index.js', import.meta.url), 'utf8');
assert.match(plugin, /onSuccess/);
assert.doesNotMatch(plugin, /failPlugin|cancelBuild|onPostBuild|onBuild/);
const pluginCheck = spawnSync(process.execPath, ['--check', new URL('../plugins/netlify-plugin-indexnow/index.js', import.meta.url).pathname], {encoding: 'utf8'});
assert.equal(pluginCheck.status, 0, pluginCheck.stderr);

function run(env) {
  return spawnSync(process.execPath, [script, dist], {
    cwd: rootPath,
    encoding: 'utf8',
    env: {PATH: process.env.PATH, INDEXNOW_OFFLINE: '1', ...env},
  });
}

function outputOf(result) {
  return `${result.stdout}\n${result.stderr}`;
}

const refused = [
  {},
  {CONTEXT: 'deploy-preview', URL: 'https://deploy-preview-99--agentswipefile.netlify.app'},
  {CONTEXT: 'deploy-preview', URL: 'https://agentswipefile.com', DEPLOY_PRIME_URL: 'https://deploy-preview-99--agentswipefile.netlify.app'},
  {CONTEXT: 'branch-deploy', URL: 'https://feature--agentswipefile.netlify.app'},
  {CONTEXT: 'dev', URL: 'https://agentswipefile.com'},
  {CONTEXT: 'Production', URL: 'https://agentswipefile.com'},
  {CONTEXT: 'production', URL: 'https://agentswipefile.netlify.app'},
  {CONTEXT: 'production', URL: 'https://www.agentswipefile.com'},
  {CONTEXT: 'production'},
  {CONTEXT: 'production', URL: 'https://agentswipefile.com', DEPLOY_PRIME_URL: 'https://deploy-preview-16--agentswipefile.netlify.app'},
  {CONTEXT: 'production', URL: 'https://agentswipefile.com', INDEXNOW_IS_LOCAL: '1'},
];
for (const env of refused) {
  const decision = submissionAllowed(env);
  assert.equal(decision.ok, false, JSON.stringify(env));
  const result = run(env);
  assert.equal(result.status, 0, outputOf(result));
  const output = outputOf(result);
  assert.match(output, /IndexNow skipped:/, output);
  assert.doesNotMatch(output, /IndexNow warning:|IndexNow response|api\.indexnow\.org/, output);
}

const opened = run({CONTEXT: 'production', URL: 'https://agentswipefile.com', DEPLOY_PRIME_URL: 'https://agentswipefile.com'});
assert.equal(opened.status, 0, outputOf(opened));
const openedOutput = outputOf(opened);
assert.match(openedOutput, /IndexNow submitting \d+ URLs/);
assert.match(openedOutput, /IndexNow warning: offline; IndexNow was not contacted/);
assert.doesNotMatch(openedOutput, /IndexNow skipped:|IndexNow response|api\.indexnow\.org/);

assert.equal(submissionAllowed({CONTEXT: 'production', URL: 'https://agentswipefile.com'}).ok, true);
assert.equal(hostnameOf('https://agentswipefile.com/sitemap.xml'), 'agentswipefile.com');
await assert.rejects(() => postIndexNow({host: 'agentswipefile.com', key, urlList: ['https://agentswipefile.com/']}), /not contacted/);

const lines = [];
const originalLog = console.log;
console.log = (...args) => lines.push(args.join(' '));
try {
  const calls = [];
  const result = await submit({
    publishDir: dist,
    env: {CONTEXT: 'production', URL: 'https://agentswipefile.com', DEPLOY_PRIME_URL: 'https://agentswipefile.com'},
    post: async body => {
      calls.push(body);
      return 202;
    },
  });
  assert.equal(result.skipped, false);
  assert.deepEqual(result.statuses, [202]);
  assert.equal(calls.length, 1);
  assert.equal(calls[0].host, 'agentswipefile.com');
  assert.equal(calls[0].key, key);
  assert.equal(calls[0].keyLocation, `https://agentswipefile.com/${keyName}`);
  assert.ok(calls[0].urlList.length > 1);
  assert.ok(calls[0].urlList.length <= 10000);
  assert.ok(calls[0].urlList.includes('https://agentswipefile.com/'));
  assert.ok(calls[0].urlList.every(url => new URL(url).hostname === 'agentswipefile.com'));
  const fromFile = sitemapUrls(readFileSync(join(dist, 'sitemap.xml'), 'utf8'));
  assert.equal(fromFile.dropped, 0);
  assert.deepEqual(calls[0].urlList, fromFile.urls);
  const countLabel = `${calls[0].urlList.length} URL${calls[0].urlList.length === 1 ? '' : 's'}`;
  assert.ok(lines.some(line => line === `IndexNow response 202 for ${countLabel}.`));
} finally {
  console.log = originalLog;
}

const held = [];
const originalWarn = console.warn;
console.log = (...args) => held.push(args.join(' '));
console.warn = (...args) => held.push(args.join(' '));
let posted = false;
let skipped;
let batched;
let warned;
const fixture = mkdtempSync(join(tmpdir(), 'indexnow-'));
try {
  skipped = await submit({
    publishDir: dist,
    env: {CONTEXT: 'deploy-preview', URL: 'https://agentswipefile.com'},
    post: async () => {
      posted = true;
      return 200;
    },
  });
  writeFileSync(join(fixture, keyName), key);
  const locs = [
    'https://agentswipefile.com/a',
    'https://agentswipefile.com/b',
    'https://agentswipefile.com/c',
    'https://example.com/nope',
    'https://agentswipefile.com/a',
  ];
  writeFileSync(join(fixture, 'sitemap.xml'), `<?xml version="1.0"?><urlset>${locs.map(url => `<url><loc>${url}</loc><lastmod>2026-11-01</lastmod></url>`).join('')}</urlset>`);
  const batches = [];
  batched = await submit({
    publishDir: fixture,
    env: {CONTEXT: 'production', URL: 'https://agentswipefile.com'},
    maxUrls: 2,
    post: async body => {
      batches.push(body.urlList);
      return body.urlList.length === 2 ? 200 : 202;
    },
  });
  assert.deepEqual(batches, [
    ['https://agentswipefile.com/a', 'https://agentswipefile.com/b'],
    ['https://agentswipefile.com/c'],
  ]);
  assert.deepEqual(batched.statuses, [200, 202]);
  warned = await main({
    publishDir: fixture,
    env: {CONTEXT: 'production', URL: 'https://agentswipefile.com'},
    post: async () => {
      throw new Error('network error: connect ECONNREFUSED');
    },
  });
  assert.equal(warned.warned, true);
} finally {
  console.log = originalLog;
  console.warn = originalWarn;
  rmSync(fixture, {recursive: true, force: true});
}
assert.equal(skipped.skipped, true);
assert.equal(posted, false);
assert.match(held.join('\n'), /IndexNow skipped: CONTEXT is deploy-preview/);
assert.match(held.join('\n'), /IndexNow warning: network error: connect ECONNREFUSED/);

assert.deepEqual(chunkUrls(['a', 'b', 'c'], 2), [['a', 'b'], ['c']]);
assert.equal(chunkUrls(Array.from({length: 10001}, (_, index) => `https://agentswipefile.com/${index}`)).length, 2);
console.log('IndexNow key file and production gate passed.');
