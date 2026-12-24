/**
 * Edge entry for human HTML pageviews.
 * Machine-readable files stay on the agent-reads function.
 * onError bypass serves the origin if the function throws.
 */
import {createPageviewHandler} from '../pageviews.mjs';
import {openStore} from '../agent-store.mjs';

export default createPageviewHandler(openStore);

export const config = {
  pattern: '^/(?:$|(?:[a-z0-9-]+/)*[a-z0-9-]+/?)$',
  onError: 'bypass',
};
