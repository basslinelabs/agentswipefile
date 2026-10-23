"""Cache official site icons with provenance; never use a live hotlinked icon in the UI."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from urllib.parse import urljoin,urlparse,quote
from urllib.request import Request,urlopen
from datetime import datetime,timezone
from bs4 import BeautifulSoup
import base64,hashlib,json

ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'research/icon-sources';CACHE.mkdir(parents=True,exist_ok=True)
HEADERS={'User-Agent':'Mozilla/5.0 (compatible; AgentSwipeFile public site icon cache)'}

def fetch(url):
    if url.startswith('data:image/'):
        header,payload=url.split(',',1)
        if ';base64' in header:return base64.b64decode(payload),url.split(',',1)[0],url
        from urllib.parse import unquote_to_bytes
        return unquote_to_bytes(payload),header,url
    if urlparse(url).scheme not in ['https','http']:raise ValueError('Not a public HTTP image')
    with urlopen(Request(url,headers=HEADERS),timeout=12) as r:
        raw=r.read(2*1024*1024);mime=r.headers.get('Content-Type','');actual=r.url
    if 'html' in mime.lower() or (b'<html' in raw[:1000].lower()):raise ValueError('HTML instead of icon')
    return raw,mime,actual

def discover(url):
    try:
        with urlopen(Request(url,headers=HEADERS),timeout=12) as r:raw=r.read(2*1024*1024);actual=r.url
        soup=BeautifulSoup(raw,'html.parser');candidates=[]
        for link in soup.find_all('link',href=True):
            rel=' '.join(link.get('rel',[])).lower()
            if 'icon' in rel and 'mask' not in rel:
                candidates.append((0 if 'apple-touch' in rel else 1,urljoin(actual,link['href'])))
        return [u for _,u in sorted(candidates,key=lambda x:x[0])]
    except Exception:return []

def pull(r):
    p=CACHE/(r['slug']+'.raw');receipt=CACHE/(r['slug']+'.json')
    if p.exists() and receipt.exists():return json.loads(receipt.read_text())
    cached=ROOT/'.firecrawl'/(r['slug']+'.json')
    d=json.loads(cached.read_text()) if cached.exists() else {};d=d.get('data',d)
    favicon=d.get('metadata',{}).get('favicon');candidates=[]
    if favicon:candidates.append(urljoin(r['url'],favicon) if not favicon.startswith('data:') else favicon)
    candidates+=discover(r['url']) if not favicon else []
    origin=urlparse(r['url']);root=origin.scheme+'://'+origin.netloc
    tried=set();errors=[]
    for round in range(2):
        for url in candidates:
            if url in tried:continue
            tried.add(url)
            try:
                raw,mime,actual=fetch(url)
                if len(raw)<50:raise ValueError('Empty image')
                p.write_bytes(raw)
                result={'slug':r['slug'],'sourcePage':r['url'],'sourceUrl':actual if not actual.startswith('data:') else r['url']+' (embedded favicon)','mime':mime,'bytes':len(raw),'checkedAt':datetime.now(timezone.utc).isoformat(),'rawPath':str(p.relative_to(ROOT))}
                receipt.write_text(json.dumps(result,indent=2));return result
            except Exception as e:errors.append(str(e)[:80])
        candidates=discover(r['url'])+[root+'/favicon.ico',root+'/apple-touch-icon.png']
    # Existing reviewed capture is preferable to a third-party or generated substitute.
    if r.get('icon'):
        previous=ROOT/'static'/r['icon'].lstrip('/');raw=previous.read_bytes();p.write_bytes(raw)
        result={'slug':r['slug'],'sourcePage':r['url'],'sourceUrl':favicon if favicon and not favicon.startswith('data:') else r['url'],'mime':'image/webp','bytes':len(raw),'checkedAt':datetime.now(timezone.utc).isoformat(),'rawPath':str(p.relative_to(ROOT)),'note':'Retained previously reviewed local site icon; source currently unavailable.'};receipt.write_text(json.dumps(result,indent=2));return result
    return {'slug':r['slug'],'failed':True,'errors':errors}

if __name__=='__main__':
    resources=json.loads((ROOT/'data/resources.json').read_text());results=[]
    with ThreadPoolExecutor(max_workers=8) as pool:
        for future in as_completed([pool.submit(pull,r) for r in resources]):
            result=future.result();results.append(result);print(json.dumps({'slug':result['slug'],'status':'failed' if result.get('failed') else 'saved'}),flush=True)
    (ROOT/'research/icon-download-receipts.json').write_text(json.dumps(results,indent=2)+'\n')
    from PIL import Image
    import io
    for result in results:
        if result.get('failed'):continue
        raw_path=ROOT/result['rawPath'];raw=raw_path.read_bytes()
        if b'<svg' not in raw:
            Image.open(io.BytesIO(raw)).convert('RGBA').save(raw_path.with_suffix('.png'))
    print(json.dumps({'saved':sum(not r.get('failed') for r in results),'failed':[r['slug'] for r in results if r.get('failed')]}))
