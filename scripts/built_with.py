"""Receipts and the public log of visuals made from catalog entries."""
from pathlib import Path
from datetime import date
from functools import lru_cache
import html
import json
import re

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'built-with.json'
STATIC = ROOT / 'static'
SEO = ROOT / 'data' / 'page-seo.json'
ITEM_KEYS = {'id', 'page', 'asset', 'type', 'size', 'madeWith', 'references'}
REF_KEYS = {'slug', 'took'}
TOOK_LIMIT = 140
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
SIZE = re.compile(r'^\d+x\d+$')
EXTERNAL = re.compile(r'https?://|www\.', re.I)
EM_DASH = '\u2014'
E = lambda value: html.escape(str(value), quote=True)

RECEIPTS_INTRO = (
    'We made the visuals on this page ourselves, using these catalog entries for direction. '
    'No third-party images are reproduced.'
)
RECEIPTS_LINK = 'See everything we made with the catalog'
HUB_TITLE = 'Built with the catalog'
HUB_H1 = 'What we made with our own catalog'
HUB_INTRO = (
    'We build original HTML and CSS from these references, and we do not reproduce another site\'s images.'
)
HUB_META = HUB_INTRO
# The design hub no longer shows the explainer, so it does not repeat the receipt.
# The assets stay on /built-with/.
RECEIPT_PAGES_HIDDEN = frozenset({'/libraries/design/'})


@lru_cache(maxsize=1)
def load():
    document = json.loads(DATA.read_text(encoding='utf-8'))
    if not isinstance(document, dict):
        raise SystemExit('data/built-with.json must be an object')
    return document


def fail(message):
    raise SystemExit(f'data/built-with.json: {message}')


def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from walk_strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_strings(child)


def image_size(static_root, asset):
    path = static_root / asset.lstrip('/')
    if not path.is_file():
        fail(f'{asset} is missing under {static_root}')
    with Image.open(path) as image:
        return image.size


def validate(document, resources, static_root, routes):
    """Fail the build when a slug, asset, page, took line, or URL is wrong."""
    if not isinstance(document, dict):
        fail('must be an object')
    expected = {'schemaVersion', 'updatedAt', 'note', 'items'}
    extra = sorted(set(document) - expected)
    missing = sorted(expected - set(document))
    if extra or missing:
        fail('needs schemaVersion, updatedAt, note, and items')
    if document['schemaVersion'] != 1:
        fail('schemaVersion must be 1')
    if not isinstance(document['updatedAt'], str) or not DATE.fullmatch(document['updatedAt']):
        fail('updatedAt must be YYYY-MM-DD')
    if not isinstance(document['note'], str) or not document['note'].strip():
        fail('note must be text')
    if EM_DASH in document['note']:
        fail('note contains an em dash')
    if not isinstance(document['items'], list) or not document['items']:
        fail('items must be a non-empty list')
    for value in walk_strings(document):
        if EXTERNAL.search(value):
            fail(f'external URL is not allowed ({value})')
    known = {resource['slug'] for resource in resources}
    if not isinstance(routes, set) or not routes:
        fail('route check needs the built routes')
    seen = set()
    for item in document['items']:
        if not isinstance(item, dict):
            fail('each item must be an object')
        item_extra = sorted(set(item) - ITEM_KEYS)
        item_missing = sorted(ITEM_KEYS - set(item))
        if item_extra or item_missing:
            fail(f'{item.get("id", "?")} needs id, page, asset, type, size, madeWith, and references')
        item_id = item['id']
        if not isinstance(item_id, str) or not item_id.strip() or item_id in seen:
            fail(f'duplicate or empty id {item_id!r}')
        seen.add(item_id)
        page = item['page']
        if not isinstance(page, str) or not page.startswith('/') or not page.endswith('/'):
            fail(f'{item_id} page must be an absolute site path')
        if page not in routes:
            fail(f'{item_id} page is not a built route: {page}')
        asset = item['asset']
        if not isinstance(asset, str) or not asset.startswith('/images/'):
            fail(f'{item_id} asset must be an /images/ path')
        width, height = image_size(static_root, asset)
        if not isinstance(item['size'], str) or item['size'] != f'{width}x{height}':
            fail(f'{item_id} size is {item["size"]!r} but the file is {width}x{height}')
        if not SIZE.fullmatch(item['size']):
            fail(f'{item_id} size must look like 1200x630')
        for key in ('type', 'madeWith'):
            value = item[key]
            if not isinstance(value, str) or not value.strip():
                fail(f'{item_id} {key} must be text')
            if EM_DASH in value:
                fail(f'{item_id} {key} contains an em dash')
        if not DATE.fullmatch(item['madeWith']):
            fail(f'{item_id} madeWith must be YYYY-MM-DD')
        refs = item['references']
        if not isinstance(refs, list) or not refs:
            fail(f'{item_id} needs at least one reference')
        for ref in refs:
            if not isinstance(ref, dict) or set(ref) != REF_KEYS:
                fail(f'{item_id} reference needs slug and took')
            slug = ref['slug']
            took = ref['took']
            if not isinstance(slug, str) or slug not in known:
                fail(f'{item_id} has unknown slug {slug!r}')
            if not isinstance(took, str) or not took.strip():
                fail(f'{item_id} took must be text')
            if len(took) > TOOK_LIMIT:
                fail(f'{item_id} took for {slug} is {len(took)} characters')
            if EM_DASH in took:
                fail(f'{item_id} took for {slug} contains an em dash')
    return document


