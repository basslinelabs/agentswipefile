"""Growth surfaces generated from the assembled catalog. No hand-copied records."""
from datetime import datetime, timezone
from email.utils import format_datetime
from urllib.parse import urlparse
import html
import json
import os

SITE=os.environ.get('SITE_URL','https://agentswipefile.com').rstrip('/')
E=lambda value: html.escape(str(value),quote=True)
MAX_LIMIT=25

# Workflow order for the first swipe pack. The why line is each record's
# catalog description, filled in at render time. Edit and QA stay empty:
# no listing's description, kind, or best-for line is a UGC timeline editor
# or an ad-claim QA tool.
DTC_PACK={
 'slug':'dtc-ugc-ad-stack',
 'title':'The DTC UGC ad stack',
 'description':'Catalog resources for a DTC brand marketer researching ads and creator examples, then scripting and generating video. Each why line is that resource’s catalog description.',
 'steps':[
  {'id':'research','title':'Research','slugs':['meta-ad-library','tiktok-creative-center-top-ads','tiktok-commercial-content-library','minea','the-artoo-swipe-file','monroe','foreplay']},
  {'id':'script','title':'Script','slugs':['billo-creative-insider','hookest','adpromptlab']},
  {'id':'generate','title':'Generate','slugs':['video-shotcraft','remotion','hyperframes']},
  {'id':'edit','title':'Edit','slugs':[]},
  {'id':'qa','title':'QA','slugs':[]},
 ]
}

def beehiiv_url():
 raw=os.environ.get('BEEHIIV_EMBED_URL','').strip()
 if not raw:return ''
 parsed=urlparse(raw)
 if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or any(char in raw for char in ' <>"\''):
  raise SystemExit('BEEHIIV_EMBED_URL must be one https URL with no userinfo, spaces, or markup.')
 return raw

def tags_for(resource):
 seen=[]
 for key in list(resource.get('subcategories') or [])+list(resource.get('collections') or []):
  if key not in seen:seen.append(key)
 return seen

def public_access(resource):
 rows=[]
 for item in resource.get('access') or []:
  if not isinstance(item,dict):continue
  row={key:item[key] for key in ('label','url','status') if item.get(key)}
  if row:rows.append(row)
 return rows

def public_resource(resource):
 pricing=(resource.get('workflow') or {}).get('pricing') or {}
 record={
  'id':resource['slug'],
  'name':resource['name'],
  'url':f'{SITE}/resources/{resource["slug"]}/',
  'officialUrl':resource['url'],
  'markdownUrl':f'{SITE}/resources/{resource["slug"]}.md',
  'description':resource['description'],
  'kind':resource['kind'],
  'bestFor':list(resource['bestFor']),
  'categories':list(resource['categories']),
  'subcategories':list(resource.get('subcategories') or []),
  'collections':list(resource.get('collections') or []),
  'tags':tags_for(resource),
  'pricing':resource.get('pricing') or '',
  'pricingSourceUrl':pricing.get('sourceUrl') or '',
  'access':public_access(resource),
  'reviewBeforeInstalling':bool(resource.get('reviewBeforeInstalling')),
  'lastChecked':resource.get('lastChecked'),
 }
 if resource.get('status'):
  record['status']=resource['status']
 if resource.get('unavailableSince'):
  record['unavailableSince']=resource['unavailableSince']
 if resource.get('status')=='unavailable' and resource.get('reason'):
  record['reason']=resource['reason']
 return record

def legend(resources,categories,subcategories,collections):
 counts={}
 tag_counts={}
 for resource in resources:
  for key in resource['categories']:counts[key]=counts.get(key,0)+1
  for key in tags_for(resource):tag_counts[key]=tag_counts.get(key,0)+1
 category_rows=[{'id':key,'label':categories[key][0],'url':f'{SITE}/libraries/{key}/','count':counts.get(key,0)} for key in categories]
 tag_rows=[]
 keys=[]
 for key in list(subcategories)+list(collections):
  if key not in keys:keys.append(key)
 for key in keys:
  kinds=[]
  if key in subcategories:kinds.append('subcategory')
  if key in collections:kinds.append('collection')
  row={'id':key,'label':collections[key]['label'] if key in collections else subcategories[key],'kinds':kinds,'count':tag_counts.get(key,0)}
  if key in collections:row['url']=f'{SITE}/collections/{key}/'
  tag_rows.append(row)
 return category_rows,tag_rows

