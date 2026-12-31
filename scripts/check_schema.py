"""Semantic release checks: canonical graph identities and rendered catalog fidelity.

These checks validate our output, not Google rich-result eligibility or indexing.
"""
from pathlib import Path
from urllib.parse import urlparse
import json
from datetime import datetime, timezone
import os
import re
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from display import public_text
import starter_prompts

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('BUILD_DIR',str(ROOT/'dist')))
SITE='https://agentswipefile.com'
source={r['slug']:r for r in json.loads((ROOT/'data/resources.json').read_text())}
catalog=json.loads((OUT/'catalog.json').read_text())
indexable=set()
counts={'pages':0,'collections':0,'guides':0,'resources':0,'code':0}

def walk(value):
    if isinstance(value,dict):
        yield value
        for child in value.values():yield from walk(child)
    elif isinstance(value,list):
        for child in value:yield from walk(child)

for file in OUT.rglob('*.html'):
    soup=BeautifulSoup(file.read_text(),'html.parser')
    canonical=soup.select_one('link[rel=canonical]')['href']
    assert canonical.startswith(SITE+'/') and not urlparse(canonical).query, file
    if 'noindex' not in soup.select_one('meta[name=robots]')['content']:indexable.add(canonical)
    scripts=soup.select('script[type="application/ld+json"]')
    assert len(scripts)==1, file
    document=json.loads(scripts[0].string)
    assert document['@context']=='https://schema.org'
    graph=document['@graph'];ids=[node['@id'] for node in graph]
    assert len(ids)==len(set(ids)),f'Duplicate entity: {file}'
    lookup={node['@id']:node for node in graph}
    page=lookup[canonical+'#webpage']
    assert page['url']==canonical and page['isPartOf']['@id']==SITE+'/#website'
    assert lookup[SITE+'/#website']['publisher']['@id']==SITE+'/#publisher'
    assert lookup[SITE+'/#publisher']['name']=='Agent Swipe File'
    publisher=lookup[SITE+'/#publisher']
    assert publisher['logo']['width']==publisher['logo']['height']==512
    assert (OUT/'images/publisher-mark-512.png').is_file()
    search=lookup[SITE+'/#website']['potentialAction']
    assert search['@type']=='SearchAction' and search['target']['urlTemplate']==SITE+'/?q={search_term_string}'
    for node in walk(graph):
        if set(node)=={'@id'} and node['@id'].startswith(SITE+'/' ):
            assert node['@id'] in lookup,f'Dangling reference {node} in {file}'
        if node.get('@type')=='FAQPage':
            assert '/guides/' in canonical or '/compare/' in canonical or '/resources/' in canonical, file
            for question in node.get('mainEntity',[]):
                assert question.get('@type')=='Question', file
                assert question['name'] in soup.get_text(), file
                assert question['acceptedAnswer']['text'] in soup.get_text(), file
        else:
            assert node.get('@type') not in ['Product','AggregateRating','Review'],file
    crumb=lookup.get(canonical+'#breadcrumbs')
    if crumb:
        items=crumb['itemListElement']
        assert [x['position'] for x in items]==list(range(1,len(items)+1))
        visible=soup.select_one('nav[aria-label=Breadcrumb]')
        assert visible, f'Schema breadcrumb missing from visible HTML: {file}'
        for item in items:assert item['name'] in visible.get_text(' ',strip=True),file
    if canonical==SITE+'/built-with/':
        assert page['@type']=='CollectionPage'
        listing=lookup[page['mainEntity']['@id']]
        assert listing['@type']=='ItemList' and listing['numberOfItems']==len(listing['itemListElement'])
        cards=soup.select('article.built-with-item')
        assert listing['numberOfItems']==len(cards)
        for item, card in zip(listing['itemListElement'], cards):
            work=item['item']
            assert item['@type']=='ListItem' and work['@type']=='CreativeWork'
            assert work['creator']=={'@id':SITE+'/#publisher'}
            assert work['name']==card.select_one('h2').get_text(strip=True)
            assert work['url']==SITE+card.select_one('h2 a')['href']
            images=card.select('.built-with-thumbs img')
            assert work['image']==[SITE+image['src'] for image in images]
            for image in images:
                assert image.get('loading')=='lazy' and image.get('width') and image.get('height') and image.get('alt')
            assert work['isBasedOn']==[SITE+a['href'] for a in card.select('ul a')]
            visible=card.get_text(' ', strip=True)
            assert '1200x' not in visible and 'Explainer' not in visible and 'Share image' not in visible
    if page['@type']=='CollectionPage' and canonical not in {SITE+'/guides/', SITE+'/built-with/'}:
        listing=lookup[page['mainEntity']['@id']]
        cards=soup.select('[data-catalog] .resource-card')
        names=[card.select_one('.card-title').get_text(strip=True) for card in cards]
        assert listing['numberOfItems']==len(cards)
        assert names==[item['name'] for item in listing['itemListElement']],file
        for card in cards:
            assert not card.select('.asset-tag'),f'Category pills should stay off resource tiles: {file}'
            assert not card.select('.fact-chip'),file
            tile=card.get_text(' ',strip=True)
            assert 'Checked' not in tile and 'Quick look' not in tile,file
        for i,(item,card) in enumerate(zip(listing['itemListElement'],cards),1):
            assert item['position']==i and item['url']==SITE+card.select_one('a.card-open')['href']
            resource=source[card['data-resource']]
            assert item['image']['url']==SITE+card.select_one('.vendor-icon')['src']==SITE+resource['icon']
            assert item.get('description')==('Featured resource' if resource['featured'] else None)
            assert item['image']['caption']==resource['name']+' logo'
            template=soup.select_one(f'template[data-inspector-template="{card["data-resource"]}"]')
            assert template and str(template.select_one('.inspector-brief').string)==public_text(source[card['data-resource']]['agentPrompt'])
        counts['collections']+=1
        if '/libraries/' in canonical or '/collections/' in canonical:
            topic=lookup[page['about']['@id']]
            assert topic['@type']=='DefinedTerm' and topic['url']==canonical
            guide=soup.select_one('.category-guide')
            assert guide and guide.select_one('h2') and guide.select_one('a') and guide.select_one('li') is None
    if '/resources/' in canonical:
        slug=urlparse(canonical).path.strip('/').split('/')[-1]
        resource=source[slug]
        assert resource['description'] in soup.get_text(' ',strip=True)
        assert public_text(resource['agentPrompt']) in soup.select_one('.prompt-copy').get_text()
        assert soup.select_one('link[rel=alternate][type="text/markdown"]')['href']==SITE+'/resources/'+slug+'.md'
        visible=soup.get_text(' ',strip=True)
        for plan in resource['workflow']['pricing']['plans']:
            shown_price=public_text(plan['price'])
            shown_billing=public_text(plan['billing'])
            if shown_price:
                assert shown_price in visible, (slug, plan['price'])
            if shown_billing:
                assert shown_billing in visible, (slug, plan['billing'])
            for amount in re.findall(r'[$€£]\s*\d[\d,]*(?:\.\d+)?', plan['price']+' '+plan['billing']):
                assert amount in visible, (slug, amount)
        article=lookup[page['mainEntity']['@id']]
        assert article['@type']=='Article' and article['dateModified'].endswith('Z') and page['lastReviewed']==resource['checkedAt']
        assert article['image']==SITE+resource['image'],f'Article image differs from the visible source preview: {file}'
        assert article['about']==page['about'] and lookup[article['about']['@id']]['name']==resource['name']
        assert page['primaryImageOfPage']['url']==article['image']
        assert lookup[page['about']['@id']]['thumbnailUrl']==SITE+resource['icon']
        assert soup.select_one('.resource-type .vendor-icon')['src']==resource['icon']
        assert article['url']==canonical and article['inLanguage']=='en'
        assert soup.select_one('.editorial-byline a')['href']=='/about/'
        assert soup.select_one('.editorial-byline time')['datetime']==article['dateModified']
        assert soup.select_one('meta[property="og:image"]')['content']==article['image']
        assert article['citation'] and article['articleSection']
        assert 'isAccessibleForFree' not in page['about'],f'Vendor access should stay in qualified pricing context, not trigger content-paywall markup: {file}'
        howto=next(node for node in graph if node.get('@type')=='HowTo')
        assert page['hasPart']['@id']==howto['@id']==canonical+'#howto'
        assert page['mainEntity']['@id']==canonical+'#article'
        assert howto['name']=='3 starter prompts'
        assert len(howto['step'])==3
        section=soup.select_one('#make-it-yours')
        assert section and section.name=='details' and not section.has_attr('open')
        assert section.select_one('summary span').get_text(strip=True)=='3 starter prompts'
        assert section.select_one('summary small').get_text(strip=True)==howto['description']
        assert section.select_one('.starter-answer') is None
        assert not section.select('.starter-how, .starter-best-for, .prompt-copy')
        buttons=section.select('button[data-copy-target]')
        assert len(buttons)==3
        visible=section.get_text()
        for step,button in zip(howto['step'],buttons):
            assert step['name'] in visible and step['text'] in visible
            target=section.select_one('#'+button['data-copy-target'])
            assert target and 'starter-prompt-copy' in target['class'] and step['text'] in target.get_text()
        assert starter_prompts.public_entry(slug)['directAnswer'] in (OUT/'resources'/f'{slug}.md').read_text()
        assert article['articleBody'] and article['articleBody'] in soup.get_text(' ',strip=True)
        faq=next((node for node in graph if node.get('@type')=='FAQPage'), None)
        assert faq, file
        visible_questions=[node.get_text(strip=True) for node in soup.select('.r-faq h2')]
        schema_questions=[item['name'] for item in faq.get('mainEntity',[])]
        assert schema_questions==visible_questions, file
        for item in faq.get('mainEntity',[]):
            assert item['name'] in soup.get_text(), file
            assert item['acceptedAnswer']['text'] in soup.get_text(), file
        counts['resources']+=1
    if canonical==SITE+'/guides/':
        assert page['@type']=='CollectionPage'
        listing=lookup[page['mainEntity']['@id']]
        cards=soup.select('.guide-index .gi-row')
        entries=listing['itemListElement']
        assert listing['@type']=='ItemList' and listing['numberOfItems']==len(cards)==len(entries)
        assert [item['position'] for item in entries]==list(range(1,len(entries)+1))
        assert [item['url'] for item in entries]==[SITE+card['href'] for card in cards]
        assert [item['name'] for item in entries]==[card.select_one('.gi-title').get_text(strip=True) for card in cards]
        counts['collections']+=1
    if canonical==SITE+'/prompts/':
        assert soup.h1.get_text(strip=True)=='AI marketing prompts'
        assert soup.select_one('#ai-marketing-prompts')
        listing=next(node for node in graph if node.get('@type')=='ItemList')
        assert listing['numberOfItems']==len(listing['itemListElement'])==10
        assert page.get('mainEntity',{}).get('@id')!=canonical+'#article'
        for item in listing['itemListElement']:
            anchor=item['url'].split('#',1)[1]
            assert soup.select_one('#'+anchor)
        assert len(soup.select('#make-it-yours, .prompt-hub-resource button[data-copy-target]'))==len(source)*3
    if canonical==SITE+'/about/':
        assert page['@type']=='AboutPage'
        assert page['about']==page['mainEntity']=={'@id':SITE+'/#publisher'}
    if '/guides/' in canonical and canonical!=SITE+'/guides/':
        article=lookup[page['mainEntity']['@id']]
        assert article['@type']=='Article' and article['headline']==soup.h1.get_text()
        assert article['image'] and article['author']['@id']==SITE+'/#publisher'
        counts['guides']+=1
    if canonical==SITE+'/skill/':
        code=lookup[page['mainEntity']['@id']]
        assert code['@type']=='SoftwareSourceCode' and code['isAccessibleForFree'] is True
        assert code['codeRepository']=='https://github.com/ramon-chanco/agentswipefile-skill'
        assert (OUT/'downloads/agentswipefile-skill.zip').is_file()
        counts['code']+=1
    # Resolve authors and check chronology/content across all editorial templates.
    for article in [node for node in graph if node.get('@type')=='Article']:
        author=lookup[article['author']['@id']]
        assert author['@type'] in ['Organization','Person'] and author['name'] and author['url']
        published=datetime.fromisoformat(article['datePublished'].replace('Z','+00:00'))
        modified=datetime.fromisoformat(article['dateModified'].replace('Z','+00:00'))
        assert published.tzinfo and modified.tzinfo and published<=modified<=datetime.now(timezone.utc)
        assert article['description'] in soup.get_text(' ',strip=True)
        assert article['image'].startswith(SITE+'/') and (OUT/article['image'].removeprefix(SITE+'/')).is_file()
    if crumb:
        links=[a['href'] for a in soup.select('nav[aria-label=Breadcrumb] a[href]')]
        assert [item['item'] for item in crumb['itemListElement'] if item.get('item')]==[SITE+url for url in links]
    assert soup.select_one('meta[property="og:site_name"]')['content']==lookup[SITE+'/#website']['name']
    assert publisher['logo']['url']==publisher['logo']['contentUrl']==SITE+'/images/publisher-mark-512.png'
    counts['pages']+=1

