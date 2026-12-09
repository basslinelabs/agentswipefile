"""Release checks for rendered content, links, metadata, and data boundaries."""
from pathlib import Path
from urllib.parse import urlparse,parse_qs,unquote
import json
import os
import re
from bs4 import BeautifulSoup
from display import public_text, voice_violations

ROOT=Path(__file__).resolve().parents[1]
DIST=Path(os.environ.get('BUILD_DIR',str(ROOT/'dist'))).resolve()
failures=[]
pages=list(DIST.rglob('*.html'))
canonicals=[]
for page in pages:
    soup=BeautifulSoup(page.read_text(),'html.parser')
    def check(value,message):
        if not value:failures.append(f'{page.relative_to(DIST)}: {message}')
    check(len(soup.find_all('h1'))==1,'requires exactly one H1')
    check(bool(soup.title and soup.title.text.strip()),'missing title')
    check(bool(soup.select_one('meta[name="description"]')),'missing description')
    canonical=soup.select_one('link[rel="canonical"]')
    check(bool(canonical),'missing canonical')
    if canonical:canonicals.append(canonical['href'])
    check(bool(soup.select_one('link[rel=icon][href="/favicon.svg"]')),'missing SVG favicon')
    check(bool(soup.select_one('link[rel=icon][href="/favicon.ico"]')),'missing ICO fallback')
    check(bool(soup.select_one('link[rel=apple-touch-icon][href="/apple-touch-icon.png"]')),'missing Apple touch icon')
    check(bool(soup.select_one('link[rel=manifest][href="/site.webmanifest"]')),'missing web manifest')
    for script in soup.select('script[type="application/ld+json"]'):
        try:json.loads(script.string)
        except Exception:check(False,'invalid JSON-LD')
    for tag,attr in [('a','href'),('img','src'),('script','src'),('link','href')]:
        for node in soup.find_all(tag):
            target=node.get(attr,'')
            if not target or target.startswith('#'):continue
            parsed=urlparse(target)
            if parsed.scheme or parsed.netloc:continue
            path=unquote(parsed.path)
            if not path:continue
            file=DIST/path.lstrip('/')
            if path.endswith('/'):file=file/'index.html'
            check(file.exists(),f'broken internal asset or link {target}')
    for image in soup.find_all('img'):
        check(image.has_attr('alt'),'image missing alt')
    for a in soup.find_all('a',href=True):
        url=urlparse(a['href'])
        if url.scheme in ['https','http'] and 'agentswipefile.' not in url.netloc:
            check(parse_qs(url.query).get('utm_source')==['agentswipefile'],f'outbound link missing source attribution {a["href"]}')
    for form in soup.find_all('form'):
        if form.get('data-newsletter')=='beehiiv':
            check(str(form.get('action','')).startswith('https://'),'newsletter form action must be an https URL')
            check(str(form.get('method','')).lower()=='post','newsletter form must post')
            check(bool(form.select_one('input[type="email"][name="email"][required]')),'newsletter form missing required email')
            check(form.get('data-netlify') is None,'newsletter form must stay off the Netlify form handler')
            check('beehiiv.com/embed.js' not in str(form),'newsletter form must not load a tracker script')
            continue
        check(form.get('data-netlify')=='true','form not registered with Netlify')
        check(bool(form.select_one('input[name="form-name"]')),'form missing form-name')
        check(bool(form.select_one('input[type="email"][required]')),'form missing required reply email')
        check(bool(form.select_one('input[name="contact-consent"][required]')),'form missing consent')
        names=[node.get('name') for node in form.find_all(['input','select','textarea'])]
        if form.get('name')=='suggest-resource':
            source=form.select_one('select[name="referral-source"]')
            detail=form.select_one('input[name="referral-detail"]')
            check(source is not None and detail is not None and 'name' in names,'listing form missing referral fields')
            if source is not None and detail is not None and 'name' in names:
                check(not source.has_attr('required') and not detail.has_attr('required'),'referral fields must stay optional')
                check(detail.get('type','text')!='hidden','referral detail must stay visible')
                options=[(o.get('value'),o.get_text(strip=True)) for o in source.select('option')]
                check(options==[
                    ('','Select one'),
                    ('X / Twitter','X / Twitter'),
                    ('LinkedIn','LinkedIn'),
                    ('Google search','Google search'),
                    ('AI assistant (ChatGPT, Claude, Perplexity, etc.)','AI assistant (ChatGPT, Claude, Perplexity, etc.)'),
                    ('A directory or awesome list','A directory or awesome list'),
                    ('GitHub','GitHub'),
                    ('Newsletter','Newsletter'),
                    ('Friend or colleague','Friend or colleague'),
                    ('Other','Other'),
                ],'referral source options changed')
                name_at=names.index('name')
                check(names.index('referral-source')<name_at and names.index('referral-detail')<name_at,'referral fields must sit before name and email')
                check(names.index('referral-source')<names.index('referral-detail'),'referral detail must follow the source select')
                source_label=source.find_parent('label')
                detail_label=detail.find_parent('label')
                check(bool(source_label) and source_label.get_text(' ',strip=True).startswith('How did you hear about us?'),'referral source label')
                check(bool(detail_label) and 'Where exactly? (optional)' in detail_label.get_text(' ',strip=True),'referral detail label')
                check(source.find_parent(class_='honeypot') is None and detail.find_parent(class_='honeypot') is None,'referral fields must not be honeypot fields')
                check(form.get('netlify-honeypot')=='website-company' and form.select_one('input[name="website-company"]') is not None,'listing form honeypot changed')
                check(source.get('aria-describedby')=='referral-source-help','referral source missing optional description')
        else:
            check('referral-source' not in names and 'referral-detail' not in names,'referral fields belong only on the listing form')
    banned=voice_violations(page.read_text())
    check(not banned,'voice rule: '+', '.join(banned))

