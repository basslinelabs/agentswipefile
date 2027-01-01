"""Static publication: HTML, JSON, and Markdown from one editorial catalog."""
from pathlib import Path
from functools import lru_cache
from PIL import Image
from urllib.parse import urlparse
from datetime import date, datetime
import html
import json
import os
import shutil
import re
import hashlib
import gzip
import subprocess
import sys
import display
import starter_prompts
import built_with
import related as related_links
from growth_kit import agents_page_body,badges_page_body,newsletter_block,pack_index_body,pack_page_body,privacy_newsletter_note,robots_txt,write_machine_files

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('BUILD_DIR',str(ROOT/'dist'))).resolve()
SITE=os.environ.get('SITE_URL','https://agentswipefile.com').rstrip('/')
ENTITY_SENTENCE='Agent Swipe File is a curated directory of creative reference libraries for people and AI agents.'
RES=json.loads((ROOT/'data/resources.json').read_text())
PUBLICATION=json.loads((ROOT/'data/publication.json').read_text())
STUDIO_ORDER=['inspicado','mobbin','bassline','refero','posts-design','foreplay','really-good-emails','email-love','deck-gallery','getdesign-ai']
RES=sorted(RES,key=lambda r:STUDIO_ORDER.index(r['slug']) if r['slug'] in STUDIO_ORDER else len(STUDIO_ORDER))
SUBCATEGORIES=json.loads((ROOT/'data/subcategories.json').read_text())
COLLECTIONS=json.loads((ROOT/'data/collections.json').read_text())
SECTION_TYPES=json.loads((ROOT/'data/section-types.json').read_text())

def load_resource_seo():
 """Optional per-slug search title, meta description, H1, subtitle, and direct answer.
 Slugs absent from the file keep the catalog heading and description."""
 path=ROOT/'data/resource-seo.json'
 if not path.exists():return {}
 raw=json.loads(path.read_text())
 if not isinstance(raw,dict):raise SystemExit('data/resource-seo.json must be an object keyed by resource slug')
 allowed={'title','description','h1','subtitle','directAnswer'}
 known={r['slug'] for r in RES}
 for slug,entry in raw.items():
  if slug not in known:raise SystemExit(f'data/resource-seo.json has unknown slug {slug}')
  if not isinstance(entry,dict):raise SystemExit(f'data/resource-seo.json {slug} must be an object')
  extra=sorted(set(entry)-allowed)
  if extra:raise SystemExit(f'data/resource-seo.json {slug} has unsupported fields: {", ".join(extra)}')
  for key in ('title','description','h1'):
   value=entry.get(key)
   if not isinstance(value,str) or not value.strip():raise SystemExit(f'data/resource-seo.json {slug} needs a {key}')
  if 'Agent Swipe File' in entry['title']:raise SystemExit(f'data/resource-seo.json {slug} title should omit the site suffix')
  if len(entry['description'])>155:raise SystemExit(f'data/resource-seo.json {slug} description is {len(entry["description"])} characters')
  for key in ('subtitle','directAnswer'):
   if key in entry and (not isinstance(entry[key],str) or not entry[key].strip()):raise SystemExit(f'data/resource-seo.json {slug} {key} must be text')
 return raw

def known_guide_slugs(guides):
 """Short notes plus the longer guide pages. Landing pages are imported lazily."""
 slugs={item[0] for item in guides}
 import landing_pages
 for page in landing_pages.PAGES:
  parts=page['path'].strip('/').split('/')
  if len(parts)==2 and parts[0]=='guides':slugs.add(parts[1])
 import sms_marketing_examples
 sms=sms_marketing_examples.PATH.strip('/').split('/')
 if len(sms)==2 and sms[0]=='guides':slugs.add(sms[1])
 import examples_pages
 slugs.update(examples_pages.SLUGS)
 return slugs

def validate_page_figure(page,figure):
 keys={'src','width','height','alt','caption'}
 if not isinstance(figure,dict):raise SystemExit(f'data/page-seo.json {page} figure must be an object')
 extra=sorted(set(figure)-keys)
 missing=sorted(keys-set(figure))
 if extra or missing:raise SystemExit(f'data/page-seo.json {page} figure needs src, width, height, alt, and caption')
 src=figure['src']
 if not isinstance(src,str) or not src.startswith('/images/'):raise SystemExit(f'data/page-seo.json {page} figure src must be an /images/ path')
 for key in ('alt','caption'):
  value=figure[key]
  if not isinstance(value,str) or not value.strip():raise SystemExit(f'data/page-seo.json {page} figure {key} must be text')
  if '\u2014' in value:raise SystemExit(f'data/page-seo.json {page} figure {key} contains an em dash')
 for key in ('width','height'):
  value=figure[key]
  if isinstance(value,bool) or not isinstance(value,int) or value<=0:raise SystemExit(f'data/page-seo.json {page} figure {key} must be a positive integer')
 actual=image_dimensions(src)
 if (figure['width'],figure['height'])!=actual:raise SystemExit(f'data/page-seo.json {page} figure is {figure["width"]}x{figure["height"]} but the file is {actual[0]}x{actual[1]}')

def load_page_seo(guides):
 """Optional search title, meta description, H1, share image, explainer figure, and guide dates.
 Paths absent from the file keep the built-in heading and description.
 Image fields can stand alone. Text fields stay required together when any one is set.
 Guide published and modified are YYYY-MM-DD days. A missing day is omitted from Article schema."""
 path=ROOT/'data/page-seo.json'
 if not path.exists():return {}
 raw=json.loads(path.read_text())
 if not isinstance(raw,dict):raise SystemExit('data/page-seo.json must be an object keyed by page path')
 guide_slugs=known_guide_slugs(guides)
 library_fields={'title','description','h1'}
 guide_fields={'description'}
 asset_fields={'image','imageAlt','figure'}
 date_fields={'published','modified'}
 day=re.compile(r'\d{4}-\d{2}-\d{2}')
 volume=re.compile(r'search volume|DataForSEO|searches/mo',re.I)
 for page,entry in raw.items():
  parts=page.strip('/').split('/')
  if len(parts)==2 and parts[0]=='libraries' and parts[1] in CATEGORIES:allowed=library_fields|asset_fields
  elif len(parts)==2 and parts[0]=='guides' and parts[1] in guide_slugs:allowed=guide_fields|asset_fields|date_fields
  else:raise SystemExit(f'data/page-seo.json has unsupported path {page}')
  if not isinstance(entry,dict):raise SystemExit(f'data/page-seo.json {page} must be an object')
  extra=sorted(set(entry)-allowed)
  if extra:raise SystemExit(f'data/page-seo.json {page} has unsupported fields: {", ".join(extra)}')
  text_fields=library_fields if parts[0]=='libraries' else guide_fields
  present=text_fields & set(entry)
  if present and present!=text_fields:raise SystemExit(f'data/page-seo.json {page} needs {", ".join(sorted(text_fields-present))}')
  if not present and not (asset_fields & set(entry)) and not (date_fields & set(entry)):raise SystemExit(f'data/page-seo.json {page} needs text or an image')
  for key,value in entry.items():
   if key=='figure':
    validate_page_figure(page,value)
    continue
   if key in date_fields:
    if not isinstance(value,str) or not day.fullmatch(value):raise SystemExit(f'data/page-seo.json {page} {key} must be a YYYY-MM-DD date')
    date.fromisoformat(value)
    continue
   if not isinstance(value,str) or not value.strip():raise SystemExit(f'data/page-seo.json {page} {key} must be text')
   if volume.search(value):raise SystemExit(f'data/page-seo.json {page} {key} contains a search-volume figure')
   if '\u2014' in value:raise SystemExit(f'data/page-seo.json {page} {key} contains an em dash')
  if 'published' in entry and 'modified' in entry and entry['published']>entry['modified']:raise SystemExit(f'data/page-seo.json {page} published is after modified')
  if ('image' in entry)!=('imageAlt' in entry):raise SystemExit(f'data/page-seo.json {page} image and imageAlt are a pair')
  if 'image' in entry:
   if not entry['image'].startswith('/images/'):raise SystemExit(f'data/page-seo.json {page} image must be an /images/ path')
   width,height=image_dimensions(entry['image'])
   if (width,height)!=(1200,630):raise SystemExit(f'data/page-seo.json {page} image must be 1200 by 630, got {width} by {height}')
  if 'title' in entry and 'Agent Swipe File' in entry['title']:raise SystemExit(f'data/page-seo.json {page} title should omit the site suffix')
  if 'description' in entry and len(entry['description'])>155:raise SystemExit(f'data/page-seo.json {page} description is {len(entry["description"])} characters')
 return raw

def load_resource_meta():
 """Optional per-slug meta description. Used only for HTML meta tags."""
 path=ROOT/'data/resource-meta.json'
 if not path.exists():return {}
 raw=json.loads(path.read_text())
 if not isinstance(raw,dict):raise SystemExit('data/resource-meta.json must be an object keyed by resource slug')
 by_slug={r['slug']:r for r in RES}
 for slug,meta in raw.items():
  if slug not in by_slug:raise SystemExit(f'data/resource-meta.json has unknown slug {slug}')
  if not isinstance(meta,str) or not meta.strip():raise SystemExit(f'data/resource-meta.json {slug} must be text')
  if not meta.startswith(by_slug[slug]['name']):raise SystemExit(f'data/resource-meta.json {slug} must start with the resource name')
  if not 140<=len(meta)<=158:raise SystemExit(f'data/resource-meta.json {slug} is {len(meta)} characters')
  if '\u2014' in meta:raise SystemExit(f'data/resource-meta.json {slug} contains an em dash')
 return raw

RESOURCE_SEO=load_resource_seo()
RESOURCE_META=load_resource_meta()
TODAY=date.today().isoformat()
E=lambda x:html.escape(str(x),quote=True)
CATEGORIES={
 'ads':('Ads','Ad inspiration libraries','Find the right starting point for paid-social creative. Explore official ad libraries, swipe-file tools, and collections that help you study hooks, formats, and messages.','spark'),
 'ugc':('UGC','UGC reference libraries','Study creator-led content, product demonstrations, and short-form executions. Find sources that help you shape an original script and a better creator brief.','play'),
 'emails':('Emails','Email inspiration libraries','Explore campaign archives, lifecycle examples, and email-design collections. Start with the job your message needs to do, from a welcome to a product launch.','mail'),
 'sms':('SMS','SMS campaign libraries','Find text-message references and lifecycle templates. Compare how brands use a few words, an offer, and a clear next action.','message'),
 'websites':('Websites','Website inspiration libraries','Find landing pages, full websites, and individual sections worth studying. Compare the message, the visual system, and the path to the next action.','globe'),
 'apps':('Apps','App design reference libraries','Study real screens, onboarding journeys, and interactions. Look beyond a single beautiful screen to understand the task and the states around it.','phone'),
 'social':('Social','Social content reference libraries','Explore posts, launches, share images, and creator content. Find visual and narrative starting points for your next social campaign.','layers'),
 'presentations':('Presentations','Presentation inspiration libraries','Research decks, slides, and pitch narratives. Study the sequence of the story as well as the hierarchy of each individual slide.','slides'),
 'context':('Agent context','Creative context for AI agents','Find design references, prompts, skills, and context tools that make a creative direction easier to communicate to your agent.','terminal'),
 'design':('Design assets','Design and visual reference libraries','Explore backgrounds, design collections, and visual treatments. Use them to develop an intentional direction and check the source license before using an asset.','palette')
}

def icon(name,size=20):
 paths={
 'arrow':'<path d="M7 17 17 7M6 7h11v11"/>',
 'chevron':'<path d="m9 5 7 7-7 7"/>',
 'search':'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4"/>',
 'bookmark':'<path d="M6 4h12v17l-6-4-6 4z"/>',
 'copy':'<rect x="8" y="8" width="12" height="13" rx="3"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
 'check':'<path d="m5 12 4 4L19 6"/>',
 'spark':'<path d="m12 3 2.4 6.6L21 12l-6.6 2.4L12 21l-2.4-6.6L3 12l6.6-2.4z"/>',
 'play':'<rect x="3" y="4" width="18" height="16" rx="5"/><path d="m10 8 6 4-6 4z"/>',
 'mail':'<rect x="3" y="5" width="18" height="14" rx="4"/><path d="m4 7 8 6 8-6"/>',
 'message':'<path d="M21 11a8 8 0 0 1-8 8H6l-4 3 1-7a8 8 0 0 1-1-4 9 9 0 0 1 19 0Z"/><path d="M7 10h10M7 14h6"/>',
 'globe':'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c5 5 5 13 0 18-5-5-5-13 0-18Z"/>',
 'phone':'<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M10 5h4M11 19h2"/>',
 'layers':'<path d="m12 3 10 6-10 6L2 9zM3 14l9 5 9-5M3 18l9 5 9-5"/>',
 'slides':'<rect x="3" y="4" width="18" height="13" rx="3"/><path d="M8 22l4-5 4 5M8 9h8M8 12h4"/>',
 'terminal':'<rect x="3" y="4" width="18" height="16" rx="4"/><path d="m7 9 3 3-3 3M13 15h4"/>',
 'palette':'<path d="M12 3a9 9 0 0 0 0 18h2a2 2 0 0 0 1-4 2 2 0 0 1 1-4h2a3 3 0 0 0 3-3 9 9 0 0 0-9-7Z"/><circle cx="7" cy="10" r=".5"/><circle cx="11" cy="7" r=".5"/><circle cx="16" cy="8" r=".5"/>',
 'grid':'<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>',
 'close':'<path d="m6 6 12 12M6 18 18 6"/>',
 'download':'<path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/>',
 'link':'<path d="m10 14 4-4M8 16l-1 1a4 4 0 0 1-6-6l4-4a4 4 0 0 1 6 0m2 2 1-1a4 4 0 0 1 6 6l-4 4a4 4 0 0 1-6 0"/>'
 }
 return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths.get(name,paths["spark"])}</svg>'


def brand():
 return f'<a class="brand" href="/" aria-label="Agent Swipe File home"><img class="brand-mark" src="/brand-assets/icons/logo-icon.svg" width="39" height="39" alt=""><span class="brand-name"><span class="brand-core">Agent Swipe</span> <em>File</em></span></a>'

def write(path,content):
 p=OUT/path.lstrip('/')
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(content,encoding='utf-8')

def breadcrumbs(items):
 return '<nav class="breadcrumbs" aria-label="Breadcrumb">'+''.join((f'<a href="{E(url)}">{E(label)}</a>' if url else f'<span aria-current="page">{E(label)}</span>')+(icon('chevron',12) if i<len(items)-1 else '') for i,(label,url) in enumerate(items))+'</nav>'

def page_graph(title,description,path,schemas):
 """Join publisher, site, page and editorial entities with stable canonical IDs."""
 absolute=SITE+path
 page={'@type':'WebPage','@id':absolute+'#webpage','url':absolute,'name':title,'description':description,'inLanguage':'en','isPartOf':{'@id':SITE+'/#website'},'publisher':{'@id':SITE+'/#publisher'}}
 graph=[{'@type':'Organization','@id':SITE+'/#publisher','name':'Agent Swipe File','url':SITE+'/','description':ENTITY_SENTENCE,'logo':{'@type':'ImageObject','url':SITE+'/images/publisher-mark-512.png','contentUrl':SITE+'/images/publisher-mark-512.png','width':512,'height':512,'caption':'Agent Swipe File'},'publishingPrinciples':SITE+'/about/','contactPoint':[{'@type':'ContactPoint','contactType':'Editorial corrections and removal','url':SITE+'/removal/'},{'@type':'ContactPoint','contactType':'Sponsorship','url':SITE+'/sponsor/'}]}, {'@type':'WebSite','@id':SITE+'/#website','name':'Agent Swipe File','url':SITE+'/','description':ENTITY_SENTENCE,'inLanguage':'en','publisher':{'@id':SITE+'/#publisher'},'potentialAction':{'@type':'SearchAction','target':{'@type':'EntryPoint','urlTemplate':SITE+'/?q={search_term_string}'},'query-input':'required name=search_term_string'}}]
 for original in schemas or []:
  node={k:v for k,v in original.items() if k!='@context'}
  kind=node.get('@type')
  if kind=='BreadcrumbList':
   node['@id']=absolute+'#breadcrumbs';page['breadcrumb']={'@id':node['@id']};graph.append(node)
  elif kind=='FAQPage':
   node['@id']=absolute+'#faq';graph.append(node)
  elif kind=='ItemList':
   n=1+sum(1 for existing in graph if isinstance(existing.get('@id'),str) and '#list-' in existing['@id'])
   node['@id']=absolute+f'#list-{n}';graph.append(node)
  elif kind=='HowTo':
   node['@id']=absolute+'#howto';graph.append(node);page['hasPart']={'@id':node['@id']}
  elif kind in ['WebPage','CollectionPage','AboutPage','ContactPage']:
   page.update(node);page['@id']=absolute+'#webpage'
   subject=page.get('about')
   if isinstance(subject,dict) and subject.get('@id') and len(subject)>1:
    graph.append(subject);page['about']={'@id':subject['@id']}
   if isinstance(page.get('mainEntity'),dict):
    entity=page['mainEntity'];entity['@id']=absolute+'#'+('resources' if entity.get('@type')=='ItemList' else 'article')
    if entity.get('@type')=='Article':
     entity.update(mainEntityOfPage={'@id':absolute+'#webpage'},publisher={'@id':SITE+'/#publisher'})
     entity.update(url=absolute,inLanguage='en',about=page['about'])
     entity.setdefault('image',(subject or {}).get('image',SITE+'/images/social-masthead-v1.png'))
     page['primaryImageOfPage']={'@type':'ImageObject','url':entity['image'],'contentUrl':entity['image']}
    graph.append(entity);page['mainEntity']={'@id':entity['@id']}
  else:
   node['@id']=absolute+('#source-code' if kind=='SoftwareSourceCode' else '#article')
   node['mainEntityOfPage']={'@id':absolute+'#webpage'}
   if kind=='Article':
    node['image']=node.get('image') or SITE+'/images/social-masthead-v1.png'
    node.update(publisher={'@id':SITE+'/#publisher'},url=absolute,inLanguage='en')
   graph.append(node);page['mainEntity']={'@id':node['@id']}
 if path=='/about/':
  page.update({'@type':'AboutPage','about':{'@id':SITE+'/#publisher'},'mainEntity':{'@id':SITE+'/#publisher'}})
 if path in ['/sponsor/','/removal/','/suggest/']:page['@type']='ContactPage'
 if page.get('dateModified'):
  page['lastReviewed']=page['dateModified']
  page['dateModified']=PUBLICATION['contentModifiedAt']
 for node in graph:
  if node.get('@type')=='Article':
   if path.startswith('/guides/'):
    seo=PAGE_SEO.get(path) or {}
    published=seo.get('published')
    modified=seo.get('modified')
    if published:node['datePublished']=published+'T00:00:00Z'
    else:node.pop('datePublished',None)
    if modified:node['dateModified']=modified+'T00:00:00Z'
    else:node.pop('dateModified',None)
   else:
    node['datePublished']=PUBLICATION['firstPublishedAt']
    node['dateModified']=PUBLICATION['contentModifiedAt']
 graph.append(page)
 return {'@context':'https://schema.org','@graph':graph}

