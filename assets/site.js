(() => {
  const track = (name, params = {}) => window.basslineAnalytics?.track(name, params);
  'use strict';
  const storageKey = 'agentswipefile:saved:v1';
  const params = new URLSearchParams(location.search);
  let saved = new Set();
  try {
    const value = JSON.parse(localStorage.getItem(storageKey) || '[]');
    if (Array.isArray(value)) saved = new Set(value.filter(x => typeof x === 'string'));
  } catch {}
  const toast = document.querySelector('.toast');
  let toastTimer;
  function notify(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('visible'), 3200);
  }
  function syncSaved() {
    document.querySelectorAll('[data-save]').forEach(button => {
      const active = saved.has(button.dataset.save);
      button.setAttribute('aria-pressed', String(active));
      const label = button.querySelector('[data-save-label]');
      if (label) label.textContent = active ? 'Saved' : 'Save resource';
      if (button.classList.contains('save-button')) {
        const name = button.dataset.name || button.closest('article')?.querySelector('h2,h3')?.textContent || 'resource';
        button.setAttribute('aria-label', `${active ? 'Unsave' : 'Save'} ${name}`);
      }
    });
    document.querySelectorAll('.saved-count').forEach(count => { count.textContent = String(saved.size); });
  }
  const catalog = document.querySelector('[data-catalog]');
  const search = document.querySelector('#resource-search');
  const access = document.querySelector('#access-filter');
  const section = document.querySelector('#section-filter');
  const collectionBrowser = document.querySelector('#collection-browser');
  const collectionLabels = Object.fromEntries([...(collectionBrowser?.options || [])].filter(option=>option.value.startsWith('/collections/')).map(option=>[option.value.split('/')[2],option.textContent]));
  let legacyTopic = params.get('topic') || '';
  let resourceMetadata = {};
  try { resourceMetadata = JSON.parse(document.querySelector('#resource-metadata')?.textContent || '{}'); } catch {}
  const searchEngine = window.AgentSwipeSearch;
  const clearSearch = document.querySelector('#clear-search');
  const scores = new Map();
  const sort = document.querySelector('#resource-sort');
  const savedFilter = document.querySelector('#saved-filter');
  const cards = [...document.querySelectorAll('[data-catalog] .resource-card')];
  const jobChips = [...document.querySelectorAll('.job-filters [data-job]')];
  let job = '';
  const requestedJob = params.get('job') || '';
  if (requestedJob && requestedJob !== 'all' && jobChips.some(chip => chip.dataset.job === requestedJob)) job = requestedJob;
  const shortlist = document.querySelector('[data-shortlist]');
  const comparison = document.querySelector('[data-comparison]');
  const compareTemplates = [...document.querySelectorAll('template[data-compare-template]')];
  function updateShortlist() {
    if (!shortlist) return;
    const selected = cards.filter(card => saved.has(card.dataset.resource));
    shortlist.hidden = !onlySaved || !selected.length;
    shortlist.querySelector('[data-shortlist-count]').textContent = `${selected.length} saved in this collection`;
    const ids = selected.slice(0, 3).map(card => card.dataset.resource);
    const signature = ids.join('|');
    if (comparison.dataset.resources !== signature) {
      comparison.replaceChildren(...ids.map(id => compareTemplates.find(t => t.dataset.compareTemplate === id).content.cloneNode(true)));
      comparison.dataset.resources = signature;
    }
    shortlist.querySelector('[data-comparison-note]').textContent = selected.length > 3
      ? `Showing the first 3 of ${selected.length} saved resources in this collection. Copy shortlist includes them all.`
      : 'Source-reviewed facts. Check the official plans for current access.';
    // Reuse the resource briefs and editorial facts already rendered in the page.
    const parts = selected.map(card => {
      const id = card.dataset.resource;
      const facts = compareTemplates.find(t => t.dataset.compareTemplate === id).content;
      const brief = document.querySelector(`template[data-inspector-template="${id}"]`).content.querySelector('.inspector-brief').textContent.trim();
      const description = [...facts.querySelectorAll('dt')].map(term => `${term.textContent}: ${term.nextElementSibling.textContent}`).join('\n');
      return `## ${facts.querySelector('h3').textContent.trim()}\n${description}\nGuide: https://agentswipefile.com/resources/${id}/\n\nResearch brief:\n${brief}`;
    });
    document.querySelector('#shortlist-brief').textContent = `# My creative reference shortlist\n\nTask: [what I am making]\nBrand and goal: [add context]\n\nCompare these sources for fit, access and documented integrations. Keep source links and mark anything you cannot inspect. Do not invent pricing, capabilities or results.\n\n${parts.join('\n\n---\n\n')}`;
  }
  const originalOrder = new Map(cards.map((card, i) => [card, i]));
  let appliedSort = 'curated';
  const inspector = document.querySelector('.studio-inspector');
  const desktopSlot = document.querySelector('.studio-inspector-slot');
  const mobileSlot = document.querySelector('.studio-mobile-inspector-slot');
  const compact = window.matchMedia('(max-width: 980px)');
  let mobileOpen = false;
  let lastTrigger = null;
  let onlySaved = params.get('saved') === '1';
  if (search) search.value = params.get('q') || '';
  if (section && [...section.options].some(option => option.value === params.get('section'))) section.value = params.get('section');
  if (access && [...access.options].some(option => option.value === params.get('access'))) access.value = params.get('access');

  function markSelected() {
    cards.forEach(card => {
      const selected = card.dataset.resource === inspector?.dataset.selected && !inspector.hidden;
      card.classList.toggle('selected', selected);
      card.querySelectorAll('[data-inspect]').forEach(button => {
        button.setAttribute('aria-expanded', String(selected));
        button.setAttribute('aria-controls', 'resource-inspector');
      });
    });
  }
  function placeInspector() {
    if (!inspector) return;
    (compact.matches ? mobileSlot : desktopSlot).append(inspector);
    inspector.hidden = !cards.some(card => !card.hidden) || (compact.matches && !mobileOpen);
    markSelected();
  }
  function inspect(slug, trigger, focus = false) {
    if (!inspector) return;
    const template = [...document.querySelectorAll('template[data-inspector-template]')].find(t => t.dataset.inspectorTemplate === slug);
    if (!template) return;
    inspector.replaceChildren(template.content.cloneNode(true));
    inspector.dataset.selected = slug;
    inspector.scrollTop = 0;
    if (trigger) { track('resource_preview', {resource_id:slug}); lastTrigger = trigger; mobileOpen = true; }
    placeInspector();
    if (focus || (compact.matches && trigger)) {
      inspector.querySelector('h2')?.focus({preventScroll: true});
      if (compact.matches) inspector.scrollIntoView({block: 'start', behavior: 'auto'});
    }
  }
  if (inspector) inspector.id = 'resource-inspector';
  compact.addEventListener('change', placeInspector);

  function applyFilters() {
    if (!catalog) return;
    const query = (search?.value || '').trim();
    const mode = access?.value || 'all';
    for (const card of cards) {
      const capabilities = (card.dataset.capabilities || '').split(' ');
      const platforms = (card.dataset.platforms || '').split(' ');
      const accessMatch = mode === 'all' || (mode === 'agent' && card.dataset.access === 'agent') || (mode === 'free' && card.dataset.free === 'true') || capabilities.includes(mode) || platforms.includes(mode);
      const topicMatch = !legacyTopic || (card.dataset.subcategories || '').split(' ').includes(legacyTopic);
      const sectionMatch = !section || section.value === 'all' || (card.dataset.sections || '').split(' ').includes(section.value);
      const jobMatch = !job || card.dataset.job === job;
      const score = searchEngine ? searchEngine.score(resourceMetadata[card.dataset.resource] || {}, query, collectionLabels) : (query ? (card.dataset.search.includes(query.toLowerCase()) ? 1 : -1) : 0);
      scores.set(card,score);
      card.hidden = !(score >= 0 && (!onlySaved || saved.has(card.dataset.resource)) && accessMatch && topicMatch && sectionMatch && jobMatch);
    }
    for (const chip of jobChips) chip.setAttribute('aria-pressed', String((chip.dataset.job || '') === job));
    const visible = cards.filter(card => !card.hidden);
    const count = catalog.querySelector('#result-count');
    if (count) count.textContent = `${visible.length} ${onlySaved ? 'saved ' : ''}resource${visible.length === 1 ? '' : 's'} to explore`;
    catalog.querySelector('.empty-state').hidden = visible.length !== 0;
    savedFilter?.setAttribute('aria-pressed', String(onlySaved));
    document.querySelector('[data-saved-nav]')?.classList.toggle('active', onlySaved);
    const grid = catalog.querySelector('.resource-grid');
    const nextSort = query && (!sort || sort.value === 'curated') ? 'relevance' : sort?.value || 'curated';
    // SSR already supplies curated order. Avoid detaching loaded images on startup
    // and on every filter/save interaction; reorder only when the sort changes.
    if (nextSort !== appliedSort || nextSort === 'relevance') {
      grid.replaceChildren(...[...cards].sort((a,b) => nextSort === 'az' ? a.dataset.name.localeCompare(b.dataset.name) : nextSort === 'relevance' ? scores.get(b)-scores.get(a) || originalOrder.get(a)-originalOrder.get(b) : originalOrder.get(a) - originalOrder.get(b)));
      appliedSort = nextSort;
    }
    if (clearSearch) clearSearch.hidden = !query;
    const active = [];
    if (query) active.push('Search: '+query);
    if (mode !== 'all') active.push(access.selectedOptions[0].textContent);
    if (section && section.value !== 'all') active.push(section.selectedOptions[0].textContent);
    if (legacyTopic) active.push('Topic: '+legacyTopic.replaceAll('-',' '));
    if (onlySaved) active.push('Saved');
    const filterBar=document.querySelector('#active-filters');
    if (filterBar) {filterBar.hidden=!active.length;filterBar.querySelector('#filter-summary').textContent=active.join(' · ');}
    const url = new URL(location.href);
    for(const [key,value] of [['q',query],['access',mode==='all'?'':mode],['section',section?.value==='all'?'':section?.value || ''],['saved',onlySaved?'1':''],['job',job]]) {
      if(value)url.searchParams.set(key,value);else url.searchParams.delete(key);
    }
    if(!legacyTopic)url.searchParams.delete('topic');
    history.replaceState(null,'',url);
    if (visible.length && !visible.some(card => card.dataset.resource === inspector?.dataset.selected)) inspect(visible[0].dataset.resource);
    placeInspector();
    updateShortlist();
  }
  function reportSearch() {
    const term = search?.value.trim() || '';
    if (!term) return;
    const count = cards.filter(card => !card.hidden).length;
    track('search_results_view', {result_count: count});
    globalThis.agentSwipeMeasure?.search(term, count);
  }
  let searchTimer;
  search?.addEventListener('input', () => { applyFilters(); clearTimeout(searchTimer); searchTimer=setTimeout(reportSearch, 700); });
  access?.addEventListener('change', () => {applyFilters();track('filter_apply',{access_filter:access.value,result_count:cards.filter(c=>!c.hidden).length});globalThis.agentSwipeMeasure?.filterUsed('access', access.value);});
  sort?.addEventListener('change', () => {applyFilters();globalThis.agentSwipeMeasure?.filterUsed('sort', sort.value);});
  section?.addEventListener('change', () => {applyFilters();track('filter_apply',{section_type:section.value,result_count:cards.filter(c=>!c.hidden).length});globalThis.agentSwipeMeasure?.filterUsed('section', section.value);});
  collectionBrowser?.addEventListener('change', () => {
    const url=new URL(collectionBrowser.value,location.origin);
    if(search?.value.trim())url.searchParams.set('q',search.value.trim());
    if(access && access.value!=='all')url.searchParams.set('access',access.value);
    const collectionId = url.pathname.split('/')[2] || 'all';
    track('collection_select',{collection_id:collectionId,placement:'collection_picker',link_type:'collection'});
    globalThis.agentSwipeMeasure?.filterUsed('collection', collectionId);
    location.assign(url.href);
  });
  clearSearch?.addEventListener('click', () => {search.value='';applyFilters();search.focus();});
  savedFilter?.addEventListener('click', () => { onlySaved = !onlySaved; applyFilters(); globalThis.agentSwipeMeasure?.filterUsed('saved', onlySaved ? 'on' : 'off'); });
  document.querySelector('.job-filters')?.addEventListener('click', event => {
    const chip = event.target.closest('[data-job]');
    if (!chip) return;
    job = chip.dataset.job || '';
    applyFilters();
  });
  function resetFilters() {
    search.value = ''; access.value = 'all'; onlySaved = false; sort.value = 'curated';
    if (section) section.value = 'all';
    legacyTopic = '';
    job = '';
    const url = new URL(location.href);
    for (const key of ['topic', 'q', 'saved','access','section','job']) url.searchParams.delete(key);
    history.replaceState(null, '', url);
    applyFilters(); search.focus();
  }
  document.querySelector('#clear-filters')?.addEventListener('click', resetFilters);
  document.querySelector('#reset-filters')?.addEventListener('click', resetFilters);
  document.addEventListener('keydown', event => {
    const editing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || document.activeElement.isContentEditable;
    if (event.key === '/' && search && !editing && !event.metaKey && !event.ctrlKey && !event.altKey) { event.preventDefault(); search.focus(); }
    if (event.key === 'Escape' && compact.matches && mobileOpen && inspector?.contains(document.activeElement)) closeInspector();
  });
  function closeInspector() {
    mobileOpen = false;
    placeInspector();
    if (lastTrigger && !lastTrigger.closest('[hidden]')) lastTrigger.focus();
  }
  const copyTimers = new WeakMap();
  async function copyBrief(target, button) {
    const text = target?.textContent.trim();
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      const resourceId = button.dataset.copyTarget === 'shortlist-brief' ? 'shortlist' : inspector?.contains(button) ? inspector.dataset.selected : location.pathname.split('/')[2] || 'example';
      if (button.dataset.copyKind !== 'snippet') track('agent_brief_copy',{resource_id:resourceId});
      const snippet = button.dataset.copyKind === 'snippet' || button.dataset.copyTarget?.startsWith('starter-copy-') || button.dataset.copyTarget?.startsWith('prompt-') || button.hasAttribute?.('data-copy-inspector');
      if (snippet) globalThis.agentSwipeMeasure?.snippetCopy(globalThis.agentSwipeMeasure?.resourceIdFromCopy?.(button) || resourceId);
      let label = button.querySelector('[data-copy-label]');
      if (!label) {
        label = document.createElement('span');
        label.dataset.copyLabel = '';
        const nodes = [...button.childNodes].filter(node => node.nodeType === Node.TEXT_NODE && node.textContent.trim());
        label.textContent = nodes.map(node => node.textContent).join('').trim();
        nodes.forEach(node => node.remove());
        button.append(label);
      }
      const original = button.dataset.copyLabel || label.textContent;
      button.dataset.copyLabel = original;
      clearTimeout(copyTimers.get(button));
      label.textContent = 'Copied';
      copyTimers.set(button, setTimeout(() => { label.textContent = original; }, 3200));
      button.parentElement.querySelector('.copy-fallback')?.remove();
      notify(button.dataset.copyKind === 'snippet' ? 'Snippet copied.' : button.dataset.copyTarget === 'shortlist-brief' ? 'Shortlist copied. Add your task, brand and goal.' : 'Agent brief copied. Add your brand and goal.');
    }
    catch {
      clearTimeout(copyTimers.get(button));
      const label = button.querySelector('[data-copy-label]');
      if (label) label.textContent = button.dataset.copyLabel;
      // Keep the complete brief accessible when clipboard permission is unavailable.
      let fallback = button.parentElement.querySelector('.copy-fallback');
      if (!fallback) { fallback = document.createElement('textarea'); fallback.className = 'copy-fallback'; fallback.readOnly = true; fallback.setAttribute('aria-label', 'Agent brief to copy'); button.parentElement.append(fallback); }
      fallback.value = text; fallback.focus(); fallback.select(); notify('Brief selected. Copy it with your keyboard.');
    }
  }
  document.addEventListener('click', event => {
    const save = event.target.closest('[data-save]');
    if (save) {
      const next = new Set(saved); const id = save.dataset.save; const existed = next.has(id);
      if (existed) next.delete(id); else next.add(id);
      try { localStorage.setItem(storageKey, JSON.stringify([...next])); saved = next; }
      catch { notify('Saving is unavailable in this browser.'); return; }
      track(existed ? 'resource_unsave' : 'resource_save',{resource_id:id}); syncSaved(); applyFilters(); notify(existed ? 'Removed from saved resources.' : 'Saved in this browser.'); return;
    }
    const trigger = event.target.closest('[data-inspect]');
    if (trigger && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey && (event.button == null || event.button === 0)) {
      event.preventDefault(); inspect(trigger.dataset.inspect, trigger, event.detail === 0); return;
    }
    if (event.target.closest('.inspector-close')) { closeInspector(); return; }
    const copy = event.target.closest('[data-copy-target], [data-copy-inspector]');
    if (copy) copyBrief(copy.hasAttribute('data-copy-inspector') ? inspector.querySelector('.inspector-brief') : document.getElementById(copy.dataset.copyTarget), copy);
    const savedNav = event.target.closest('[data-saved-nav]');
    if (savedNav && location.pathname === '/' && !event.metaKey && !event.ctrlKey) {
      event.preventDefault(); onlySaved = !onlySaved; applyFilters(); globalThis.agentSwipeMeasure?.filterUsed('saved', onlySaved ? 'on' : 'off'); search.focus();
    }
  });
  syncSaved(); applyFilters();
  if (search?.value.trim()) reportSearch();
  // Scroll only the category strip: the document stays at its initial position.
  const categories = document.querySelector('.studio-categories');
  const currentCategory = categories?.querySelector('[aria-current="page"]');
  if (categories && currentCategory && compact.matches) {
    categories.scrollLeft = currentCategory.offsetLeft - categories.offsetLeft - (categories.clientWidth - currentCategory.offsetWidth) / 2;
  }

  const resourceParam = params.get('resource');
  const resourceField = document.querySelector('#resource-url');
  if (resourceParam && resourceField && /^[a-z0-9-]+$/.test(resourceParam)) resourceField.value = `${location.origin}/resources/${resourceParam}/`;
  const referralLabels = {
    'ChatGPT, Claude or another AI assistant': 'Which assistant?',
    'A newsletter': 'Which newsletter?',
    'A directory': 'Which directory?',
    'Other': 'Where exactly?'
  };
  document.querySelectorAll('form[name="suggest-resource"]').forEach(form => {
    const source = form.querySelector('[name="referral-source"]');
    const detailWrap = form.querySelector('[data-referral-detail]');
    const detail = form.querySelector('[name="referral-detail"]');
    const detailLabel = form.querySelector('[data-referral-detail-label]');
    if (!source || !detailWrap || !detail) return;
    const syncReferralDetail = () => {
      const label = referralLabels[source.value];
      const show = Boolean(label);
      detailWrap.hidden = !show;
      detail.disabled = !show;
      detail.required = show;
      if (!show) detail.value = '';
      if (detailLabel) detailLabel.textContent = label || 'Referral detail';
    };
    syncReferralDetail();
    source.addEventListener('change', syncReferralDetail);
  });
  document.querySelectorAll('form[data-contact-form]').forEach(form => form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const button = form.querySelector('[type=submit]');
    const status = form.querySelector('.form-status');
    if (button.disabled) return;
    button.disabled = true; status.textContent = 'Sending your request…';
    try {
      const payload = new URLSearchParams(new FormData(form));
      const result = await fetch('/', {method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded'}, body:payload.toString()});
      if (!result.ok) throw new Error('Submission failed');
      track('generate_lead',{form_id:form.getAttribute('name') || 'directory_contact'});
      const formName = form.getAttribute('name') || '';
      if (formName === 'suggest-resource') globalThis.agentSwipeMeasure?.submitResource();
      if (formName === 'sponsorship') globalThis.agentSwipeMeasure?.sponsorInquiry();
      location.assign(form.getAttribute('action') || '/thanks/');
    } catch { track('form_error',{form_id:form.getAttribute('name') || 'directory_contact',error_type:'submission_failed'}); status.textContent = 'Your request could not be sent. Please try again in a moment.'; button.disabled = false; }
  }));
})();
