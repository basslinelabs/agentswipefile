/**
 * Shared measurement rules for agent reads and MCP tool calls.
 * Pure data: no network, no blobs, no user-agent storage.
 * Counters are daily aggregates. Raw queries, IPs, and full user agents never enter them.
 */

export const STORE_NAME = 'agent-measure';
export const FAMILIES = ['GPTBot', 'ClaudeBot', 'PerplexityBot', 'Google-Extended', 'Bingbot', 'other', 'human'];
export const DEPLOY_CONTEXTS = ['production', 'deploy-preview', 'branch-deploy', 'dev', 'other'];
export const TOOLS = ['search_resources', 'get_resource', 'list_categories', 'list_recent', 'other'];
export const COARSE = new Set(['mixed', 'unspecified']);
const FAMILY_SET = new Set(FAMILIES);
const CONTEXT_SET = new Set(DEPLOY_CONTEXTS);
const TOOL_SET = new Set(TOOLS);
const NAMED_FAMILIES = [
  ['GPTBot', /GPTBot/i],
  ['ClaudeBot', /ClaudeBot/i],
  ['PerplexityBot', /PerplexityBot/i],
  ['Google-Extended', /Google-Extended/i],
  ['Bingbot', /bingbot/i],
];
const BOT_LIKE = /bot\b|spider|crawl|slurp|wget|curl\/|python-requests|httpie|go-http-client|axios|headless|scrapy|semrush|ahrefs|bytespider|amazonbot|applebot|duckduck|yandex|baidu|googlebot|facebookexternal|embedly|anthropic|claude|openai|chatgpt|perplexity|petalbot|mj12|dotbot|ccbot|gpt/i;
const FIXED_PATHS = new Set([
  '/llms.txt',
  '/llms-full.txt',
  '/catalog.json',
  '/api/resources.json',
  '/api/categories.json',
  '/server.json',
  '/mcp',
]);
const LIBRARY_TOKEN = /^[a-z0-9-]{1,40}$/;
const KIND_TOKEN = /^[A-Za-z0-9][A-Za-z0-9 .+/&-]{0,80}$/;
const DAY = /^\d{4}-\d{2}-\d{2}$/;

export function botFamily(userAgent) {
  const agent = String(userAgent || '');
  for (const [name, pattern] of NAMED_FAMILIES) if (pattern.test(agent)) return name;
  if (!agent.trim() || BOT_LIKE.test(agent)) return 'other';
  return 'human';
}

export function loggedPath(pathname) {
  let path = String(pathname || '');
  try { path = decodeURIComponent(path); } catch { return null; }
  if (path.includes('\\') || path.includes('\0') || path.includes('@')) return null;
  if (path.length > 1 && path.endsWith('/')) path = path.slice(0, -1);
  if (FIXED_PATHS.has(path)) return path;
  if (/^\/resources\/[a-z0-9-]+\.md$/.test(path)) return path;
  return null;
}

export function normalizeContext(value) {
  return CONTEXT_SET.has(value) ? value : 'other';
}

export function utcDate(now = new Date()) {
  return now.toISOString().slice(0, 10);
}

export function clampDays(raw) {
  const value = Number(raw);
  if (!Number.isInteger(value) || value < 1) return 28;
  return Math.min(value, 90);
}

function librariesOf(catalog) {
  return new Set((catalog?.categories || []).map(row => row.id).filter(id => LIBRARY_TOKEN.test(id)));
}

function kindsOf(catalog) {
  return new Set((catalog?.resources || []).map(row => row.kind).filter(kind => KIND_TOKEN.test(kind)));
}

function dominant(values, known) {
  const ids = [...new Set(values.filter(value => known.has(value)))];
  if (ids.length === 1) return ids[0];
  if (ids.length > 1) return 'mixed';
  return 'unspecified';
}

function primaryLibrary(record, libraries) {
  return (record?.categories || []).find(id => libraries.has(id)) || '';
}

function rowsFor(tool, payload) {
  if (tool === 'search_resources' || tool === 'list_recent') return payload?.results || [];
  if (tool === 'get_resource' && payload?.resource) return [payload.resource];
  return [];
}

function resultCount(tool, payload) {
  if (tool === 'search_resources' && Number.isFinite(payload?.total)) return payload.total;
  if (tool === 'list_categories') return (payload?.categories || []).length;
  if (tool === 'get_resource') return payload?.resource ? 1 : 0;
  return (payload?.results || []).length;
}

/**
 * Coarse task category for one tool call.
 * `input.category` is kept only when it is a catalog library id.
 * The query string is never read.
 */
export function classifyToolCall(catalog, tool, input = {}, payload = {}) {
  const name = TOOL_SET.has(tool) ? tool : 'other';
  const libraries = librariesOf(catalog);
  const kinds = kindsOf(catalog);
  const requested = typeof input.category === 'string' ? input.category.trim().toLowerCase() : '';
  const rows = rowsFor(name, payload);
  const library = libraries.has(requested)
    ? requested
    : dominant(rows.map(row => primaryLibrary(row, libraries)), libraries);
  const kind = dominant(rows.map(row => row?.kind), kinds);
  const count = Math.min(100000, Math.max(0, Math.floor(Number(resultCount(name, payload)) || 0)));
  return {tool: name, library, kind, count};
}