def catalog_document(resources,categories,subcategories,collections,updated_at):
 category_rows,tag_rows=legend(resources,categories,subcategories,collections)
 records=[public_resource(resource) for resource in resources]
 return {
  'schemaVersion':'1.0',
  'name':'Agent Swipe File',
  'url':SITE,
  'generatedFrom':'data/resources.json',
  'updatedAt':updated_at,
  'resourceCount':len(records),
  'maxLimit':MAX_LIMIT,
  'dateNote':'lastChecked is the capture or verification date stored on the record. It is null when the record has no such date. It is not the catalog checkedAt date.',
  'categories':category_rows,
  'tags':tag_rows,
  'resources':records,
 }

def categories_document(document):
 return {'schemaVersion':document['schemaVersion'],'name':document['name'],'url':document['url'],'updatedAt':document['updatedAt'],'categories':document['categories'],'tags':document['tags']}

def llms_guide_line(entry):
 """One guide index line. Entries are (path, title, description) or the older (slug, title, description, ...) tuple."""
 if isinstance(entry[0],str) and entry[0].startswith('/'):
  path,title,desc=entry[0],entry[1],entry[2]
 else:
  path,title,desc=f'/guides/{entry[0]}/',entry[1],entry[2]
 return f'- [{title}]({SITE}{path}): {desc}'

def llms_txt(resources,categories,collections,guides,comparisons=None,twins=None):
 by_slug={resource['slug']:resource for resource in resources}
 lines=[
  '# Agent Swipe File',
  '',
  '> A curated directory of creative reference libraries for people and AI agents.',
  '',
  '## Start here',
  '',
  f'- [Home]({SITE}/): browse the collection.',
  f'- [Built with the catalog]({SITE}/built-with/): assets this site made from its own catalog, with the references used.',
  f'- [Built-with feed]({SITE}/api/built-with.json): the same assets and references, with absolute URLs.',
  f'- [For agents]({SITE}/for-agents/): briefs, Markdown, and the difference between browser access and documented agent access.',
  f'- [Starter prompts]({SITE}/prompts/): starter prompts for applying a resource to your own brand.',
  f'- [Compare]({SITE}/compare/): side-by-side notes from catalog records.',
  f'- [Agent catalog]({SITE}/agents/): how to read the feeds and connect the read-only MCP server.',
  f'- [Full resource index]({SITE}/llms-full.txt): one compact entry per resource.',
  f'- [JSON catalog]({SITE}/catalog.json): public catalog schema 2.0. About 1.6 MB.',
  f'- [Resource feed]({SITE}/api/resources.json): about 220 KB. Use this feed for agents. Ids, page URLs, pricing, access, categories, tags, and last-checked dates.',
  f'- [Categories and tags]({SITE}/api/categories.json): counts for the same feed.',
  f'- [Category records]({SITE}/api/categories/ads.json): full catalog records for one category. Other category ids use the same folder.',
  f'- [RSS feed]({SITE}/feed.xml): resources newest first, dated from the catalog check date.',
  f'- [MCP server]({SITE}/mcp): read-only Streamable HTTP. No account. No writes.',
  f'- [Swipe packs]({SITE}/packs/): curated sequences of resources already in the catalog.',
  f'- [Featured badges]({SITE}/badges/): Markdown and HTML for a featured badge that links back to a resource page.',
  '',
  '## Guides',
  '',
  f'- [Field notes]({SITE}/guides/): short research guides.',
 ]
 for entry in guides:
  lines.append(llms_guide_line(entry))
 if comparisons:
  lines+=['','## Comparisons','']
  for entry in comparisons:
   lines.append(llms_guide_line(entry))
 lines+=['','## Packs','',f'- [The DTC UGC ad stack]({SITE}/packs/dtc-ugc-ad-stack/): {DTC_PACK["description"]}','','## Categories','']
 for key,(label,_title,desc,_glyph) in categories.items():
  lines.append(f'- [{label}]({SITE}/libraries/{key}/): {desc}')
 lines+=['','## Collections','']
 for key,collection in collections.items():
  lines.append(f'- [{collection["label"]}]({SITE}/collections/{key}/): {collection["description"]}')
 lines+=['','Resources can appear in more than one evidenced collection. A missing label is not evidence of absence.','','## Featured resources','']
 for resource in resources:
  if resource.get('featured') and resource.get('status')!='unavailable':
   lines.append(f'- [{resource["name"]}]({SITE}/resources/{resource["slug"]}.md): featured resource. Read the Markdown guide, then the catalog record.')
 lines+=['','## Optional','',f'- [Free directory skill]({SITE}/skill/): task matching from the public catalog. No MCP server is required for the skill.',f'- [How we curate]({SITE}/about/)',f'- [Privacy]({SITE}/privacy/)','']
 if twins:
  lines+=['','## JSON twins','','Each line is the JSON twin of a human page. The Markdown twin uses the same path with .md.','']
  for path,title in twins:
   lines.append(f'- [{title}]({SITE}{path})')
 if not by_slug:raise SystemExit('llms.txt needs the catalog.')
 return '\n'.join(lines)

