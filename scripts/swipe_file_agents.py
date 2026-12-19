"""Guide: what a swipe file for an AI agent is, and which catalog records fit each job."""
import json
from pathlib import Path

import landing_pages as L

PATH = '/guides/swipe-file-for-ai-agents/'
SKILL_URL = 'https://github.com/basslinelabs/agentswipefile-skill'
JOBS = (
    'Browse creative references',
    'Save and organize references',
    'Research competitors and creative patterns',
    'Give an agent reusable context',
    'Create or adapt creative work',
)
# The landing-page check rejects this name on guide HTML.
SKIP = {'bassline'}
PER_JOB = 3


def documented_mcp(record):
    fact = (record.get('workflow') or {}).get('capabilities', {}).get('mcp') or {}
    return fact.get('status') == 'documented'


def rows_for(resources):
    """Featured records first, then other records with a documented MCP. Catalog order."""
    chosen = []
    for job in JOBS:
        matched = [
            record for record in resources
            if record.get('slug') not in SKIP
            and (record.get('workflow') or {}).get('primaryJob') == job
            and record.get('status') != 'unavailable'
        ]
        featured = sorted((record for record in matched if record.get('featured')), key=lambda record: record['name'].casefold())
        rest = sorted(
            (record for record in matched if record not in featured and documented_mcp(record)),
            key=lambda record: record['name'].casefold(),
        )
        picked = (featured + rest)[:PER_JOB]
        if picked:
            chosen.append((job, picked))
    return chosen


def icon_table(B, resources):
    body = []
    for job, records in rows_for(resources):
        body.append(f'<tr class="job-band"><th colspan="4" scope="colgroup">{L.E(job)}</th></tr>')
        for record in records:
            slug = record['slug']
            mcp = 'MCP' if documented_mcp(record) else ''
            body.append(
                '<tr>'
                f'<td><span class="name-cell">{B.vendor_icon(record)}'
                f'<a href="/resources/{slug}/">{L.E(record["name"])}</a></span></td>'
                f'<td>{L.E(record["kind"])}</td>'
                f'<td>{L.E(record.get("pricing") or "")}</td>'
                f'<td>{mcp}</td>'
                '</tr>'
            )
    head = (
        '<th scope="col">Resource</th><th scope="col">What it covers</th>'
        '<th scope="col">Price</th><th scope="col">MCP</th>'
    )
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        '<caption class="sr-only">Featured records first, then records with a documented MCP.</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
    )


def table_markdown(resources):
    lines = [
        '| Resource | What it covers | Price | MCP |',
        '| --- | --- | --- | --- |',
    ]
    for job, records in rows_for(resources):
        lines.append(f'| {job} | | | |')
        for record in records:
            price = (record.get('pricing') or '').replace('|', '/')
            mcp = 'MCP' if documented_mcp(record) else ''
            lines.append(
                f'| {record["name"]} | {record["kind"].replace("|", "/")} | {price} | {mcp} |'
            )
    return '\n'.join(lines)


def listed_slugs():
    records = json.loads((Path(__file__).resolve().parents[1] / 'data' / 'resources.json').read_text())
    return [record['slug'] for _job, group in rows_for(records) for record in group]


def build(B):
    resources = list(B.RES)
    intro = f'''<section><h2>Four ways an agent reads this catalog</h2>
<p>The <a href="{B.SITE}/mcp">MCP server</a> is read-only. It searches the catalog that was bundled when the site was built.</p>
<p>The <a href="/skill/">skill</a> matches a task to catalog records on your machine. It does not require the MCP server.</p>
<p>Each resource page has a <a href="/resources/inspicado.md">Markdown twin</a> and a <a href="/resources/inspicado.json">JSON twin</a>. <a href="/catalog.json">catalog.json</a> is the full record set.</p></section>
<section class="compare-section"><h2>Featured records by job</h2>
<p>Featured records come first. The other rows have a documented MCP.</p>
{icon_table(B, resources)}</section>'''
    faqs = [
        (
            'What is a swipe file for AI agents?',
            'A swipe file for AI agents is a set of references an agent can open. You keep the next piece in your own words.',
        ),
        (
            'How does an agent open a library here?',
            'Use the MCP server, the skill, a Markdown twin, or a JSON twin. The resource page names the vendor access the record documents.',
        ),
    ]
    entries = []
    for _job, records in rows_for(resources):
        for record in records:
            entries.append((record['name'], B.SITE + f'/resources/{record["slug"]}/'))
    markdown = '\n\n'.join([
        '## Four ways an agent reads this catalog',
        'The MCP server at /mcp is read-only. It searches the catalog bundled at build time.',
        f'The skill is {SKILL_URL}. It matches a task to catalog records on your machine.',
        'Each resource page has a Markdown twin and a JSON twin. catalog.json is the full record set.',
        '## Featured records by job',
        'Featured records come first. The other rows have a documented MCP.',
        table_markdown(resources),
        '## FAQ',
        L.faq_markdown(faqs),
    ]) + '\n'
    return intro, [L.item_list('Catalog records by job', entries), L.faq_schema(faqs)], markdown, L.faq_html(faqs)


PAGE = {
    'path': PATH,
    'nav': 'Swipe file for agents',
    'title': 'Swipe file for AI agents',
    'h1': 'Swipe file for AI agents',
    'meta': 'A swipe file for AI agents is a set of references an agent can read through MCP, a skill, Markdown, or JSON.',
    'answer': 'A swipe file for AI agents is a set of references an agent can read. Use MCP, the skill, Markdown, or JSON, then pick a featured record for the job.',
    'phrase': 'swipe file for ai agents',
    'related': [
        ('/guides/what-is-a-swipe-file/', 'What is a swipe file'),
        ('/for-agents/', 'For agents'),
        ('/skill/', 'The directory skill'),
        ('/agents/', 'Agent catalog'),
    ],
    'build': build,
    'deck': 'How an agent reads the catalog, and featured records by job.',
    'json': True,
}
