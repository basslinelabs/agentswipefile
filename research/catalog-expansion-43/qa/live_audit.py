"""Independent read-only production crawl for the 43-listing expansion."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[3]
DEST = Path(__file__).resolve().parent
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'https://agentswipefile.com').rstrip('/')
EXPECTED = json.loads((ROOT / 'data/resources.json').read_text())

def get(path):
    try:
        response = requests.get(BASE + path, timeout=30)
        return path, response, None
    except requests.RequestException as exc:
        return path, None, str(exc)

issues = []
catalog_response = requests.get(BASE + '/catalog.json', timeout=30)
catalog_response.raise_for_status()
catalog = catalog_response.json()
assert catalog['resourceCount'] == len(EXPECTED) == 109
expected_slugs = {r['slug'] for r in EXPECTED}
assert {r['slug'] for r in catalog['resources']} == expected_slugs
assert all('utm_source=agentswipefile' in r['outboundUrl'] for r in catalog['resources'])
sitemap = requests.get(BASE + '/sitemap.xml', timeout=30)
sitemap.raise_for_status()
locations = [x.text for x in ET.fromstring(sitemap.content).iter() if x.tag.endswith('}loc')]
assert all(u.startswith('https://agentswipefile.com/') for u in locations)
paths = sorted({urlsplit(u).path for u in locations})
pages = []
assets = set()
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    for path, response, error in pool.map(get, paths):
        if error:
            issues.append({'path': path, 'issue': 'request_error', 'error': error})
            continue
        if response.status_code != 200:
            issues.append({'path': path, 'issue': 'non_200', 'status': response.status_code})
            continue
        soup = BeautifulSoup(response.content, 'html.parser')
        canonical = soup.select_one('link[rel="canonical"]')
        if not canonical or canonical.get('href') != 'https://agentswipefile.com' + path:
            issues.append({'path': path, 'issue': 'canonical', 'value': canonical.get('href') if canonical else None})
        robots = soup.select_one('meta[name="robots"]')
        if (robots and 'noindex' in robots.get('content', '')) or 'noindex' in response.headers.get('X-Robots-Tag', ''):
            issues.append({'path': path, 'issue': 'production_noindex'})
        if len(soup.select('h1')) != 1:
            issues.append({'path': path, 'issue': 'h1_count'})
        if 'ramon@usebassline.com' in response.text:
            issues.append({'path': path, 'issue': 'private_email_public'})
        graph = []
        for script in soup.select('script[type="application/ld+json"]'):
            try:
                graph.extend(json.loads(script.string or script.get_text()).get('@graph', []))
            except (ValueError, TypeError) as exc:
                issues.append({'path': path, 'issue': 'invalid_jsonld', 'error': str(exc)})
        if not graph:
            issues.append({'path': path, 'issue': 'missing_jsonld'})
        for entity in graph:
            if entity.get('@type') in ['Product', 'Offer', 'AggregateOffer', 'SoftwareApplication']:
                issues.append({'path': path, 'issue': 'unsupported_editorial_commerce', 'type': entity['@type']})
        for image in soup.select('img[src]'):
            if image['src'].startswith('/'):
                assets.add(image['src'])
            if not image.has_attr('alt'):
                issues.append({'path': path, 'issue': 'image_alt'})
        artifact = ROOT / 'dist' / path.lstrip('/') / 'index.html'
        if path == '/':
            artifact = ROOT / 'dist/index.html'
        same = artifact.exists() and artifact.read_bytes() == response.content
        form_normalized = False
        if not same and path in ['/suggest/', '/sponsor/', '/removal/'] and artifact.exists():
            local_soup = BeautifulSoup(artifact.read_bytes(), 'html.parser')
            for form in local_soup.select('form'):
                form.attrs.pop('data-netlify', None)
                form.attrs.pop('netlify-honeypot', None)
            # Netlify removes only these declarations and serializes the form tag.
            form_normalized = str(local_soup) == str(soup)
            same = form_normalized
        if not same:
            issues.append({'path': path, 'issue': 'artifact_mismatch'})
        pages.append({'path': path, 'status': response.status_code, 'sha256': hashlib.sha256(response.content).hexdigest(), 'artifactMatches': same, 'expectedNetlifyFormNormalization': form_normalized, 'schemaTypes': [e.get('@type') for e in graph]})
asset_results = []
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    for path, response, error in pool.map(get, sorted(assets)):
        ok = response is not None and response.status_code == 200 and response.headers.get('Content-Type', '').startswith('image/')
        asset_results.append({'path': path, 'status': response.status_code if response is not None else None, 'ok': ok})
        if not ok:
            issues.append({'path': path, 'issue': 'image_fetch', 'error': error})
summary = {'base': BASE, 'checkedAt': '2026-10-21', 'catalogRecords': len(catalog['resources']), 'sitemapUrls': len(locations), 'pagesChecked': len(pages), 'imageAssetsChecked': len(asset_results), 'issueCount': len(issues)}
report = {'summary': summary, 'issues': issues, 'pages': pages, 'assets': asset_results}
(DEST / 'live-audit.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(summary, indent=2))
print(json.dumps(issues[:15], indent=2))
sys.exit(1 if issues else 0)