def compact_entry(record):
 tags=f' Tags: {", ".join(record["tags"])}.' if record['tags'] else ''
 categories=', '.join(record['categories'])
 description=' '.join(record['description'].split())
 checked=f' Last checked: {record["lastChecked"]}.' if record.get('lastChecked') else ''
 status=' Status: unavailable.' if record.get('status')=='unavailable' else ''
 json_url=record['markdownUrl'].removesuffix('.md')+'.json' if record.get('markdownUrl','').endswith('.md') else ''
 twin=f' JSON: {json_url}.' if json_url else ''
 return f'- [{record["name"]}]({record["url"]}): {description} Categories: {categories}.{tags}{checked}{status}{twin}'

def llms_full_txt(records):
 body='\n'.join(compact_entry(record) for record in records)
 return f'''# Agent Swipe File — full resource index

> One compact entry per catalog resource. Descriptions, categories, tags, and dates are copied from the catalog at build time. Last checked is the record evidence date, and it is omitted when that date is null.

{body}
'''

def rss_datetime(day):
 parsed=datetime.strptime(day,'%Y-%m-%d').replace(tzinfo=timezone.utc)
 return format_datetime(parsed)

def feed_xml(records,updated_at,checked_at=None):
 """RSS stays on checkedAt so every item has a date. lastChecked can be null."""
 checked_at=checked_at or {}
 grouped={}
 for record in records:
  day=checked_at.get(record['id']) or record.get('lastChecked')
  if not day:continue
  grouped.setdefault(day,[]).append(record)
 items=[]
 for day in sorted(grouped,reverse=True):
  for record in sorted(grouped[day],key=lambda item: item['id']):
   description=E(record['description'])
   categories=''.join(f'<category>{E(key)}</category>' for key in record['categories'])
   items.append(f'''<item><title>{E(record["name"])}</title><link>{E(record["url"])}</link><guid isPermaLink="false">{E(record["url"]+"#"+day)}</guid><pubDate>{rss_datetime(day)}</pubDate><description>{description}</description>{categories}</item>''')
 updated=rss_datetime(updated_at[:10])
 return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>New on Agent Swipe File</title><link>{E(SITE)}/</link><description>Resources in the Agent Swipe File catalog, newest by the catalog check date. pubDate is that date at 00:00:00 UTC because the catalog stores a date, not a clock time.</description><language>en</language><lastBuildDate>{updated}</lastBuildDate><atom:link href="{E(SITE)}/feed.xml" rel="self" type="application/rss+xml"/>{''.join(items)}</channel></rss>
'''

def badge_markdown(slug,dark=False):
 file='featured-dark.svg' if dark else 'featured.svg'
 return f'[![Featured on Agent Swipe File]({SITE}/badges/{file})]({SITE}/resources/{slug}/?utm_source=badge&utm_medium=referral)'

def badge_html(slug,dark=False):
 file='featured-dark.svg' if dark else 'featured.svg'
 href=f'{SITE}/resources/{slug}/?utm_source=badge&utm_medium=referral'
 src=f'{SITE}/badges/{file}'
 return f'<a href="{E(href)}"><img src="{E(src)}" width="248" height="28" alt="Featured on Agent Swipe File"></a>'

def badge_svg(dark=False):
 if dark:
  background,ink,stroke='#103781','#FAF8F2','#103781'
 else:
  background,ink,stroke='#FAF8F2','#1646AC','#D9D3C6'
 return f'''<svg xmlns="http://www.w3.org/2000/svg" width="248" height="28" viewBox="0 0 248 28" role="img" aria-label="Featured on Agent Swipe File">
