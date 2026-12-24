"""Checks for generated feeds, llms indexes, badges, packs, and the newsletter fallback."""
from pathlib import Path
from urllib.parse import urlparse
import json
import os
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from bs4 import BeautifulSoup
import growth_kit

ROOT=Path(__file__).resolve().parents[1]
DIST=Path(os.environ.get('BUILD_DIR',str(ROOT/'dist'))).resolve()
SITE='https://agentswipefile.com'
SOURCE=json.loads((ROOT/'data/resources.json').read_text())
BY={resource['slug']:resource for resource in SOURCE}

def fail(message):
 raise SystemExit(message)

def main():
 document=json.loads((DIST/'api/resources.json').read_text())
 bundled=json.loads((ROOT/'netlify/functions/catalog.json').read_text())
 if document!=bundled:fail('Function catalog drifted from /api/resources.json')
 if document['resourceCount']!=len(SOURCE) or len(document['resources'])!=len(SOURCE):fail('Resource feed count')
 if document['maxLimit']!=25 or document['generatedFrom']!='data/resources.json':fail('Feed contract')
 seen=set()
 generated={record['id']:record for record in document['resources']}
 for record in (growth_kit.public_resource(resource) for resource in SOURCE):
  source=generated.get(record['id'])
  if source!=record:fail(f'Public record drifted for {record["id"]}')
  if record['id'] in seen:fail('Duplicate id')
  seen.add(record['id'])
  original=BY[record['id']]
  if record['url']!=f'{SITE}/resources/{record["id"]}/':fail('Page URL')
  if record['officialUrl']!=original['url']:fail('Official URL')
  if record['categories']!=original['categories']:fail('Categories')
  if record['lastChecked']!=original['checkedAt']:fail('Last checked')
  if record['reviewBeforeInstalling']!=bool(original.get('reviewBeforeInstalling')):fail('Review flag')
  if 'warning' in record or 'reviewWarning' in document:fail('Review warning was published')
 if seen!=set(generated):fail('Feed ids diverged from the catalog')
 categories=json.loads((DIST/'api/categories.json').read_text())
 if categories['categories']!=document['categories'] or categories['tags']!=document['tags']:fail('Category legend drifted')
 if sum(row['count'] for row in categories['categories'])!=sum(len(resource['categories']) for resource in SOURCE):fail('Category counts')
 llms=(DIST/'llms.txt').read_text()
 for needle in ['# Agent Swipe File','> Agent Swipe File is a curated directory of creative reference libraries for people and AI agents.','## Start here','## Guides','## Packs','## Categories','## Collections','## Featured resources',f'{SITE}/llms-full.txt',f'{SITE}/api/resources.json',f'{SITE}/api/categories.json',f'{SITE}/feed.xml',f'{SITE}/mcp',f'{SITE}/agents/',f'{SITE}/catalog.json',f'{SITE}/guides/ugc-reference-to-brief/',f'{SITE}/packs/dtc-ugc-ad-stack/',f'- [Built with the catalog]({SITE}/built-with/): assets this site made from its own catalog, with the references used.',f'{SITE}/api/built-with.json']:
  if needle not in llms:fail(f'llms.txt missing {needle}')
 if llms.count('\n- [')>=len(SOURCE):fail('llms.txt should stay an index, with the full list in llms-full.txt')
 full_text=(DIST/'llms-full.txt').read_text()
 if 'Agent Swipe File is a curated directory of creative reference libraries for people and AI agents.' not in full_text:fail('llms-full.txt missing the entity sentence')
 if '\u2014' in full_text:fail('llms-full.txt contains an em dash')
 full=full_text.splitlines()
 entries=[line for line in full if line.startswith('- [')]
 if len(entries)!=len(SOURCE):fail(f'llms-full entries {len(entries)}')
 for record in document['resources']:
  line=next(item for item in entries if f']({record["url"]})' in item)
  if record['description'] not in line or f'Last checked: {record["lastChecked"]}' not in line:fail(f'Compact entry {record["id"]}')
  if 'Review before installing' in line:fail('Compact entry surfaces the review label')
 feed=ET.fromstring((DIST/'feed.xml').read_text())
 items=feed.findall('./channel/item')
 if len(items)!=len(SOURCE):fail('Feed item count')
 parsed=[parsedate_to_datetime(item.find('pubDate').text) for item in items]
 if parsed!=sorted(parsed,reverse=True):fail('Feed is not newest first')
 newest=max(resource['checkedAt'] for resource in SOURCE)
 newest_ids=[item.find('guid').text.rsplit('#',1)[1] for item in items if item.find('guid').text.endswith('#'+newest)]
 if newest_ids!=sorted(newest_ids):fail('Same-day feed items are not ordered by id')
 if newest not in items[0].find('pubDate').text and newest not in items[0].find('guid').text:fail('Newest catalog date missing')
 channel=feed.find('channel')
 atom='{http://www.w3.org/2005/Atom}link'
 if channel.find(atom).attrib.get('href')!=f'{SITE}/feed.xml':fail('Atom self link')
 if 'Review before installing' in (DIST/'llms.txt').read_text() or 'Review before installing' in (DIST/'llms-full.txt').read_text() or 'Review before installing' in (DIST/'feed.xml').read_text():fail('A feed surfaces the review label')
 robots=(DIST/'robots.txt').read_text()
 for needle in [f'Sitemap: {SITE}/sitemap.xml',f'{SITE}/llms.txt',f'{SITE}/llms-full.txt',f'{SITE}/api/resources.json',f'{SITE}/api/categories.json',f'{SITE}/feed.xml',f'{SITE}/mcp']:
  if needle not in robots:fail(f'robots missing {needle}')
 if 'Disallow: /assets' in robots:fail('robots blocked assets')
 sitemap=ET.parse(DIST/'sitemap.xml')
 locations={node.text for node in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
 for path in ['/agents/','/badges/','/packs/','/packs/dtc-ugc-ad-stack/']:
  if SITE+path not in locations:fail(f'sitemap missing {path}')
 for name in ['featured.svg','featured-dark.svg']:
  svg=(DIST/'badges'/name).read_text()
  if 'Featured on Agent Swipe File' not in svg or 'width="248"' not in svg:fail(name)
 sample=BY['remotion']
 page=BeautifulSoup((DIST/'resources/remotion/index.html').read_text(),'html.parser')
 expected=growth_kit.badge_markdown('remotion')
 if page.select_one('.badge-snippet') or page.select_one('#badge-md-remotion'):fail('Resource pages should not render the badge')
 text=page.get_text(' ',strip=True)
 if 'Review before installing' in text or page.select_one('.review-tag'):fail('Remotion page renders the review label')
 if not sample.get('reviewBeforeInstalling'):fail('Remotion record lost the internal review flag')
 remotion_md=(DIST/'resources/remotion.md').read_text()
 if 'The official skills repository is github.com/remotion-dev/skills' not in remotion_md:fail('Remotion install note missing from the Markdown twin')
 if 'The official skills repository is github.com/remotion-dev/skills' in text:fail('Remotion install note should leave the human page')
 badges=BeautifulSoup((DIST/'badges/index.html').read_text(),'html.parser')
 if len(badges.select('.badge-resource'))!=len(SOURCE):fail('Badge page coverage')
 if badges.select_one('#badge-md-remotion').get_text()!=expected:fail('Badge page markdown')
 agents=BeautifulSoup((DIST/'agents/index.html').read_text(),'html.parser')
 agent_text=agents.get_text(' ',strip=True)
 for needle in ['/llms.txt','/llms-full.txt','/api/resources.json','/api/categories.json','/feed.xml','search_resources','get_resource','list_categories','list_recent','https://agentswipefile.com/mcp','Claude Code','Cursor','Claude Desktop']:
  if needle not in agents.decode() and needle not in agent_text:fail(f'Agents page missing {needle}')
 if 'Review before installing' in agent_text or 'review-before-installing' in agent_text.lower():fail('Agents page surfaces the review label')
 glama='https://glama.ai/mcp/connectors/com.agentswipefile/agent-swipe-file'
 glama_links=[a for a in agents.select('a[href]') if a['href'].startswith(glama)]
 if len(glama_links)!=2:fail(f'Agents page should link the Glama listing twice, found {len(glama_links)}')
 for link in glama_links:
  if 'utm_source=agentswipefile' not in link['href'] or 'utm_medium=referral' not in link['href']:fail('Glama link missing referral attribution')
 badge=agents.select_one('img[alt="Agent Swipe File MCP connector on Glama"]')
 if not badge or badge.get('width')!='110' or badge.get('height')!='20':fail('Glama badge missing dimensions or alt')
 if badge.get('src')!=glama+'/badges/score.svg':fail('Glama badge src')
 if badge.parent.name!='a' or not badge.parent['href'].startswith(glama):fail('Glama badge is not inside the listing link')
 if 'Also listed on' not in agent_text:fail('Agents page missing the Glama listing line')
 pack=BeautifulSoup((DIST/'packs/dtc-ugc-ad-stack/index.html').read_text(),'html.parser')
 cited=[slug for step in growth_kit.DTC_PACK['steps'] for slug in step['slugs']]
 if len(cited)!=len(set(cited)):fail('Pack repeats a slug')
 links=[a['href'] for a in pack.select('ol.pack-steps a')]
 if links!=[f'/resources/{slug}/' for slug in cited]:fail(f'Pack order {links}')
 for slug in cited:
  block=pack.select_one(f'a[href="/resources/{slug}/"]').find_parent('li')
  if BY[slug]['description'] not in block.get_text(' ',strip=True):fail(f'Pack why is not the catalog description for {slug}')
 if pack.select('.review-tag') or 'Review before installing' in pack.get_text():fail('Pack surfaces the review label')
 edit=pack.select_one('#edit').get_text(' ',strip=True)
 qa=pack.select_one('#qa').get_text(' ',strip=True)
 if 'UGC timeline editor' not in edit or pack.select_one('#edit a[href^="/resources/"]'):fail('Edit step should state the catalog gap')
 if 'QA tool' not in qa or pack.select_one('#qa a')['href']!='/guides/ugc-reference-to-brief/':fail('QA step should stay a catalog gap')
 for path in ['index.html','resources/mobbin/index.html','guides/ugc-reference-to-brief/index.html','packs/index.html']:
  soup=BeautifulSoup((DIST/path).read_text(),'html.parser')
  if soup.select_one('.newsletter-block'):fail(f'Newsletter rendered while Beehiiv is unset on {path}')
  if soup.select_one('form[data-newsletter="beehiiv"]'):fail(f'Form shown while Beehiiv is unset on {path}')
  alternate=soup.select_one('link[rel=alternate][type="application/rss+xml"]')
  if not alternate or alternate.get('href')!=f'{SITE}/feed.xml':fail(f'RSS alternate link missing on {path}')
 if not BeautifulSoup((DIST/'index.html').read_text(),'html.parser').select_one('a[href="/feed.xml"]'):fail('Home should keep the RSS anchor')
 privacy=BeautifulSoup((DIST/'privacy/index.html').read_text(),'html.parser').get_text(' ',strip=True)
 if 'weekly email is not connected' in privacy.lower():fail('Privacy should stay quiet until a list is connected')
 server=json.loads((DIST/'server.json').read_text())
 if server['remotes']!=[{'type':'streamable-http','url':f'{SITE}/mcp'}]:fail('server.json remote')
 if len(server['description'])>100:fail('server.json description is over the registry limit')
 if 'packages' in server:fail('server.json must not publish a package')
 redirects=(DIST/'_redirects').read_text()
 if '/mcp /.netlify/functions/mcp 200!' not in redirects:fail('MCP rewrite missing')
 if '/api/stats/agents /.netlify/functions/agent-stats 200!' not in redirects:fail('Agent stats rewrite missing')
 print(json.dumps({'resources':len(SOURCE),'llms':'index plus full file','feed':len(items),'badges':2,'pack':growth_kit.DTC_PACK['slug'],'newsletter':'hidden until connected'},indent=2))

def beehiiv_build():
 tmp=tempfile.mkdtemp(prefix='agentswipefile-beehiiv-')
 env=os.environ.copy()
 env['BUILD_DIR']=tmp
 env['BEEHIIV_EMBED_URL']='https://example.invalid/subscribe'
 subprocess.check_call(['python3','scripts/build.py'],cwd=ROOT,env=env)
 home=BeautifulSoup((Path(tmp)/'index.html').read_text(),'html.parser')
 form=home.select_one('form[data-newsletter="beehiiv"]')
 if not form:fail('Beehiiv form was not rendered')
 if form['action']!='https://example.invalid/subscribe' or form['method'].lower()!='post':fail('Beehiiv form action')
 if not form.select_one('input[type="email"][name="email"][required]'):fail('Beehiiv email field')
 if form.get('data-netlify') or 'embed.js' in home.decode() or '<script src="https://example.invalid' in home.decode():fail('Beehiiv build added a tracker')
 if 'example.invalid' not in BeautifulSoup((Path(tmp)/'privacy/index.html').read_text(),'html.parser').get_text():fail('Privacy did not name the configured host')
 env['PYTHONPATH']=str(ROOT/'scripts')
 subprocess.check_call(['python3','scripts/check_site.py'],cwd=ROOT,env=env)
 subprocess.check_call(['python3','scripts/check_schema.py'],cwd=ROOT,env=env)
 print(json.dumps({'beehiivBuild':tmp,'form':'https subscribe action','checks':'site and schema passed'},indent=2))

if __name__=='__main__':
 main()
 beehiiv_build()
