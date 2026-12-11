/**
 * Count machine-readable reads after the origin responds.
 * The blob write is scheduled with waitUntil and never blocks the response.
 * A thrown logger is discarded. This function does not read the body, the IP, or store the user agent.
 */
import {botFamily, loggedPath, normalizeContext, recordRead} from './agent-measure.mjs';

export function createAgentReadHandler(open) {
  return async function agentReads(request, context) {
    if (request.method === 'OPTIONS') return;
    let pathname = '';
    try { pathname = new URL(request.url).pathname; } catch { return; }
    const path = loggedPath(pathname);
    if (!path) return;
    const family = botFamily(request.headers.get('user-agent'));
    const deploy = normalizeContext(context?.deploy?.context);
    let response;
    try {
      response = await context.next();
    } catch {
      return;
    }
    const entry = {path, family, status: response?.status, context: deploy, now: new Date()};
    const job = (async () => {
      try {
        const store = await Promise.resolve(open());
        if (store) await recordRead(store, entry);
      } catch { /* fail open */ }
    })();
    try {
      if (typeof context.waitUntil === 'function') context.waitUntil(job);
      else job.catch(() => {});
    } catch { job.catch(() => {}); }
    return response;
  };
}