def sorted_items(document):
    """Newest madeWith first. Equal dates keep the file order."""
    return sorted(document['items'], key=lambda item: item['madeWith'], reverse=True)


def page_references(document, path, resources):
    """One row per catalog entry on a page. Later took lines join with a middle dot."""
    by_slug = {resource['slug']: resource for resource in resources}
    order = []
    tooks = {}
    for item in sorted_items(document):
        if item['page'] != path:
            continue
        for ref in item['references']:
            slug = ref['slug']
            if slug not in tooks:
                order.append(slug)
                tooks[slug] = []
            if ref['took'] not in tooks[slug]:
                tooks[slug].append(ref['took'])
    return [(slug, ' · '.join(tooks[slug]), by_slug[slug]['name']) for slug in order]


def citation_urls(document, path, site):
    order = []
    for item in sorted_items(document):
        if item['page'] != path:
            continue
        for ref in item['references']:
            if ref['slug'] not in order:
                order.append(ref['slug'])
    return [f'{site}/resources/{slug}/' for slug in order]


def attach_citations(graph, path, site):
    urls = citation_urls(load(), path, site)
    if not urls:
        return
    for node in graph['@graph']:
        kind = node.get('@type')
        if kind == 'Article' or (kind == 'CollectionPage' and path.startswith('/libraries/')):
            existing = node.get('citation') or []
            if isinstance(existing, str):
                existing = [existing]
            node['citation'] = list(dict.fromkeys([*existing, *urls]))


def receipts_html(path, resources):
    if path in RECEIPT_PAGES_HIDDEN:
        return ''
    document = load()
    rows = page_references(document, path, resources)
    if not rows:
        return ''
    items = ''.join(
        f'<li><a href="/resources/{E(slug)}/">{E(name)}</a><span>{E(took)}</span></li>'
        for slug, took, name in rows
    )
    return (
        '<aside class="receipts" aria-labelledby="receipts-h">'
        '<h2 id="receipts-h">Made with these references</h2>'
        f'<p>{E(RECEIPTS_INTRO)}</p>'
        f'<ul>{items}</ul>'
        f'<a class="text-link" href="/built-with/">{E(RECEIPTS_LINK)}</a>'
        '</aside>'
    )


def asset_alt(asset):
    seo = json.loads(SEO.read_text(encoding='utf-8'))
    for entry in seo.values():
        if not isinstance(entry, dict):
            continue
        if entry.get('image') == asset:
            return entry['imageAlt']
        figure = entry.get('figure') or {}
        if isinstance(figure, dict) and figure.get('src') == asset:
            return figure['alt']
    fail(f'no alt text for {asset}')


def human_date(iso_day):
    return date.fromisoformat(iso_day).strftime('%B %d, %Y').replace(' 0', ' ')


def resource_index(resources):
    if isinstance(resources, dict):
        return resources
    return {resource['slug']: resource for resource in resources}


def pages_in_order(document):
    order = []
    for item in sorted_items(document):
        if item['page'] not in order:
            order.append(item['page'])
    return order


def assets_for(document, path):
    items = [item for item in sorted_items(document) if item['page'] == path]
    return sorted(items, key=lambda item: 0 if item['type'] == 'Share image' else 1)


