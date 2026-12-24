/**
 * Cookieless human traffic counters.
 * Daily aggregates only: path, referrer domain, outbound slug, destination domain.
 * No cookies, no IP, no query strings, no full user agents.
 */
import {bump, clampDays, datesEnding, normalizeContext, parseBucket, readDay, utcDate} from './agent-measure.mjs';

const PAGE_TOKEN = /^\/(?:[a-z0-9-]+(?:\/[a-z0-9-]+)*)?$/;
const SLUG_TOKEN = /^[a-z0-9-]{1,80}$/;
const DOMAIN_TOKEN = /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+$/;
const SITE_HOSTS = new Set(['agentswipefile.com', 'www.agentswipefile.com']);
const TOP = 25;

export function loggedPagePath(pathname) {
  let path = String(pathname || '');
  try { path = decodeURIComponent(path); } catch { return null; }
  if (path.includes('?') || path.includes('#')) path = path.split(/[?#]/)[0];
  if (path.includes('\\') || path.includes('\0') || path.includes('@') || path.includes('..')) return null;
  if (path.length > 1 && path.endsWith('/')) path = path.slice(0, -1);
  if (!path) path = '/';
  if (path.length > 120) return null;
  if (path !== '/' && /\.[a-z0-9]{1,8}$/i.test(path)) return null;
  if (path === '/mcp' || path.startsWith('/api/') || path.startsWith('/assets/') || path.startsWith('/.netlify/')) return null;
  if (path !== '/' && !PAGE_TOKEN.test(path)) return null;
  return path;
}

export function referrerDomain(referer, requestHost = '') {
  const raw = String(referer || '').trim();
  if (!raw) return 'direct';
  try {
    const url = new URL(raw);
    if (url.protocol !== 'http:' && url.protocol !== 'https:') return 'direct';
    const host = url.hostname.replace(/^www\./, '').toLowerCase();
    if (!host || host.includes('@')) return 'direct';
    const self = String(requestHost || '').replace(/^www\./, '').toLowerCase();
    if (host === self || SITE_HOSTS.has(host) || host.endsWith('.agentswipefile.com') || host.endsWith('--agentswipefile.netlify.app') || host === 'agentswipefile.netlify.app') {
      return 'internal';
    }
    if (host === 'localhost' || host === '127.0.0.1') return 'internal';
    if (!DOMAIN_TOKEN.test(host) || host.length > 80) return 'other';
    return host;
  } catch {
    return 'direct';
  }
}

export function cleanSlug(value) {
  const slug = String(value || '').trim().toLowerCase();
  return SLUG_TOKEN.test(slug) ? slug : null;
}

export function cleanDomain(value) {
  const host = String(value || '').trim().toLowerCase().replace(/^www\./, '');
  if (!DOMAIN_TOKEN.test(host) || host.length > 80) return null;
  return host;
}

export function slugFromHost(hostname) {
  const host = cleanDomain(hostname);
  if (!host) return null;
  const slug = host.replace(/\./g, '-');
  return SLUG_TOKEN.test(slug) ? slug : null;
}

export function pageBucket(entry) {
  const path = loggedPagePath(entry?.path);
  if (!path) return null;
  const referrer = typeof entry?.referrer === 'string' && (entry.referrer === 'direct' || entry.referrer === 'internal' || entry.referrer === 'other' || DOMAIN_TOKEN.test(entry.referrer))
    ? entry.referrer
    : 'direct';
  return ['page', path, referrer, normalizeContext(entry.context)];
}

export function clickBucket(entry) {
  const slug = cleanSlug(entry?.slug);
  const domain = cleanDomain(entry?.domain);
  if (!slug || !domain) return null;
  return ['click', slug, domain, normalizeContext(entry.context)];
}

export async function recordPage(store, entry) {
  const parts = pageBucket(entry);
  if (!store || !parts) return;
  await bump(store, utcDate(entry.now), parts);
}

export async function recordClick(store, entry) {
  const parts = clickBucket(entry);
  if (!store || !parts) return;
  await bump(store, utcDate(entry.now), parts);
}

function topRows(map, keyName, limit = TOP) {
  return [...map.entries()]
    .map(([key, count]) => ({[keyName]: key, count}))
    .sort((a, b) => b.count - a.count || String(a[keyName]).localeCompare(String(b[keyName])))
    .slice(0, limit);
}

export async function aggregateTraffic(store, days, now = new Date()) {
  const windowDays = clampDays(days);
  const dates = datesEnding(windowDays, now);
  const docs = await Promise.all(dates.map(async date => [date, await readDay(store, `day:${date}`)]));
  const pages = [];
  const clicks = [];
  for (const [date, data] of docs) {
    for (const [raw, count] of Object.entries(data?.counts || {})) {
      const parts = parseBucket(raw);
      const value = Number(count);
      if (!parts || !Number.isInteger(value) || value < 1) continue;
      if (parts[0] === 'page' && parts.length === 4) {
        const path = loggedPagePath(parts[1]);
        if (!path) continue;
        pages.push({date, path, referrer: parts[2], context: normalizeContext(parts[3]), count: value});
      } else if (parts[0] === 'click' && parts.length === 4) {
        const slug = cleanSlug(parts[1]);
        const domain = cleanDomain(parts[2]);
        if (!slug || !domain) continue;
        clicks.push({date, slug, domain, context: normalizeContext(parts[3]), count: value});
      }
    }
  }
  const pathTotals = new Map();
  const referrerTotals = new Map();
  const outboundTotals = new Map();
  let pageviews = 0;
  let outboundClicks = 0;
  for (const row of pages) {
    pageviews += row.count;
    pathTotals.set(row.path, (pathTotals.get(row.path) || 0) + row.count);
    referrerTotals.set(row.referrer, (referrerTotals.get(row.referrer) || 0) + row.count);
  }
  for (const row of clicks) {
    outboundClicks += row.count;
    const key = `${row.slug}\t${row.domain}`;
    outboundTotals.set(key, (outboundTotals.get(key) || 0) + row.count);
  }
  const topOutbound = [...outboundTotals.entries()]
    .map(([key, count]) => {
      const [slug, domain] = key.split('\t');
      return {slug, domain, count};
    })
    .sort((a, b) => b.count - a.count || a.slug.localeCompare(b.slug) || a.domain.localeCompare(b.domain))
    .slice(0, TOP);
  return {
    days: windowDays,
    from: dates[0],
    to: dates[dates.length - 1],
    timezone: 'UTC',
    totals: {pageviews, outboundClicks},
    topPaths: topRows(pathTotals, 'path'),
    topReferrers: topRows(referrerTotals, 'domain'),
    topOutbound,
  };
}

export function emptyTraffic(days, now = new Date()) {
  const windowDays = clampDays(days);
  const dates = datesEnding(windowDays, now);
  return {
    days: windowDays,
    from: dates[0],
    to: dates[dates.length - 1],
    timezone: 'UTC',
    totals: {pageviews: 0, outboundClicks: 0},
    topPaths: [],
    topReferrers: [],
    topOutbound: [],
  };
}
