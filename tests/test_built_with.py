"""Receipts block and the /built-with/ log."""
from pathlib import Path
import copy
import json
import os
import sys

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import built_with

DIST = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist'))).resolve()
SITE = 'https://agentswipefile.com'
SOURCE = json.loads((ROOT / 'data/resources.json').read_text())
BY = {resource['slug']: resource for resource in SOURCE}
PAGES = (
    '/guides/choose-ad-inspiration/',
    '/guides/design-md/',
)


def fail(message):
    raise SystemExit(message)


def soup(path):
    file = DIST / 'index.html' if path == '/' else DIST / path.strip('/') / 'index.html'
    if not file.is_file():
        fail(f'missing built page {path}')
    return BeautifulSoup(file.read_text(encoding='utf-8'), 'html.parser')


def graph(page):
    return json.loads(page.select_one('script[type="application/ld+json"]').string)


def test_validation_rejects_a_bogus_slug():
    document = copy.deepcopy(built_with.load())
    document['items'][0]['references'][0]['slug'] = 'not-a-real-slug'
    routes = {item['page'] for item in document['items']}
    try:
        built_with.validate(document, SOURCE, ROOT / 'static', routes)
    except SystemExit as error:
        if 'not-a-real-slug' not in str(error):
            fail(f'bogus slug error should name the slug, got {error}')
        return
    fail('a bogus slug in built-with.json should fail validation')


def test_pages():
    if not DIST.is_dir():
        fail('dist is missing. Run npm run build first.')
    document = built_with.load()
    for path in PAGES:
        page = soup(path)
        block = page.select_one('aside.receipts')
        if block is None:
            fail(f'{path} is missing the receipts block')
        links = [a['href'] for a in block.select('ul a')]
        if not 2 <= len(links) <= 3:
            fail(f'{path} receipts should list 2 to 3 references, found {links}')
        if len(links) != len(set(links)):
            fail(f'{path} repeats a reference')
        for href in links:
            slug = href.strip('/').split('/')[-1]
            if slug not in BY:
                fail(f'{path} links an unknown slug {slug}')
            target = DIST / href.strip('/') / 'index.html'
            if not target.is_file():
                fail(f'{path} receipt link does not resolve {href}')
        if block.select_one('a[href="/built-with/"]') is None:
            fail(f'{path} receipts do not link to /built-with/')
        data = graph(page)
        urls = []
        for node in data['@graph']:
            if node.get('@type') == 'Article' or (node.get('@type') == 'CollectionPage' and path.startswith('/libraries/')):
                urls = node.get('citation') or []
        expected = [SITE + href for href in links]
        if urls != expected and not all(url in urls for url in expected):
            fail(f'{path} citation is missing receipt URLs: {urls}')
        for url in expected:
            if not url.startswith(SITE + '/resources/'):
                fail(f'{path} citation left the site: {url}')
    about = soup('/about/')
    if about.select_one('aside.receipts'):
        fail('/about/ should not render receipts')
    if about.select_one('footer.site-footer a[href="/built-with/"]') is None:
        fail('Explore column is missing Built with the catalog')
    library = soup('/libraries/ads/')
    if library.select_one('aside.receipts'):
        fail('/libraries/ads/ should not render receipts')
    if library.select_one('a[href="/built-with/"]') is None:
        fail('catalog footer is missing Built with the catalog')
    agents = soup('/for-agents/')
    if agents.select_one('a[href="/built-with/"]') is None:
        fail('/for-agents/ is missing the built-with link')