<title>Featured on Agent Swipe File</title>
<rect width="248" height="28" rx="6" fill="{background}"/>
<rect x="0.5" y="0.5" width="247" height="27" rx="5.5" fill="none" stroke="{stroke}"/>
<text x="124" y="18" text-anchor="middle" fill="{ink}" font-family="Manrope, system-ui, sans-serif" font-size="12" font-weight="700">Featured on Agent Swipe File</text>
</svg>
'''

def newsletter_block(placement='page'):
 url=beehiiv_url()
 heading='New on Agent Swipe File'
 if not url:
  return ''
 host=E(urlparse(url).hostname)
 return f'''<aside class="newsletter-block newsletter-{E(placement)}" data-newsletter-state="form"><div><h2>{heading}</h2><p>A weekly email of resources added or updated in the directory. Subscribe posts your email to {host}. This page does not add a tracker script. <a href="/privacy/">Privacy</a></p></div><form data-newsletter="beehiiv" method="post" action="{E(url)}"><label>Email<input type="email" name="email" required autocomplete="email" maxlength="254" placeholder="you@company.com"></label><button class="button button-dark" type="submit">Subscribe</button></form><a class="text-link" href="/feed.xml">RSS feed</a></aside>'''

def privacy_newsletter_note():
 url=beehiiv_url()
 if not url:
  return ''
 host=E(urlparse(url).hostname)
 return f'<section><h2>Weekly email.</h2><p>Where the signup form is shown, it posts the email address you submit to {host}. The directory does not add a third-party analytics script to that form. The newsletter host has its own privacy terms. You can follow the same updates from the <a href="/feed.xml">RSS feed</a> without submitting an address.</p></section>'

def resource_badge_html(resource):
 markdown=badge_markdown(resource['slug'])
 return f'''<section class="badge-snippet detail-panel"><h2>Featured here? Add the badge.</h2><p>A static badge that links to this page. It does not mean the vendor endorses the directory.</p><a href="{E(SITE)}/resources/{E(resource["slug"])}/?utm_source=badge&amp;utm_medium=referral"><img src="/badges/featured.svg" width="248" height="28" alt="Featured on Agent Swipe File"></a><pre class="badge-markdown" id="badge-md-{E(resource["slug"])}">{E(markdown)}</pre><button class="button button-white" type="button" data-copy-target="badge-md-{E(resource["slug"])}" data-copy-kind="snippet">Copy Markdown</button></section>'''

def agents_page_body():
 # Directory credit for the read-only server. utm_source is required on every outbound link.
 glama='https://glama.ai/mcp/connectors/com.agentswipefile/agent-swipe-file?utm_source=agentswipefile&utm_medium=referral&utm_campaign=mcp'
 glama_badge='https://glama.ai/mcp/connectors/com.agentswipefile/agent-swipe-file/badges/score.svg'
 configs=[
  ('Claude Code','''{
  "mcpServers": {
    "agent-swipe-file": {
      "type": "http",
      "url": "https://agentswipefile.com/mcp"
    }
  }
}''','Add this to the project `.mcp.json` or the user Claude Code MCP config.'),
  ('Cursor','''{
  "mcpServers": {
    "agent-swipe-file": {
      "url": "https://agentswipefile.com/mcp"
    }
  }
}''','Add this to `.cursor/mcp.json` or Cursor Settings → MCP.'),
  ('Claude Desktop','''{
  "mcpServers": {
    "agent-swipe-file": {
      "url": "https://agentswipefile.com/mcp"
    }
  }
}''','Add this to the desktop app’s MCP config where that build accepts a remote URL. No command and no token.'),
 ]
 blocks=''.join(f'<section><h3>{E(name)}</h3><p>{E(note)}</p><pre class="config-snippet" id="mcp-config-{E(name.lower().replace(" ","-"))}">{E(config)}</pre><button class="button button-white" type="button" data-copy-target="mcp-config-{E(name.lower().replace(" ","-"))}" data-copy-kind="snippet">Copy config</button></section>' for name,config,note in configs)
 return f'''<section><h2>Read the catalog without an account.</h2><ul>
