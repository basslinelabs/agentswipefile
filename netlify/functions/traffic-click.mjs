/**
 * Cookieless outbound-click ingest.
 * POST /api/stats/click  {slug, domain}
 * Stores daily aggregates only. No cookies, no IP, no full URL.
 */
import {normalizeContext} from '../agent-measure.mjs';
import {openStore} from '../agent-store.mjs';
import {cleanDomain, cleanSlug, recordClick} from '../traffic-measure.mjs';

const HEADERS = {
  'content-type': 'application/json; charset=utf-8',
  'cache-control': 'no-store',
  'access-control-allow-origin': '*',
  'access-control-allow-methods': 'POST, OPTIONS',
  'access-control-allow-headers': 'content-type',
  'x-content-type-options': 'nosniff',
};

function json(status, body) {
  return new Response(JSON.stringify(body), {status, headers: HEADERS});
}

export async function handleClick(request, deps = {}) {
  if (request.method === 'OPTIONS') return new Response(null, {status: 204, headers: HEADERS});
  if (request.method !== 'POST') return json(405, {error: 'Method not allowed'});
  let payload = {};
  try { payload = await request.json(); } catch { return json(400, {error: 'Invalid JSON'}); }
  const slug = cleanSlug(payload?.slug);
  const domain = cleanDomain(payload?.domain);
  if (!slug || !domain) return json(400, {error: 'Invalid click'});
  const context = normalizeContext(deps.context || process.env.CONTEXT);
  try {
    const store = deps.store || openStore();
    if (store) await recordClick(store, {slug, domain, context, now: deps.now || new Date()});
  } catch { /* fail open */ }
  return new Response(null, {status: 204, headers: HEADERS});
}

export default function handler(request, context) {
  return handleClick(request, {context: context?.deploy?.context || process.env.CONTEXT});
}
