/* Shared, local-only discovery helpers. No network requests or query telemetry. */
(() => {
  'use strict';
  const aliases = {emails:'email',websites:'website',sites:'website',site:'website',screens:'screen',flows:'flow',ads:'ad',adverts:'ad',advertising:'ad',components:'component',sections:'section',logos:'logo',fonts:'font',tokens:'token',skills:'skill',prompts:'prompt',heroes:'hero',navbars:'navigation',navbar:'navigation',nav:'navigation',footers:'footer',testimonials:'testimonial',animations:'animation',animated:'animation',motions:'motion',creators:'ugc',creator:'ugc',newsletters:'newsletter',texts:'sms',texting:'sms'};
  const stop = new Set(['a','an','and','the','for','to','with','i','need','find','me','please','library','libraries','resource','resources','tool','tools','inspiration']);
  function normalize(value) {
    return String(value || '').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/e[ -]mail/g,'email').replace(/design\s*\.\s*md/g,'designmd').replace(/text messages?/g,'sms').replace(/user[ -]generated content/g,'ugc').replace(/calls? to action/g,'cta').replace(/pricing tables?/g,'pricing').replace(/[^a-z0-9]+/g,' ').trim();
  }
  function tokens(value) {return normalize(value).split(/\s+/).filter(Boolean).map(word=>aliases[word] || word);}
  function parseQuery(value) {return [...new Set(tokens(value).filter(word=>!stop.has(word)))];}
  function score(resource, query, labels = {}) {
    const terms = parseQuery(query);
    const free = terms.includes('free');
    if (free && resource.freeAccess !== true) return -1;
    const caps=resource.capabilities || {};
    for (const capability of ['mcp','api']) if(free && terms.includes(capability) && caps[capability]?.freeAccess !== true) return -1;
    const fields = [
      [resource.name,12],[resource.url,7],[resource.description,3],[(resource.bestFor||[]).join(' '),5],
      [(resource.categories||[]).join(' '),3],[(resource.collections||[]).map(k=>labels[k]?.label || labels[k] || k).join(' '),4],
      [(resource.sectionTypes||[]).join(' '),4],[Object.entries(caps).filter(([,v])=>v.status==='documented').map(([k])=>k.replace(/([a-z])([A-Z])/g,'$1 $2')).join(' '),4],[(resource.platforms||[]).join(' '),3]
    ].map(([value,weight])=>[tokens(value),weight]);
    let total=0;
    for(const term of terms.filter(t=>t!=='free')) {
      let hit=0;
      for(const [words,weight] of fields) if(words.some(word=>word===term || term.length>=3 && word.startsWith(term))) hit+=weight;
      if(!hit)return -1;
      total+=hit;
    }
    if(normalize(resource.name)===normalize(query))total+=100;
    return total;
  }
  window.AgentSwipeSearch={normalize,parseQuery,score};
})();