<li><a href="/llms.txt">/llms.txt</a> is the short index: what the site is, where the sections are, and which feeds to open.</li>
<li><a href="/llms-full.txt">/llms-full.txt</a> has one compact line per resource.</li>
<li><a href="/api/resources.json">/api/resources.json</a> is the read-only JSON feed. It includes the id, page URL, official URL, pricing, access, categories, tags, and last-checked date.</li>
<li><a href="/api/categories.json">/api/categories.json</a> is the category and tag legend for that feed.</li>
<li><a href="/api/categories/ads.json">/api/categories/ads.json</a> is the full catalog for ads. Every category id has a file in that folder.</li>
<li><a href="/catalog.json">/catalog.json</a> remains the fuller public catalog.</li>
<li><a href="/feed.xml">/feed.xml</a> is the RSS feed, newest catalog check date first.</li>
<li><a href="/server.json">/server.json</a> is MCP registry-style metadata. It is not a registry publication.</li>
<li><a href="https://agentswipefile.com/api/stats/agents">/api/stats/agents</a> is the public daily count of feed reads and MCP tool calls. It returns totals only.</li>
</ul><p>The feeds are generated from the catalog when the site is built. They do not call vendor sites.</p></section>
<section><h2>Read-only MCP server.</h2><p>The production endpoint is <a href="https://agentswipefile.com/mcp">https://agentswipefile.com/mcp</a>. It speaks Streamable HTTP, serves the catalog bundled at build time, and has no login, no write tools, and no outbound requests. A tool <code>limit</code> above 25 is capped at 25. Search text longer than 200 characters is rejected.</p>
<ul>
<li><code>search_resources</code>: query, optional category id, optional limit.</li>
<li><code>get_resource</code>: id, the catalog slug.</li>
<li><code>list_categories</code>: category and tag counts.</li>
<li><code>list_recent</code>: newest catalog check dates, optional limit.</li>
</ul>
<p>Also listed on <a href="{E(glama)}">Glama</a>.</p>
<p><a href="{E(glama)}"><img src="{E(glama_badge)}" width="110" height="20" alt="Agent Swipe File MCP connector on Glama"></a></p>
<p>Every result includes the resource page URL on agentswipefile.com. The local static server does not run this function. After <code>npm run build</code>, run <code>node scripts/mcp-local.mjs</code> and POST to <code>http://127.0.0.1:4174/mcp</code>.</p></section>
<section><h2>Client setup.</h2>{blocks}</section>
<section><h2>What the server will not do.</h2><p>It cannot add or edit listings, install a vendor’s code, or fetch a live vendor page. Open the resource page before you act on a result.</p></section>
<section><h2>For tools that read the web.</h2><p>Resource pages are rendered as regular HTML, with descriptive headings, original editorial text, source links, and structured data. Each has a Markdown version at <code>/resources/slug.md</code>. The public <a href="/catalog.json">JSON catalog</a> contains the same approved listing information.</p><p>The directory can be read by crawlers and tools such as Firecrawl. A vendor's separate website may still require an account, a paid plan, or its own connector.</p><p><a href="/llms.txt">Read the agent index</a> for the available entry points. The <a href="/agents/">agent catalog</a> explains the JSON feed, RSS feed, and read-only MCP server.</p></section>'''

def badges_page_body(resources):
 rows=[]
 for resource in resources:
  light=badge_markdown(resource['slug'])
  dark=badge_markdown(resource['slug'],dark=True)
  light_html=badge_html(resource['slug'])
  dark_html=badge_html(resource['slug'],dark=True)
  slug=E(resource['slug'])
  rows.append(f'''<section class="badge-resource" id="{slug}"><h3><a href="/resources/{slug}/">{E(resource["name"])}</a></h3><img src="/badges/featured.svg" width="248" height="28" alt="Featured on Agent Swipe File"><img src="/badges/featured-dark.svg" width="248" height="28" alt="Featured on Agent Swipe File"><h4>Markdown</h4><pre id="badge-md-{slug}">{E(light)}</pre><button class="button button-white" type="button" data-copy-target="badge-md-{slug}" data-copy-kind="snippet">Copy light Markdown</button><pre id="badge-md-dark-{slug}">{E(dark)}</pre><button class="button button-white" type="button" data-copy-target="badge-md-dark-{slug}" data-copy-kind="snippet">Copy dark Markdown</button><h4>HTML</h4><pre id="badge-html-{slug}">{E(light_html)}</pre><button class="button button-white" type="button" data-copy-target="badge-html-{slug}" data-copy-kind="snippet">Copy light HTML</button><pre id="badge-html-dark-{slug}">{E(dark_html)}</pre><button class="button button-white" type="button" data-copy-target="badge-html-dark-{slug}" data-copy-kind="snippet">Copy dark HTML</button></section>''')
 return f'''<section><h2>Two static files.</h2><p>Light and dark badges are generated SVG files. They link to a resource page with <code>utm_source=badge</code>. Featuring here is a directory credit, not a vendor endorsement or a performance claim.</p><p><a href="/badges/featured.svg">Light SVG</a> · <a href="/badges/featured-dark.svg">Dark SVG</a></p></section>{''.join(rows)}'''