function statusCode(value) {
  const status = Number(value);
  return Number.isInteger(status) && status >= 100 && status <= 599 ? status : 0;
}

function libraryValue(value) {
  if (value === 'mixed' || value === 'unspecified') return value;
  return LIBRARY_TOKEN.test(value) ? value : 'unspecified';
}

function kindValue(value) {
  if (value === 'mixed' || value === 'unspecified') return value;
  return KIND_TOKEN.test(value) ? value : 'unspecified';
}

export function readBucket(entry) {
  const path = loggedPath(entry?.path);
  const family = FAMILY_SET.has(entry?.family) ? entry.family : 'other';
  if (!path) return null;
  return ['read', path, family, statusCode(entry.status), normalizeContext(entry.context)];
}

export function toolBucket(entry) {
  const tool = TOOL_SET.has(entry?.tool) ? entry.tool : 'other';
  return ['tool', tool, libraryValue(entry?.library), kindValue(entry?.kind), normalizeContext(entry?.context)];
}

async function readDay(store, key) {
  if (typeof store.getWithMetadata === 'function') {
    const found = await store.getWithMetadata(key, {consistency: 'strong', type: 'json'});
    return found?.data || null;
  }
  return (await store.get(key, {type: 'json'})) || null;
}

export async function bump(store, date, parts) {
  if (!DAY.test(date) || !Array.isArray(parts)) return;
  const bucket = JSON.stringify(parts);
  const key = `day:${date}`;
  // One colliding writer succeeds per pass. The cap covers a short burst, then the extra hits are dropped.
  for (let attempt = 0; attempt < 40; attempt += 1) {
    const existing = await store.getWithMetadata(key, {consistency: 'strong', type: 'json'});
    const counts = {...(existing?.data?.counts || {})};
    counts[bucket] = (Number(counts[bucket]) || 0) + 1;
    const next = {counts};
    const written = existing?.etag
      ? await store.setJSON(key, next, {onlyIfMatch: existing.etag})
      : await store.setJSON(key, next, {onlyIfNew: true});
    if (written?.modified) return;
  }
}

export async function recordRead(store, entry) {
  const parts = readBucket(entry);
  if (!store || !parts) return;
  await bump(store, utcDate(entry.now), parts);
}

export async function recordTool(store, entry) {
  if (!store) return;
  await bump(store, utcDate(entry.now), toolBucket(entry));
}

function parseBucket(raw) {
  try {
    const parts = JSON.parse(raw);
    return Array.isArray(parts) ? parts : null;
  } catch {
    return null;
  }
}

function datesEnding(days, now) {
  const dates = [];
  for (let index = days - 1; index >= 0; index -= 1) dates.push(utcDate(new Date(now.getTime() - index * 86400000)));
  return dates;
}

export async function aggregate(store, days, now = new Date()) {
  const windowDays = clampDays(days);
  const dates = datesEnding(windowDays, now);
  const docs = await Promise.all(dates.map(async date => [date, await readDay(store, `day:${date}`)]));
  const reads = [];
  const tools = [];
  for (const [date, data] of docs) {
    for (const [raw, count] of Object.entries(data?.counts || {})) {
      const parts = parseBucket(raw);
      const value = Number(count);
      if (!parts || !Number.isInteger(value) || value < 1) continue;
      if (parts[0] === 'read' && parts.length === 5) {
        const path = loggedPath(parts[1]);
        if (!path || !FAMILY_SET.has(parts[2])) continue;
        reads.push({date, path, family: parts[2], status: statusCode(parts[3]), context: normalizeContext(parts[4]), count: value});
      } else if (parts[0] === 'tool' && parts.length === 5) {
        tools.push({
          date,
          tool: TOOL_SET.has(parts[1]) ? parts[1] : 'other',
          library: libraryValue(parts[2]),
          kind: kindValue(parts[3]),
          context: normalizeContext(parts[4]),
          count: value,
        });
      }
    }
  }
  reads.sort((a, b) => a.date.localeCompare(b.date) || a.path.localeCompare(b.path) || a.family.localeCompare(b.family) || a.status - b.status);
  tools.sort((a, b) => a.date.localeCompare(b.date) || a.tool.localeCompare(b.tool) || a.library.localeCompare(b.library) || a.kind.localeCompare(b.kind));
  const readsByFamily = {};
  const toolsByName = {};
  for (const row of reads) readsByFamily[row.family] = (readsByFamily[row.family] || 0) + row.count;
  for (const row of tools) toolsByName[row.tool] = (toolsByName[row.tool] || 0) + row.count;
  return {
    days: windowDays,
    from: dates[0],
    to: dates[dates.length - 1],
    timezone: 'UTC',
    reads,
    tools,
    totals: {
      reads: reads.reduce((sum, row) => sum + row.count, 0),
      tools: tools.reduce((sum, row) => sum + row.count, 0),
      readsByFamily,
      toolsByName,
    },
  };
}

export function emptyStats(days, now = new Date()) {
  const windowDays = clampDays(days);
  const dates = datesEnding(windowDays, now);
  return {
    days: windowDays,
    from: dates[0],
    to: dates[dates.length - 1],
    timezone: 'UTC',
    reads: [],
    tools: [],
    totals: {reads: 0, tools: 0, readsByFamily: {}, toolsByName: {}},
  };
}
