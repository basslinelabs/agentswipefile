/** Local Streamable HTTP endpoint for the bundled catalog. No outbound calls. */
import {createServer} from 'node:http';
import {handleMcp} from '../netlify/functions/mcp.mjs';

const port = Number(process.env.PORT || 4174);
const server = createServer(async (req, res) => {
  try {
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const body = Buffer.concat(chunks);
    const headers = new Headers();
    for (const [key, value] of Object.entries(req.headers)) {
      if (value === undefined) continue;
      headers.set(key, Array.isArray(value) ? value.join(', ') : value);
    }
    const request = new Request(`http://127.0.0.1:${port}${req.url}`, {
      method: req.method,
      headers,
      body: req.method === 'GET' || req.method === 'HEAD' ? undefined : body,
    });
    const response = await handleMcp(request);
    res.writeHead(response.status, Object.fromEntries(response.headers));
    res.end(Buffer.from(await response.arrayBuffer()));
  } catch (error) {
    res.writeHead(500, {'Content-Type': 'application/json'});
    res.end(JSON.stringify({error: error instanceof Error ? error.message : 'Local MCP request failed.'}));
  }
});
server.listen(port, '127.0.0.1', () => {
  console.log(`Agent Swipe File MCP listening at http://127.0.0.1:${port}/mcp`);
});
