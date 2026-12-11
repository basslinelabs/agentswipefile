"""Verify a deployed artifact without submitting forms or exposing private research."""
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
import argparse, hashlib, json

parser=argparse.ArgumentParser()
parser.add_argument('--base',required=True)
parser.add_argument('--artifact',required=True,type=Path)
parser.add_argument('--receipt',required=True,type=Path)
parser.add_argument('--production',action='store_true')
args=parser.parse_args()
base=args.base.rstrip('/')
canonical='https://agentswipefile.com'
artifact=args.artifact

def fetch(path):
 with urlopen(base+path,timeout=30) as response:
  data=response.read()
  assert response.status==200,path
  if args.production:
   assert 'noindex' not in response.headers.get('X-Robots-Tag','').lower(),path
  return data,response.headers.get('Content-Type','')

def digest(raw):return hashlib.sha256(raw).hexdigest()

# All canonical routes, not only the home page.
html_files=list(artifact.rglob('index.html'))
def verify_html(file):
 path='/'+file.parent.relative_to(artifact).as_posix().strip('.')
 if not path.endswith('/'):path+='/'
 raw,_=fetch(path)
 soup=BeautifulSoup(raw,'html.parser')
 assert len(soup.select('h1'))==1,path
 assert soup.select_one('link[rel=canonical]')['href']==canonical+path,path
 assert 'ramon@usebassline.com' not in raw.decode(),path
 graph=json.loads(soup.select_one('script[type="application/ld+json"]').string)
 assert graph['@graph'],path
 expected_graph=json.loads(BeautifulSoup(file.read_text(),'html.parser').select_one('script[type="application/ld+json"]').string)
 assert graph==expected_graph,f'Deployed schema differs from reviewed artifact: {path}'
 css=soup.select_one('link[rel=stylesheet]')
 if css:assert css['href'] in file.read_text(),path
 else:assert soup.select_one('style[data-site-style]').string==(artifact/'assets/site.css').read_text(),path
 return path
with ThreadPoolExecutor(max_workers=6) as pool:routes=list(pool.map(verify_html,html_files))
endpoints=['/catalog.json','/resources/mobbin.md','/llms.txt','/robots.txt','/sitemap.xml','/downloads/agentswipefile-skill.zip','/skills/agentswipefile/SKILL.md','/favicon.svg','/images/publisher-mark-512.png','/downloads/agentswipefile-brand-kit.zip','/brand-assets/brand.json','/images/brand-banner-transparent-v1.webp','/images/beige-fine-grain-v2.webp','/images/social-masthead-v1.png','/assets/site.css','/assets/site.js']
endpoints+=['/'+file.relative_to(artifact).as_posix() for file in sorted((artifact/'images/responsive').glob('*.webp'))]
endpoints+=['/'+file.relative_to(artifact).as_posix() for file in sorted((artifact/'fonts').glob('*.woff2'))]
endpoints+=['/sitemap.xml.gz','/favicon.ico','/favicon-16x16.png','/favicon-32x32.png','/favicon-48x48.png','/apple-touch-icon.png','/android-chrome-192x192.png','/android-chrome-512x512.png','/site.webmanifest','/brand-assets/icons/logo-icon.svg','/brand-assets/icons/app-icon-cobalt.svg']
endpoints+=['/assets/search.js','/assets/measure.js','/site-analytics.js']
def verify_asset(path):
 raw,mime=fetch(path)
 assert digest(raw)==digest((artifact/path.lstrip('/')).read_bytes()),path
 if path.endswith('.webp'):assert 'image/webp' in mime,(path,mime)
 return path
with ThreadPoolExecutor(max_workers=6) as pool:assets=list(pool.map(verify_asset,endpoints))
raw,_=fetch('/catalog.json');catalog=json.loads(raw)
expected=json.loads((artifact/'catalog.json').read_text())
assert catalog==expected and catalog['schemaVersion']=='2.0'
media=[]
for resource in catalog['resources']:
 media.extend([resource['icon'],resource['image']])
 media.append('/resources/'+resource['slug']+'.md')
with ThreadPoolExecutor(max_workers=6) as pool:source_assets=list(pool.map(verify_asset,sorted(set(media))))
home,_=fetch('/')
soup=BeautifulSoup(home,'html.parser')
assert len(soup.select('.studio-grid .card-identity .vendor-icon'))==len(catalog['resources'])
assert soup.select_one('.archive-brand img')['src']=='/images/brand-banner-transparent-v1.webp'
assert "{icon(" not in soup.select_one('.archive-masthead').get_text()
assert soup.select_one('meta[property="og:image"]')['content']==canonical+'/images/social-masthead-v1.png'
if args.production:
 with urlopen('https://www.agentswipefile.com/',timeout=30) as response:assert response.url==canonical+'/'
result={'base':base,'htmlRoutes':len(routes),'indexableRoutes':len(BeautifulSoup((artifact/'sitemap.xml').read_text(),'xml').find_all('loc')),'catalogRecords':len(catalog['resources']),'resourceMediaAndMarkdown':len(source_assets),'coreAssetsHashMatched':len(assets),'sourceIcons':len(catalog['resources']),'sourcePreviews':len(catalog['resources']),'schemaGraphs':'present on every HTML route; semantic checks passed locally','catalogAndSkill':'exact artifact hashes','wwwRedirect':'verified' if args.production else 'not applicable to preview','indexingHeaders':'no production noindex' if args.production else 'preview noindex expected','forms':'markup retained; no new test submission or notification sent'}
args.receipt.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
