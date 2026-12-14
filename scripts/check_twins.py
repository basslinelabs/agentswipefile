"""Every human page with a Markdown twin also has a JSON twin, and neither link 404s."""
from pathlib import Path
from urllib.parse import unquote, urlparse
import json
import os
import sys

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DIST = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist'))).resolve()
AUTH_LINE = 'v=MCPv1; k=ed25519; p=tF/yESMDF6tX8ven6/TM2OwFqV4jaRabURJHOuZtYiw='
REQUIRED_PREFIXES = ('resources/', 'guides/', 'libraries/', 'collections/', 'compare/', 'packs/', 'built-with/')
failures = []


def fail(message):
    failures.append(message)


def local_path(href):
    if not href or href.startswith('#'):
        return None
    parsed = urlparse(href)
    if parsed.scheme or parsed.netloc:
        return None
    path = unquote(parsed.path)
    if not path.startswith('/'):
        return None
    return path


def file_for(path):
    return DIST / path.lstrip('/')


def main():
    if not DIST.is_dir():
        print(f'twin check: build directory not found: {DIST}', file=sys.stderr)
        raise SystemExit(1)
    pages = [path for path in DIST.rglob('*.html') if path.is_file()]
    linked_md = 0
    for page in pages:
        soup = BeautifulSoup(page.read_text(encoding='utf-8'), 'html.parser')
        for node in soup.find_all(['a', 'link']):
            path = local_path(node.get('href') or '')
            if not path or not path.endswith('.md'):
                continue
            linked_md += 1
            if not file_for(path).is_file():
                fail(f'{page.relative_to(DIST)} links to missing Markdown {path}')
        for link in soup.select('link[rel="alternate"]'):
            kind = link.get('type') or ''
            path = local_path(link.get('href') or '')
            if not path:
                continue
            if kind == 'text/markdown' and not file_for(path).is_file():
                fail(f'{page.relative_to(DIST)} markdown alternate 404s: {path}')
            if kind == 'application/json' and path != '/catalog.json' and not file_for(path).is_file():
                fail(f'{page.relative_to(DIST)} JSON alternate 404s: {path}')
    for page in pages:
        relative = page.relative_to(DIST).as_posix()
        if relative == '404.html' or relative.startswith('thanks/'):
            continue
        if page.name != 'index.html':
            continue
        stem = '' if page.parent == DIST else page.parent.relative_to(DIST).as_posix()
        if not any(stem == prefix.rstrip('/') or stem.startswith(prefix) for prefix in REQUIRED_PREFIXES):
            continue
        md = DIST / f'{stem}.md'
        js = DIST / f'{stem}.json'
        soup = BeautifulSoup(page.read_text(encoding='utf-8'), 'html.parser')
        if not md.is_file():
            fail(f'/{stem}/ is missing its Markdown twin')
        if not js.is_file():
            fail(f'/{stem}/ is missing its JSON twin')
        md_link = soup.select_one('link[rel="alternate"][type="text/markdown"]')
        json_link = soup.select_one('link[rel="alternate"][type="application/json"]')
        if not md_link or not (md_link.get('href') or '').endswith(f'/{stem}.md'):
            fail(f'/{stem}/ is missing its Markdown alternate link')
        if not json_link or not (json_link.get('href') or '').endswith(f'/{stem}.json'):
            fail(f'/{stem}/ is missing its JSON alternate link')
        if js.is_file() and md.is_file():
            document = json.loads(js.read_text(encoding='utf-8'))
            if document.get('markdown') != md.read_text(encoding='utf-8'):
                fail(f'/{stem}.json markdown does not match the Markdown twin')
    auth = DIST / '.well-known' / 'mcp-registry-auth'
    if not auth.is_file():
        fail('dist/.well-known/mcp-registry-auth is missing')
    else:
        lines = auth.read_text(encoding='utf-8').splitlines()
        if lines != [AUTH_LINE]:
            fail('mcp-registry-auth is not the single approved line')
    source = json.loads((ROOT / 'data' / 'resources.json').read_text(encoding='utf-8'))
    if any(record.get('status') == 'unavailable' for record in source):
        fail('a catalog record is marked unavailable; this change must not mark one')
    if failures:
        print('\n'.join(failures))
        raise SystemExit(f'{len(failures)} twin checks failed')
    print(json.dumps({'markdownLinks': linked_md, 'pages': len(pages), 'registryAuth': 'one line'}, indent=2))


if __name__ == '__main__':
    main()
