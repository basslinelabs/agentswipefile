import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const source=readFileSync(new URL('../static/site-analytics.js',import.meta.url),'utf8');
function boot(consent='denied',gpc=false){
 const elements=new Map(),scripts=[],listeners={};
 function element(tag){return {tag,textContent:'',setAttribute(){},remove(){elements.delete(this.id);},querySelector(selector){this.children??={};return this.children[selector]??={firstChild:{textContent:''}};}};}
 const document={referrer:'https://example.com/?email=private@example.com',cookie:'',documentElement:{scrollHeight:2000},createElement:element,getElementById:id=>id==='resource-metadata'?{textContent:JSON.stringify({mobbin:{name:'Mobbin',categories:['apps']}})}:elements.get(id),head:{append:e=>{if(e.tag==='script')scripts.push(e.src);}},body:{append:e=>elements.set(e.id,e)},addEventListener:(name,handler)=>listeners[name]=handler};
 const location=new URL('https://agentswipefile.com/collections/product-ui/?q=private@example.com&utm_source=qa');
 const window={addEventListener(){}};
 vm.runInNewContext(source,{window,document,location,navigator:{globalPrivacyControl:gpc},localStorage:{getItem:()=>consent,setItem(){}},URL,innerHeight:900,scrollY:0,WeakSet,Date});
 return {window,document,elements,scripts,listeners,events:()=>window.dataLayer?.map(x=>Array.from(x)).filter(x=>x[0]==='event') || []};
}
const denied=boot();
denied.window.basslineAnalytics.track('resource_save',{resource_id:'mobbin'});
assert.equal(denied.scripts.length,0);assert.equal(denied.events().length,0);
denied.window.basslineAnalytics.showChoice();
denied.elements.get('analytics-choice').querySelector('[data-accept]').onclick();
assert.equal(denied.scripts.length,1);
assert.match(denied.scripts[0],/G-BB0R42K5CP/);
denied.window.basslineAnalytics.track('resource_save',{resource_id:'mobbin',query:'private@example.com',email:'private@example.com'});
const save=denied.events().find(x=>x[1]==='resource_save')[2];
assert.equal(save.resource_name,'Mobbin');assert.equal(save.category,'apps');assert.equal(save.collection_id,'product-ui');
assert.equal(save.page_location,'https://agentswipefile.com/collections/product-ui/');
assert.equal(save.page_referrer,'https://example.com/');assert.equal(save.query,undefined);assert.equal(save.email,undefined);
denied.window.basslineAnalytics.track('unapproved_event',{});
assert.ok(!denied.events().some(x=>x[1]==='unapproved_event'));
const anchor={href:'https://mobbin.com/?utm_source=agentswipefile&utm_campaign=pricing&utm_content=mobbin',closest:()=>null};
denied.listeners.click({target:{closest:selector=>selector==='a'?anchor:null}});
assert.ok(denied.events().some(x=>x[1]==='resource_documentation_click' && x[2].link_type==='pricing'));
anchor.href='https://mobbin.com/?utm_source=agentswipefile&utm_campaign=directory&utm_content=mobbin';
denied.listeners.click({target:{closest:selector=>selector==='a'?anchor:null}});
assert.ok(denied.events().some(x=>x[1]==='resource_outbound_click' && x[2].resource_name==='Mobbin'));
denied.window.basslineAnalytics.showChoice();
denied.elements.get('analytics-choice').querySelector('[data-decline]').onclick();
const before=denied.events().length;denied.window.basslineAnalytics.track('resource_save',{resource_id:'mobbin'});
assert.equal(denied.events().length,before);
assert.equal(denied.window['ga-disable-G-BB0R42K5CP'],true);
const gpc=boot('granted',true);assert.equal(gpc.scripts.length,0);
gpc.window.basslineAnalytics.showChoice();assert.equal(gpc.elements.get('analytics-choice').querySelector('[data-accept]').disabled,true);
const granted=boot('granted');
granted.window.basslineAnalytics.track('generate_lead',{form_id:'suggest-resource',referral_source:'a post on X, a friend',referral_detail:'private@example.com newsletter'});
const lead=granted.events().find(x=>x[1]==='generate_lead')[2];
assert.equal(lead.form_id,'suggest-resource');
assert.equal(lead.referral_source,undefined);
assert.equal(lead.referral_detail,undefined);
assert.equal(lead.email,undefined);
for (const unsafe of ['linkedin','x-twitter','X / Twitter','private@example.com','a post on X, a friend, Google','','other<script>']) {
 granted.window.basslineAnalytics.track('generate_lead',{form_id:'suggest-resource',referral_source:unsafe});
 const sent=granted.events().filter(x=>x[1]==='generate_lead').at(-1)[2];
 assert.equal(sent.form_id,'suggest-resource');
 assert.equal(sent.referral_source,undefined,unsafe);
}
const site=readFileSync(new URL('../assets/site.js',import.meta.url),'utf8');
assert.match(site,/new URLSearchParams\(new FormData\(form\)\)/);
assert.match(site,/track\('generate_lead',\{form_id:form\.getAttribute\('name'\) \|\| 'directory_contact'\}\)/);
assert.doesNotMatch(site,/referral_source|referral-source|referral-detail|referral_detail|referralSources/);
assert.doesNotMatch(source,/referral_source|referralSources/);
console.log('GA4 opt-in, opt-out, GPC, resource enrichment, event classification and query privacy passed.');
