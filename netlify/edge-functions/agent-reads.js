/**
 * Edge entry for catalog, Markdown, llms, and MCP reads.
 * HTML pages are outside `pattern`, so a page load does not enter this function.
 * onError bypass serves the origin if the function throws.
 */
import {createAgentReadHandler} from '../agent-reads.mjs';
import {openStore} from '../agent-store.mjs';

export default createAgentReadHandler(openStore);

export const config = {
  pattern: '^/(?:llms\\.txt|llms-full\\.txt|catalog\\.json|api/resources\\.json|api/categories\\.json|server\\.json|resources/[a-z0-9-]+\\.md|mcp/?)$',
  onError: 'bypass',
};
