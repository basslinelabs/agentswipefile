/**
 * Read-only Agent Swipe File MCP server.
 * Streamable HTTP via the official SDK's Web Standard transport.
 * Stateless: one server and transport per request. JSON responses, no SSE hold.
 * The catalog is the file written by scripts/build.py. This module does not fetch.
 */
import {McpServer} from '@modelcontextprotocol/sdk/server/mcp.js';
import {WebStandardStreamableHTTPServerTransport} from '@modelcontextprotocol/sdk/server/webStandardStreamableHttp.js';
import {z} from 'zod';
import catalog from './catalog.json' with {type: 'json'};
import {botFamily, callerFamily, classifyToolCall, normalizeContext} from '../agent-measure.mjs';
import {recordMcpRead, recordQueuedTools} from '../agent-store.mjs';
import {getResource, listCategories, listRecent, searchResources, toolText} from './tools.mjs';

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'POST, DELETE, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Accept, Mcp-Session-Id, Mcp-Protocol-Version, Last-Event-ID',
  'Access-Control-Expose-Headers': 'Mcp-Session-Id, Mcp-Protocol-Version',
};

const READ_ONLY = {readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false};

function jsonRpcError(status, message, extra = {}) {
  return new Response(JSON.stringify({jsonrpc: '2.0', error: {code: -32000, message}, id: null}), {
    status,
    headers: {'Content-Type': 'application/json', Allow: 'POST, DELETE, OPTIONS', ...CORS, ...extra},
  });
}

function toolResult(payload, isError = false) {
  return {content: [{type: 'text', text: toolText(payload)}], structuredContent: payload, isError};
}

export function createCatalogServer(document = catalog, observe = () => {}) {
  const note = (tool, input, payload) => {
    try { observe(classifyToolCall(document, tool, input, payload)); }
    catch { /* fail open: a counter never blocks a catalog read */ }
  };
  const server = new McpServer({
    name: 'agent-swipe-file',
    title: 'Agent Swipe File',
    version: '1.0.0',
  }, {
    instructions: 'Read-only directory catalog bundled at build time. Every result includes the resource page URL. This server cannot change the catalog or contact vendors.',
  });
  server.registerTool('search_resources', {
    title: 'Search resources',
    description: 'Search the bundled Agent Swipe File catalog by name, description, kind, id, category, or tag. Results include the directory page URL. limit is capped at 25.',
    inputSchema: {
      query: z.string().describe('Text to match. Maximum 200 characters.'),
      category: z.string().optional().describe('Optional primary category id, such as ads or ugc.'),
      limit: z.number().int().optional().describe('Maximum results. Values above 25 are capped at 25.'),
    },
    annotations: READ_ONLY,
  }, async ({query, category, limit}) => {
    const payload = searchResources(document, {query, category, limit});
    note('search_resources', {category}, payload);
    return toolResult(payload);
  });
  server.registerTool('get_resource', {
    title: 'Get resource',
    description: 'Fetch one catalog resource by its stable id (the directory slug). Includes the page URL, pricing, access, and Markdown URL.',
    inputSchema: {id: z.string().describe('Resource id, the catalog slug.')},
    annotations: READ_ONLY,
  }, async ({id}) => {
    const payload = getResource(document, {id});
    note('get_resource', {}, payload);
    return toolResult(payload, Boolean(payload.error));
  });
  server.registerTool('list_categories', {
    title: 'List categories',
    description: 'List primary categories and tags with counts from the bundled catalog.',
    annotations: READ_ONLY,
  }, async () => {
    const payload = listCategories(document);
    note('list_categories', {}, payload);
    return toolResult(payload);
  });
  server.registerTool('list_recent', {
    title: 'List recent resources',
    description: 'List catalog resources newest by lastChecked. The date is the catalog check date. limit is capped at 25.',
    inputSchema: {limit: z.number().int().optional().describe('Maximum results. Values above 25 are capped at 25.')},
    annotations: READ_ONLY,
  }, async (args = {}) => {
    const payload = listRecent(document, args || {});
    note('list_recent', {}, payload);
    return toolResult(payload);
  });
  return server;
}

function scheduleMcpLog(request, status, context, queued = []) {
  if (request.method === 'OPTIONS') return;
  const deploy = normalizeContext(context?.deployContext || process.env.CONTEXT);
  const job = (async () => {
    try { await recordQueuedTools(queued, {context: deploy, caller: callerFamily(request.headers.get('user-agent'))}); }
    catch { /* fail open */ }
    try {
      await recordMcpRead({
        path: '/mcp',
        family: botFamily(request.headers.get('user-agent')),
        status,
        context: deploy,
        now: new Date(),
      });
    } catch { /* fail open */ }
  })();
  if (typeof context?.waitUntil === 'function') context.waitUntil(job);
  else job.catch(() => {});
}

export async function handleMcp(request, context, document = catalog) {
  if (request.method === 'OPTIONS') return new Response(null, {status: 204, headers: CORS});
  if (request.method === 'GET') {
    const response = jsonRpcError(405, 'This read-only server does not offer a standalone SSE stream. Use POST.');
    scheduleMcpLog(request, response.status, context);
    return response;
  }
  const queued = [];
  const server = createCatalogServer(document, entry => { queued.push(entry); });
  const transport = new WebStandardStreamableHTTPServerTransport({
    sessionIdGenerator: undefined,
    enableJsonResponse: true,
  });
  await server.connect(transport);
  try {
    const response = await transport.handleRequest(request);
    const body = await response.text();
    const headers = new Headers(response.headers);
    for (const [key, value] of Object.entries(CORS)) headers.set(key, value);
    scheduleMcpLog(request, response.status, context, queued);
    return new Response(body, {status: response.status, statusText: response.statusText, headers});
  } finally {
    await server.close();
  }
}

export default async function netlifyHandler(request, context) {
  return handleMcp(request, {waitUntil: context?.waitUntil?.bind(context), deployContext: context?.deploy?.context || process.env.CONTEXT});
}