assert len(canonicals)==len(set(canonicals)),'Duplicate canonical pages'
catalog=json.loads((DIST/'catalog.json').read_text())
resources=catalog['resources']
assert catalog['resourceCount']==len(resources)
assert [r['slug'] for r in resources[:3]]==['mobbin','bassline','refero']
assert {r['slug'] for r in resources if r['featured']}=={'mobbin','bassline','refero'}
assert len({r['slug'] for r in resources})==len(resources)
for r in resources:
    assert (DIST/'resources'/r['slug']/'index.html').exists()
    md=DIST/'resources'/f'{r["slug"]}.md'
    assert md.exists() and public_text(r['agentPrompt']) in md.read_text()
    assert parse_qs(urlparse(r['outboundUrl']).query)['utm_source']==['agentswipefile']
    assert r['bestFor'] and r['editorialNote'] and r['checkedAt']
for p in DIST.rglob('*'):
    if p.suffix in ['.html','.js','.json','.md','.txt','.xml','.css']:
        text=p.read_text()
        if re.search(r'ramon@usebassline\.com|app\.notion\.com|Bassline Labs|from the same maker|\.firecrawl|SCRAPECREATORS_API_KEY|OPENAI_API_KEY',text,re.I):
            failures.append(f'{p.relative_to(DIST)}: private/internal content leaked')
assert not (DIST/'research').exists()
assert (DIST/'images/social-card.png').exists(),'Missing social image'
if failures:
    print('\n'.join(failures))
    raise SystemExit(f'{len(failures)} release checks failed')
print(json.dumps({'htmlPages':len(pages),'resources':len(resources),'markdownPages':len(list((DIST/'resources').glob('*.md'))),'forms':sum('data-netlify="true"' in p.read_text() for p in pages),'internalLinks':'passed','schema':'valid JSON-LD','outboundAttribution':'passed','privateDataBoundary':'passed'},indent=2))

# Keep the built browser identity aligned with the reviewed package masters.
from PIL import Image
for name in ['favicon.svg','favicon.ico','apple-touch-icon.png','site.webmanifest']:
    assert (DIST/name).read_bytes()==(ROOT/'branding/brand-kit/icons'/name).read_bytes(),name
with Image.open(DIST/'favicon.ico') as image:
    assert image.ico.sizes()=={(16,16),(32,32),(48,48)}
with Image.open(DIST/'apple-touch-icon.png') as image:
    assert image.size==(180,180)
manifest=json.loads((DIST/'site.webmanifest').read_text())
for entry in manifest['icons']:
    with Image.open(DIST/entry['src'].lstrip('/')) as image:
        assert 'x'.join(map(str,image.size))==entry['sizes']
print('Favicon declarations, packaged identity bytes, ICO sizes and app manifest passed.')
