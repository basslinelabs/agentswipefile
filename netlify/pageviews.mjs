/**
 * Count human HTML pageviews after the origin responds.
 * The blob write uses waitUntil and never blocks the page.
 * Query strings, cookies, IPs, and the raw user agent are not stored.
 */
import {botFamily, normalizeContext} from './agent-measure.mjs';
import {loggedPagePath, recordPage, referrerDomain} from './traffic-measure.mjs';

export function createPageviewHandler(open) {
  return async function pageviews(request, context) {
    if (request.method !== 'GET') return;
    let url;
    try { url = new URL(request.url); } catch { return; }
    const path = loggedPagePath(url.pathname);
    if (!path) return;
    if (botFamily(request.headers.get('user-agent')) !== 'human') return;
    const referrer = referrerDomain(request.headers.get('referer'), url.hostname);
    const deploy = normalizeContext(context?.deploy?.context);
    let response;
    try {
      response = await context.next();
    } catch {
      return;
    }
    if (!response || response.status !== 200) return response;
    const type = String(response.headers.get('content-type') || '');
    if (type && !/text\/html/i.test(type)) return response;
    const entry = {path, referrer, context: deploy, now: new Date()};
    const job = (async () => {
      try {
        const store = await Promise.resolve(open());
        if (store) await recordPage(store, entry);
      } catch { /* fail open */ }
    })();
    try {
      if (typeof context.waitUntil === 'function') context.waitUntil(job);
      else job.catch(() => {});
    } catch { job.catch(() => {}); }
    return response;
  };
}
