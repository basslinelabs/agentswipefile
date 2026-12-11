/**
 * Public daily aggregates for the agent scorecard.
 * GET /api/stats/agents?days=28
 * No auth secret: the route is documented and returns counts only.
 */
import {aggregate, clampDays, emptyStats} from '../agent-measure.mjs';
import {openStore} from '../agent-store.mjs';

const HEADERS = {
  'content-type': 'application/json; charset=utf-8',
  'cache-control': 'public, max-age=120, s-maxage=120',
  'netlify-cdn-cache-control': 'public, durable, max-age=120',
  'access-control-allow-origin': '*',
  'x-content-type-options': 'nosniff',
};

export async function handleStats(request, deps = {}) {
  if (request.method === 'OPTIONS') return new Response(null, {status: 204, headers: {'access-control-allow-origin': '*', allow: 'GET, HEAD, OPTIONS'}});
  if (request.method !== 'GET' && request.method !== 'HEAD') {
    return new Response(JSON.stringify({error: 'Method not allowed'}), {status: 405, headers: {...HEADERS, allow: 'GET, HEAD, OPTIONS'}});
  }
  const days = clampDays(new URL(request.url).searchParams.get('days'));
  const now = deps.now || new Date();
  let body = emptyStats(days, now);
  try {
    const store = deps.store || openStore();
    if (store) body = await aggregate(store, days, now);
  } catch { /* fail open with empty aggregates */ }
  const payload = JSON.stringify(body);
  if (request.method === 'HEAD') return new Response(null, {status: 200, headers: HEADERS});
  return new Response(payload, {status: 200, headers: HEADERS});
}

export default function handler(request) {
  return handleStats(request);
}
