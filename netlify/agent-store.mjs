/** Opens the site-wide Netlify Blobs store. No API token is read from the repo. */
import {getStore} from '@netlify/blobs';
import {recordRead, recordTool, STORE_NAME} from './agent-measure.mjs';

export function openStore() {
  try {
    return getStore({name: STORE_NAME, consistency: 'strong'});
  } catch {
    return null;
  }
}

export async function recordMcpRead(entry) {
  const store = openStore();
  if (!store) return;
  await recordRead(store, entry);
}

export async function recordQueuedTools(entries, meta = {}) {
  if (!entries?.length) return;
  const store = openStore();
  if (!store) return;
  const context = meta.context;
  const now = meta.now || new Date();
  const caller = meta.caller;
  for (const entry of entries) {
    try { await recordTool(store, {...entry, context, caller, now}); }
    catch { /* fail open: one failed counter does not drop the rest */ }
  }
}
