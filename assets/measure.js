/* Product events sent through the existing basslineAnalytics gtag helper. */
(() => {
  const send = (name, params = {}) => window.basslineAnalytics?.track(name, params);
  function searchTerm(value) {
    const stripped = String(value ?? '').replace(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi, ' ').replace(/[\u0000-\u001f]/g, ' ').replace(/\s+/g, ' ').trim();
    return Array.from(stripped).slice(0, 100).join('');
  }
  function pageType(pathname = location.pathname) {
    if (pathname === '/') return 'home';
    if (pathname.startsWith('/collections/')) return 'collection';
    if (pathname.startsWith('/libraries/')) return 'library';
    if (pathname.startsWith('/resources/')) return 'resource';
    if (pathname.startsWith('/guides/')) return 'guide';
    if (pathname.startsWith('/compare/')) return 'compare';
    if (pathname.startsWith('/prompts/')) return 'prompts';
    if (pathname === '/sponsor/') return 'sponsor';
    if (pathname === '/suggest/') return 'suggest';
    return 'other';
  }
  function search(term, resultCount) {
    const search_term = searchTerm(term);
    if (!search_term) return;
    send(Number(resultCount) === 0 ? 'zero_result_search' : 'search', {search_term});
  }
  function filterUsed(filterName, value) {
    send('filter_used', {filter_name: filterName, value});
  }
  function goalSelected(goal) {
    send('goal_selected', {goal});
  }
  function resourceOpen(resourceId, page) {
    send('resource_open', {resource_id: resourceId, page: page || pageType()});
  }
  function outboundClick(resourceId, linkDomain, position, pageTypeName) {
    send('outbound_click', {resource_id: resourceId, link_domain: linkDomain, position, page_type: pageTypeName || pageType()});
  }
  function snippetCopy(resourceId) {
    send('snippet_copy', {resource_id: resourceId || 'unknown'});
  }
  function submitResource() { send('submit_resource'); }
  function sponsorInquiry() { send('sponsor_inquiry'); }
  function resourceIdFromCopy(button) {
    const target = button?.dataset?.copyTarget || '';
    const starter = /^starter-copy-(.+)-\d+$/.exec(target);
    if (starter && /^[a-z0-9-]+$/.test(starter[1])) return starter[1];
    const badge = /^badge-(?:md|html)(?:-dark)?-(.+)$/.exec(target);
    if (badge && /^[a-z0-9-]+$/.test(badge[1])) return badge[1];
    const prompt = /^prompt-(.+)$/.exec(target);
    if (prompt && /^[a-z0-9-]+$/.test(prompt[1])) return prompt[1];
    const page = /^\/resources\/([a-z0-9-]+)\/$/.exec(location.pathname);
    if (page) return page[1];
    if (/^[a-z0-9-]{1,80}$/.test(target)) return target;
    return '';
  }
  function positionOf(node) {
    if (node.closest('.studio-inspector')) return 'inspector';
    if (node.closest('.resource-card')) return 'card';
    if (node.closest('.resource-hero, .resource-actions')) return 'hero';
    if (node.closest('header, nav')) return 'nav';
    if (node.closest('footer')) return 'footer';
    return 'content';
  }
  function slugFromHost(hostname) {
    const host = String(hostname || '').replace(/^www\./, '').toLowerCase();
    const slug = host.replace(/\./g, '-');
    return /^[a-z0-9-]{1,80}$/.test(slug) ? slug : '';
  }
  function resourceIdFor(node, url) {
    const selected = node.closest('[data-selected]')?.dataset.selected || '';
    const card = node.closest('[data-resource]')?.dataset.resource || '';
    const fromPath = (url.pathname.match(/^\/resources\/([a-z0-9-]+)\/$/) || [])[1] || '';
    const fromPage = (location.pathname.match(/^\/resources\/([a-z0-9-]+)\/$/) || [])[1] || '';
    const utm = url.searchParams.get('utm_content') || '';
    const candidate = [selected, card, fromPath, fromPage, utm].find(value => /^[a-z0-9-]{1,80}$/.test(value));
    return candidate || slugFromHost(url.hostname) || 'outbound';
  }
  function countOutbound(slug, domain) {
    const host = String(location.hostname || '');
    if (host === '127.0.0.1' || host === 'localhost') return;
    const body = JSON.stringify({slug, domain});
    try {
      if (navigator.sendBeacon) {
        navigator.sendBeacon('/api/stats/click', new Blob([body], {type: 'application/json'}));
        return;
      }
    } catch {}
    try {
      fetch('/api/stats/click', {method: 'POST', body, headers: {'content-type': 'application/json'}, keepalive: true, credentials: 'omit'});
    } catch {}
  }
  window.agentSwipeMeasure = {search, filterUsed, goalSelected, resourceOpen, outboundClick, snippetCopy, submitResource, sponsorInquiry, searchTerm, pageType, resourceIdFromCopy};
  document.addEventListener('change', event => {
    const chooser = event.target?.closest?.('[data-goal-chooser]');
    if (!chooser) return;
    if (event.target.value) goalSelected(event.target.value);
  });
  document.addEventListener('click', event => {
    const link = event.target?.closest?.('a[href]');
    if (!link) return;
    let url;
    try { url = new URL(link.href, location.href); } catch { return; }
    if (url.origin === location.origin && /^\/resources\/[a-z0-9-]+\/$/.test(url.pathname)) {
      resourceOpen(url.pathname.split('/')[2], pageType());
      return;
    }
    if (url.protocol !== 'http:' && url.protocol !== 'https:') return;
    if (url.hostname === location.hostname) return;
    const slug = resourceIdFor(link, url);
    const domain = String(url.hostname || '').replace(/^www\./, '').toLowerCase();
    outboundClick(slug, domain, positionOf(link), pageType());
    countOutbound(slug, domain);
  });
})();
