"""Create an editorial public catalog from approved copy and public source evidence."""
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse
import concurrent.futures
import csv
import io
import json
import re
import urllib.request
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def slug(value):
    return re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')

def tracked(url, resource, campaign='directory'):
    parsed = urlparse(url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query.update(utm_source='agentswipefile', utm_medium='referral', utm_campaign=campaign, utm_content=resource)
    return urlunparse(parsed._replace(query=urlencode(query)))

def fetch_image(url, target, size=(1200, 850)):
    if target.exists():
        return True
    if not isinstance(url, str) or not url.startswith('https://'):
        return False
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'AgentSwipeFile/1.0 (public resource preview)'})
        with urllib.request.urlopen(req, timeout=25) as response:
            raw = response.read(12 * 1024 * 1024)
        image = Image.open(io.BytesIO(raw)).convert('RGB')
        image.thumbnail(size, Image.Resampling.LANCZOS)
        target.parent.mkdir(parents=True, exist_ok=True)
        image.save(target, 'WEBP', quality=84)
        return True
    except Exception:
        return False

ACCESS = {
    'Refero': [('MCP','https://refero.design/mcp')],
    'Mobbin': [('MCP','https://mobbin.com/mcp')],
    'Foreplay': [('API','https://www.foreplay.co/api'),('MCP','https://www.foreplay.co/mcp')],
    'Monroe': [('API / MCP','https://monroe.app/')],
    'posts.design': [('Markdown','https://posts.design/llms.txt'),('MCP','https://posts.design/mcp')],
    'getdesign.ai': [('DESIGN.md','https://getdesign.ai/')],
    'getdesign.md': [('DESIGN.md','https://getdesign.md/what-is-design-md')],
    'Marketing MCP': [('MCP','https://marketingmcp.io/docs')],
    'Marketing Skills': [('Skills','https://github.com/coreyhaines31/marketingskills')],
    'Jiro': [('Prompts','https://jiro.build/')],
    'Kage': [('Prompts','https://kage.design/')],
    'UI Sources': [('MCP','https://screensdesign.com/mcp')]
}

def main():
    editorial = json.loads((ROOT/'data/editorial.json').read_text())
    with (ROOT/'research/resource-catalog.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    rows += json.loads((ROOT/'research/additional-resources.json').read_text())
    resources, excluded, tasks = [], [], []
    for row in rows:
        name = row['name']
        if name == 'Godly':
            excluded.append({'name':name,'url':row['url'],'reason':'Now redirects to Recent.design, already included as its own canonical resource.'})
            continue
        resource_id = slug(name)
        source = ROOT/'.firecrawl'/f'{resource_id}.json'
        if not source.exists():
            excluded.append({'name':name,'url':row['url'],'reason':'Public scrape unavailable; retained in internal backlog.'})
            continue
        data = json.loads(source.read_text())
        data = data.get('data',data)
        meta = data.get('metadata',{})
        text = data.get('markdown','')
        if meta.get('statusCode',200) >= 400 or len(text)<200 or re.search(r'just a moment|access denied|domain.*for sale', meta.get('title',''), re.I):
            excluded.append({'name':name,'url':row['url'],'reason':'Source response is incomplete, unavailable, or not a current resource.'})
            continue
        profile = editorial[name]
        url = row['url']
        display_name = 'ScreensDesign' if name=='UI Sources' else name
        if name=='UI Sources':
            url='https://screensdesign.com/'
        if name=='Inboox.ai':
            # Keep the reviewed login destination; do not invent authenticated access.
            profile['pricing']='Account required'
        access = [{'label':'Browser','url':url,'status':'Public source reviewed'}]
        for label,link in ACCESS.get(name,[]):
            # The source page must actually advertise the associated capability.
            token = 'mcp' if 'MCP' in label else 'api' if label=='API' else 'design.md' if 'DESIGN' in label else 'markdown' if label=='Markdown' else 'skill' if label=='Skills' else 'prompt'
            if token in text.lower():
                access.append({'label':label,'url':link,'status':'Vendor documented; connection not tested'})
        cats=profile['categories']
        prompt=(f"I am making [asset and goal] for [brand, audience, and product]. Use {display_name} ({tracked(url,resource_id,'agent-brief')}) as a reference source, within the access available to me. "
                f"Focus on {', '.join(profile['bestFor'][:2]).lower()}. Find three relevant references and return their original source URLs. "
                "For each, explain the opening message, structure, visual or narrative choices, and call to action. Say why it fits our task and identify anything you could not access. "
                "Then propose three original directions grounded in our brand voice and actual product facts. Use references to understand patterns; do not copy another brand's wording, claims, identity, or footage.")
        image_path=ROOT/'static/images'/f'{resource_id}.webp'
        icon_path=ROOT/'static/images'/f'{resource_id}-icon.webp'
        tasks.append((data.get('screenshot') or meta.get('ogImage'),image_path,(1200,850)))
        favicon=meta.get('favicon')
        if favicon and not favicon.startswith('http'):
            from urllib.parse import urljoin
            favicon=urljoin(url,favicon)
        tasks.append((favicon,icon_path,(80,80)))
        resources.append({
            'slug':resource_id,'name':display_name,'url':url,'outboundUrl':tracked(url,resource_id),
            'description':profile['description'],'categories':cats,'kind':profile['kind'],
            'bestFor':profile['bestFor'],'editorialNote':profile['note'],
            'pricing':profile.get('pricing','See source'),'access':access,'agentPrompt':prompt,
            'checkedAt':datetime.now(timezone.utc).date().isoformat(),
            'sourceStatus':'Sign-in page reviewed' if name=='Inboox.ai' else 'Public page reviewed',
            'sourceTitle':meta.get('title',display_name),'image':f'/images/{resource_id}.webp',
            'icon':f'/images/{resource_id}-icon.webp','featured':name in {'Mobbin','Bassline','Refero'},
            'discoveryUrl':row.get('discovery','')
        })
    # Fetch only public resource preview media. Never publish raw source or private notes.
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        futures=[pool.submit(fetch_image,*task) for task in tasks]
        for future in concurrent.futures.as_completed(futures):
            future.result()
    for r in resources:
        if not (ROOT/'static'/r['image'].lstrip('/')).exists():
            r['image']=''
        if not (ROOT/'static'/r['icon'].lstrip('/')).exists():
            r['icon']=''
    # Retain the normalized, source-backed icons when rebuilding editorial data.
    icon_manifest=ROOT/'data/resource-icons.json'
    if icon_manifest.exists():
        icons=json.loads(icon_manifest.read_text())
        for r in resources:
            entry=icons.get(r['slug'])
            if entry and (ROOT/'static'/entry['icon'].lstrip('/')).exists():
                r['icon']=entry['icon']
    preferred=['bassline','posts-design','foreplay','monroe','really-good-emails','mobbin','getdesign-ai','recart-campaign-library','deck-gallery','refero','motion-creative-strategy-library','email-love']
    resources.sort(key=lambda r:(preferred.index(r['slug']) if r['slug'] in preferred else 100, r['name'].lower()))
    (ROOT/'data/resources.json').write_text(json.dumps(resources,indent=2,ensure_ascii=False))
    (ROOT/'research/excluded-resources.json').write_text(json.dumps(excluded,indent=2))
    print(json.dumps({'publishedCandidates':len(resources),'previewImages':sum(bool(r['image']) for r in resources),'icons':sum(bool(r['icon']) for r in resources),'excluded':excluded},indent=2))

if __name__=='__main__':
    main()
