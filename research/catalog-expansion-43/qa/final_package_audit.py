"""Read-only final skill, Markdown and connector-destination regression checks."""
import concurrent.futures
import importlib.util
import io
import json
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
import zipfile

import requests

ROOT = Path(__file__).resolve().parents[3]
QA = Path(__file__).resolve().parent
BASE = 'https://agentswipefile.com'
review = json.loads((QA / 'vendor-review.json').read_text())
response = requests.get(BASE + '/catalog.json', timeout=25)
response.raise_for_status()
catalog = response.json()
resources = {r['slug']: r for r in catalog['resources']}
issues = []

def original_url(url):
    parts = urlsplit(url)
    query = urlencode([(k, v) for k, v in parse_qsl(parts.query) if not k.startswith('utm_')])
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment))

destinations = []
for slug, data in review.items():
    actual = {i['kind']: i for i in resources[slug]['workflow']['integrations']}
    for kind, expected in data.get('integrationUrls', {}).items():
        ok = kind in actual and original_url(actual[kind]['url']) == original_url(expected)
        destinations.append({'slug': slug, 'kind': kind, 'expected': expected, 'actual': actual.get(kind, {}).get('url'), 'matches': ok})
        if not ok:
            issues.append({'issue': 'integration_destination', 'slug': slug, 'kind': kind})

def markdown_check(slug):
    path = '/resources/' + slug + '.md'
    try:
        r = requests.get(BASE + path, timeout=25)
        expected = (ROOT / 'dist' / path.lstrip('/')).read_bytes()
        return {'slug': slug, 'status': r.status_code, 'contentType': r.headers.get('Content-Type'), 'matchesArtifact': r.content == expected}
    except Exception as exc:
        return {'slug': slug, 'error': str(exc), 'matchesArtifact': False}

with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    markdown = list(pool.map(markdown_check, review))
for result in markdown:
    if result.get('status') != 200 or not result['matchesArtifact']:
        issues.append({'issue': 'markdown_guide', **result})

zip_response = requests.get(BASE + '/downloads/agentswipefile-skill.zip', timeout=30)
zip_response.raise_for_status()
zip_ok = zip_response.content == (ROOT / 'static/downloads/agentswipefile-skill.zip').read_bytes()
with zipfile.ZipFile(io.BytesIO(zip_response.content)) as archive:
    unwanted = [n for n in archive.namelist() if '__pycache__' in n or n.endswith('.pyc')]
if not zip_ok or unwanted:
    issues.append({'issue': 'skill_zip', 'matchesArtifact': zip_ok, 'unwanted': unwanted})
tree_response = requests.get('https://api.github.com/repos/ramon-chanco/agentswipefile-skill/git/trees/main?recursive=1', timeout=25)
tree_response.raise_for_status()
tree = tree_response.json()
github = []
for entry in tree['tree']:
    if entry['type'] != 'blob':
        continue
    remote = requests.get('https://raw.githubusercontent.com/ramon-chanco/agentswipefile-skill/main/' + entry['path'], timeout=25)
    local = ROOT / 'public-skill' / entry['path']
    ok = remote.status_code == 200 and local.exists() and local.read_bytes() == remote.content
    github.append({'path': entry['path'], 'status': remote.status_code, 'matchesArtifact': ok})
    if not ok:
        issues.append({'issue': 'github_file', 'path': entry['path']})

spec = importlib.util.spec_from_file_location('qa_skill', ROOT / 'public-skill/skills/agentswipefile/scripts/find_resources.py')
finder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(finder)
free_mcp = [r['slug'] for r in finder.shortlist(catalog, requires='mcp', free=True, limit=20)]
claude_free = [r['slug'] for r in finder.shortlist(catalog, requires='mcp', free=True, platform='Claude', limit=20)]
flows = [r['slug'] for r in finder.shortlist(catalog, subcategory='product-flows', limit=20)]
if not {'a1-gallery', 'inspo-mcp', 'prompts-chat'} <= set(free_mcp):
    issues.append({'issue': 'missing_free_mcp_recommendation', 'result': free_mcp})
if {'curated', 'savee', 'gethookd', 'hookest'} & set(free_mcp):
    issues.append({'issue': 'paid_mcp_in_free_results', 'result': free_mcp})
if not {'mobbin', 'refero', 'page-flows', 'before-click'} <= set(flows):
    issues.append({'issue': 'missing_flow_recommendation', 'result': flows})
if not any(p['name'] == 'Lifetime (sold out)' for p in resources['details-so']['workflow']['pricing']['plans']):
    issues.append({'issue': 'sold_out_plan_label'})
summary = {'catalogRecords': len(resources), 'newMarkdownGuidesChecked': len(markdown), 'specificDestinationsChecked': len(destinations), 'zipMatchesArtifact': zip_ok, 'githubFilesChecked': len(github), 'githubMatchesArtifact': all(x['matchesArtifact'] for x in github), 'issueCount': len(issues)}
report = {'summary': summary, 'issues': issues, 'destinations': destinations, 'markdown': markdown, 'github': github, 'skillQueries': {'freeMcp': free_mcp, 'freeClaudeMcp': claude_free, 'productFlows': flows}}
(QA / 'final-package-audit.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(summary, indent=2))
print(json.dumps(issues, indent=2))
raise SystemExit(1 if issues else 0)