def test_hub():
    page = soup('/built-with/')
    if page.h1.get_text(strip=True) != built_with.HUB_H1:
        fail('built-with H1')
    if page.title.get_text(strip=True) != built_with.HUB_TITLE + ' | Agent Swipe File':
        fail('built-with title')
    cards = page.select('article.built-with-item')
    document = built_with.load()
    items = built_with.sorted_items(document)
    pages = built_with.pages_in_order(document)
    if len(items) != 6 or len(cards) != len(pages) or len(pages) != 3:
        fail(f'built-with should render 3 page rows from 6 assets, found {len(cards)} rows')
    intro = page.select_one('.built-with-intro')
    if intro is None or intro.select_one('time') is None:
        fail('intro should put the date in a time element')
    if intro.select_one('time')['datetime'] != document['updatedAt']:
        fail('intro time')
    if '1200x' in page.select_one('main').get_text() or 'Explainer' in page.select_one('main').get_text() or 'Share image' in page.select_one('main').get_text():
        fail('human page should not show pixel sizes or asset types')
    for card, path in zip(cards, pages):
        images = card.select('.built-with-thumbs img')
        expected = [item['asset'] for item in built_with.assets_for(document, path)]
        if [image['src'] for image in images] != expected or len(images) != 2:
            fail(f'{path} thumbnails { [image["src"] for image in images] }')
        for image in images:
            if image.get('loading') != 'lazy' or not image.get('width') or not image.get('height'):
                fail(f'{path} image is missing lazy loading or dimensions')
            if not (DIST / image['src'].lstrip('/')).is_file():
                fail(f'{path} image file missing')
        hrefs = [a['href'] for a in card.select('ul a')]
        if len(hrefs) != len(set(hrefs)):
            fail(f'{path} repeats a reference')
        for href in hrefs:
            if not (DIST / href.strip('/') / 'index.html').is_file():
                fail(f'{path} reference does not resolve {href}')
    design = soup('/libraries/design/')
    if design.select_one('aside.receipts'):
        fail('/libraries/design/ should not render the receipts block')
    design_visible = design.get_text(' ', strip=True)
    for phrase in (
        'Which references made these visuals?',
        'Name chips on each job row',
        'Five labelled jobs',
        'Grouped by the job',
    ):
        if phrase in design_visible:
            fail(f'/libraries/design/ still shows the explainer receipt: {phrase}')
    design_md = (DIST / 'libraries/design.md').read_text(encoding='utf-8')
    if 'Made with these references' in design_md or 'Name chips on each job row' in design_md:
        fail('libraries/design.md still includes the explainer receipt')
    for path in PAGES:
        twin = (DIST / (path.strip('/') + '.md')).read_text(encoding='utf-8')
        if '## Which references made these visuals?' not in twin:
            fail(f'{path} twin is missing the receipts section')
    log = (DIST / 'built-with.md').read_text(encoding='utf-8')
    api = json.loads((DIST / 'api/built-with.json').read_text(encoding='utf-8'))
    design_items = [item for item in api['items'] if item['page'] == '/libraries/design/']
    design_ids = [item['id'] for item in design_items]
    if design_ids != ['explainer-libraries-design', 'og-libraries-design']:
        fail(f'design built-with entries changed: {design_ids}')
    tooks = [ref['took'] for item in design_items for ref in item['references']]
    if 'Name chips on each job row, and a review-before-installing mark.' not in tooks:
        fail('built-with API dropped the explainer receipt')
    if 'Five labelled jobs, each with one line.' not in tooks:
        fail('built-with API dropped the share-image receipt')
    if '/images/built-with/explainer-libraries-design.webp' not in log or '/images/built-with/og-libraries-design.jpg' not in log:
        fail('built-with.md dropped a design asset')
    alternate = page.select_one('link[rel="alternate"][type="text/markdown"]')
    if alternate is None or alternate['href'] != SITE + '/built-with.md':
        fail('built-with markdown alternate')
    twin = (DIST / 'built-with.md').read_text()
    if 'Type:' not in twin or 'Size:' not in twin:
        fail('markdown twin should keep type and size')
    payload = json.loads((DIST / 'api/built-with.json').read_text())
    raw = (DIST / 'api/built-with.json').read_bytes()
    if len(raw) >= 50 * 1024:
        fail(f'api/built-with.json is {len(raw)} bytes')
    if [item['id'] for item in payload['items']] != [item['id'] for item in items]:
        fail('API item order')
    for item in payload['items']:
        if not item['pageUrl'].startswith(SITE + '/'):
            fail('pageUrl')
        if not item['assetUrl'].startswith(SITE + '/images/'):
            fail('assetUrl')
        for ref in item['references']:
            if ref['slug'] not in BY:
                fail(f'API slug {ref["slug"]}')
            if ref['url'] != f'{SITE}/resources/{ref["slug"]}/':
                fail('reference url')
            if ref['officialUrl'] != BY[ref['slug']]['url']:
                fail('officialUrl')
    import xml.etree.ElementTree as ET
    sitemap = ET.parse(DIST / 'sitemap.xml')
    ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    match = None
    for node in sitemap.findall('s:url', ns):
        if node.find('s:loc', ns).text == SITE + '/built-with/':
            match = node
    if match is None:
        fail('sitemap missing /built-with/')
    if match.find('s:lastmod', ns).text != built_with.load()['updatedAt']:
        fail('sitemap lastmod')
    llms = (DIST / 'llms.txt').read_text()
    line = f'- [Built with the catalog]({SITE}/built-with/): assets this site made from its own catalog, with the references used.'
    if line not in llms or f'{SITE}/api/built-with.json' not in llms:
        fail('llms.txt built-with lines')
    if '\u2014' in page.get_text() or page.select_one('.eyebrow'):
        fail('built-with page has an em dash or an eyebrow')


def main():
    test_validation_rejects_a_bogus_slug()
    test_pages()
    test_hub()
    print('built-with receipts, hub, API, and sitemap passed')


if __name__ == '__main__':
    main()