def hub_cards(resources, page_label, static_root):
    document = load()
    by_slug = resource_index(resources)
    cards = []
    for path in pages_in_order(document):
        thumbs = []
        for item in assets_for(document, path):
            width, height = image_size(static_root, item['asset'])
            alt = asset_alt(item['asset'])
            thumbs.append(
                f'<img src="{E(item["asset"])}" alt="{E(alt)}" width="{width}" height="{height}" loading="lazy" decoding="async">'
            )
        refs = ''.join(
            f'<li><a href="/resources/{E(slug)}/">{E(name)}</a><span>{E(took)}</span></li>'
            for slug, took, name in page_references(document, path, list(by_slug.values()))
        )
        label = page_label(path)
        cards.append(
            '<article class="built-with-item">'
            f'<h2><a href="{E(path)}">{E(label)}</a></h2>'
            f'<div class="built-with-thumbs">{"".join(thumbs)}</div>'
            f'<ul>{refs}</ul>'
            '</article>'
        )
    return ''.join(cards)


def hub_markdown(resources, page_label, site):
    document = load()
    by_slug = resource_index(resources)
    lines = [
        f'# {HUB_H1}',
        '',
        HUB_INTRO,
        '',
        f'updatedAt: {document["updatedAt"]}',
        '',
        f'Machine-readable log: {site}/api/built-with.json',
        '',
    ]
    for item in sorted_items(document):
        lines += [
            f'## {page_label(item["page"])}',
            '',
            f'- Type: {item["type"]}',
            f'- Size: {item["size"]}',
            f'- Page: {site}{item["page"]}',
            f'- Asset: {site}{item["asset"]}',
            '',
        ]
        for ref in item['references']:
            name = by_slug[ref['slug']]['name']
            lines.append(f'- [{name}]({site}/resources/{ref["slug"]}/): {ref["took"]}')
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def api_document(resources, site):
    document = load()
    by_slug = {resource['slug']: resource for resource in resources}
    items = []
    for item in sorted_items(document):
        refs = []
        for ref in item['references']:
            record = by_slug[ref['slug']]
            refs.append({
                'slug': ref['slug'],
                'took': ref['took'],
                'url': f'{site}/resources/{ref["slug"]}/',
                'officialUrl': record['url'],
            })
        items.append({
            'id': item['id'],
            'page': item['page'],
            'pageUrl': site + item['page'],
            'asset': item['asset'],
            'assetUrl': site + item['asset'],
            'type': item['type'],
            'size': item['size'],
            'madeWith': item['madeWith'],
            'references': refs,
        })
    return {
        'schemaVersion': document['schemaVersion'],
        'updatedAt': document['updatedAt'],
        'note': document['note'],
        'items': items,
    }


def schema_graph(resources, page_label, site):
    document = load()
    elements = []
    for index, path in enumerate(pages_in_order(document), 1):
        rows = page_references(document, path, resources)
        elements.append({
            '@type': 'ListItem',
            'position': index,
            'item': {
                '@type': 'CreativeWork',
                'name': page_label(path),
                'image': [site + item['asset'] for item in assets_for(document, path)],
                'url': site + path,
                'isBasedOn': [f'{site}/resources/{slug}/' for slug, _took, _name in rows],
                'creator': {'@id': site + '/#publisher'},
            },
        })
    return {
        '@type': 'CollectionPage',
        'name': HUB_TITLE,
        'url': site + '/built-with/',
        'description': HUB_META,
        'mainEntity': {
            '@type': 'ItemList',
            'name': HUB_TITLE,
            'numberOfItems': len(elements),
            'itemListElement': elements,
        },
    }


def markdown_receipts(path, resources, site):
    rows = page_references(load(), path, resources)
    if not rows:
        return ''
    lines = ['## Made with these references', '', RECEIPTS_INTRO, '']
    for slug, took, name in rows:
        lines.append(f'- [{name}]({site}/resources/{slug}/): {took}')
    lines.append('')
    lines.append(f'[{RECEIPTS_LINK}]({site}/built-with/)')
    return '\n'.join(lines) + '\n'


def append_guide_notes(out, resources, site):
    """Add the visible receipts to a guide twin that already exists."""
    pages = {item['page'] for item in load()['items']}
    for path in sorted(pages):
        if path in RECEIPT_PAGES_HIDDEN:
            continue
        md = out / (path.strip('/') + '.md')
        if not md.is_file():
            continue
        block = markdown_receipts(path, resources, site)
        text = md.read_text(encoding='utf-8')
        marker = '## Made with these references'
        if marker in text:
            continue
        updated = text.rstrip() + '\n\n' + block
        md.write_text(updated, encoding='utf-8')
        js = md.with_suffix('.json')
        if js.is_file():
            document = json.loads(js.read_text(encoding='utf-8'))
            document['markdown'] = updated
            js.write_text(json.dumps(document, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
