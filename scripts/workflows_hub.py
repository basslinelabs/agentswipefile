"""Hub of end-to-end AI content workflows that start from catalog libraries."""
from pathlib import Path
import json

PATH = '/workflows/'
TITLE = 'AI content workflows'
H1 = 'AI content workflows'
LEAD = 'End-to-end AI content workflows that start from real creative reference libraries.'
META = 'Six live playbooks turn catalog libraries into finished work: ads, lifecycle email, landing pages, and app onboarding screens with a paywall.'
PLAYBOOKS = (
    {
        'name': 'AI UGC ad workflow',
        'path': '/guides/ai-ugc-ad-workflow/',
        'summary': 'Catalog UGC references to a finished 9:16 creator video.',
    },
    {
        'name': 'Static Meta ad workflow',
        'path': '/guides/static-meta-ad-workflow/',
        'summary': 'Catalog static ads to a launch-ready 4:5, 1:1, and 9:16 set.',
    },
    {
        'name': 'Lifecycle email workflow',
        'path': '/guides/ai-lifecycle-email-workflow/',
        'summary': 'Catalog lifecycle emails to sendable Klaviyo flows.',
    },
    {
        'name': 'AI landing page workflow',
        'path': '/guides/ai-landing-page-workflow/',
        'summary': 'Catalog landing pages to a deployed product page.',
    },
    {
        'name': 'AI video product ad workflow',
        'path': '/guides/ai-video-product-ad-workflow/',
        'summary': 'Catalog video ads to a finished product ad export.',
    },
    {
        'name': 'AI app onboarding workflow',
        'path': '/guides/ai-app-onboarding-paywall-workflow/',
        'summary': 'Catalog app flows to shippable onboarding and paywall screens.',
    },
)
ROOT = Path(__file__).resolve().parents[1]


def table_html(E):
    rows = []
    for item in PLAYBOOKS:
        rows.append(
            '<tr>'
            f'<td><a href="{E(item["path"])}">{E(item["name"])}</a></td>'
            f'<td>{E(item["summary"])}</td>'
            '</tr>'
        )
    return (
        '<div class="compare-wrap"><table class="compare-table">'
        '<caption class="sr-only">Published AI content workflows.</caption>'
        '<thead><tr><th scope="col">Playbook</th><th scope="col">What it makes</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def markdown():
    lines = [
        f'# {H1}',
        '',
        LEAD,
        '',
        '| Playbook | What it makes |',
        '| --- | --- |',
    ]
    for item in PLAYBOOKS:
        lines.append(f'| [{item["name"]}]({item["path"]}) | {item["summary"]} |')
    lines.append('')
    return '\n'.join(lines)


def publish(B):
    if '\u2014' in LEAD + META + ''.join(item['summary'] for item in PLAYBOOKS):
        raise SystemExit('workflows hub copy contains an em dash')
    crumb = [('Home', '/'), (TITLE, None)]
    entries = [(item['name'], B.SITE + item['path']) for item in PLAYBOOKS]
    listing = {
        '@type': 'ItemList',
        'name': 'Published AI content workflows',
        'numberOfItems': len(entries),
        'itemListElement': [
            {'@type': 'ListItem', 'position': index, 'name': name, 'url': url}
            for index, (name, url) in enumerate(entries, 1)
        ],
    }
    body = (
        f'<div class="page-width">{B.breadcrumbs(crumb)}</div>'
        f'<section class="text-hero page-width"><h1>{B.E(H1)}</h1>'
        f'<p class="tldr">{B.E(LEAD)}</p></section>'
        f'<div class="prose page-width">{table_html(B.E)}</div>'
    )
    B.write(
        PATH + 'index.html',
        B.layout(H1, META, body, PATH, [B.crumb_schema(crumb), listing], document_title=TITLE, markdown=True),
    )
    md = markdown()
    B.write('/workflows.md', md)
    document = {
        'url': B.SITE + PATH,
        'title': TITLE,
        'h1': H1,
        'description': META,
        'answer': LEAD,
        'markdown': md,
        'markdownUrl': B.SITE + '/workflows.md',
        'playbooks': [
            {'name': item['name'], 'url': B.SITE + item['path'], 'summary': item['summary']}
            for item in PLAYBOOKS
        ],
    }
    B.write('/workflows.json', json.dumps(document, indent=2, ensure_ascii=False) + '\n')