# Public machine-readable facts must remain lossless after the visual redesign.
for r in catalog['resources']:
    assert r['starterPrompts']==starter_prompts.public_entry(r['slug'])
    facts={k:v for k,v in r.items() if k!='starterPrompts'}
    assert all(facts[k]==source[r['slug']][k] for k in facts),r['slug']
    assert 'starterPrompts' not in source[r['slug']]
    md=(OUT/'resources'/f'{r["slug"]}.md').read_text()
    assert public_text(r['agentPrompt']) in md and public_text(r['workflow']['pricing']['summary']) in md
    assert r['starterPrompts']['directAnswer'] in md
    for prompt in r['starterPrompts']['prompts']:
        assert prompt['prompt'] in md and prompt['title'] in md
assert len(source)==len(catalog['resources'])==catalog['resourceCount']
sitemap=ET.parse(OUT/'sitemap.xml')
locations={node.text for node in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
assert locations==indexable,(locations-indexable,indexable-locations)
assert f'Sitemap: {SITE}/sitemap.xml' in (OUT/'robots.txt').read_text()
import gzip
assert gzip.decompress((OUT/'sitemap.xml.gz').read_bytes())==(OUT/'sitemap.xml').read_bytes()
assert 'Disallow: /assets' not in (OUT/'robots.txt').read_text()
llms=(OUT/'llms.txt').read_text()
assert SITE+'/catalog.json' in llms and SITE+'/prompts/' in llms
assert SITE+'/prompts/' in locations
home=BeautifulSoup((OUT/'index.html').read_text(),'html.parser')
about=BeautifulSoup((OUT/'about/index.html').read_text(),'html.parser')
assert about.select_one('nav.top-nav a[href="/prompts/"]')
assert about.select_one('footer.site-footer a[href="/prompts/"]')
assert home.select_one('nav[aria-label=More] a[href="/prompts/"]')
assert home.select_one('footer.studio-footer a[href="/prompts/"]')
assert about.select_one('nav.top-nav a[href="/workflows/"]')
assert about.select_one('footer.site-footer a[href="/workflows/"]')
assert home.select_one('nav[aria-label=More] a[href="/workflows/"]')
assert home.select_one('footer.studio-footer a[href="/workflows/"]')
assert SITE+'/workflows/' in llms
assert SITE+'/workflows/' in locations
lastmods=[node.text for node in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod')]
assert len(lastmods)==len(locations)
w3c_date=re.compile(r'^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2}))?$')
assert all(value and w3c_date.fullmatch(value) for value in lastmods)
assert len(set(lastmods))>1

# The published branding must preserve genuine transparency and a clean bundle.
from PIL import Image
import zipfile
with Image.open(OUT/'images/publisher-mark-512.png') as publisher_logo:
    assert publisher_logo.size==(512,512)
with Image.open(OUT/'images/brand-banner-transparent-v1.webp') as banner:
    assert banner.mode=='RGBA' and banner.getchannel('A').getextrema()==(0,255)
home=BeautifulSoup((OUT/'index.html').read_text(),'html.parser')
collections=json.loads((ROOT/'data/collections.json').read_text())
assert len(home.select('.studio-categories a[href^="/collections/"]'))==len(collections)
assert home.select_one('.masthead-link')['href'].startswith('https://github.com/ramon-chanco/agentswipefile-skill')
with zipfile.ZipFile(OUT/'downloads/agentswipefile-brand-kit.zip') as kit:
    assert kit.testzip() is None
    for name in kit.namelist():
        assert name.startswith('agentswipefile-brand-kit/') and not any(part.startswith('.') for part in Path(name).parts)
        if name.endswith(('.html','.md','.json','.css','.svg','.txt')):
            body=kit.read(name).decode()
            assert 'ramon@' not in body and 'Bassline Labs' not in body and '/Users/' not in body
print(json.dumps({**counts,'indexablePages':len(indexable),'graphReferences':'resolved','catalogFidelity':f'{len(source)} complete records preserved','sitemap':'matches all canonical indexable pages','richResults':'requires independent Google evaluation'},indent=2))