def layout(title,description,body,path='/',schemas=None,noindex=False,catalog=False,document_title=None,markdown=False,share_image=None,share_alt=None):
 absolute=SITE+path
 graph=page_graph(title,description,path,schemas)
 built_with.attach_citations(graph,path,SITE)
 schema='<script type="application/ld+json">'+json.dumps(graph,ensure_ascii=False).replace('<','\\u003c')+'</script>'
 page_title=document_title or (title if 'Agent Swipe File' in title else title+' | Agent Swipe File')
 if document_title and 'Agent Swipe File' not in document_title:page_title=document_title+' | Agent Swipe File'
 article=next((n for n in graph['@graph'] if n.get('@type')=='Article'),None)
 if share_image:share_path=share_image
 elif article and article.get('image'):share_path=article['image'].removeprefix(SITE)
 else:share_path='/images/social-masthead-v1.png'
 share_width,share_height=image_dimensions(share_path)
 if not share_alt:share_alt=title if article else 'Agent Swipe File, cobalt lettering and written asset labels on a quiet ivory background'
 document=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(page_title)}</title><meta name="description" content="{E(description)}"><meta name="robots" content="{'noindex,follow' if noindex else 'index,follow,max-image-preview:large'}"><link rel="canonical" href="{E(absolute)}"><link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32x32.png" type="image/png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#1646AC"><meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:site_name" content="Agent Swipe File"><meta property="og:title" content="{E(page_title)}"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{E(absolute)}"><meta property="og:image" content="{SITE}{share_path}"><meta property="og:image:width" content="{share_width}"><meta property="og:image:height" content="{share_height}"><meta property="og:image:alt" content="{E(share_alt)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}{share_path}"><link rel="preload" href="/fonts/manrope-400-latin.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/barlow-condensed-800-italic-latin.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/site.css"><script src="/site-analytics.js" defer></script><script src="/assets/measure.js" defer></script><script src="/assets/search.js" defer></script><script src="/assets/site.js" defer></script>{schema}</head><body><a class="skip-link" href="#main">Skip to content</a><header class="site-header"><div class="header-inner">{brand()}<nav class="top-nav" aria-label="Main"><a href="/#collection">The collection</a><a href="/for-agents/">For agents</a><a href="/guides/">Field notes</a><a href="/workflows/">Workflows</a><a href="/compare/">Compare</a><a href="/prompts/">Prompts</a></nav><div class="header-actions"><a class="save-nav" href="/?saved=1#collection" aria-label="View saved resources">{icon('bookmark',18)}<span>Saved</span><span class="saved-count" aria-label="Saved resource count">0</span></a><a class="button button-small button-dark" href="/suggest/">List your product <span class="button-circle">+</span></a></div></div></header><main id="main">{body}</main><footer class="site-footer">{newsletter_block("compact")}<div class="footer-main"><div>{brand()}<p>Good references. Better starting points.</p></div><div class="footer-links"><div><span>Explore</span><a href="/#collection">The collection</a><a href="/for-agents/">For agents</a><a href="/agents/">Agent catalog</a><a href="/guides/">Field notes</a><a href="/workflows/">Workflows</a><a href="/compare/">Compare</a><a href="/prompts/">Prompts</a><a href="/packs/">Swipe packs</a><a href="/badges/">Badges</a><a href="/built-with/">Built with the catalog</a></div><div><span>Contribute</span><a href="/suggest/">List your product</a><a href="/sponsor/">Sponsorship</a><a href="/removal/">Corrections & removal</a></div><div><span>The small print</span><a href="/brand/">Brand assets</a><a href="/about/">How we curate</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></div></div></div><div class="footer-bottom"><span>© {date.today().year} Agent Swipe File</span><a href="/catalog.json">JSON catalog {icon('arrow',13)}</a></div></footer><div class="toast" role="status" aria-live="polite"></div></body></html>'''
 receipts=built_with.receipts_html(path,RES)
 if receipts:
  if '<footer class="studio-footer">' in document:document=document.replace('<footer class="studio-footer">',receipts+'<footer class="studio-footer">',1)
  elif 'guide-main' in document and '</div></div></main>' in document:document=document.replace('</div></div></main>',receipts+'</div></div></main>',1)
  else:document=document.replace('</main>',receipts+'</main>',1)

 # Public, bounded resource metadata powers local search and consent-gated reporting.
 metadata={r['slug']:{'name':r['name'],'url':r['url'],'description':r['description'],'bestFor':r['bestFor'],'categories':r['categories'],'collections':r.get('collections',[]),'sectionTypes':r.get('sectionTypes',[]),'capabilities':{key:{'status':value['status'],'freeAccess':value.get('freeAccess')} for key,value in r['workflow']['capabilities'].items()},'platforms':[p['platform'] for p in r['workflow']['platforms'] if p.get('status')=='documented' and p.get('scope')=='resource'],'freeAccess':r['workflow']['pricing']['freeAccess']} for r in RES if catalog or path=='/resources/'+r['slug']+'/'}
 metadata_json=json.dumps(metadata,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 document=document.replace('</main>',f'<script type="application/json" id="resource-metadata">{metadata_json}</script></main>')

 # The collection's first viewport needs the full layout immediately. Inlining
 # the small stylesheet removes a render-blocking round trip on cold visits.
 if catalog:
  css=(ROOT/'assets/site.css').read_text()
  css_hash=hashlib.sha256(css.encode()).hexdigest()[:12]
  document=document.replace('<link rel="stylesheet" href="/assets/site.css">',f'<style data-site-style="{css_hash}">{css}</style>')
 # Discover the first visible screenshot before parsing the full catalog.
 if path=='/':
  first=RES[0]
  first_image=image(first,eager=True,priority=True)
  responsive=re.search(r'srcset="([^"]+)" sizes="([^"]+)"',first_image)
  preload=f'<link rel="preload" as="image" imagesrcset="{responsive[1]}" imagesizes="{responsive[2]}" fetchpriority="high">'
  document=document.replace('<style data-site-style=',preload+'<style data-site-style=')
 # Versioned assets prevent a previously cached design from surviving a release.
 for asset in ['site.css','site.js','search.js','measure.js','compact.css']:
  digest=hashlib.sha256((ROOT/'assets'/asset).read_bytes()).hexdigest()[:12]
  document=document.replace('/assets/'+asset,'/assets/'+asset+'?v='+digest)
 alternate=''
 if path.startswith('/resources/') and path.endswith('/'):
  alternate=f'<link rel="alternate" type="text/markdown" href="{SITE}{path.rstrip("/")}.md" title="Markdown resource guide">'
 elif markdown:
  alternate=f'<link rel="alternate" type="text/markdown" href="{SITE}{path.rstrip("/")}.md" title="Markdown guide">'
 elif path=='/':alternate=f'<link rel="alternate" type="application/json" href="{SITE}/catalog.json" title="Structured resource catalog">'
 if path=='/':alternate+='<meta name="google-site-verification" content="7uxZNYcKQfVPm_XPs_vyyQZQEgUGGnPOor3-XGwOvxc">'
 alternate+=f'<link rel="alternate" type="application/rss+xml" href="{SITE}/feed.xml" title="New on Agent Swipe File">'
 document=document.replace('</head>',alternate+'</head>')
 # Serve lightweight previews while retaining the downloadable originals.
 def brand_preview(match):
  tag=match.group(0)
  src=re.search(r'src="([^"]+)"',tag)[1]
  if not src.startswith('/brand-assets/') or not src.endswith('.png'):return tag
  width,height=image_dimensions(src)
  stem=Path(src).stem
  candidates=[w for w in [240,480,800] if w<=width]
  srcset=', '.join(f'/images/responsive/brand-{stem}-{w}.webp {w}w' for w in candidates)
  sizes='120px' if '/avatar-' in src else '(max-width:700px) calc(100vw - 36px), 600px'
  tag=tag.replace('src="'+src+'"',f'src="/images/responsive/brand-{stem}-{candidates[-1]}.webp" srcset="{srcset}" sizes="{sizes}" decoding="async"')
  if 'width=' not in tag:tag=tag.replace('<img ',f'<img width="{width}" height="{height}" ')
  return tag
 document=re.sub(r'<img\b[^>]*>',brand_preview,document)
 document=re.sub(r'<span class="eyebrow">.*?</span>','',document)
 if catalog:
  document=re.sub(r'<header class="site-header">.*?</header>','',document)
  document=re.sub(r'<footer class="site-footer">.*?</footer>','',document)
  document=document.replace('<body>','<body class="studio-catalog">').replace('<main id="main">','<main id="main" class="studio-shell">')
 return document

def crumb_schema(items):
 return {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':label,**({'item':SITE+url} if url else {})} for i,(label,url) in enumerate(items)]}

def image(r,cls='',eager=False,priority=False,thumb=False):
 shot=(r.get('workflow') or {}).get('screenshot') or {}
 if thumb and shot.get('thumbnail'):
  src,width,height=shot['thumbnail'],640,400
  srcset=f'{src} 640w'
  return f'<img class="{cls}" src="{E(src)}" srcset="{E(srcset)}" sizes="(max-width:700px) 46vw, 280px" alt="Preview of {E(r["name"])}" width="{width}" height="{height}" loading="{"eager" if eager else "lazy"}" decoding="{"sync" if priority else "async"}" fetchpriority="{"high" if priority else "auto"}">'
 if r.get('image'):
  width,height=image_dimensions(r['image'])
  stem=Path(r['image']).stem
  srcset=', '.join(f'/images/responsive/{stem}-{w}.webp {w}w' for w in [400,800] if w<width)+f', {r["image"]} {width}w'
  sizes='(max-width:420px) calc(100vw - 52px), (max-width:700px) calc((100vw - 64px)/2), (max-width:980px) calc((100vw - 80px)/3), (max-width:1250px) calc((100vw - 570px)/2), calc((100vw - 600px)/3)'
  if cls=='full-resource-image':sizes='(max-width:700px) calc(100vw - 36px), (max-width:1100px) calc((100vw - 96px)/2), 640px'
  return f'<img class="{cls}" src="{E(r["image"])}" srcset="{E(srcset.lstrip(", "))}" sizes="{sizes}" alt="Preview of {E(r["name"])}" width="{width}" height="{height}" loading="{"eager" if eager else "lazy"}" decoding="{"sync" if priority else "async"}" fetchpriority="{"high" if priority else "auto"}">'
 return f'<div class="image-fallback {cls}">{icon(CATEGORIES[r["categories"][0]][3],48)}<span>{E(r["name"])}</span></div>'

@lru_cache(maxsize=None)
def image_dimensions(path):
 with Image.open(ROOT/'static'/path.lstrip('/')) as image:return image.size

def page_figure(seo):
 """One explainer under the page's own share image. Absent when the page has none."""
 fig=(seo or {}).get('figure')
 if not fig:return ''
 return f'<figure class="page-figure"><img src="{E(fig["src"])}" loading="lazy" decoding="async" width="{fig["width"]}" height="{fig["height"]}" alt="{E(fig["alt"])}"><figcaption>{E(fig["caption"])}</figcaption></figure>'

def editorial_byline(tag='p'):
 updated=PUBLICATION['contentModifiedAt']
 label=date.fromisoformat(updated[:10]).strftime('%B %d, %Y').replace(' 0',' ')
 inner=f'Edited by <a href="/about/">Agent Swipe File</a> · Updated <time datetime="{updated}">{label}</time>'
 if tag=='span':return f'<span class="editorial-byline">{inner}</span>'
 return f'<p class="editorial-byline">{inner}</p>'

def first_sentence(text):
 text=display.human_plain(text).strip()
 if not text:return ''
 return re.split(r'(?<=[.!?])\s+',text,maxsplit=1)[0]

def caveat_text(r):
 return display.public_text(r.get('caveat') or '').strip()

def caveat_html(r):
 text=caveat_text(r)
 return f'<p class="r-caveat">{E(text)}</p>' if text else ''

def glance_values(r):
 w=r.get('workflow') or {}
 pricing=w.get('pricing') or {}
 price=display.human_plain(pricing.get('accessLabel') or '').strip() or 'Check the source'
 if r.get('slug')=='mobbin':price='Free plan · Pro $10/mo yearly'
 access=' · '.join(a['label'] for a in r.get('access') or []) or 'Browser'
 platforms=[p['platform'] for p in w.get('platforms') or [] if p.get('scope')=='resource']
 if not platforms:works='Browser'
 else:
  shown=platforms[:4]
  extra=len(platforms)-len(shown)
  works=', '.join(shown)+(f' +{extra}' if extra else '')
 return price,access,works

def glance_html(r):
 import table_cells
 return table_cells.fact_strip_html(r)

def more_details(title,body,note=''):
 small=f'<small>{E(note)}</small>' if note else ''
 return f'<details class="r-more"><summary><span>{E(title)}</span>{small}</summary><div class="r-more-body">{body}</div></details>'

def visible_article_body(r):
 parts=[item for item in r['bestFor']]
 caveat=caveat_text(r)
 if caveat:parts.append(caveat)
 return ' '.join(parts)

def vendor_icon(r):
 return f'<img class="vendor-icon" src="{E(r["icon"])}" width="27" height="27" alt="" loading="lazy" decoding="async">' if r.get('icon') else f'<span class="vendor-initial">{E(r["name"][0])}</span>'

def asset_tags(r,cls=''):
 primary=f'<div class="asset-tags {cls}" aria-label="Asset types">'+''.join(f'<a class="asset-tag asset-tag-{c}" href="/libraries/{c}/">{E(CATEGORIES[c][0])}</a>' for c in r['categories'])+'</div>'
 secondary='<div class="resource-topic-tags" aria-label="Reference collections">'+''.join(f'<a href="/collections/{c}/">{E(COLLECTIONS[c]["label"])}</a>' for c in r.get('collections',[]))+'</div>' if r.get('collections') and 'card' not in cls else ''
 return primary+secondary

def card(r,index=0):
 badges=r['access'][1:]
 cat=' '.join(r['categories'])
 workflow=r.get('workflow',{})
 supported=[k for k,v in workflow.get('capabilities',{}).items() if v['status']=='documented']
 clients=[p['platform'].lower() for p in workflow.get('platforms',[]) if p.get('scope')=='resource']
 search=' '.join([r['name'],r['description'],r['kind']]+r['bestFor']+[CATEGORIES[c][0] for c in r['categories']]+supported+clients).lower()
 return f'''<article class="resource-card {'featured-card' if r['featured'] else ''}" data-resource="{r['slug']}" data-categories="{E(cat)}" data-search="{E(search)}" data-access="{'agent' if badges else 'browser'}" data-free="{'true' if workflow.get('pricing',{}).get('freeAccess') is True else 'false'}" data-capabilities="{E(chr(32).join(supported))}" data-platforms="{E(chr(32).join(clients))}" data-name="{E(r['name'].lower())}"><a class="card-open" href="/resources/{r['slug']}/" aria-label="Explore {E(r['name'])}"><span class="card-preview">{image(r,eager=index<2,priority=index==0,thumb=True)}{'<span class="feature-label">'+icon('spark',12)+' Featured</span>' if r['featured'] else ''}</span><span class="card-body"><span class="card-name-row"><span class="card-identity">{vendor_icon(r)}</span><span class="card-title"><h3>{E(r['name'])}</h3></span></span><p class="card-line">{E(r['description'])}</p></span></a><button class="save-button" type="button" data-save="{r['slug']}" aria-label="Save {E(r['name'])}" aria-pressed="false">{icon('bookmark',18)}</button></article>'''

CAP_LABELS={'mcp':'MCP','api':'API','figmaPlugin':'Figma','browserExtension':'Extension','markdown':'Markdown','skills':'Skills'}

def resource_capabilities(r):
 return [k for k,v in r.get('workflow',{}).get('capabilities',{}).items() if v['status']=='documented']

def is_waitlist(r):
 return r.get('workflow',{}).get('pricing',{}).get('accessLabel','').casefold() in {'early access','waitlist'}

def install_review_tag(r):
 """The reviewBeforeInstalling flag stays on the record and is not rendered."""
 return ''

def hub_review_tag(r):
 if not r.get('reviewBeforeInstalling'):return ''
 return '<span class="tag tag-context">Review before installing</span>'

def load_library_jobs():
 """Job chips for a library hub. Each catalog slug in that category has one job."""
 path=ROOT/'data/library-jobs.json'
 raw=json.loads(path.read_text())
 if not isinstance(raw,dict) or set(raw)!={'hubs'}:raise SystemExit('data/library-jobs.json needs one hubs object')
 hubs=raw['hubs']
 if not isinstance(hubs,dict) or not hubs:raise SystemExit('data/library-jobs.json hubs must be a non-empty object')
 known={r['slug']:r for r in RES}
 job_id=re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
 for hub,entry in hubs.items():
  parts=hub.strip('/').split('/')
  if len(parts)!=2 or parts[0]!='libraries' or parts[1] not in CATEGORIES:raise SystemExit(f'data/library-jobs.json has unsupported hub {hub}')
  if not isinstance(entry,dict) or set(entry)!={'jobs'}:raise SystemExit(f'{hub} needs a jobs list')
  jobs=entry['jobs']
  if not isinstance(jobs,list) or not jobs:raise SystemExit(f'{hub} jobs must be a non-empty list')
  seen_ids=set();seen_slugs=set();category=parts[1]
  members={r['slug'] for r in RES if category in r['categories']}
  for job in jobs:
   if not isinstance(job,dict) or set(job)!={'id','label','resources'}:raise SystemExit(f'{hub} each job needs id, label, and resources')
   jid,label,resources=job['id'],job['label'],job['resources']
   if not isinstance(jid,str) or not job_id.fullmatch(jid) or jid in seen_ids or jid=='all':raise SystemExit(f'{hub} job id {jid!r} is invalid or repeated')
   seen_ids.add(jid)
   if not isinstance(label,str) or not label.strip() or '\u2014' in label:raise SystemExit(f'{hub} job {jid} label must be text')
   if not isinstance(resources,list) or not resources:raise SystemExit(f'{hub} job {jid} needs resources')
   for slug in resources:
    if not isinstance(slug,str) or slug not in known:raise SystemExit(f'{hub} job {jid} has unknown slug {slug!r}')
    if category not in known[slug]['categories']:raise SystemExit(f'{hub} job {jid} slug {slug} is not in {category}')
    if slug in seen_slugs:raise SystemExit(f'{hub} slug {slug} is in more than one job')
    seen_slugs.add(slug)
  missing=sorted(members-seen_slugs)
  extra=sorted(seen_slugs-members)
  if missing or extra:raise SystemExit(f'{hub} job list does not match the {category} catalog: missing {missing} extra {extra}')
 return hubs

LIBRARY_JOBS=load_library_jobs()

def job_filter_row(key):
 """One chip row for a hub that has jobs. Empty on every other collection."""
 entry=LIBRARY_JOBS.get(f'/libraries/{key}/') if key in CATEGORIES else None
 if not entry:return '',{}
 jobs=entry['jobs']
 job_of={slug:job['id'] for job in jobs for slug in job['resources']}
 total=len(job_of)
 chips=[f'<button type="button" class="job-chip" data-job="" aria-pressed="true">All {total}</button>']
 for job in jobs:
  chips.append(f'<button type="button" class="job-chip" data-job="{E(job["id"])}" aria-pressed="false">{E(job["label"])} {len(job["resources"])}</button>')
 return f'<div class="job-filters" role="group" aria-label="Job">{"".join(chips)}</div>',job_of

def studio_card(r,index=0,show_review=False,job=''):
 caps=resource_capabilities(r)
 w=r.get('workflow',{})
 clients=[p['platform'].lower() for p in w.get('platforms',[]) if p.get('scope')=='resource' and p.get('status')=='documented']
 search=' '.join([r['name'],r['description'],r['kind']]+r['bestFor']+[CATEGORIES[c][0] for c in r['categories']]+[SUBCATEGORIES[c] for c in r.get('subcategories',[])]+[COLLECTIONS[c]['label'] for c in r.get('collections',[])]+[SECTION_TYPES[c] for c in r.get('sectionTypes',[])]+caps+clients).lower()
 job_attr=f' data-job="{E(job)}"' if job else ''
 return f'''<article class="resource-card studio-card asset-{r["categories"][0]} {'featured-card' if r['featured'] else ''}" data-resource="{r['slug']}"{job_attr} data-search="{E(search)}" data-collections="{E(' '.join(r.get('collections',[])))}" data-sections="{E(' '.join(r.get('sectionTypes',[])))}" data-subcategories="{E(' '.join(r.get('subcategories',[])))}" data-access="{'agent' if caps else 'browser'}" data-free="{'true' if w.get('pricing',{}).get('freeAccess') is True else 'false'}" data-capabilities="{' '.join(caps)}" data-platforms="{' '.join(clients)}" data-name="{E(r['name'].lower())}"><a class="card-open" href="/resources/{r['slug']}/" data-inspect="{r['slug']}" aria-label="Preview {E(r['name'])}"><span class="card-preview">{image(r,eager=index<2,priority=index==0,thumb=True)}{'<span class="feature-label">'+icon('spark',12)+' Featured</span>' if r['featured'] else ''}</span><span class="card-body"><span class="card-name-row"><span class="card-identity">{vendor_icon(r)}</span><span class="card-title"><h2>{E(r['name'])}</h2></span></span><p class="card-kind">{E(r['description'])}</p>{hub_review_tag(r) if show_review else ''}</span></a><button class="save-button" type="button" data-save="{r['slug']}" data-name="{E(r['name'])}" aria-label="Save {E(r['name'])}" aria-pressed="false">{icon('bookmark',18)}</button></article>'''

def studio_rail(active):
 counts={c:sum(c in r['categories'] for r in RES) for c in CATEGORIES}
 def link(key,label,url,glyph,count):
  return f'<a class="studio-category {"active" if key==active else ""}" href="{url}" {"aria-current=page" if key==active else ""}>{icon(glyph,18)}<span>{label}</span><small>{count}</small></a>'
 nav=link('all','The collection','/','grid',len(RES))
 for k,v in CATEGORIES.items():
  if k in ['websites','context']:
   group='web' if k=='websites' else 'agents'
   children=[(key,c) for key,c in COLLECTIONS.items() if c['group']==group]
   current=active in [key for key,_ in children]
   links=link(k,'All '+('websites' if k=='websites' else 'agent resources'),f'/libraries/{k}/',v[3],counts[k])
   links+=''.join(link(key,c['label'],f'/collections/{key}/',c['icon'],sum(key in r.get('collections',[]) for r in RES)) for key,c in children)
   nav+=f'<details class="collection-nav" {"open" if current or active=="all" and group=="web" else ""}><summary>{icon(v[3],18)}<span>{"Web & product design" if group=="web" else "For your agent"}</span>{icon("chevron",12)}</summary><div>{links}</div></details>'
   nav+=f'<span class="mobile-asset-link">{link(k,v[0],f"/libraries/{k}/",v[3],counts[k])}</span>'
  else:nav+=link(k,v[0],f'/libraries/{k}/',v[3],counts[k])
 return f'''<aside class="studio-rail"><div class="rail-identity"><a class="archive-brand" href="/" aria-label="Agent Swipe File home"><img src="/images/brand-banner-transparent-v1.webp" srcset="/images/responsive/brand-banner-transparent-v1-320.webp 320w, /images/responsive/brand-banner-transparent-v1-480.webp 480w" sizes="180px" width="1600" height="533" alt="Agent Swipe File. Good references. Better starting points."></a></div><nav class="studio-categories" aria-label="Asset types">{nav}</nav><a class="rail-saved" href="/?saved=1" data-saved-nav>{icon('bookmark',18)}<span>Saved</span><span class="saved-count">0</span></a><div class="rail-bottom"><a class="rail-skill" href="https://github.com/ramon-chanco/agentswipefile-skill?utm_source=agentswipefile&amp;utm_medium=referral&amp;utm_campaign=skill">{icon('terminal',18)} Get the free skill {icon('arrow',15)}</a><nav aria-label="More"><a href="/for-agents/">For agents</a><a href="/agents/">Agent catalog</a><a href="/packs/">Swipe packs</a><a href="/guides/">Field notes</a><a href="/workflows/">Workflows</a><a href="/compare/">Compare</a><a href="/prompts/">Prompts</a><a href="/built-with/">Built with the catalog</a><a href="/suggest/">List your product</a><a href="/sponsor/">Sponsorship</a><a href="/brand/">Brand assets</a><a href="/about/">How we curate</a></nav></div></aside>'''
def comparison_card(r):
 w=r.get('workflow',{})
 price=w.get('pricing',{}).get('summary') or r.get('pricing','Check official plans.')
 caps=', '.join(CAP_LABELS.get(k,k) for k in resource_capabilities(r)) or 'Browser'
 clients=', '.join(p['platform'] for p in w.get('platforms',[]) if p.get('scope')=='resource' and p.get('status')=='documented')
 fields=[('Best for','; '.join(r['bestFor'])),('Asset types',', '.join(CATEGORIES[c][0] for c in r['categories'])),('Connections',caps),('Pricing',price)]
 if clients:fields.insert(3,('Works with',clients))
 facts=''.join(f'<dt>{E(label)}</dt><dd>{E(value)}</dd>\n' for label,value in fields)
 return f'<article class="comparison-card">{image(r,"compare-shot",thumb=True)}<h3>{vendor_icon(r)}{E(r["name"])}</h3>\n<dl>{facts}</dl><a class="text-link" href="/resources/{r["slug"]}/">Full guide &amp; official plans {icon("arrow",14)}</a></article>'

def pricing_context(r):
 """Keep a limited free preview distinct from the price of paid access."""
 p=r.get('workflow',{}).get('pricing',{})
 if is_waitlist(r):
  headline,detail='Waitlist','See the vendor for current access.'
 elif p.get('scope')!='resource':
  headline,detail='Check the source','See the vendor for current amounts.'
 elif p.get('display'):
  headline,detail=p['display']['headline'],p['display']['detail']
 else:
  plans=p.get('plans',[])
  amounts=[re.search(r'[$€£]\s*(\d[\d,]*(?:\.\d+)?)',plan['price']) for plan in plans]
  paid=bool(p.get('paidPlansAvailable')) or any(plan.get('planType')=='paid' for plan in plans) or any(float(match[1].replace(',',''))>0 for match in amounts if match)
  preview=p.get('freeAccessType')=='limited_preview' or any('preview' in plan['name'].lower() for plan in plans)
  if p.get('freeAccess') is True:
   headline='Free preview + paid plans' if preview and paid else 'Free + paid plans' if paid else 'Limited free preview' if preview else 'Free access available'
   detail=p.get('summary') or 'Check account requirements, paid upgrades and plan limits.'
  elif plans:
   plan=plans[0]
   headline=f'{plan["name"]}: {plan["price"]}'
   detail=plan['billing']+(' · More plans available.' if len(plans)>1 else '')
  else:
   headline,detail='Check the source',p.get('summary') or 'See the vendor for current amounts.'
 headline=display.public_text(headline).rstrip('.') or 'Check the source'
 detail=display.public_text(detail).strip()
 if '. ' in detail:detail=detail.split('. ',1)[0]
 detail=detail.rstrip('.') or 'See the vendor for current amounts.'
 return f'<strong>{E(headline)}</strong><small>{E(detail)}</small>'

def pricing_plan_details(r):
 p=r.get('workflow',{}).get('pricing',{})
 plans=p.get('plans',[]) if p.get('scope')=='resource' else []
 if len(plans)<2:return ''
 items=''.join(f'<li><strong>{E(plan["name"])}</strong><span>{E(plan["price"])}</span><small>{E(plan["billing"])}</small></li>' for plan in plans)
 return f'<details class="inspector-plan-details"><summary>View {len(plans)} plan options</summary><ul>{items}</ul></details>'

def inspector_content(r):
 w=r.get('workflow',{})
 direct=[i for i in w.get('integrations',[]) if i['scope']=='resource' and i['status']=='documented']
 platforms=[p for p in w.get('platforms',[]) if p['scope']=='resource' and p['status']=='documented']
 access=install_review_tag(r)+(''.join(f'<a class="access-tag capability-{E(i["kind"])}" href="{E(i["url"])}" target="_blank" rel="noopener">{E(CAP_LABELS.get(i["kind"],i["label"]))} {icon("arrow",11)}</a>' for i in direct) or '<span class="access-tag">Browser</span>')
 clients=''.join(f'<a href="{E(p["sourceUrl"])}" target="_blank" rel="noopener">{E(p["platform"])}</a>' for p in platforms)
 pricing=w.get('pricing',{})
 price=pricing_context(r)+pricing_plan_details(r)
 platform_fact=f'<div class="inspector-fact"><dt>Works with</dt><dd class="platform-links">{clients}</dd></div>' if clients else ''
 return f'''<div class="inspector-heading">{vendor_icon(r)}<h2 tabindex="-1">{E(r['name'])}</h2><button class="inspector-close" type="button" aria-label="Close resource preview">{icon('close',19)}</button></div><a class="inspector-preview" href="/resources/{r['slug']}/" aria-label="Read the full {E(r['name'])} guide">{image(r)}</a><h3>{E(r['kind'])}</h3><p class="inspector-description">{E(r['description'])}</p>{asset_tags(r,"inspector-asset-tags")}<dl class="inspector-facts"><div class="inspector-fact"><dt>Access</dt><dd class="access-tags">{access}</dd></div>{platform_fact}<div class="inspector-fact inspector-pricing"><dt>Pricing</dt><dd>{price}<a href="{E(pricing.get('sourceUrl',r['outboundUrl']))}" target="_blank" rel="noopener">Official plans {icon('arrow',12)}</a></dd></div></dl><div class="inspector-actions"><button class="button button-blue" type="button" data-copy-inspector>{icon('copy',17)} Copy agent brief</button><a class="button button-white" href="{E(r['outboundUrl'])}" target="_blank" rel="noopener">{'Join the waitlist' if is_waitlist(r) else 'Visit resource'} {icon('arrow',16)}</a></div><a class="inspector-full-guide" href="/resources/{r['slug']}/">Full guide, plans & workflow {icon('chevron',14)}</a><div class="inspector-meta"><a href="/resources/{r['slug']}.md">Markdown {icon('arrow',11)}</a></div><pre class="inspector-brief" hidden>{E(display.public_text(r['agentPrompt']))}</pre>'''

CATEGORY_GUIDANCE={
 'ads':('Choosing an ad inspiration library','Start with the platform, product category and creative format you are researching. A useful ad library lets you study the opening, offer, proof and next action together, rather than collecting unrelated screenshots.',[
 'Use official ad libraries to inspect what a brand is running; check dates and platform coverage before treating a saved example as current.',
 'Compare swipe-file tools by saving, tagging and collaboration needs. Native MCP or API access is useful only when the documented scope includes the references you need.',
 'Use examples to develop an original brief. A visible or long-running ad is not proof that it performed well.' ],'/guides/choose-ad-inspiration/'),
 'ugc':('Choosing UGC references','Look for creator-led examples that match the communication job: demonstrating a product, explaining an objection, or showing a real use case. Study the sequence and delivery as well as the opening hook.',[
 'Separate a public inspiration gallery from a creator marketplace or content-production platform; access to one does not imply access to the other.',
 'Compare examples by format, audience and production constraints. A reference that needs a studio may not fit a phone-shot brief.',
 'Keep creator permissions, product claims and asset ownership separate from inspiration. Build a new script around your own evidence.' ],'/guides/ugc-reference-to-brief/'),
 'emails':('Choosing an email inspiration library','Start with the campaign you are building: welcome, product launch, promotion or re-engagement. A full email and its surrounding sequence tell you more than a subject line alone.',[
 'Compare campaign archives with lifecycle and design libraries. Check whether the source includes the message type, brand and surrounding context you need.',
 'If you work in Figma or an email platform, confirm the documented plugin and export scope. Browser access is different from a native integration.',
 'Study hierarchy, offer and CTA, then write for your own audience. A reference does not establish deliverability or conversion performance.' ],'/guides/email-inspiration-by-campaign/'),
 'sms':('Choosing SMS campaign references','SMS leaves little room for explanation. Research how a message connects the reason for sending, an offer or update, and a clear next action. Distinguish a single promotion from an automated lifecycle flow.',[
 'Check whether a library contains real campaign examples, flow templates or broader vendor documentation; they answer different questions.',
 'Compare timing, message length and landing-page context. A standalone screenshot may omit earlier messages or the relationship with the subscriber.',
 'Use a reference for structure, then confirm your own consent, disclosure and messaging requirements with the relevant provider and guidance.' ],'/guides/sms-marketing-examples/'),
 'websites':('Choosing website design references','Decide whether you need a complete site, a landing page or one section. Research how the message, hierarchy and next action work together before choosing a visual treatment.',[
 'For a landing page, study the page sequence and offer. For a section, keep enough surrounding context to understand its role.',
 'Compare screenshot collections with inspectable sites and design-context tools. Check the documented export or agent-access route for your workflow.',
 'Bring your product facts, audience and constraints into the brief. Adapt a useful pattern without copying another brand’s identity or claims.' ],'/for-agents/'),
 'apps':('Choosing app and UX references','Start with a task such as onboarding, checkout or account setup. Follow the steps and states around a screen so a polished layout does not hide a missing interaction.',[
 'Look for relevant platforms and user journeys. Mobile screens, web apps and marketing pages are related references with different constraints.',
 'Check whether the library documents full flows, search, saving or a native agent connector. Confirm account and plan requirements before integrating it.',
 'Turn the reference into a brief that names the user action, empty state, error state and success state you need to support.' ],'/for-agents/'),
 'social':('Choosing social content references','Choose the post format and communication job first: an announcement, a useful explanation, a product demonstration or a visual story. Compare the idea and sequence as well as the finished artwork.',[
 'Look for sources that match the platform and format you plan to publish. A feed graphic and a short video need different reference details.',
 'If an agent will use the library, check the documented access, Markdown context and export options rather than assuming every visible example is retrievable.',
 'Use the reference to develop your own concept. Rework the message, evidence and visual system for your audience instead of copying a finished post.' ],'/for-agents/'),
 'presentations':('Choosing presentation references','Find decks that match the decision your audience needs to make. Study the narrative across slides, the evidence behind a claim and the information density of each page.',[
 'Use full-deck galleries to understand story order. A collection of isolated slides is more useful for layout and hierarchy.',
 'Compare the purpose of the deck with your own: a pitch, a product explanation and a research readout need different supporting evidence.',
 'Bring your own facts and visuals. Do not carry another company’s metrics or customer claims into your presentation.' ],'/for-agents/'),
 'context':('Choosing creative context for an agent','A good creative brief needs references plus an explanation of what to study. Choose a source that makes its access route, use case and practical limits clear.',[
 'Distinguish a native MCP, an API, a downloadable skill, Markdown context and browser-only research. Each listing labels the access the vendor publishes.',
 'Compare supported clients, account requirements and plan limits before adding a resource to an automated workflow.',
 'Describe the pattern you want to adapt, the original facts you will supply and the output you need. The free directory skill can help shortlist relevant sources.' ],'/for-agents/'),
 'design':('Choosing design assets and visual references','Decide whether you need inspiration or an asset you can actually reuse. A visual gallery can explain a direction, while a downloadable background or design file needs clear license terms.',[
 'Compare the format, dimensions and source terms with the work you are making. A public preview does not establish commercial reuse rights.',
 'Use collections to study material, color, type and composition. Name the specific choices an agent should carry into the new design.',
 'Check access and export requirements before building a workflow around a source. Keep the creator link and any required attribution with the asset.' ],'/for-agents/')
}

def category_guidance(key):
 if key=='all':return ''
 import landing_pages
 extra=landing_pages.guide_links(key)
 if key in COLLECTIONS:
  c=COLLECTIONS[key]
  return '<section class="category-guide"><h2>Choosing a useful reference</h2><p>'+E(display.public_text(c['description']))+'</p><p><a href="/for-agents/">For agents</a>'+extra+'</p></section>'
 title,intro,_points,guide=CATEGORY_GUIDANCE[key]
 # Link to an existing guide or the agent toolkit, rather than inventing a thin landing page.
 # The bullet lists stay in CATEGORY_GUIDANCE and collections.json. Hubs show the intro and the guide link.
 paired=' DTC retention programs run email and SMS together. See <a href="/guides/sms-marketing-examples/">SMS marketing examples</a>.' if key=='emails' else ''
 if key=='ugc':action='Turn a UGC reference into a brief'
 elif key=='sms':action='See SMS marketing examples for DTC brands'
 elif guide=='/for-agents/':action='Explore the agent toolkit'
 else:action='Read the related research guide'
 return f'<section class="category-guide"><h2>{E(title)}</h2><p>{E(intro)}</p><p><a href="{guide}">{action}</a> or <a href="https://github.com/ramon-chanco/agentswipefile-skill?utm_source=agentswipefile&amp;utm_medium=referral&amp;utm_campaign=skill">ask the free agent skill for a shortlist</a>.{extra}{paired}</p></section>'

def priority_pages():
 """Links in the homepage main column, before the footer."""
 links=[
  ('/libraries/presentations/','Presentation inspiration libraries'),
  ('/agents/','The catalog, for agents'),
  ('/guides/mobbin-alternatives/','Mobbin alternatives for screens and flows'),
  ('/guides/mobbin-mcp/','Mobbin MCP plans, setup, and clients'),
  ('/guides/design-inspiration-mcp/','Design inspiration MCP servers'),
  ('/guides/sms-marketing-examples/','SMS marketing examples for DTC brands'),
  ('/guides/claude-skills-for-marketing/','Claude skills for marketing, by job'),
  ('/guides/ad-swipe-file/','Ad swipe file: where to find DTC ad examples and how to keep your own'),
  ('/guides/agent-skills-directory/','Agent skills directory: browse skills, Claude Code lists, and MCP servers'),
  ('/guides/email-inspiration-by-campaign/','Email design inspiration by campaign'),
  ('/guides/frontend-design-skill/','Frontend design skill for interface work'),
  ('/guides/design-md/','DESIGN.md examples and the spec'),
  ('/guides/claude-design/','Claude Design moved into Claude'),
 ]
 items=''.join(f'<li><a href="{href}">{E(label)}</a></li>' for href,label in links)
 return f'<section class="directory-pages"><h2>Guides and library pages</h2><ul>{items}</ul></section>'

def collection(active='all',heading='The collection',summary=None,show_review=False):
 selected=[r for r in RES if active=='all' or active in r['categories'] or active in r.get('collections',[])]
 initial=selected[0]
 options=[('all','All access'),('agent','Agent access'),('free','Free access'),('mcp','MCP'),('api','API'),('figmaPlugin','Figma plugin'),('browserExtension','Browser extension'),('markdown','Markdown context'),('claude','Works with Claude'),('cursor','Works with Cursor'),('chatgpt','Works with ChatGPT'),('codex','Works with Codex')]
 label=COLLECTIONS[active]['label'] if active in COLLECTIONS else CATEGORIES[active][0] if active!='all' else 'The collection'
 desc='Creative reference libraries for you and your agent.' if active=='all' else COLLECTIONS[active]['description'] if active in COLLECTIONS else (summary if summary is not None else CATEGORIES[active][2])
 masthead=f'''<section class="archive-masthead" aria-label="About Agent Swipe File"><div class="masthead-caption"><h1>Find your next creative reference.</h1><p>{len(RES)} creative libraries, with pricing, integrations and agent access.</p><div class="masthead-actions"><a href="https://github.com/ramon-chanco/agentswipefile-skill?utm_source=agentswipefile&amp;utm_medium=referral&amp;utm_campaign=skill" class="masthead-link">Get the free agent skill {icon('arrow',15)}</a><a href="/suggest/" class="masthead-link submission-link">List your product {icon('arrow',15)}</a></div></div></section>''' if active=='all' else '' 

 access_counts={'agent':sum(bool(resource_capabilities(r)) for r in selected),'free':sum(r['workflow']['pricing']['freeAccess'] is True for r in selected)}
 for key in CAP_LABELS:access_counts[key]=sum(key in resource_capabilities(r) for r in selected)
 options=[(key,('Free library access' if key=='free' else 'Documented '+value if key in CAP_LABELS else value)) for key,value in options if key=='all' or key in access_counts and 3<=access_counts[key]<len(selected)]
 topic_filter='<label class="collection-picker"><span class="sr-only">Browse a collection</span><select id="collection-browser" aria-label="Browse a collection"><option value="/">All resources</option>'
 for group,title in [('web','Web & product design'),('agents','For your agent')]:
  topic_filter+=f'<optgroup label="{title}">'+''.join(f'<option value="/collections/{key}/" {"selected" if key==active else ""}>{E(c["label"])}</option>' for key,c in COLLECTIONS.items() if c['group']==group)+'</optgroup>'
 topic_filter+='</select></label>'
 if active=='website-sections':
  section_options=[(key,name,sum(key in r.get('sectionTypes',[]) for r in selected)) for key,name in SECTION_TYPES.items()]
  useful=[(key,name,count) for key,name,count in section_options if 3<=count<len(selected)]
  if useful:topic_filter+='<label class="section-picker"><span class="sr-only">Section type</span><select id="section-filter" aria-label="Section type"><option value="all">All section types</option>'+''.join(f'<option value="{key}">{E(name)} ({count})</option>' for key,name,count in useful)+'</select></label>'
 compare_templates=''.join(f'<template data-compare-template="{r["slug"]}">{comparison_card(r)}</template>' for r in selected)
 figure_path=f'/libraries/{active}/' if active in CATEGORIES else f'/collections/{active}/' if active in COLLECTIONS else ''
 figure=page_figure(PAGE_SEO.get(figure_path) or {}) if figure_path else ''
 shortlist=f'''<section class="shortlist-panel" data-shortlist hidden aria-label="Your saved shortlist"><div class="shortlist-heading"><div><h2>Your research shortlist</h2><p data-shortlist-count></p></div><div class="shortlist-actions"><button type="button" class="button button-white" data-copy-target="shortlist-brief">{icon('copy',16)} Copy shortlist for my agent</button></div></div><details><summary>Compare saved resources</summary><p data-comparison-note></p><div class="comparison-grid" data-comparison></div></details><pre id="shortlist-brief" hidden></pre></section>'''
 templates=''.join(f'<template data-inspector-template="{r["slug"]}">{inspector_content(r)}</template>' for r in selected)
 job_row,job_of=job_filter_row(active)
 if job_row:figure=''
 home_links=priority_pages() if active=='all' else ''
 return f'''{studio_rail(active)}<section class="studio-main" id="collection" data-catalog><div class="studio-toolbar finder"><div class="search-control"><label class="search-box">{icon('search',19)}<span class="sr-only">Search resources</span><input type="search" id="resource-search" aria-label="Search resources" placeholder="Search names, tasks or tools…" autocomplete="off"><kbd>/</kbd></label><button type="button" class="search-clear" id="clear-search" aria-label="Clear search" hidden>{icon("close",16)}</button></div><label class="access-filter"><span class="sr-only">Filter access</span><select id="access-filter" aria-label="Filter access">{''.join(f'<option value="{k}">{v}</option>' for k,v in options)}</select></label><label class="sort-label">{icon('grid',17)}<span class="sr-only">Sort resources</span><select id="resource-sort" aria-label="Sort resources"><option value="curated">Curated</option><option value="relevance">Best match</option><option value="az">Name A–Z</option></select></label>{topic_filter}</div>{masthead}<header class="studio-collection-heading {'collection-summary' if active=='all' else ''}">{breadcrumbs([("Home","/"),(label,None)]) if active!="all" else ""}{('<h1>'+E(heading)+'</h1>') if active!='all' else ''}<div><p id="result-count" aria-live="polite">{len(selected)} resources to explore</p><button type="button" class="saved-filter" id="saved-filter" aria-pressed="false">{icon('bookmark',15)} Saved</button></div>{'<p class="category-description">'+E(desc)+'</p>' if active!='all' else ''}</header><div class="active-filters" id="active-filters" hidden aria-label="Applied filters"><span id="filter-summary"></span><button type="button" id="reset-filters">Clear all</button></div>{figure}{shortlist}<div class="studio-mobile-inspector-slot"></div>{job_row}<div class="resource-grid studio-grid">{''.join(studio_card(r,i,show_review,job_of.get(r['slug'],'')) for i,r in enumerate(selected))}</div><div class="empty-state" hidden>{icon('search',30)}<h2>No matching resources.</h2><p>Try another search.</p><button class="button button-blue" type="button" id="clear-filters">Clear filters</button></div>{category_guidance(active)}<noscript><p class="noscript-note">Open any resource title for its complete guide. Enable JavaScript for search, filters and quick previews.</p></noscript>{home_links}<footer class="studio-footer">{newsletter_block("compact")}<p>{E(desc)}</p><nav aria-label="Directory information"><a href="https://github.com/ramon-chanco/agentswipefile-skill?utm_source=agentswipefile&amp;utm_medium=referral&amp;utm_campaign=skill">Free agent skill</a><a href="/for-agents/">Agent toolkit</a><a href="/agents/">Agent catalog</a><a href="/catalog.json">JSON catalog</a><a href="/api/resources.json">Resource feed</a><a href="/feed.xml">RSS</a><a href="/packs/">Swipe packs</a><a href="/guides/">Field notes</a><a href="/workflows/">Workflows</a><a href="/compare/">Compare</a><a href="/prompts/">Prompts</a><a href="/built-with/">Built with the catalog</a><a href="/suggest/">List your product</a><a href="/sponsor/">Sponsorship</a><a href="/brand/">Brand assets</a><a href="/about/">How we curate</a><a href="/removal/">Corrections & removal</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></nav><small>© {date.today().year} Agent Swipe File</small></footer></section><div class="studio-inspector-slot"><aside class="studio-inspector" aria-label="Resource preview" data-selected="{initial['slug']}">{inspector_content(initial)}</aside></div>{templates}{compare_templates}'''
def home():
 schema={'@type':'CollectionPage','name':'Creative reference libraries for people and AI agents','url':SITE+'/','description':ENTITY_SENTENCE,'mainEntity':item_list(RES)}
 write('/index.html',layout('Agent Swipe File | Creative Reference Libraries',ENTITY_SENTENCE,collection(heading='Creative reference libraries'),schemas=[schema],catalog=True))

def resource_logo(r):
 width,height=image_dimensions(r['icon'])
 return {'@type':'ImageObject','url':SITE+r['icon'],'contentUrl':SITE+r['icon'],'width':width,'height':height,'caption':r['name']+' logo'}

def item_list(resources):
 return {'@type':'ItemList','numberOfItems':len(resources),'itemListElement':[{'@type':'ListItem','position':i+1,'url':SITE+'/resources/'+r['slug']+'/','name':r['name'],'image':resource_logo(r),**({'description':'Featured resource'} if r['featured'] else {})} for i,r in enumerate(resources)]}

def library_markdown(key,h1,meta,items):
 """Hub twin from the same guidance, figure, jobs, and resource list the page renders."""
 import landing_pages
 seo=PAGE_SEO.get(f'/libraries/{key}/') or {}
 lines=[f'# {h1}','',meta,'']
 figure=seo.get('figure') or {}
 jobs=(LIBRARY_JOBS.get(f'/libraries/{key}/') or {}).get('jobs') or []
 if not jobs:
  if figure.get('caption'):lines+=[figure['caption'],'']
  if figure.get('alt'):lines+=[figure['alt'],'']
 if jobs:
  by_slug={resource['slug']:resource['name'] for resource in items}
  lines+=['## Jobs','']
  for job in jobs:
   names=', '.join(by_slug[slug] for slug in job['resources'])
   lines.append(f'- {job["label"]}: {names}')
  lines.append('')
 title,intro,points,guide=CATEGORY_GUIDANCE[key]
 lines+=[f'## {title}','',intro,'']
 lines+=[f'- {point}' for point in points]
 lines.append('')
 link='Turn a UGC reference into a brief' if key=='ugc' else 'See SMS marketing examples for DTC brands' if key=='sms' else 'Explore the agent toolkit' if guide=='/for-agents/' else 'Read the related research guide'
 lines.append(f'{link}: {SITE}{guide}')
 lines.append('Ask the free agent skill for a shortlist: https://github.com/ramon-chanco/agentswipefile-skill?utm_source=agentswipefile&utm_medium=referral&utm_campaign=skill')
 for href,label in landing_pages.GUIDE_LINKS.get(key,[]):
  lines.append(f'- [{label}]({SITE}{href})')
 if key=='emails':
  lines.append('DTC retention programs run email and SMS together. See SMS marketing examples: '+SITE+'/guides/sms-marketing-examples/')
 lines+=['','## Resources','']
 for resource in items:
  lines.append(f'- [{resource["name"]}]({SITE}/resources/{resource["slug"]}/): {resource["description"]}')
 lines.append('')
 return '\n'.join(lines)

def category_pages():
 for key,(label,title,desc,glyph) in CATEGORIES.items():
  seo=PAGE_SEO.get(f'/libraries/{key}/') or {}
  h1=seo.get('h1') or title
  meta=seo.get('description') or desc
  schema_name=seo.get('title') or title
  items=[r for r in RES if key in r['categories']]
  schemas=[crumb_schema([('Home','/'),(label,None)]),{'@type':'CollectionPage','name':schema_name,'url':SITE+'/libraries/'+key+'/','description':meta,'about':{'@type':'DefinedTerm','@id':SITE+'/libraries/'+key+'/#topic','name':label,'description':meta,'url':SITE+'/libraries/'+key+'/'},'mainEntity':item_list(items)}]
  write(f'/libraries/{key}/index.html',layout(h1,meta,collection(key,h1,summary=meta,show_review=True),f'/libraries/{key}/',schemas,catalog=True,markdown=True,document_title=seo.get('title'),share_image=seo.get('image'),share_alt=seo.get('imageAlt')))
  write(f'/libraries/{key}.md',library_markdown(key,h1,meta,items))

def collection_pages():
 for key,c in COLLECTIONS.items():
  items=[r for r in RES if key in r.get('collections',[])]
  assert len(items)>=3, f'Insufficient coverage for an indexable collection: {key}'
  path=f'/collections/{key}/';title=c['label']+' reference libraries'
  schemas=[crumb_schema([('Home','/'),(c['label'],None)]),{'@type':'CollectionPage','name':title,'url':SITE+path,'description':c['description'],'about':{'@type':'DefinedTerm','@id':SITE+path+'#topic','name':c['label'],'description':c['description'],'url':SITE+path},'mainEntity':item_list(items)}]
  write(path+'index.html',layout(title,c['description'],collection(key,title),path,schemas,catalog=True))

def markdown(r):
 access='\n'.join(f'- {a["label"]}: {a["url"]}' for a in r['access'])
 return f'''# {r['name']}

{r['description']}

Canonical listing: {SITE}/resources/{r['slug']}/
Official resource: {r['outboundUrl']}
Asset types: {', '.join(CATEGORIES[c][0] for c in r['categories'])}
Collections: {', '.join(COLLECTIONS[c]['label'] for c in r.get('collections',[])) or 'Browse by asset type'}
{('Section coverage: '+', '.join(SECTION_TYPES[c] for c in r.get('sectionTypes',[]))+chr(10)) if r.get('sectionTypes') else ''}
Topics: {', '.join(SUBCATEGORIES[c] for c in r.get('subcategories',[])) or 'General references'}
Resource kind: {r['kind']}

## Best for

{chr(10).join('- '+x for x in r['bestFor'])}

## Editorial note

{display.public_text(r['editorialNote'])}

## Source access

{access}

Account, plan, and pricing details can change. Follow the source for current requirements.

## Research brief for an agent

{display.public_text(r['agentPrompt'])}

## Keep the work original

Use references to understand structures and choices. Follow the source's access rules. Do not reuse another brand's assets, copy, claims, or identity without the necessary permission.

This is an editorial resource summary, not a copy of the vendor's content library. For corrections or removal: {SITE}/removal/
'''

def workflow_markdown(r):
 w=r.get('workflow',{})
 if not w:return ''
 lines=['## Workflow fit',w['primaryJob'],'',w['included'],'','## Integrations and supported platforms']
 for key,fact in w['capabilities'].items():lines.append(f'- {key}: {fact["status"]}')
 for item in w['integrations']:lines.append(f'- {item["label"]} ({item["status"]}; scope: {item["scope"]}): {item["url"]}. {display.public_text(item.get("requirements") or "")}')
 for item in w['platforms']:lines.append(f'- {item["platform"]}: {item["status"]}; scope: {item["scope"]}. Source: {item["sourceUrl"]}')
 p=w['pricing'];lines+=['','## Pricing and what is included',display.public_text(p['summary']),f'Official pricing source: {p["sourceUrl"]}']
 for plan in p['plans']:
  price=display.public_text(plan.get('price') or '')
  billing=display.public_text(plan.get('billing') or '')
  included='; '.join(item for item in (display.public_text(x) for x in plan['included']) if item)
  limits=display.public_text(plan.get('limits') or '')
  lines+=[f'### {plan["name"]}']+[line for line in ('. '.join(x for x in (price, billing) if x), included, limits) if line]
 lines+=['','## Practical limits']+['- '+item for item in (display.public_text(x) for x in w['limitations']) if item]+['',f'Source-page screenshot: {SITE}{r["image"]}','']
 return '\n'.join(lines)+'\n'

def workflow_html(r):
 """Collapsed pricing, access and client facts. Full records stay in the Markdown twin."""
 w=r.get('workflow',{})
 if not w:return '',''
 direct=[i for i in w['integrations'] if i['scope']=='resource']
 parent=[i for i in w['integrations'] if i['scope']!='resource']
 def entries(items):
  rows=[]
  for i in items:
   tag='' if i['status']=='documented' else f'<span class="tag">{E(i["status"].replace("_"," "))}</span>'
   rows.append(f'<li><div><a href="{E(i["url"])}" target="_blank" rel="noopener"><strong>{E(i["label"])}</strong></a>{tag}</div></li>')
  return ''.join(rows)
 plats=[p for p in w['platforms'] if p.get('scope')=='resource']
 shown,extra=plats[:4],max(0,len(plats)-4)
 platforms=''.join(f'<a class="tag" href="{E(p["sourceUrl"])}" target="_blank" rel="noopener">{E(p["platform"])}</a>' for p in shown)
 if extra:platforms+=f'<span class="tag">+{extra}</span>'
 p=w['pricing']
 def plan_article(plan):
  price=display.human_html(plan.get('price') or '')
  billing=display.human_html(plan.get('billing') or '')
  kept=[]
  for item in plan['included']:
   text=display.human_html(item)
   if not text:continue
   kept.append(text)
   if len(kept)==4:break
  included=''.join(f'<li>{item}</li>' for item in kept)
  return f'<article class="plan-summary"><div><h3>{E(plan["name"])}</h3>{("<strong>"+price+"</strong>") if price else ""}</div>{("<small>"+billing+"</small>") if billing else ""}<ul>{included}</ul></article>'
 plans=''.join(plan_article(plan) for plan in p['plans'])
 summary=display.human_html(first_sentence(p.get('summary') or ''))
 connections='<ul class="integration-list">'+entries(direct)+'</ul>' if direct else '<p>No connector listed.</p>'
 parent_block=f'<details class="vendor-capabilities"><summary>Connections in the wider vendor product</summary><ul class="integration-list">{entries(parent)}</ul></details>' if parent else ''
 platform_block=f'<h3>Works with</h3><div class="resource-tags">{platforms}</div>' if platforms else ''
 fit=f'<section class="r-plain workflow-panel"><h3>Connections & plugins</h3>{connections}{platform_block}{parent_block}</section>'
 pricing=f'<section class="r-plain workflow-pricing"><h3>Pricing</h3>{("<p>"+summary+"</p>") if summary else ""}<div class="plan-summaries">{plans}</div><a class="text-link" href="{E(p["sourceUrl"])}" target="_blank" rel="noopener">Check official plans</a></section>'
 note=[]
 label=display.public_text(p.get('accessLabel') or '').strip()
 if label:note.append(label)
 note+=[i['label'] for i in direct[:3]]
 return fit+pricing,' · '.join(note)

def apply_resource_seo(r,body):
 """Apply a search override without changing pages that are not in the map."""
 seo=RESOURCE_SEO.get(r['slug'])
 doc_title=None
 meta=RESOURCE_META.get(r['slug']) or r['description']
 page_name=r['name']+' resource guide'
 headline=r['name']+': reference guide and agent brief'
 if not seo:return doc_title,meta,page_name,headline,body
 subtitle=seo.get('subtitle') or r['description']
 lead=f'<h1>{E(r["name"])}</h1><p>{E(r["description"])}</p>'
 replacement=f'<h1>{E(seo["h1"])}</h1><p>{E(subtitle)}</p>'
 if seo.get('directAnswer'):replacement+=f'<p class="direct-answer">{E(seo["directAnswer"])}</p>'
 if lead not in body:raise SystemExit(f'resource SEO could not find the hero heading for {r["slug"]}')
 return seo['title'],seo['description'],seo['title'],seo['title'],body.replace(lead,replacement,1)

def mobbin_sections(r):
 """Visible definition and plan facts. Prices match mobbin.com/pricing."""
 pricing=r['workflow']['pricing']['sourceUrl']
 return (
  '<section class="r-best page-width">'
  '<h2>What is Mobbin</h2>'
  f'<p>Mobbin is a UI and UX library. {E(r["description"])}</p>'
  '<p><a href="/guides/mobbin-alternatives/">Compare Mobbin alternatives</a> for other UI libraries. '
  '<a href="/guides/mobbin-mcp/">Set up the Mobbin MCP</a> on a plan that includes it.</p>'
  '</section>'
  '<section class="r-best page-width">'
  '<h2>Pricing and free plan</h2>'
  '<p>The free plan limits apps and sites, and it does not include flows or MCP. '
  'Pro is $10 per month billed yearly for one member, and Team is $16 per member per month billed yearly.</p>'
  f'<p>Enterprise is custom. <a href="{E(pricing)}" target="_blank" rel="noopener">See the pricing page</a>.</p>'
  '</section>'
 )

def mobbin_markdown(r, guide):
 seo=RESOURCE_SEO['mobbin']
 old=f"# {r['name']}\n\n{r['description']}\n"
 new=(
  f"# {seo['h1']}\n\n{seo['subtitle']}\n\n{r['description']}\n\n"
  '## What is Mobbin\n\n'
  f"Mobbin is a UI and UX library. {r['description']}\n\n"
  f"Compare Mobbin alternatives: {SITE}/guides/mobbin-alternatives/\n\n"
  f"Set up the Mobbin MCP: {SITE}/guides/mobbin-mcp/\n\n"
  '## Pricing and free plan\n\n'
  'The free plan limits apps and sites, and it does not include flows or MCP. '
  'Pro is $10 per month billed yearly for one member, and Team is $16 per member per month billed yearly.\n\n'
  f"Enterprise is custom. Pricing page: {r['workflow']['pricing']['sourceUrl']}\n\n"
 )
 if old not in guide:raise SystemExit('mobbin markdown lead missing')
 return guide.replace(old, new, 1)

def resource_pages():
 import landing_pages
 mentioned=landing_pages.mentions()
 related_picks=related_links.assign(RES)
 by_slug={item['slug']:item for item in RES}
 for r in RES:
  crumb=[('Home','/'),(CATEGORIES[r['categories'][0]][0],'/libraries/'+r['categories'][0]+'/'),(r['name'],None)]
  related=[by_slug[slug] for slug in related_picks.get(r['slug'],[])]
  access=''.join(f'<div class="access-row"><span>{icon("terminal" if a["label"]!="Browser" else "globe",18)}<strong>{E(a["label"])}</strong></span><a href="{E(track_doc(a["url"],r["slug"]))}" target="_blank" rel="noopener">View source</a></div>' for a in r['access'])
  visit='Join the waitlist' if is_waitlist(r) else 'Visit resource'
  featured='<span class="tag tag-blue">Featured</span>' if r['featured'] else ''
  bullets=''.join(f'<li>{E(b)}</li>' for b in r['bestFor'])
  hero=f'<section class="resource-hero page-width"><div class="resource-intro"><div class="resource-type">{vendor_icon(r)}<span>{E(r["kind"])}</span>{featured}{install_review_tag(r)}</div><h1>{E(r["name"])}</h1><p>{E(r["description"])}</p><div class="resource-actions"><a class="button button-dark" href="{E(r["outboundUrl"])}" target="_blank" rel="noopener">{visit}<span class="button-circle">{icon("arrow",15)}</span></a><button type="button" class="button button-white" data-copy-target="prompt-{r["slug"]}">{icon("copy",17)} <span data-copy-label>Copy agent brief</span></button><button type="button" class="button button-white" data-save="{r["slug"]}" aria-label="Save resource" aria-pressed="false">{icon("bookmark",17)} <span data-save-label>Save resource</span></button></div></div><a class="resource-main-preview" href="{E(r["outboundUrl"])}" target="_blank" rel="noopener" aria-label="Visit {E(r["name"])}"><div class="mini-browser"><i></i><i></i><i></i><span>{E(urlparse(r["url"]).netloc.replace("www.",""))}</span></div>{image(r,"full-resource-image",eager=True,priority=True)}</a></section>'
  best=f'<section class="r-best"><h2>Best for</h2><ul class="best-for">{bullets}</ul>{caveat_html(r)}</section>'
  workflow,note=workflow_html(r)
  if r['slug']=='mobbin' and workflow:
   workflow=workflow.replace('</section><section class="r-plain workflow-pricing">','<p><a href="/guides/mobbin-mcp/">Set up the Mobbin MCP</a> for Claude, Cursor, ChatGPT, and the other clients Mobbin documents.</p></section><section class="r-plain workflow-pricing">',1)
  pricing=more_details('Pricing, access and clients',workflow,note) if workflow else ''
  brief=more_details('Agent brief',f'<div class="prompt-actions"><button type="button" class="button button-dark" data-copy-target="prompt-{r["slug"]}">{icon("copy",16)} <span data-copy-label>Copy research brief</span></button><a class="text-link" href="/resources/{r["slug"]}.md" download>Download Markdown</a></div><div class="prompt-copy" id="prompt-{r["slug"]}">{display.human_html(r["agentPrompt"])}</div>','Copy and paste into your agent')
  sources=f'<aside class="resource-facts r-links"><div class="facts-card"><h2>Sources</h2>{access}<a class="text-link" href="/removal/?resource={E(r["slug"])}">Suggest a correction</a></div></aside>'
  foot=f'<p class="r-foot page-width"><a href="/resources/{r["slug"]}.md">Markdown</a> · <a href="/catalog.json">JSON</a> · <a href="/removal/?resource={E(r["slug"])}">Suggest a correction</a> · {editorial_byline("span")}</p>'
  explain=mobbin_sections(r) if r['slug']=='mobbin' else ''
  import review
  review_block,faqs=review.review_html(r, related)
  related_guides=''
  if r['slug']!='darkugc':
   import alternatives_pages
   import examples_pages
   pairs=[]
   for href,label in alternatives_pages.RELATED.get(r['slug'],[])+examples_pages.RELATED.get(r['slug'],[]):
    if (href,label) not in pairs:pairs.append((href,label))
   if pairs:
    related_guides='<ul class="related-guides">'+''.join(f'<li><a href="{E(href)}">{E(label)}</a></li>' for href,label in pairs)+'</ul>'
  body=f'<div class="page-width">{breadcrumbs(crumb)}</div>{hero}{glance_html(r)}{explain}{review_block}<div class="resource-detail-layout r-main page-width"><div>{best}{pricing}{brief}{starter_prompts.section_html(r,icon("copy",16))}</div>{sources}</div>{foot}<section class="related-section page-width"><div class="section-heading"><div><h2>Related</h2></div></div><div class="resource-grid related-grid">{"".join(card(s) for s in related)}</div>{related_guides}</section>'
  doc_title,meta,page_name,headline,body=apply_resource_seo(r,body)
  if r['slug'] in mentioned:
   links=', '.join(f'<a href="{E(href)}">{E(label)}</a>' for href,label in mentioned[r['slug']])
   body=body.replace('<p class="r-foot page-width">',f'<p class="r-mentioned page-width">Mentioned in {links}</p><p class="r-foot page-width">',1)
  entity={'@type':'CreativeWork','@id':r['url'].rstrip('/')+'/#resource','name':r['name'],'url':r['url'],'description':r['description'],'genre':[CATEGORIES[c][0] for c in r['categories']]+[COLLECTIONS[c]['label'] for c in r.get('collections',[])]+[SECTION_TYPES[c] for c in r.get('sectionTypes',[])],'image':SITE+r['image'],'thumbnailUrl':SITE+r['icon']}
  schema={'@context':'https://schema.org','@type':'WebPage','name':page_name,'url':SITE+'/resources/'+r['slug']+'/','description':r['description'],'dateModified':r['checkedAt'],'publisher':{'@id':SITE+'/#publisher'},'about':entity,'mainEntity':{'@type':'Article','headline':headline,'description':r['description'],'dateModified':r['checkedAt'],'author':{'@id':SITE+'/#publisher'},'articleBody':visible_article_body(r),'articleSection':[CATEGORIES[c][0] for c in r['categories']],'citation':list(dict.fromkeys([r['outboundUrl'],r['workflow']['pricing']['sourceUrl']]+[a['url'] for a in r['access']]))}}
  write(f'/resources/{r["slug"]}/index.html',layout(r['name']+' Guide',meta,body,f'/resources/{r["slug"]}/',[crumb_schema(crumb),schema,starter_prompts.howto(r,SITE),review.faq_schema(faqs)],document_title=doc_title))
  guide=markdown(r).replace('## Research brief for an agent',workflow_markdown(r)+'\n## Research brief for an agent')
  guide=guide.replace('## Keep the work original',starter_prompts.markdown_block(r)+'\n## Keep the work original')
  guide=guide.replace('## Best for', review.review_md(r, related)+'\n## Best for', 1)
  if r['slug']=='mobbin':guide=mobbin_markdown(r, guide)
  write(f'/resources/{r["slug"]}.md',guide)

def track_doc(url,resource):
 from enrich_catalog import tracked
 return tracked(url,resource,'resource-docs')

def link_phrase(sentence,phrase,href):
 if sentence.count(phrase)!=1:raise SystemExit(f'expected {phrase!r} once in {sentence!r}')
 before,after=sentence.split(phrase)
 return f'{E(before)}<a href="{E(href)}">{E(phrase)}</a>{E(after)}'

def guide_frame(nav,main,label='In this guide'):
 if not nav:
  return f'<div class="guide-layout guide-layout-solo page-width"><div class="guide-main">{main}</div></div>'
 rail=f'<aside class="guide-rail"><p class="rail-label">{E(label)}</p>{nav}</aside>'
 return f'<div class="guide-layout page-width">{rail}<div class="guide-main">{main}</div></div>'

def frame_guide_content(content,label='In this guide'):
 match=re.search(r'<nav class="page-toc"[\s\S]*?</nav>',content)
 nav=match.group(0) if match else ''
 main=content.replace(nav,'',1) if nav else content
 return guide_frame(nav,main,label)

def simple_page(title,desc,content,path,eyebrow='FIELD NOTES',schemas=None,lead_html=None,markdown_body=None):
 parents=[('Field notes','/guides/')] if path.startswith('/guides/') and path!='/guides/' else [('Swipe packs','/packs/')] if path.startswith('/packs/') and path!='/packs/' else []
 crumb=[('Home','/')]+parents+[(title,None)]
 byline=editorial_byline() if any(node.get('@type')=='Article' for node in schemas or []) else ''
 tldr=lead_html if lead_html is not None else E(desc)
 seo=PAGE_SEO.get(path) or {}
 guide=bool(markdown_body) or (path.startswith('/guides/') and path!='/guides/')
 hero='text-hero page-width guide-hero' if guide else 'text-hero page-width'
 inner=frame_guide_content(content) if path.startswith('/guides/') and path!='/guides/' else f'<div class="prose page-width">{content}</div>'
 verdict_block=''
 if path.startswith('/guides/') and path!='/guides/':
  import verdict
  verdict_block=verdict.verdict_html(path, {item['slug']:item for item in RES})
 body=f'<div class="page-width">{breadcrumbs(crumb)}</div><section class="{hero}"><span class="eyebrow">{E(eyebrow)}</span><h1>{E(title)}</h1><p class="tldr">{tldr}</p>{verdict_block}{byline}</section>{inner}'
 write(path+'index.html',layout(title,desc,body,path,[crumb_schema(crumb)]+(schemas or []),markdown=guide,share_image=seo.get('image'),share_alt=seo.get('imageAlt')))
 if markdown_body:
  text=markdown_body if str(markdown_body).endswith('\n') else markdown_body+'\n'
  write(path.rstrip('/')+'.md',text)

def brand_page():
 tiles=[('stacked-color-transparent.png','Stacked display','Transparent PNG for square spaces.',''),('one-color-cobalt-transparent.png','Cobalt display','A tonal display reduction for light backgrounds.',''),('one-color-white-transparent.png','White display','Textured lettering for dark campaign backgrounds.','brand-stage-dark'),('utility-wordmark-cobalt.svg','Utility wordmark','Native outlined SVG, with cobalt, navy and white variants.','')]
 grid=''.join(f'<article class="brand-tile"><div class="brand-stage {dark}"><img src="/brand-assets/logos/{file}" alt="Agent Swipe File {title.lower()}" loading="lazy"></div><div><h3>{title}</h3><p>{description}</p><a href="/brand-assets/logos/{file}" download>Download {file.rsplit(".",1)[1].upper()} {icon("download",14)}</a></div></article>' for file,title,description,dark in tiles)
 tags=''.join(f'<a class="asset-tag asset-tag-{key}" href="/libraries/{key}/">{E(value[0])}</a>' for key,value in CATEGORIES.items())
 content=f'''<section class="brand-intro"><img class="brand-wide-art" src="/images/brand-banner-transparent-v1.webp" width="1600" height="533" alt="Agent Swipe File. Good references. Better starting points."><div class="resource-actions"><a class="button button-dark" href="/downloads/agentswipefile-brand-kit.zip" download>Download the brand kit {icon('download',16)}</a><a href="/brand-assets/guidelines/brand-guide.md">Read the usage guide</a></div><p>Logos, avatars, launch graphics, licensed fonts, editable layouts and copy. Everything in one package.</p></section><section><h2>A little personality. Room to work.</h2><p>Cobalt lettering, orbital stars and warm ivory. The expressive display logo anchors broad spaces. A simpler vector wordmark and orbital mark keep small applications clear.</p><div class="brand-grid">{grid}</div><p class="brand-format-note">Display logos are transparent raster artwork. Utility wordmarks and orbital icons are native vectors. The kit includes PNG exports of both.</p></section><section><h2>The icon, ready for small spaces.</h2><p>Our orbital star in cobalt and ivory, with a heavier orbit for browser tabs.</p><div class="brand-avatars"><a href="/brand-assets/icons/logo-icon.svg" download><img src="/brand-assets/icons/logo-icon.svg" width="120" height="120" alt="Download the transparent cobalt icon"></a><a href="/brand-assets/icons/app-icon-cobalt.svg" download><img src="/brand-assets/icons/app-icon-cobalt.svg" width="120" height="120" alt="Download the cobalt app icon"></a><a href="/brand-assets/icons/app-icon-light.svg" download><img src="/brand-assets/icons/app-icon-light.svg" width="120" height="120" alt="Download the ivory app icon"></a></div><p><a href="/favicon.svg" download>SVG favicon</a> · <a href="/favicon.ico" download>ICO favicon</a> · <a href="/apple-touch-icon.png" download>Apple touch icon</a></p></section><section><h2>Small marks. Same identity.</h2><div class="brand-avatars">{''.join(f'<a href="/brand-assets/social/avatar-{key}-1024.png" download><img src="/brand-assets/social/avatar-{key}-1024.png" alt="Download {label} avatar" width="120" height="120" loading="lazy"></a>' for key,label in [('light','ivory'),('cobalt','cobalt'),('navy','navy')])}</div></section><section><h2>Color with a purpose.</h2><p>Quiet surfaces leave room for the references. Written, color-coded tags explain what each library is for.</p><div class="asset-tags">{tags}</div></section><section><h2>Ready for your next post.</h2><div class="brand-grid"><a href="/brand-assets/social/launch-landscape-1600x900.png" download><img class="brand-launch" src="/brand-assets/social/launch-landscape-1600x900.png" alt="Download the landscape launch graphic" width="1600" height="900" loading="lazy"></a><a href="/brand-assets/social/launch-square-1080.png" download><img class="brand-launch" src="/brand-assets/social/launch-square-1080.png" alt="Download the square launch graphic" width="1080" height="1080" loading="lazy"></a></div><p>The kit also includes a story layout, a transparent profile header, an Open Graph image, editable HTML and SVG compositions, an email template and launch copy.</p><p>Use these assets to refer to Agent Swipe File. Keep the proportions and clear space, and choose a version that stays legible. <a href="/brand-assets/brand.json">View the asset manifest</a>.</p></section>'''
 simple_page('The brand, all in one place.','Our identity and launch kit. A useful creative shelf with a little personality.',content,'/brand/')

def skill_page():
 repo='https://github.com/ramon-chanco/agentswipefile-skill?utm_source=agentswipefile&utm_medium=referral&utm_campaign=skill'
 body=f'''<div class="page-width">{breadcrumbs([('Home','/'),('The agent skill',None)])}</div><section class="skill-hero page-width"><div><span class="eyebrow">YOUR NEXT GREAT STARTING POINT</span><h1>Good references.<br>One simple ask.</h1><p>Meet <strong>/agentswipefile</strong>. A free skill that finds creative libraries for your task, your budget, and the way your agent works.</p><div class="resource-actions"><a class="button button-dark" href="{E(repo)}" target="_blank" rel="noopener">Get it on GitHub {icon('arrow',16)}</a><a class="button button-white" href="/downloads/agentswipefile-skill.zip" download>Download the skill {icon('download',16)}</a></div><small>No account. No API key. No MCP server required.</small></div><img src="/images/brand-banner-transparent-v1.webp" srcset="/images/responsive/brand-banner-transparent-v1-320.webp 320w, /images/responsive/brand-banner-transparent-v1-480.webp 480w, /images/responsive/brand-banner-transparent-v1-800.webp 800w, /images/responsive/brand-banner-transparent-v1-1200.webp 1200w, /images/brand-banner-transparent-v1.webp 1600w" sizes="(max-width:980px) calc(100vw - 36px), calc(100vw - 580px)" alt="Agent Swipe File. Good references. Better starting points." width="1600" height="533" fetchpriority="high"></section><div class="prose page-width"><section class="skill-example"><span class="eyebrow">START WITH WHAT YOU NEED</span><div class="prompt-copy" id="skill-example">/agentswipefile Find an email reference library with a Figma plugin and a free tier.</div><button class="button button-dark" data-copy-target="skill-example">{icon('copy',16)} Copy example</button></section><section><h2>A shortlist with the useful details.</h2><p>The skill compares the job you are doing with each resource’s purpose, documented connections, supported platforms, pricing evidence and practical limits. You get a few relevant options, the reason each fits, and an honest note about what still needs checking.</p><p>Featured placements do not influence the skill’s matching. A native MCP is different from browser access. A free gallery is different from the paid platform around it. Those distinctions stay visible.</p></section><section><h2>Add it to your agent.</h2><ol><li>Download the package or open the GitHub repository.</li><li>Copy <code>skills/agentswipefile</code> into your agent’s skills folder.</li><li>For Codex, use <code>~/.codex/skills/agentswipefile</code>. For Claude Code, use <code>~/.claude/skills/agentswipefile</code>.</li><li>Invoke <code>/agentswipefile</code> or <code>$agentswipefile</code>, depending on your host.</li></ol><p>Other agents can read the same <a href="/skills/agentswipefile/SKILL.md">SKILL.md instructions</a> and public catalog. The optional helper uses standard Python and filters locally.</p></section><section><h2>Free to find. Clear about access.</h2><p>The skill and directory need no authentication. Individual products may require an account, a paid plan or permission to connect. The skill helps you choose; it does not install plugins, connect accounts, subscribe or spend money for you.</p><div class="brief-downloads"><a class="button button-white" href="/catalog.json">Read the catalog {icon('arrow',14)}</a><a class="button button-white" href="/for-agents/">Explore the toolkit {icon('arrow',14)}</a></div></section></div>'''
 schema={'@context':'https://schema.org','@type':'SoftwareSourceCode','name':'Agent Swipe File skill','description':'An open agent skill for finding creative reference libraries by task, budget and documented integrations.','codeRepository':'https://github.com/ramon-chanco/agentswipefile-skill','license':'https://opensource.org/license/mit','programmingLanguage':'Python','url':SITE+'/skill/','isAccessibleForFree':True}
 write('/skill/index.html',layout('The free Agent Swipe File skill','Find the right creative reference library for your task, budget and agent workflow. Download the free skill. No authentication or API key required.',body,'/skill/',[crumb_schema([('Home','/'),('The agent skill',None)]),schema]))

def agent_pages():
 cards=''.join(f'<a class="toolkit-card" href="{url}"><span class="category-orb">{icon(glyph,25)}</span><h2>{title}</h2><p>{desc}</p><span class="text-link">{cta} {icon("arrow",15)}</span></a>' for title,desc,url,glyph,cta in [
 ('Copy a research brief','Every listing gives your agent a specific task, a source, and a clear output.','/#collection','copy','Explore resources'),
 ('Read the Markdown','A readable version of each resource page, with the same editorial context.','/resources/posts-design.md','terminal','See an example'),
 ('Use the JSON catalog','Browse the public resource catalog as structured data. No account or API key.','/catalog.json','layers','Open the catalog')])
 content=f'''<section class="skill-callout"><span class="eyebrow">A SKILL FOR YOUR CREATIVE WORKFLOW</span><h2>Find the right reference. In one ask.</h2><p>Use /agentswipefile to match creative libraries to your task, budget and documented integrations. No directory login or API key.</p><a class="button button-dark" href="https://github.com/ramon-chanco/agentswipefile-skill?utm_source=agentswipefile&amp;utm_medium=referral&amp;utm_campaign=skill">Get the free skill {icon('arrow',15)}</a><a class="text-link skill-setup-link" href="/skill/">Setup instructions</a></section><div class="toolkit-grid">{cards}</div><details class="r-more"><summary>How to brief an agent</summary><div class="r-more-body"><p>A source becomes useful when an agent understands the job. Tell it what you are making, who it is for, and which brand facts are fixed. Then ask it to compare a few references and explain its choices before creating an original direction.</p><ol><li><strong>Choose the asset.</strong> An ad, a welcome email, a landing page, or a product flow.</li><li><strong>Choose the source.</strong> Check its purpose and current access requirements.</li><li><strong>Copy the brief.</strong> Add your product, audience, brand voice, and goal.</li><li><strong>Review the evidence.</strong> Keep original links and mark anything the agent could not inspect.</li><li><strong>Make it your own.</strong> Use the pattern to develop a direction grounded in your brand.</li></ol></div></details><div class="note-box"><h2>Browser access and agent access are different.</h2><p>Some sources provide MCP, APIs, Markdown, or prompts. Others work in the browser with your own account. Each listing labels the access the vendor publishes.</p></div><section><h2>Two useful starting briefs.</h2><div class="brief-downloads"><a class="button button-dark" href="/briefs/creative-research.md" download>{icon('download',17)} Creative research brief</a><a class="button button-white" href="/briefs/brand-context.md" download>{icon('download',17)} Brand context template</a></div></section><p>The site's original visuals, and the catalog entries behind each one, are listed on <a href="/built-with/">Built with the catalog</a>.</p>'''
 simple_page('A little more context. A much better start.','A creative reference toolkit for you and your agent. Browse in a browser, copy a brief, or read the collection as Markdown and JSON.',content,'/for-agents/','MADE FOR PEOPLE. READY FOR AGENTS.')
 write('/briefs/creative-research.md','# Creative reference research brief\n\n## Our task\nAsset: [ad / email / website / app / deck]\nGoal: [one outcome]\nAudience: [who and what they know]\nBrand context: [voice, visual rules, product facts, approved claims]\nSource: [resource URL from Agent Swipe File]\n\n## Research\nFind three relevant examples within my access. Return source links, the opening, structure, visual/narrative choices, and CTA. Explain why each fits. Mark anything you could not inspect.\n\n## Create\nPropose three original directions using our facts and voice. Explain the tradeoffs. Do not copy another brand\'s language, claims, identity, or assets. Ask for missing facts rather than inventing them.\n\n## Review\nWhich direction best fits our task? What needs a human check before production?\n')
 write('/briefs/brand-context.md','# Brand context for a creative agent\n\n## Brand\nName:\nAudience:\nWhat we offer:\nPrimary difference:\n\n## Voice\nThree characteristics:\nWords we use:\nWords we avoid:\nTwo approved writing examples:\n\n## Visual direction\nColors:\nTypography:\nComposition:\nProduct and logo references:\n\n## Facts and claims\nVerified product facts:\nApproved claims and evidence:\nClaims we cannot make:\n\n## This project\nAsset type:\nGoal:\nPrimary action:\nReference links and what we like about each:\nFixed requirements:\nDeliverable format:\n\n## Review\nDo not invent product details or results. Flag missing information. Keep the work original and explain how references inform it.\n')

GUIDES=[
 ('choose-ad-inspiration','Where to find your next ad reference.','A practical way to choose ad libraries, swipe-file tools, and creative-strategy resources.','ads',[
 ('What research question should I start with?','Start by naming the job: a competitor’s current message, a new visual format, or a board of saved examples. Official ad libraries, creative-strategy collections, and swipe-file tools each cover a different part of that job.'),
 ('How do official ad libraries and swipe-file tools compare?','Official libraries show the live ad a platform publishes. Swipe-file tools save examples for the next brief.'),
 ('When should I use an official ad library?','Use Meta Ad Library or TikTok Creative Center Top Ads when you need the original ad. An active ad does not show that it made money.'),
 ('How do Foreplay and free ad libraries compare?','Meta Ad Library, TikTok Creative Center Top Ads, and The Artoo Swipe File are free to open. Foreplay is a paid research board with a free trial, and Swipekit is a board tool for saved ads.'),
 ('How do I give an agent ad references to compare?','Choose three references that serve a similar job, and keep each original link. Ask the agent to explain structure, then write new directions from your own product facts.')]),
 ('email-inspiration-by-campaign','Email design inspiration by campaign','Choose email inspiration by the job the message needs to do, not just the visual style.','emails',[
 ('Which lifecycle moment should I start with?','A welcome email, an abandoned-cart reminder, a product announcement, and a newsletter answer different questions. Start with the recipient’s context and the next action the message should support.'),
 ('What should I study besides the hero image?','Study the subject, opening, information hierarchy, proof, and primary action. Email Love, Really Good Emails, Milled, and other archives give you different ways to explore those choices.'),
 ('Why should I read a sequence as a sequence?','If the message belongs to onboarding or a post-purchase journey, the surrounding emails matter. Record the trigger, delay, and purpose of each step.'),
 ('How do I turn email research into a brief?','Ask your agent to compare three examples for the same lifecycle job. Have it explain the structural choices, then draft original versions in your brand voice.')]),
 ('ugc-reference-to-brief','Turn UGC examples into an original brief','Use creator examples to explain execution without copying a creator’s identity or footage.','ugc',[
 ('How do I break a UGC video into decisions?','Note what happens in the first seconds and when the product appears. Record whether the proof is a demonstration, a story, or an explanation, plus the shot sequence toward the close.'),
 ('Which UGC source should I open?','Monroe connects creator posts to brands. Platform libraries show their own commercial-content collections, and Billo’s Creative Insider offers creator-ad resources.'),
 ('Can I reuse a creator pattern as my own asset?','A hook structure or shot sequence can help communicate a new idea. The original creator’s recording, voice, likeness, copy, and licensed usage stay separate.'),
 ('How do I write the brief around my own facts?','Give your agent the audience, goal, product facts, approved claims, and a few original source links. Ask for a new script and shot list, with assumptions marked.')])
]

PAGE_SEO=load_page_seo(GUIDES)

def quick_pick_row(resources, heading='Which sources should I open first?'):
 if not resources:return ''
 items=''.join(f'<a class="quick-pick" href="/resources/{r["slug"]}/">{image(r,"quick-pick-shot",thumb=True)}<span class="quick-pick-meta">{vendor_icon(r)}<strong>{E(r["name"])}</strong><em>{E(r["description"])}</em></span></a>' for r in resources)
 return f'<section class="quick-picks"><h2>{E(heading)}</h2><div class="quick-pick-row">{items}</div></section>'

AD_COMPARE_SLUGS=['meta-ad-library','tiktok-creative-center-top-ads','the-artoo-swipe-file','motion-creative-strategy-library','foreplay','swipekit']

def ad_compare_table():
 """Human comparison table from catalog fields already on each record."""
 import landing_pages
 landing_pages.RES={r['slug']:r for r in RES}
 rows=[]
 md=['| Name | Type | Best for | Price | MCP |','| --- | --- | --- | --- | --- |']
 for slug in AD_COMPARE_SLUGS:
  record=landing_pages.resource(slug)
  import table_cells
  price_html=table_cells.price_html(record)
  mcp_html=table_cells.capability_html(record,'mcp')
  job_html=table_cells.best_for_html(record)
  rows.append(f'<tr id="row-{slug}">'
   f'<td>{landing_pages.cell(slug,"name")}</td>'
   f'<td>{E(record["kind"])}</td>'
   f'<td>{job_html}</td>'
   f'<td>{price_html}</td>'
   f'<td>{mcp_html}</td>'
   '</tr>')
  md.append('| '+' | '.join([
   record['name'],
   record['kind'],
   table_cells.best_for_md(record).replace('|','/'),
   table_cells.price_md(record).replace('|','/'),
   table_cells.capability_md(record,'mcp').replace('|','/'),
  ])+' |')
 html=('<div class="compare-wrap"><table class="compare-table"><thead><tr>'
  '<th scope="col">Name</th><th scope="col">Type</th><th scope="col">Best for</th>'
  '<th scope="col">Price</th><th scope="col">MCP</th></tr></thead><tbody>'
  +''.join(rows)+'</tbody></table></div>')
 return html,'\n'.join(md)

def index_categories():
 out={}
 for key,(label,title,desc,glyph) in CATEGORIES.items():
  seo=PAGE_SEO.get(f'/libraries/{key}/') or {}
  out[key]=(label,seo.get('h1') or title,seo.get('description') or desc,glyph)
 return out

def guide_markdown(title,meta,sections,related,cat,seo,sms=False,extra_lines=None,table_md=None,sources_heading='Sources worth exploring',practice_heading='Put it into practice',practice_answer='Choose a source, then give your agent the context it needs.'):
 """Guide twin from the same sections, figure, and source list the page renders."""
 lines=[f'# {title}','',meta,'']
 figure=(seo or {}).get('figure') or {}
 if figure.get('caption'):lines+=[figure['caption'],'']
 if figure.get('alt'):lines+=[figure['alt'],'']
 for heading,paragraph in sections:
  head=heading[:-1] if heading.endswith('.') else heading
  lines+=[f'## {head}','',paragraph,'']
  if table_md and heading.startswith('How do official ad libraries'):
   lines+=[table_md,'']
 lines+=[f'## {sources_heading}','']
 if sources_heading=='Which sources should I open next?':
  lines+=['Open a catalog listing when you need the price, access, and documented agent tools for that source. The cards below are the first three ads records in catalog order.','']
 for resource in related:
  lines.append(f'- [{resource["name"]}]({SITE}/resources/{resource["slug"]}/): {resource["description"]}')
 lines+=['',f'## {practice_heading}','',practice_answer,'']
 if sms:
  lines+=[f'For text messages, use [SMS marketing examples]({SITE}/guides/sms-marketing-examples/).','']
 if extra_lines:
  lines+=extra_lines
  lines.append('')
 lines.append(f'Explore {CATEGORIES[cat][0]} libraries: {SITE}/libraries/{cat}/')
 lines.append(f'Research brief template: {SITE}/briefs/creative-research.md')
 lines.append('')
 return '\n'.join(lines)

def guide_pages():
 cards=[]
 for slug,title,desc,cat,sections in GUIDES:
  seo=PAGE_SEO.get(f'/guides/{slug}/',{})
  meta=seo.get('description',desc)
  if slug=='email-inspiration-by-campaign' and seo:lead=link_phrase(meta,'email design inspiration','/libraries/emails/')
  elif slug=='ugc-reference-to-brief' and seo.get('description'):lead=link_phrase(meta,'UGC examples','/libraries/ugc/')
  else:lead=None
  related=[r for r in RES if cat in r['categories']][:3]
  picks_heading='Which ad libraries should I open first?' if slug=='choose-ad-inspiration' else 'Which sources should I open first?'
  sources_heading='Which sources should I open next?' if slug=='choose-ad-inspiration' else 'Which sources should I open next?'
  practice_heading='How do I turn ad references into a brief?' if slug=='choose-ad-inspiration' else 'How do I put these references into a brief?'
  practice_answer='Choose a source, then give your agent the product facts and the original links. Keep research and original production as separate steps.' if slug=='choose-ad-inspiration' else 'Choose a source, then give your agent the context it needs. Keep the original links with the brief.'
  picks=quick_pick_row(related, picks_heading)
  if slug=='choose-ad-inspiration':
   picks=picks.replace('<div class="quick-pick-row">','<p>These cards are the first three ads-library records in catalog order. Open a card when you want that source\'s listing before you compare the table below.</p><div class="quick-pick-row">',1)
  table_html=''
  table_md=None
  if slug=='choose-ad-inspiration':
   table_html,table_md=ad_compare_table()
  heads=[h[:-1] if h.endswith('.') else h for h,_ in sections]+[sources_heading,practice_heading]
  toc='<nav class="page-toc" aria-label="On this page">'+''.join(f'<a href="#note-{i}">{E(h)}</a>' for i,h in enumerate(heads))+'</nav>'
  section_html=[]
  for i,(heading,paragraph) in enumerate(sections):
   head=heading[:-1] if heading.endswith('.') else heading
   extra=table_html if slug=='choose-ad-inspiration' and heading.startswith('How do official ad libraries') else ''
   section_html.append(f'<section><h2 id="note-{i}">{E(head)}</h2><p>{E(paragraph)}</p>{extra}</section>')
  content=picks+page_figure(seo)+toc+''.join(section_html)+f'<section><h2 id="note-{len(sections)}">{E(sources_heading)}</h2>'+(f'<p>Open a catalog listing when you need the price, access, and documented agent tools for that source. The cards below are the first three ads records in catalog order.</p>' if slug=='choose-ad-inspiration' else '')+f'<div class="resource-grid related-grid">'+''.join(card(r) for r in related)+'</div></section>'+newsletter_block('page')
  sms_note='<p>For text messages, use <a href="/guides/sms-marketing-examples/">SMS marketing examples</a>.</p>' if slug=='email-inspiration-by-campaign' else ''
  extra_html=''
  extra_lines=None
  if slug=='choose-ad-inspiration':
   extra_html='<p>Read <a href="/guides/what-is-a-swipe-file/">what a swipe file is</a>, where to see <a href="/guides/facebook-ad-examples/">Facebook ad examples</a>, and a <a href="/guides/creative-brief-template/">creative brief template for ads</a>.</p>'
   extra_lines=['Read what a swipe file is: '+SITE+'/guides/what-is-a-swipe-file/','Where to see Facebook ad examples: '+SITE+'/guides/facebook-ad-examples/','A creative brief template for ads: '+SITE+'/guides/creative-brief-template/']
  elif slug=='ugc-reference-to-brief':
   extra_html='<p>When the reference becomes an ad, fill in a <a href="/guides/creative-brief-template/">creative brief template</a>.</p><p>To take a brief through generation, use the <a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a>.</p>'
   extra_lines=['When the reference becomes an ad, fill in a creative brief template: '+SITE+'/guides/creative-brief-template/','To take a brief through generation, use the AI UGC ad workflow: '+SITE+'/guides/ai-ugc-ad-workflow/']
  import verdict
  catalog={item['slug']:item for item in RES}
  path=f'/guides/{slug}/'
  if slug=='choose-ad-inspiration':
   content=verdict.ensure_row_ids(content)
   jump=verdict.jump_html(path, catalog)
   if jump:
    content=content.replace('<div class="compare-wrap">', jump+'<div class="compare-wrap">', 1)
  content+=f'<section class="guide-next-step"><h2 id="note-{len(sections)+1}">{E(practice_heading)}</h2><p>{E(practice_answer)}</p>{sms_note}{extra_html}<div class="resource-actions"><a class="button button-dark" href="/libraries/{cat}/">Explore {E(CATEGORIES[cat][0])} libraries</a><a class="button button-white" href="/briefs/creative-research.md" download>{icon("download",16)} Research brief template</a></div></section>'
  content+=verdict.choose_link_html()
  schema={'@context':'https://schema.org','@type':'Article','headline':title,'description':meta,'author':{'@id':SITE+'/#publisher'},'publisher':{'@id':SITE+'/#publisher'},'mainEntityOfPage':SITE+'/guides/'+slug+'/'}
  if seo.get('image'):schema['image']=SITE+seo['image']
  markdown_body=guide_markdown(title,meta,sections,related,cat,seo,sms=slug=='email-inspiration-by-campaign',extra_lines=extra_lines,table_md=table_md,sources_heading=sources_heading,practice_heading=practice_heading,practice_answer=practice_answer)
  if slug=='choose-ad-inspiration':
   markdown_body=verdict.verdict_md(path, catalog)+verdict.jump_md(path, catalog)+markdown_body
  markdown_body=markdown_body.rstrip()+'\n\n'+verdict.choose_link_md()
  simple_page(title,meta,content,f'/guides/{slug}/',schemas=[schema],lead_html=lead,markdown_body=markdown_body)
  if slug=='choose-ad-inspiration':
   write('/guides/choose-ad-inspiration.json', json.dumps({'url':SITE+'/guides/choose-ad-inspiration/','title':title,'h1':title,'description':meta,'answer':meta,'markdown':markdown_body if markdown_body.endswith('\n') else markdown_body+'\n','markdownUrl':SITE+'/guides/choose-ad-inspiration.md'}, indent=2, ensure_ascii=False)+'\n')
  cards.append((f'/guides/{slug}/',title,meta))
 return cards

# Lead guides, then the groups a reader scans. Anything new falls into More.
GUIDE_START=(
 '/guides/choose-ad-inspiration/',
 '/guides/mobbin-mcp/',
 '/guides/design-md/',
)
GUIDE_GROUPS=(
 ('Find references',(
  '/guides/ad-swipe-file/',
  '/guides/email-inspiration-by-campaign/',
  '/guides/sms-marketing-examples/',
  '/guides/ugc-reference-to-brief/',
  '/guides/ai-ugc-ad-workflow/',
  '/guides/static-meta-ad-workflow/',
  '/guides/ai-lifecycle-email-workflow/',
  '/guides/ai-landing-page-workflow/',
  '/guides/ai-video-product-ad-workflow/',
  '/guides/ai-app-onboarding-paywall-workflow/',
  '/guides/what-is-a-swipe-file/',
  '/guides/facebook-ad-examples/',
  '/guides/creative-brief-template/',
  '/guides/email-marketing-examples/',
  '/guides/tiktok-ad-examples/',
  '/guides/ugc-ad-examples/',
  '/guides/saas-landing-page-examples/',
  '/guides/social-media-ad-examples/',
 )),
 ('Connect your agent',(
  '/guides/design-inspiration-mcp/',
  '/guides/21st-dev-mcp/',
  '/guides/higgsfield-mcp/',
  '/guides/claude-skills-for-marketing/',
  '/guides/agent-skills-directory/',
  '/guides/skills-sh-malware/',
  '/guides/do-agent-skills-help/',
 )),
 ('Design systems and comparisons',(
  '/guides/claude-design/',
  '/guides/stitch-cli-design-skills/',
  '/guides/frontend-design-skill/',
  '/guides/mobbin-alternatives/',
 )),
)

def guide_row(path,title,desc,big=False):
 cls='gi-row big' if big else 'gi-row'
 return f'<a class="{cls}" href="{E(path)}"><span class="gi-title">{E(title)}</span><span class="gi-desc">{E(desc)}</span></a>'

def write_guide_index(cards):
 by={path:(title,desc) for path,title,desc in cards}
 placed=[]
 def take(paths):
  found=[]
  for path in paths:
   if path in by and path not in placed:
    found.append(path)
    placed.append(path)
  return found
 blocks=[]
 ordered=[]
 start=take(GUIDE_START)
 if start:
  rows=''.join(guide_row(path,*by[path],big=True) for path in start)
  blocks.append(f'<section class="gi-start"><h2>Start here</h2><div class="gi-list">{rows}</div></section>')
  ordered.extend(start)
 for label,paths in GUIDE_GROUPS:
  found=take(paths)
  if not found:continue
  rows=''.join(guide_row(path,*by[path]) for path in found)
  blocks.append(f'<section class="gi-group"><h2>{E(label)}</h2><div class="gi-list">{rows}</div></section>')
  ordered.extend(found)
 rest=[path for path,_title,_desc in cards if path not in placed]
 if rest:
  rows=''.join(guide_row(path,*by[path]) for path in rest)
  blocks.append('<section class="gi-group"><h2>More</h2><div class="gi-list">'+rows+'</div></section>')
  ordered.extend(rest)
 guide_index={'@type':'CollectionPage','mainEntity':{'@type':'ItemList','numberOfItems':len(ordered),'itemListElement':[{'@type':'ListItem','position':i+1,'name':by[path][0],'url':SITE+path} for i,path in enumerate(ordered)]}}
 simple_page('A few notes for the creative process.','Short, practical guides to finding useful references and turning them into original work.','<div class="guide-index">'+''.join(blocks)+'</div>','/guides/',schemas=[guide_index])

def form_page(kind,title,desc,question):
 crumb=[('Home','/'),(title,None)]
 submission=kind=='suggest-resource'
 submit_label={'suggest-resource':'Request a listing','sponsorship':'Send sponsorship inquiry','removal':'Send correction request'}[kind]
 extra=''
 referral=''
 if submission:
  category_options=''.join(f'<option value="{key}">{E(value[0])}</option>' for key,value in CATEGORIES.items())
  extra=f'''<label>Product name<input name="product-name" required maxlength="120" placeholder="Your product or library"></label><label>Primary asset type<select name="asset-type" required><option value="">Choose a category</option>{category_options}</select></label>'''
  referral_choices=('Google or another search engine','ChatGPT, Claude or another AI assistant','X / Twitter','LinkedIn','A newsletter','A directory','A friend or colleague','GitHub','Other')
  referral_options=''.join(f'<option value="{E(choice)}">{E(choice)}</option>' for choice in referral_choices)
  referral=f'''<label>How did you hear about us?<select name="referral-source" required><option value="">Choose one</option>{referral_options}</select></label><label data-referral-detail><span data-referral-detail-label>Referral detail</span><input type="text" name="referral-detail" maxlength="200" autocomplete="off"></label>'''
 note=f'''<details class="submission-process"><summary>How listing review works</summary><ol class="submission-steps"><li><strong>Share the essentials.</strong> Tell us what your product helps people make.</li><li><strong>We review the source.</strong> We check fit, public access and documented capabilities.</li><li><strong>We curate the listing.</strong> If it fits, we’ll prepare the resource guide. We may contact you for details.</li></ol></details><p class="submission-note">Listings are reviewed before publishing. Inclusion and featured placement aren’t guaranteed. For paid placement, <a href="/sponsor/">ask about sponsorship</a>.</p>''' if submission else f'''<div class="contact-note">{icon('message',22)}<div><strong>Good conversations start here.</strong><p>Send a few details. We’ll review your request and reply if we need more information.</p></div></div>'''
 body=f'''<div class="page-width">{breadcrumbs(crumb)}</div><section class="contact-layout page-width"><div><span class="eyebrow">{'JOIN THE COLLECTION' if submission else "LET'S TALK"}</span><h1>{E(title)}</h1><p>{E(desc)}</p>{note}</div><form class="contact-form" name="{kind}" method="POST" action="/thanks/" data-netlify="true" data-contact-form netlify-honeypot="website-company"><input type="hidden" name="form-name" value="{kind}"><p class="honeypot" hidden aria-hidden="true"><label>Leave this field empty <input name="website-company" tabindex="-1" autocomplete="off"></label></p>{extra}<label>{'Product website' if submission else 'Resource URL' if kind!='sponsorship' else 'Your website'}<input type="url" name="resource-url" required maxlength="1000" placeholder="https://" id="resource-url"></label><label>{E(question)}<textarea name="message" required rows="4" minlength="10" maxlength="5000" placeholder="A little context goes a long way…"></textarea></label>{referral}<div class="form-row"><label>Your name<input name="name" required maxlength="120" autocomplete="name" placeholder="Alex Taylor"></label><label>Contact email<input name="email" type="email" required maxlength="254" autocomplete="email" placeholder="you@company.com"></label></div><label class="consent"><input type="checkbox" name="contact-consent" required value="yes"><span>I agree that my details can be used to review and respond to this request. <a href="/privacy/">Privacy policy</a></span></label><button class="button button-dark" type="submit">{submit_label} <span class="button-circle">{icon('arrow',15)}</span></button><p class="form-status" role="status" aria-live="polite"></p><small>Your contact details stay private. We’ll contact you if we need more information.</small></form></section>'''
 route={'sponsorship':'sponsor','removal':'removal','suggest-resource':'suggest'}[kind]
 write(f'/{route}/index.html',layout(title,desc,body,f'/{route}/',[crumb_schema(crumb)]))

def info_pages():
 simple_page('A thoughtfully edited shelf.','Agent Swipe File helps people and their AI agents find better references for creative work.','''<section><h2>Organized around what you are making.</h2><p>We collect libraries, galleries, tools, and context resources for ads, creator content, emails, SMS, websites, apps, presentations, and design. Every listing explains its purpose, a few useful tasks, and how to start researching with it.</p></section><section id="how-we-choose"><h2>How we choose and verify</h2><p>We include creative reference libraries, swipe files, and design, ad, copy, and skill collections for people and AI agents. Generic generation tools stay out.</p><p>Facts, pricing, and MCP or skill documentation are checked against the vendor's own pages and docs. A listing states a catalog fact or leaves the cell blank.</p><p>Featured or sponsored listings are labeled. Placement stays separate from the verification facts on the record.</p><p>We refresh catalog facts on a 90-day cycle.</p></section><section><h2>What you will find.</h2><p>Each listing covers what the library is for, a few tasks it supports, and how to open it. Prices and connectors are included when the vendor publishes them.</p></section><section><h2>Featured resources and sponsorship.</h2><p>Featured placements are editorial or promotional selections. They are labeled and are separate from alphabetical sorting. Inclusion does not certify a resource or imply that a vendor endorses this directory.</p><p>Interested in a placement? <a href="/sponsor/">Tell us about your resource.</a></p></section><section><h2>Keep the source close.</h2><p>Library previews and brand names identify the resources being discussed. Resource content and marks belong to their respective owners. Outbound resource links include referral parameters identifying Agent Swipe File as the traffic source.</p><p>See something outdated or need a preview removed? <a href="/removal/">Request a correction or removal.</a> Have something useful to add? <a href="/suggest/">List your product.</a></p></section>''','/about/','HOW WE CURATE')
 simple_page('Privacy, plainly.','Here is what this directory stores and how contact requests are handled.','''<section><h2>Browsing the directory.</h2><p>You do not need an account. Saved resources are stored in your browser’s local storage and stay on that device. You can remove them using the bookmark buttons or clear local storage in your browser. Your saved list is not sent to a directory account.</p><p>The site does not install advertising trackers or collect the text of the briefs you copy. The hosting provider processes ordinary request information to serve and protect the site. Daily counts of catalog-feed reads and MCP tool calls are public at /api/stats/agents. Those counts store a path or tool name, a bot family or catalog category, a status or result count, and the day. They do not store IP addresses or the full user agent.</p></section><section><h2>Optional analytics.</h2><p>With your permission, Google Analytics uses cookies to measure visits, referral sources, page views, resource previews, saves, successful brief copies, outbound resource clicks, searches, filters, and accepted contact requests. A search sends the search text, cut off at 100 characters, with email addresses removed. We do not send names, contact emails, free-text form fields, or copied briefs to Google Analytics. Use Analytics choices to allow or decline analytics at any time. We respect Global Privacy Control. <a href="https://policies.google.com/technologies/partner-sites?utm_source=agentswipefile&amp;utm_medium=referral">How Google processes information from sites using its services</a>.</p></section><section><h2>When you send a form.</h2><p>We collect the name, contact email, website or resource URL, product name, category, message, and consent you submit. A listing request asks how you heard about the directory. Some choices also ask for a name. The hosting provider, Netlify, processes form submissions and spam checks. Requests are delivered privately to the team so they can be reviewed and answered. Do not include passwords, payment details, or confidential customer material.</p><p>We use request details to respond, investigate a correction or removal, or discuss a resource or sponsorship. We do not publish your contact details in the directory or sell them to advertisers. Request deletion or ask a privacy question through the <a href="/removal/">contact form</a>.</p></section><section><h2>When you visit a resource.</h2><p>Outbound links include UTM parameters identifying Agent Swipe File as the referral source. These parameters identify the directory and placement, not your identity. The destination site has its own privacy practices.</p></section>'''+privacy_newsletter_note()+'''<section><h2>Updates.</h2><p>This notice may change as the directory develops. Last updated: '''+TODAY+'''.</p></section>''','/privacy/','THE SMALL PRINT')
 simple_page('A few sensible terms.','Use the directory as a starting point, then check the original source.','''<section><h2>About the information.</h2><p>Agent Swipe File publishes editorial resource summaries, links, and original research briefs. Information can change. We do not guarantee availability, pricing, capabilities, performance, or suitability for a particular task.</p></section><section><h2>Original sources and rights.</h2><p>Resources, brand names, previews, and third-party content belong to their respective owners. A listing does not grant a license to reuse the vendor’s content or assets. Follow the original source’s terms, access requirements, and licenses.</p><p>You may use the original downloadable brief templates for your own work. Do not represent the directory’s summaries as authenticated vendor integrations or product tests.</p></section><section><h2>Suggestions and requests.</h2><p>Sending a resource or sponsorship inquiry does not guarantee inclusion, placement, or a commercial agreement. Do not send unlawful, abusive, or confidential material. You may request corrections and removal through the <a href="/removal/">request form</a>.</p></section><section><h2>Responsibility.</h2><p>Review any work made from a brief before using it. You are responsible for the accuracy of your claims and the permissions needed for your final creative. Last updated: '''+TODAY+'''.</p></section>''','/terms/','THE SMALL PRINT')
 form_page('sponsorship','A good place to be discovered.','Put your resource in front of people looking for their next creative starting point. Tell us what you are building.','What would you like to feature?')
 form_page('removal','Keep the collection useful.','Need a correction, a preview removed, or a listing updated? Tell us which resource and what needs attention.','What should we correct or remove?')
 form_page('suggest-resource','List your product.','Share your creative library or tool. We’ll review it for the collection.','What makes your product useful?')
 write('/thanks/index.html',layout('Your request is in.','Your request has been received.',f'<section class="thanks-page page-width"><span class="category-orb">{icon("check",30)}</span><span class="eyebrow">MESSAGE RECEIVED</span><h1>Your request is in.</h1><p>Thanks for helping make the collection better.<br>We’ll review your note and get in touch if needed.</p><a class="button button-dark" href="/">Back to the collection <span class="button-circle">{icon("arrow",15)}</span></a></section>','/thanks/',noindex=True))
 write('/404.html',layout('This reference slipped away.','The page you requested could not be found.',f'<section class="thanks-page page-width"><span class="eyebrow">404 · NOTHING ON THIS SHELF</span><h1>This reference<br>slipped away.</h1><p>There is still plenty of good inspiration to explore.</p><a class="button button-dark" href="/">Explore the collection {icon("arrow",15)}</a></section>','/404.html',noindex=True))

W3C_DATE=re.compile(r'^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2}))?$')
BROWSE_SECTIONS=(('Guides','guides'),('Libraries','libraries'),('Collections','collections'),('Compare','compare'),('Packs','packs'))

def resource_stamp(resource):
 """Latest last-checked or reviewed date stored on the resource record."""
 if not resource:return ''
 stamps=[]
 reviewed=(resource.get('workflow') or {}).get('reviewedAt')
 for value in (resource.get('checkedAt'), reviewed):
  if isinstance(value,str) and W3C_DATE.fullmatch(value):
   stamps.append(value[:10])
 return max(stamps) if stamps else ''

def newest_stamp(resources):
 stamps=[resource_stamp(resource) for resource in resources]
 stamps=[stamp for stamp in stamps if stamp]
 return max(stamps) if stamps else ''

@lru_cache(maxsize=None)
def git_committed_at(path):
 """Last commit date for a source file, as a W3C datetime. Empty when git has no date."""
 try:
  completed=subprocess.run(['git','log','-1','--format=%cI','--',str(path)],cwd=ROOT,capture_output=True,text=True,check=False)
 except OSError:
  return ''
 value=(completed.stdout or '').strip()
 return value if W3C_DATE.fullmatch(value) else ''

def guide_source(slug):
 """Source file that defines a guide, so its sitemap date follows that file's last commit."""
 needle=f'/guides/{slug}/'
 assign=f"PATH = '{needle}'"
 for path in sorted((ROOT/'scripts').glob('*.py')):
  if path.name.startswith('test_'):continue
  text=path.read_text(encoding='utf-8')
  if assign in text or f'PATH = "{needle}"' in text:
   return path
 if any(item[0]==slug for item in GUIDES):
  return ROOT/'scripts'/'build.py'
 landing=ROOT/'scripts'/'landing_pages.py'
 if needle in landing.read_text(encoding='utf-8'):
  return landing
 examples=ROOT/'scripts'/'examples_pages.py'
 if needle in examples.read_text(encoding='utf-8'):
  return examples
 return None

def pack_members(slug):
 from growth_kit import DTC_PACK
 if slug!=DTC_PACK['slug']:return []
 by_slug={resource['slug']:resource for resource in RES}
 return [by_slug[item] for step in DTC_PACK['steps'] for item in step['slugs'] if item in by_slug]

def later_stamp(*values):
 """Latest W3C date. Offsets are compared, not string length."""
 best=''
 best_at=None
 for value in values:
  if not isinstance(value,str) or not value:continue
  text=value if len(value)>10 else value+'T00:00:00+00:00'
  current=datetime.fromisoformat(text)
  if best_at is None or current>best_at:
   best,best_at=value,current
 return best

def sitemap_lastmod(path):
 """Per-URL lastmod. Build day is only the fallback when the page has no earlier date.
 Search-title files count, so a copy edit moves lastmod on the next commit."""
 if path=='/built-with/':return built_with.load()['updatedAt']
 parts=[part for part in path.strip('/').split('/') if part]
 if len(parts)==2 and parts[0]=='resources':
  stamp=resource_stamp(next((resource for resource in RES if resource['slug']==parts[1]),None))
  extra=git_committed_at(ROOT/'data'/'resource-seo.json') if parts[1] in RESOURCE_SEO else ''
  meta_extra=git_committed_at(ROOT/'data'/'resource-meta.json') if parts[1] in RESOURCE_META else ''
  return later_stamp(stamp, extra, meta_extra) or TODAY
 if len(parts)==2 and parts[0]=='libraries':
  stamp=newest_stamp([resource for resource in RES if parts[1] in resource['categories']])
  entry=PAGE_SEO.get(path) or {}
  extra=git_committed_at(ROOT/'data'/'page-seo.json') if {'title','description','h1'}<=set(entry) else ''
  return later_stamp(stamp, extra) or TODAY
 if len(parts)==2 and parts[0]=='collections':
  return newest_stamp([resource for resource in RES if parts[1] in resource.get('collections',[])]) or TODAY
 if len(parts)==2 and parts[0]=='packs':
  return newest_stamp(pack_members(parts[1])) or TODAY
 if len(parts)==2 and parts[0]=='guides':
  dates=[]
  source=guide_source(parts[1])
  if source:dates.append(git_committed_at(source))
  # Title and answer for several guides live in landing_pages.py even when PATH is elsewhere.
  landing=ROOT/'scripts'/'landing_pages.py'
  if f"'path': '/guides/{parts[1]}/'" in landing.read_text(encoding='utf-8'):
   dates.append(git_committed_at(landing))
  if (PAGE_SEO.get(path) or {}).get('description'):
   dates.append(git_committed_at(ROOT/'data'/'page-seo.json'))
  return later_stamp(*dates) or TODAY
 return TODAY

def section_pages(folder):
 root=OUT/folder
 if not root.is_dir():return []
 pages=[]
 for page in root.rglob('index.html'):
  parent=page.parent.relative_to(OUT).as_posix()
  pages.append('/'+parent+'/')
 return sorted(set(pages))

def page_label(path):
 file=OUT/'index.html' if path=='/' else OUT/path.strip('/')/'index.html'
 match=re.search(r'<title>(.*?)</title>',file.read_text(encoding='utf-8'),re.S)
 label=html.unescape(match.group(1)) if match else path
 return re.sub(r'\s*\|\s*Agent Swipe File\s*$','',re.sub(r'\s+',' ',label)).strip() or path

def browse_section():
 blocks=[]
 for label,folder in BROWSE_SECTIONS:
  pages=section_pages(folder)
  if not pages:continue
  links=''.join(f'<a href="{E(path)}">{E(page_label(path))}</a>' for path in pages)
  blocks.append(f'<p>{E(label)}</p><nav aria-label="{E(label)}">{links}</nav>')
 if not blocks:return ''
 return '<div id="browse-everything"><p>Browse everything</p>'+''.join(blocks)+'</div>'

def add_homepage_browse_section():
 page=OUT/'index.html'
 text=page.read_text(encoding='utf-8')
 marker='<nav aria-label="Directory information">'
 section=browse_section()
 if marker not in text or not section:
  raise SystemExit('Could not place the homepage browse section')
 page.write_text(text.replace(marker,section+marker,1),encoding='utf-8')

def growth_pages():
 simple_page('The catalog, for agents.','How to read the Agent Swipe File feeds and connect the read-only MCP server.',agents_page_body(),'/agents/','FOR AGENTS AND TOOLS')
 simple_page('Featured on Agent Swipe File.','Copy a badge that links back to a resource page.',badges_page_body(RES),'/badges/','A CREDIT, NOT AN ENDORSEMENT')
 simple_page('Swipe packs.','Short sequences of resources already in the catalog.',pack_index_body(),'/packs/','A WORKING ORDER')
 simple_page('The DTC UGC ad stack','Catalog resources for researching, scripting, and generating DTC UGC ads.',pack_page_body(RES),'/packs/dtc-ugc-ad-stack/','A SWIPE PACK')

def site_routes():
 import landing_pages
 routes={f'/guides/{slug}/' for slug,*_ in GUIDES}
 routes.update(page['path'] for page in landing_pages.PAGES)
 routes.update(f'/libraries/{key}/' for key in CATEGORIES)
 routes.update(f'/collections/{key}/' for key in COLLECTIONS)
 routes.add('/built-with/')
 return routes

def built_with_label(path):
 for slug,title,*_ in GUIDES:
  if path==f'/guides/{slug}/':return title.rstrip('.')
 import landing_pages
 for page in landing_pages.PAGES:
  if page['path']==path:return page['h1'].rstrip('.')
 parts=[part for part in path.strip('/').split('/') if part]
 if len(parts)==2 and parts[0]=='libraries' and parts[1] in CATEGORIES:
  seo=PAGE_SEO.get(path) or {}
  return (seo.get('h1') or CATEGORIES[parts[1]][1]).rstrip('.')
 if len(parts)==2 and parts[0]=='collections' and parts[1] in COLLECTIONS:
  return COLLECTIONS[parts[1]]['label']+' reference libraries'
 raise SystemExit(f'No page title for {path}')

def built_with_page():
 updated=built_with.load()['updatedAt']
 shown=built_with.human_date(updated)
 by={resource['slug']:resource for resource in RES}
 cards=built_with.hub_cards(by,built_with_label,ROOT/'static')
 crumb=[('Home','/'),(built_with.HUB_TITLE,None)]
 body=f'<div class="page-width">{breadcrumbs(crumb)}</div><section class="text-hero page-width"><h1>{E(built_with.HUB_H1)}</h1><p class="built-with-intro">{E(built_with.HUB_INTRO)} Updated <time datetime="{E(updated)}">{E(shown)}</time>.</p></section><div class="prose page-width"><div class="built-with-list">{cards}</div><p>The <a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a> is the playbook from catalog references to a finished video.</p></div>'
 schema=built_with.schema_graph(RES,built_with_label,SITE)
 write('/built-with/index.html',layout(built_with.HUB_TITLE,built_with.HUB_META,body,'/built-with/',[crumb_schema(crumb),schema],document_title=built_with.HUB_TITLE,markdown=True))
 write('/built-with.md',built_with.hub_markdown(by,built_with_label,SITE))
 write('/api/built-with.json',json.dumps(built_with.api_document(RES,SITE),indent=2,ensure_ascii=False)+'\n')

def main():
 built_with.validate(built_with.load(),RES,ROOT/'static',site_routes())
 if OUT.exists():shutil.rmtree(OUT)
 OUT.mkdir()
 shutil.copytree(ROOT/'static',OUT,dirs_exist_ok=True)
 shutil.copytree(ROOT/'assets',OUT/'assets',dirs_exist_ok=True)
 import landing_pages
 import sms_marketing_examples
 import alternatives_pages
 import examples_pages
 sms_marketing_examples.install(landing_pages)
 alternatives_pages.install(landing_pages)
 examples_pages.install(landing_pages)
 home();category_pages();collection_pages();resource_pages();agent_pages();skill_page();guide_cards=guide_pages();guide_cards+=landing_pages.publish(sys.modules[__name__]);write_guide_index(guide_cards);info_pages();brand_page();growth_pages();built_with_page();import workflows_hub;workflows_hub.publish(sys.modules[__name__]);built_with.append_guide_notes(OUT,RES,SITE)
 starter_prompts.publish_hub(write,layout,crumb_schema,breadcrumbs,RES,CATEGORIES,icon('copy',16),SITE)
 public_fields=['collections','sectionTypes','subcategories','workflow','slug','name','url','outboundUrl','description','categories','kind','bestFor','editorialNote','pricing','access','agentPrompt','checkedAt','sourceStatus','image','icon','featured']
 catalog_resources=[]
 for r in RES:
  record={k:r[k] for k in public_fields}
  record['starterPrompts']=starter_prompts.public_entry(r['slug'])
  catalog_resources.append(record)
 write('/catalog.json',json.dumps({'schemaVersion':'2.0','name':'Agent Swipe File','url':SITE,'updatedAt':PUBLICATION['contentModifiedAt'][:10],'resourceCount':len(RES),'taxonomy':{'categories':{k:v[0] for k,v in CATEGORIES.items()},'subcategories':SUBCATEGORIES,'collections':{k:{'label':c['label'],'description':c['description'],'url':SITE+'/collections/'+k+'/'} for k,c in COLLECTIONS.items()},'sectionTypes':SECTION_TYPES},'resources':catalog_resources},indent=2,ensure_ascii=False))
 write_machine_files(write,ROOT,RES,index_categories(),SUBCATEGORIES,COLLECTIONS,PUBLICATION['contentModifiedAt'][:10],guide_cards,comparisons=landing_pages.COMPARISONS,full_records=catalog_resources)
 write('/robots.txt',robots_txt())
 add_homepage_browse_section()
 paths=['/']+['/'+str(p.relative_to(OUT)).replace('index.html','') for p in OUT.rglob('index.html') if p.parent!=OUT and p.parent.name!='thanks']
 write('/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{E(SITE+p)}</loc><lastmod>{E(sitemap_lastmod(p))}</lastmod></url>' for p in sorted(set(paths)))+'</urlset>')
 (OUT/'sitemap.xml.gz').write_bytes(gzip.compress((OUT/'sitemap.xml').read_bytes(),mtime=0))
 redirects='https://agentswipefile.netlify.app/* https://agentswipefile.com/:splat 301!\n/index.html / 301!\n'
 redirects+=''.join(f'{path}index.html {path} 301!\n' for path in sorted(set(paths)) if path!='/')
 redirects+='/resources /#collection 302\n/libraries /#collection 302\n/resources/blender-mcp/ /resources/mcp-for-blender/ 301!\n/mcp /.netlify/functions/mcp 200!\n/mcp/ /.netlify/functions/mcp 200!\n/api/stats/agents /.netlify/functions/agent-stats 200!\n/api/stats/agents/ /.netlify/functions/agent-stats 200!\n'
 write('/_redirects',redirects)
 headers=''.join(f'/resources/{r["slug"]}.md\n  Link: <{SITE}/resources/{r["slug"]}/>; rel="canonical"\n\n' for r in RES)
 headers+=f'/built-with.md\n  Link: <{SITE}/built-with/>; rel="canonical"\n\n'
 write('/_headers',headers)
 print(f'Built {len(paths)} indexable HTML pages, {len(RES)} Markdown resources, JSON catalog, and contact forms at {SITE}.')

if __name__=='__main__':main()