def _pack_resources(resources):
 by={resource['slug']:resource for resource in resources}
 missing=[slug for step in DTC_PACK['steps'] for slug in step['slugs'] if slug not in by]
 if missing:raise SystemExit(f'Swipe pack cites slugs missing from the catalog: {missing}')
 return by

def pack_index_body():
 return f'''<section><h2>Sequences, not a second catalog.</h2><p>A pack points at resources that are already listed. It does not add claims, prices, or members.</p><article class="guide-card"><h2><a href="/packs/{DTC_PACK["slug"]}/">{E(DTC_PACK["title"])}</a></h2><p>{E(DTC_PACK["description"])}</p><a class="text-link" href="/packs/{DTC_PACK["slug"]}/">Open the stack</a></article></section>{newsletter_block("page")}'''

def pack_page_body(resources):
 by=_pack_resources(resources)
 steps=[]
 for step in DTC_PACK['steps']:
  if step['id']=='edit':
   body='<p>No listing’s description, kind, or best-for line describes a UGC timeline editor. Remotion and HyperFrames sit under Generate as code-based video tools.</p>'
  elif step['id']=='qa':
   body='<p>No listing’s description, kind, or best-for line describes an ad-claim or footage QA tool. A listing does not grant reuse of another brand’s footage, likeness, or claims. <a href="/guides/ugc-reference-to-brief/">From a UGC reference to an original brief</a> is a field note about writing a brief, not a QA product.</p>'
  else:
   items=[]
   for slug in step['slugs']:
    resource=by[slug]
    access=resource.get('pricing') or ''
    access_bit=f' Access label: {E(access)}.' if access else ''
    items.append(f'''<li><h3><a href="/resources/{E(slug)}/">{E(resource["name"])}</a></h3><p>{E(resource["description"])}</p><p class="pack-meta">Catalog kind: {E(resource["kind"])}.{access_bit}</p></li>''')
   body=f'<ol class="pack-steps">{"".join(items)}</ol>'
  steps.append(f'<section id="{E(step["id"])}"><h2>{E(step["title"])}</h2>{body}</section>')
 return f'''{''.join(steps)}{newsletter_block("page")}'''

def robots_txt():
 return f'''User-agent: *
Allow: /

Sitemap: {SITE}/sitemap.xml

# Agent-readable catalog, linked from /agents/ which is listed in the sitemap.
# {SITE}/llms.txt
# {SITE}/llms-full.txt
# {SITE}/api/resources.json
# {SITE}/api/categories.json
# {SITE}/feed.xml
# {SITE}/mcp
'''

def category_shard(key,label,records,updated_at):
 matched=[record for record in records if key in (record.get('categories') or [])]
 return {
  'schemaVersion':'2.0',
  'name':'Agent Swipe File',
  'url':SITE,
  'updatedAt':updated_at,
  'category':{'id':key,'label':label,'url':f'{SITE}/libraries/{key}/'},
  'resourceCount':len(matched),
  'resources':matched,
 }

def write_category_shards(write,records,categories,updated_at):
 for key,(label,_title,_desc,_glyph) in categories.items():
  write(f'/api/categories/{key}.json',json.dumps(category_shard(key,label,records,updated_at),indent=2,ensure_ascii=False)+'\n')

def write_machine_files(write,root,resources,categories,subcategories,collections,updated_at,guides,supplement='',comparisons=None,full_records=None,twins=None):
 document=catalog_document(resources,categories,subcategories,collections,updated_at)
 payload=json.dumps(document,indent=2,ensure_ascii=False)+'\n'
 write('/api/resources.json',payload)
 write('/api/categories.json',json.dumps(categories_document(document),indent=2,ensure_ascii=False)+'\n')
 if full_records is not None:
  write_category_shards(write,full_records,categories,updated_at)
 index=llms_txt(resources,categories,collections,guides,comparisons,twins).rstrip()+'\n'
 if supplement.strip():
  index+=supplement.strip()+'\n'
 write('/llms.txt',index)
 write('/llms-full.txt',llms_full_txt(document['resources']))
 checked_at={resource['slug']:resource.get('checkedAt') for resource in resources}
 write('/feed.xml',feed_xml(document['resources'],updated_at,checked_at))
 write('/badges/featured.svg',badge_svg(False))
 write('/badges/featured-dark.svg',badge_svg(True))
 write('/server.json',(root/'server.json').read_text())
 function_catalog=root/'netlify'/'functions'/'catalog.json'
 function_catalog.parent.mkdir(parents=True,exist_ok=True)
 function_catalog.write_text(payload,encoding='utf-8')
 return document
