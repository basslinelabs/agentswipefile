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
            sources=form.select('[name="referral-source"]')
            source=sources[0] if len(sources)==1 else None
            details=form.select('[name="referral-detail"]')
            detail=details[0] if len(details)==1 else None
            check(len(sources)==1 and source is not None and source.name=='select','listing form must have exactly one referral-source select')
            check(len(details)==1 and detail is not None and detail.name=='input','listing form must have exactly one referral-detail input')
            if source is not None and source.name=='select' and 'name' in names:
                check(source.has_attr('required'),'referral source must be required')
                options=[option.get('value','') for option in source.find_all('option')]
                expected=['','Google or another search engine','ChatGPT, Claude or another AI assistant','X / Twitter','LinkedIn','A newsletter','A directory','A friend or colleague','GitHub','Other']
                check(options==expected,'referral source options')
                name_at=names.index('name')
                check(names.index('referral-source')<name_at and names.index('referral-source')<names.index('email'),'referral source must sit before name and email')
                check('referral-detail' in names and names.index('referral-detail')==names.index('referral-source')+1,'referral detail must sit directly under referral source')
                source_label=source.find_parent('label')
                label_text=source_label.get_text(' ',strip=True) if source_label else ''
                check(label_text.startswith('How did you hear about us?'),'referral source label')
                check('Optional.' not in label_text,'referral source must not say Optional')
                check(source.find_parent(class_='honeypot') is None,'referral source must not be a honeypot field')
                check(form.get('data-netlify')=='true' and form.get('method','').upper()=='POST','listing form must stay detectable by Netlify')
                check(form.get('netlify-honeypot')=='website-company' and form.select_one('input[name="website-company"]') is not None,'listing form honeypot changed')
                check('integrations' not in names,'listing form must not include an integrations field')
            if detail is not None and detail.name=='input':
                check(detail.get('type')=='text','referral detail must be a text input')
                check(detail.get('maxlength')=='200','referral detail maxlength')
                check(not detail.has_attr('required'),'referral detail must stay optional without JavaScript')
                check(not detail.has_attr('disabled'),'referral detail must stay enabled without JavaScript')
                detail_label=detail.find_parent('label')
                check(detail_label is not None and not detail_label.has_attr('hidden'),'referral detail must stay visible without JavaScript')
                detail_text=detail_label.get_text(' ',strip=True) if detail_label else ''
                check(detail_text.startswith('Referral detail'),'referral detail label')
                check(detail.find_parent(class_='honeypot') is None,'referral detail must not be a honeypot field')
        else:
            check('referral-source' not in names and 'referral-detail' not in names,'referral fields belong only on the listing form')
            check('integrations' not in names,'integrations field must not appear on contact forms')
    banned=voice_violations(page.read_text())
    check(not banned,'voice rule: '+', '.join(banned))

assert len(canonicals)==len(set(canonicals)),'Duplicate canonical pages'
catalog=json.loads((DIST/'catalog.json').read_text())
resources=catalog['resources']
assert catalog['resourceCount']==len(resources)
assert [r['slug'] for r in resources[:4]]==['inspicado','mobbin','bassline','refero']
assert {r['slug'] for r in resources if r['featured']}=={'inspicado','mobbin','bassline','refero'}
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
import built_with
source_resources=json.loads((ROOT/'data/resources.json').read_text())
built_routes=set()
for html_page in DIST.rglob('index.html'):
    relative=html_page.relative_to(DIST).as_posix()
    built_routes.add('/' if relative=='index.html' else '/'+relative[:-len('index.html')])
try:
    built_with.validate(built_with.load(), source_resources, ROOT/'static', built_routes)
except SystemExit as error:
    failures.append(str(error))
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
