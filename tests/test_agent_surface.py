"""Feed fields, one guides section, category shards, and markdown twins."""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import growth_kit  # noqa: E402

DIST = ROOT / 'dist'
SITE = 'https://agentswipefile.com'
NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}


def fail(message):
    raise SystemExit(message)


def sitemap_locs():
    sitemap = ET.parse(DIST / 'sitemap.xml')
    return [node.text for node in sitemap.findall('.//s:loc', NS)]


def test_guides_are_one_section():
    llms = (DIST / 'llms.txt').read_text(encoding='utf-8')
    if llms.count('\n## Guides\n') != 1:
        fail('llms.txt should have one Guides section')
    if '## Guides and comparisons' in llms:
        fail('llms.txt still splits guides and comparisons')
    if '\n## Comparisons\n' not in llms:
        fail('llms.txt is missing the Comparisons section')
    if 'About 1.6 MB' not in llms or 'about 220 KB' not in llms:
        fail('llms.txt is missing the catalog size notes')
    feed = f'{SITE}/api/resources.json'
    window = llms[llms.index(feed):llms.index(feed) + 220]
    if 'Use this feed for agents' not in window:
        fail('the resource feed is not the one recommended for agents')
    for loc in sitemap_locs():
        if '/guides/' not in loc:
            continue
        if loc not in llms:
            fail(f'llms.txt is missing sitemap guide {loc}')


def test_markdown_alternates_exist():
    missing = []
    for page in DIST.rglob('*.html'):
        soup = BeautifulSoup(page.read_text(encoding='utf-8'), 'html.parser')
        for link in soup.select('link[rel="alternate"][type="text/markdown"]'):
            href = link.get('href') or ''
            path = urlparse(href).path
            target = DIST / path.lstrip('/')
            if not target.is_file():
                missing.append(f'{page.relative_to(DIST)} -> {href}')
    if missing:
        fail('markdown alternate missing a file:\n' + '\n'.join(missing))
    design = (DIST / 'guides/design-md.md').read_text(encoding='utf-8')
    for heading in (
        'What is DESIGN.md?',
        'What does a DESIGN.md example look like?',
        'Which DESIGN.md examples are in the catalog?',
        'Is MASTER.md the same as DESIGN.md?',
        '## What does each DESIGN.md record include?',
        '## FAQ',
        'Northwind Pantry',
    ):
        if heading not in design:
            fail(f'design-md.md is missing {heading}')
    choose = (DIST / 'guides/choose-ad-inspiration.md').read_text(encoding='utf-8')
    if '## What research question should I start with?' not in choose:
        fail('choose-ad-inspiration.md is missing its first section')
    if '| Name | Type | Best for | Price | MCP |' not in choose:
        fail('choose-ad-inspiration.md is missing its comparison table')
    library = (DIST / 'libraries/design.md').read_text(encoding='utf-8')
    if not library.startswith('# '):
        fail('libraries/design.md is missing its heading')
    if '## Resources' not in library or '/resources/' not in library:
        fail('libraries/design.md is missing the resource list')


def test_category_shards_are_full_records():
    catalog = json.loads((DIST / 'catalog.json').read_text(encoding='utf-8'))
    by_id = {record['slug']: record for record in catalog['resources']}
    source = json.loads((ROOT / 'data/resources.json').read_text(encoding='utf-8'))
    og = next(record for record in source if record['slug'] == 'og-folio')
    feed = json.loads((DIST / 'api/resources.json').read_text(encoding='utf-8'))
    shaped = next(record for record in feed['resources'] if record['id'] == 'og-folio')
    expected = growth_kit.public_resource(og)
    if shaped != expected:
        fail('og-folio feed record drifted from the catalog fields')
    if shaped.get('pricing') != og['pricing'] or not shaped.get('access'):
        fail('og-folio feed is missing pricing or access')
    legend = json.loads((DIST / 'api/categories.json').read_text(encoding='utf-8'))
    for row in legend['categories']:
        path = DIST / 'api/categories' / f'{row["id"]}.json'
        if not path.is_file():
            fail(f'missing category shard {row["id"]}')
        shard = json.loads(path.read_text(encoding='utf-8'))
        if shard['resourceCount'] != len(shard['resources']) or shard['category']['id'] != row['id']:
            fail(f'shard contract {row["id"]}')
        if not shard['resources']:
            fail(f'empty shard {row["id"]}')
        for record in shard['resources']:
            if row['id'] not in record.get('categories', []):
                fail(f'{record.get("slug")} is in the wrong shard {row["id"]}')
            if record != by_id[record['slug']]:
                fail(f'{record.get("slug")} shard record is not the catalog record')
    social = json.loads((DIST / 'api/categories/social.json').read_text(encoding='utf-8'))
    social_og = next(record for record in social['resources'] if record['slug'] == 'og-folio')
    if social_og['pricing'] != og['pricing'] or social_og['access'] != og['access']:
        fail('social shard changed og-folio pricing or access')


def main():
    test_guides_are_one_section()
    test_markdown_alternates_exist()
    test_category_shards_are_full_records()
    print('agent surface: guides, twins, shards, and og-folio fields passed')


if __name__ == '__main__':
    main()
