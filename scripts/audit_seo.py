"""Live crawl with per-URL SEO and schema evidence. No form submissions.

Rendered JSON-LD verification is recorded separately using the browser.
"""
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.parse import urlparse,urljoin
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,deque
from datetime import datetime,timezone
from bs4 import BeautifulSoup
import argparse,hashlib,json,re,time,xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--base',default='https://agentswipefile.com');parser.add_argument('--label',required=True);args=parser.parse_args()
BASE=args.base.rstrip('/');SITE='https://agentswipefile.com'
OUT=ROOT/'research'/('seo-'+args.label);OUT.mkdir(parents=True,exist_ok=True)
class Redirects(HTTPRedirectHandler):
    def __init__(self):self.chain=[]
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.chain.append({'from':req.full_url,'status':code,'to':newurl})
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(url):
    handler=Redirects();opener=build_opener(handler);started=time.monotonic()
    try:response=opener.open(Request(url,headers={'User-Agent':'AgentSwipeFile-SEO-audit/1.0'}),timeout=40)
    except HTTPError as error:response=error
    with response:
        raw=response.read();return raw,{'status':response.code,'finalUrl':response.url,'redirects':handler.chain,'seconds':round(time.monotonic()-started,3),'headers':dict(response.headers.items())}
raw,sitemap_response=fetch(BASE+'/sitemap.xml');(OUT/'sitemap.xml').write_bytes(raw)
urls=[node.text for node in ET.fromstring(raw).findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
def audit(canonical):
    path=urlparse(canonical).path;raw,response=fetch(BASE+path);soup=BeautifulSoup(raw,'html.parser')
    title=soup.title.get_text(strip=True) if soup.title else ''
    meta=soup.select_one('meta[name=description]');description=meta.get('content','') if meta else ''
    canonical_tag=soup.select_one('link[rel=canonical]');actual=canonical_tag.get('href') if canonical_tag else None
    robots=soup.select_one('meta[name=robots]');robots=robots.get('content','') if robots else ''
    header_robots=next((v for k,v in response['headers'].items() if k.lower()=='x-robots-tag'),'')
    graph=[];schema_errors=[]
    for tag in soup.select('script[type="application/ld+json"]'):
        try:graph.extend(json.loads(tag.string).get('@graph',[]))
        except Exception as error:schema_errors.append(str(error))
    headings=[{'level':int(t.name[1]),'text':t.get_text(' ',strip=True)} for t in soup.select('h1,h2,h3,h4,h5,h6') if not t.find_parent('template')]
    links=sorted(set(urljoin(canonical,a['href']).split('#')[0].split('?')[0] for a in soup.select('a[href]') if not a.find_parent('template') and urlparse(urljoin(canonical,a['href'])).netloc==urlparse(SITE).netloc))
    findings=[]
    if response['status']!=200:findings.append('non-200 canonical')
    if actual!=canonical:findings.append('canonical mismatch')
    if 'noindex' in (robots+header_robots).lower():findings.append('indexable URL noindexed')
    if not title:findings.append('missing title')
    if not description:findings.append('missing description')
    if len([h for h in headings if h['level']==1])!=1:findings.append('invalid H1 count')
    if any(b['level']>a['level']+1 for a,b in zip(headings,headings[1:])):findings.append('skipped heading level')
    if any(i.get('src','').startswith('http:') for i in soup.select('img,script')):findings.append('mixed content')
    if any(not i.has_attr('alt') for i in soup.select('img')):findings.append('image missing alt')
    article=next((n for n in graph if n.get('@type')=='Article'),None)
    page=next((n for n in graph if n.get('@id')==canonical+'#webpage'),{})
    if path.startswith('/resources/'):
        if not article:findings.append('resource Article missing')
        elif not article.get('about'):findings.append('Article not linked to reviewed subject')
        if not page.get('primaryImageOfPage'):findings.append('primary image relationship missing')
        if not soup.select_one('.editorial-byline'):findings.append('visible editorial byline missing')
    if path.startswith('/libraries/'):
        if not page.get('about'):findings.append('collection topic missing')
    if not graph:findings.append('no static schema; render before concluding absent')
    if schema_errors:findings.append('invalid JSON-LD')
    for node in graph:
        if node.get('@type')=='Article':
            for key in ['headline','image','datePublished','dateModified','author','publisher']:
                if not node.get(key):findings.append('Article missing '+key)
    text_soup=BeautifulSoup(raw,'html.parser')
    for node in text_soup.select('script,style,template,nav,footer,header'):node.decompose()
    text=text_soup.get_text(' ',strip=True)
    return {'url':canonical,**response,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'title':title,'titleLength':len(title),'description':description,'descriptionLength':len(description),'canonical':actual,'robots':robots,'headerRobots':header_robots,'headings':headings,'wordCount':len(text.split()),'internalLinks':links,'schemaTypes':[n.get('@type') for n in graph],'schemaGraph':graph,'findings':findings}
with ThreadPoolExecutor(max_workers=6) as pool:pages=list(pool.map(audit,urls))
lookup={p['url']:p for p in pages};depth={SITE+'/':0};queue=deque(depth)
while queue:
    url=queue.popleft()
    for target in lookup[url]['internalLinks']:
        if target in lookup and target not in depth:depth[target]=depth[url]+1;queue.append(target)
for page in pages:page['clickDepth']=depth.get(page['url'])
duplicates={field:[{'value':v,'urls':[p['url'] for p in pages if p[field]==v]} for v,c in Counter(p[field] for p in pages).items() if c>1] for field in ['title','description']}
extra=['http://agentswipefile.com/','https://www.agentswipefile.com/','http://www.agentswipefile.com/','https://agentswipefile.netlify.app/','https://agentswipefile.com/libraries/ads','https://agentswipefile.com/libraries/ads/index.html','https://agentswipefile.com/this-page-does-not-exist-seo-audit/','https://agentswipefile.com/?q=email','https://agentswipefile.com/robots.txt']
variants=[]
if BASE==SITE:
    for url in extra:
        data,response=fetch(url);variants.append({'url':url,**response,'canonical':(m['href'] if (m:=BeautifulSoup(data,'html.parser').select_one('link[rel=canonical]')) else None)})
    robots,_=fetch(BASE+'/robots.txt');(OUT/'robots.txt').write_bytes(robots)
summary={'checkedAt':datetime.now(timezone.utc).isoformat(),'base':BASE,'sitemapStatus':sitemap_response['status'],'indexableURLs':len(pages),'categoryPages':sum('/libraries/' in p['url'] for p in pages),'resourcePages':sum('/resources/' in p['url'] for p in pages),'http200':sum(p['status']==200 for p in pages),'findings':dict(Counter(f for p in pages for f in p['findings'])),'duplicateMetadata':duplicates,'orphanPages':[p['url'] for p in pages if p['clickDepth'] is None],'maxClickDepth':max(depth.values()),'titlesOver65':[p['url'] for p in pages if p['titleLength']>65],'descriptionsOver170':[p['url'] for p in pages if p['descriptionLength']>170],'descriptionUnder70':[p['url'] for p in pages if p['descriptionLength']<70],'variantChecks':variants}
(OUT/'pages.json').write_text(json.dumps(pages,indent=2)+'\n');(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ['variantChecks','titlesOver65','descriptionsOver170','descriptionUnder70']},indent=2))
