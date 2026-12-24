/* First-party GA4 integration. No Google requests before analytics consent. */
(() => {
  if (window.basslineAnalytics) return;
  const sites = {
    'usebassline.com': ['G-7YVRG0R5ND', 'product'],
    'basslinelabs.com': ['G-H5KYBJGY51', 'labs'],
    'agentswipefile.com': ['G-BB0R42K5CP', 'swipefile'],
  };
  function resolveSite(hostname) {
    const host = String(hostname || '').replace(/^www\./, '');
    if (sites[host]) return sites[host];
    if (host === 'agentswipefile.netlify.app' || host.endsWith('--agentswipefile.netlify.app')) return sites['agentswipefile.com'];
    return null;
  }
  const config = resolveSite(location.hostname);
  if (!config) return;
  const [measurementId, site] = config;
  const key = 'bassline-analytics-consent-v1';
  let consent = 'unknown';
  try { consent = localStorage.getItem(key) || 'unknown'; } catch {}
  if (navigator.globalPrivacyControl === true) consent = 'denied';
  let initialized = false, lastPage = '', scrolled = false;
  const allowed = new Set(['page_view','scroll','cta_click','beta_form_start','inquiry_start','generate_lead','form_error','booking_start','appointment_booked','view_service','view_case_study','resource_preview','resource_view','resource_save','resource_unsave','agent_brief_copy','resource_documentation_click','agent_skill_click','collection_select','filter_apply','search_results_view','contact_click','search','zero_result_search','filter_used','goal_selected','resource_open','outbound_click','snippet_copy','submit_resource','sponsor_inquiry']);
  const paramKeys = new Set(['form_id','placement','service_id','resource_id','resource_name','category','collection_id','section_type','destination_host','access_filter','result_count','error_type','percent_scrolled','link_type']);
  const measurementParams = {search:['search_term'],zero_result_search:['search_term'],filter_used:['filter_name','value'],goal_selected:['goal'],resource_open:['resource_id','page'],outbound_click:['resource_id','link_domain','position','page_type'],snippet_copy:['resource_id'],submit_resource:[],sponsor_inquiry:[]};
  function searchTerm(value) {
    const stripped = String(value ?? '').replace(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi, ' ').replace(/[\u0000-\u001f]/g, ' ').replace(/\s+/g, ' ').trim();
    return Array.from(stripped).slice(0, 100).join('');
  }
  const clean = value => typeof value === 'number' ? value : String(value).replace(/[^a-zA-Z0-9_.\-/]/g, '_').slice(0,80);
  function slugFromHost(hostname) {
    const slug = String(hostname || '').replace(/^www\./, '').toLowerCase().replace(/\./g, '-');
    return /^[a-z0-9-]{1,80}$/.test(slug) ? slug : 'outbound';
  }
  function safeUrl(raw, campaign = false) {
    try {
      const url = new URL(raw, location.origin);
      const out = new URL(url.origin + url.pathname);
      if (campaign) for (const k of ['utm_source','utm_medium','utm_campaign','utm_content','utm_term']) {
        const v = url.searchParams.get(k);
        if (v && /^[a-zA-Z0-9_. -]{1,100}$/.test(v)) out.searchParams.set(k, v);
      }
      return out.href;
    } catch { return ''; }
  }
  function gtag() { window.dataLayer.push(arguments); }
  let resources={};
  try {resources=JSON.parse(document.getElementById('resource-metadata')?.textContent || '{}');} catch {}
  function track(name, params = {}) {
    if (consent !== 'granted' || !initialized || !allowed.has(name)) return;
    if (measurementParams[name]) {
      const safe = {send_to: measurementId, site_id: site, page_location: safeUrl(location.href), page_referrer: safeUrl(document.referrer)};
      for (const key of measurementParams[name]) {
        const value = params[key];
        if (value == null || value === '') continue;
        if (key === 'search_term') {
          const term = searchTerm(value);
          if (!term) return;
          safe.search_term = term;
        } else safe[key] = clean(value);
      }
      if ((name === 'search' || name === 'zero_result_search') && !safe.search_term) return;
      gtag('event', name, safe);
      return;
    }
    const resource=resources[params.resource_id];
    params={...(resource?{resource_name:resource.name,category:resource.categories[0]}:{}),collection_id:location.pathname.startsWith('/collections/')?location.pathname.split('/')[2]:'all',...params};
    const safe = {send_to: measurementId, site_id: site, page_location: safeUrl(location.href), page_referrer: safeUrl(document.referrer)};
    for (const [k,v] of Object.entries(params)) if (paramKeys.has(k) && v != null) safe[k] = clean(v);
    gtag('event', name, safe);
  }
  function page() {
    if (!initialized || consent !== 'granted' || lastPage === location.pathname) return;
    lastPage = location.pathname; scrolled = false;
    gtag('set', {page_location: safeUrl(location.href, true), page_referrer: safeUrl(document.referrer)});
    gtag('event', 'page_view', {send_to: measurementId, site_id: site, page_location: safeUrl(location.href, true), page_referrer: safeUrl(document.referrer), page_title: document.title});
    if (site === 'labs') {
      if (/^\/(ai-ops|pricing|industries)(\/|$)/.test(location.pathname)) track('view_service', {service_id: location.pathname});
      if (location.pathname.startsWith('/case-studies/')) track('view_case_study', {service_id: location.pathname.split('/')[2]});
      if (location.pathname === '/book') track('booking_start');
    }
    if (site === 'swipefile' && /^\/resources\/[^/]+\/$/.test(location.pathname)) track('resource_view', {resource_id: location.pathname.split('/')[2]});
  }
  function initialize() {
    if (initialized || consent !== 'granted') return;
    initialized = true;
    window.dataLayer = window.dataLayer || [];
    window['ga-disable-' + measurementId] = false;
    gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    gtag('js', new Date());
    gtag('config', measurementId, {send_page_view:false, allow_google_signals:false, allow_ad_personalization_signals:false, page_location:safeUrl(location.href,true), page_referrer:safeUrl(document.referrer)});
    const script = document.createElement('script'); script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + measurementId;
    document.head.append(script);
    page();
  }
  const style = document.createElement('style');
  style.textContent = '#analytics-choice{position:fixed;bottom:16px;left:16px;right:16px;max-width:520px;background:#fff;color:#17231c;border:1px solid #c7cdc8;border-radius:12px;padding:18px;z-index:2147483000;box-shadow:0 6px 30px #0002;font:14px/1.5 system-ui,sans-serif}#analytics-choice p{margin:0 0 12px}#analytics-choice a{color:inherit;text-decoration:underline}#analytics-choice .actions{display:flex;gap:10px;flex-wrap:wrap}#analytics-choice button{font:inherit;padding:8px 15px;border:1px solid #28513d;background:white;color:#17231c;border-radius:6px;cursor:pointer}#analytics-choice button:focus-visible,#analytics-settings:focus-visible{outline:3px solid #5681c9;outline-offset:3px}#analytics-choice button[data-accept]{background:#28513d;color:white}#analytics-settings{position:fixed;bottom:8px;right:10px;z-index:2147482000;background:#fff;color:#17231c;border:1px solid #c7cdc8;border-radius:6px;padding:4px 8px;font:11px system-ui,sans-serif;cursor:pointer}';
  if(site==='swipefile')style.textContent=style.textContent.replaceAll('#28513d','#1646AC').replaceAll('#17231c','#223351').replaceAll('background:#fff','background:#FFFEFA');
  document.head.append(style);
  function choose(next) {
    consent = next;
    try { localStorage.setItem(key, next); } catch {}
    document.getElementById('analytics-choice')?.remove();
    if (next === 'granted') {
      if (initialized) { window['ga-disable-' + measurementId] = false; gtag('consent','update',{analytics_storage:'granted'}); lastPage=''; page(); } else initialize();
    }
    else if (initialized) {
      gtag('consent','update',{analytics_storage:'denied'});
      window['ga-disable-' + measurementId] = true;
      for (const cookie of document.cookie.split(';')) {
        const name = cookie.trim().split('=')[0];
        if (!/^_ga($|_)/.test(name)) continue;
        for (const domain of ['', location.hostname, '.' + location.hostname.replace(/^www\./,'')]) document.cookie = name+'=; Max-Age=0; path=/'+(domain?'; domain='+domain:'');
      }
    }
  }
  function showChoice() {
    if (document.getElementById('analytics-choice')) return;
    const panel = document.createElement('section'); panel.id = 'analytics-choice'; panel.setAttribute('role','region'); panel.setAttribute('aria-label','Analytics preferences');
    panel.innerHTML = '<p>Allow analytics cookies? They help us understand visits and improve the site. We use Google Analytics. <a href="/privacy">Privacy</a></p><div class="actions"><button type="button" data-accept>Allow analytics</button><button type="button" data-decline>Decline analytics</button></div>';
    if(consent==='granted')panel.querySelector('p').firstChild.textContent='Analytics is on. You can change your choice here. We use Google Analytics to understand visits and improve the site. ';
    if(consent==='denied')panel.querySelector('p').firstChild.textContent='Analytics is off. You can keep it off or allow Google Analytics to help us improve the site. ';
    if (navigator.globalPrivacyControl === true) panel.querySelector('p').firstChild.textContent = 'Your browser privacy preference is respected. Analytics is off. ';
    panel.querySelector('[data-accept]').disabled = navigator.globalPrivacyControl === true;
    panel.querySelector('[data-accept]').onclick = () => choose('granted');
    panel.querySelector('[data-decline]').onclick = () => choose('denied');
    document.body.append(panel);
  }
  window.basslineAnalytics = {track, page, showChoice};
  const settings = document.createElement('button'); settings.type='button';settings.id='analytics-settings';settings.textContent='Analytics choices';settings.onclick=showChoice;document.body.append(settings);
  if (consent === 'granted') initialize(); else if (consent === 'unknown') showChoice();
  window.addEventListener('bassline:analytics', e => track(e.detail?.name, e.detail?.params));
  window.addEventListener('bassline:page', page);
  window.addEventListener('scroll', () => {
    const height = document.documentElement.scrollHeight - innerHeight;
    if (!scrolled && height > 0 && scrollY / height >= .9) {scrolled=true;track('scroll',{percent_scrolled:90});}
  }, {passive:true});
  const started = new WeakSet();
  document.addEventListener('focusin', e => {
    if (consent !== 'granted') return;
    const form = e.target.closest?.('form');
    if (!form || started.has(form)) return;
    if (form.closest('.waitlist')) {started.add(form);track('beta_form_start',{form_id:form.closest('.waitlist').id});}
    else if (form.matches('.booking-native-form, [data-contact-form]')) {started.add(form);track('inquiry_start',{form_id:form.getAttribute('name') || 'consulting_inquiry'});}
  });
  document.addEventListener('click', e => {
    const button = e.target.closest?.('button');
    if (site === 'labs' && button && /^(Book a free intro call|Contact us|Discuss this add-on)/.test(button.textContent.trim())) {
      track('cta_click', {placement:button.closest('.hero-actions')?'hero':button.closest('.final-cta')?'footer_cta':'offer'});
    }
    const a = e.target.closest?.('a'); if (!a) return;
    const u = new URL(a.href, location.href);
    const placement = a.closest('header,nav') ? 'navigation' : a.closest('footer') ? 'footer' : 'content';
    if (u.protocol === 'mailto:' || u.protocol === 'tel:') {track('contact_click',{link_type:u.protocol.slice(0,-1),placement});return;}
    if (site === 'product' && u.origin === location.origin && u.hash === '#waitlist') track('cta_click',{placement});
    if (site === 'labs' && u.origin === location.origin && u.pathname === '/book') track('cta_click',{placement});
    if (site === 'swipefile' && u.origin === location.origin && u.pathname === '/downloads/agentswipefile-skill.zip') track('agent_skill_click',{placement,link_type:'download'});
    if (site === 'swipefile' && u.origin === location.origin && /^\/(collections|libraries)\//.test(u.pathname)) track('collection_select',{collection_id:u.pathname.split('/')[2],placement,link_type:u.pathname.startsWith('/collections/')?'collection':'asset'});
    if (site === 'swipefile' && /^https?:$/.test(u.protocol) && u.hostname !== location.hostname) {
      if (u.hostname === 'github.com' && u.pathname.includes('agentswipefile-skill')) track('agent_skill_click',{placement,destination_host:u.hostname});
      else if (u.searchParams.get('utm_source') === 'agentswipefile') {
        const resourceId=a.closest('[data-selected]')?.dataset.selected || (location.pathname.startsWith('/resources/')?location.pathname.split('/')[2]:null) || u.searchParams.get('utm_content');
        const campaign=u.searchParams.get('utm_campaign');
        const documentation=['pricing','integration','platform-source','workflow-source'].includes(campaign);
        if (documentation) track('resource_documentation_click',{resource_id:resourceId || slugFromHost(u.hostname),destination_host:u.hostname,placement,link_type:campaign});
      }
    }
  });
})();
