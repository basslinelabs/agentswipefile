"""Bounded, resumable public vendor evidence collection for the approved expansion."""
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
import csv, json, re, subprocess, time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/catalog-expansion-43'
OUT.mkdir(parents=True,exist_ok=True)
CACHE=ROOT/'.firecrawl/expansion-43'; CACHE.mkdir(parents=True,exist_ok=True)
TODAY='2026-10-21'
def slug(name): return re.sub('[^a-z0-9]+','-',name.lower()).strip('-')
def fetch(url):
    try:
        with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; AgentSwipeFile public resource research)'}),timeout=25) as r:
            raw=r.read(4000000); final=r.url; status=r.status
        soup=BeautifulSoup(raw,'html.parser')
        links=[{'label':a.get_text(' ',strip=True),'url':urljoin(final,a['href'])} for a in soup.select('a[href]')]
        icons=[urljoin(final,x['href']) for x in soup.select('link[href]') if 'icon' in ' '.join(x.get('rel',[]))]
        og=soup.select_one('meta[property="og:image"]')
        title=soup.title.get_text(' ',strip=True) if soup.title else ''
        for n in soup(['script','style','noscript','svg']):n.decompose()
        return dict(url=url,finalUrl=final,status=status,title=title,text=soup.get_text('\n',strip=True)[:110000],links=links[:700],icons=icons,ogImage=urljoin(final,og['content']) if og and og.get('content') else '',checkedAt=TODAY)
    except Exception as e:return dict(url=url,text='',links=[],status='unavailable',error=str(e)[:180],checkedAt=TODAY)
def collect(row):
    key=slug(row['name']); target=OUT/(key+'.json')
    if target.exists():return json.loads(target.read_text())
    home=fetch(row['url']); sources=[]; seen={row['url'].rstrip('/')}
    host=urlparse(home.get('finalUrl',row['url'])).netloc.removeprefix('www.')
    selected=[]
    for link in home['links']:
        u=link['url'].split('#')[0]; p=urlparse(u)
        if p.scheme not in ['http','https'] or u.rstrip('/') in seen:continue
        same=p.netloc.removeprefix('www.')==host
        if same and (re.search(r'pricing|plans|\bmcp\b|/docs|/api|integrations|plugins|extensions',p.path+' '+link['label'],re.I)):
            seen.add(u.rstrip('/')); selected.append(u)
    # Discovery CSV links are leads, never treated as proof of their claim.
    for u in re.findall(r'https?://[^\s)]+',row['mcp_api_plugin']):
        if u.rstrip('/') not in seen: selected.append(u);seen.add(u.rstrip('/'))
    selected.sort(key=lambda u:0 if re.search('pricing|plans',u) else 1)
    for u in selected[:4]:sources.append(fetch(u))
    result=dict(slug=key,discovery=row,home=home,sources=sources)
    target.write_text(json.dumps(result,indent=2)); print(key,home['status'],len(home['text']),len(sources),flush=True)
    return result
def rendered():
    jobs=[]
    for p in sorted(OUT.glob('*.json')):
        r=json.loads(p.read_text())
        if 'home' not in r:continue
        # Capture real rendered page previews while preserving direct source facts.
        target=CACHE/(r['slug']+'.json')
        if target.exists():continue
        jobs.append((r,target))
    remaining=max(0,35-len(list(CACHE.glob('*.json'))))
    def run(pair):
        r,target=pair
        try:
            job=subprocess.run(['firecrawl','scrape',r['discovery']['url'],'--format','markdown,links,images,screenshot','--json','-o',str(target)],capture_output=True,text=True,timeout=100)
            print('render',r['slug'],job.returncode,flush=True)
            if job.returncode:(CACHE/(r['slug']+'.error.txt')).write_text(job.stderr[-1500:])
        except Exception as e:print('render',r['slug'],str(e),flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[]
        for pair in jobs[:remaining]:
            futures.append(pool.submit(run,pair));time.sleep(8)
        for future in futures:future.result()
if __name__=='__main__':
    import sys, shutil
    if sys.argv[1:]==['render']:rendered()
    else:
        baseline=OUT/'baseline-resources.json'
        if not baseline.exists():shutil.copy2(ROOT/'data/resources.json',baseline)
        rows=list(csv.DictReader((OUT/'incoming/approved-43.csv').open()))
        with ThreadPoolExecutor(max_workers=4) as pool: records=list(pool.map(collect,rows))
        (OUT/'manifest.json').write_text(json.dumps(records,indent=2))
