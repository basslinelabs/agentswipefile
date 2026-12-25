"""Catalog-backed verdicts and Best-for jump lists for comparison guides."""
from __future__ import annotations

import html
import re

import table_cells

E = lambda x: html.escape(str(x), quote=True)

# Pages that compare catalog records in a table. How-to pages without a
# resource comparison stay off this list.
COMPARE_SLUGS = {
    '/guides/choose-ad-inspiration/': [
        'meta-ad-library', 'tiktok-creative-center-top-ads', 'the-artoo-swipe-file',
        'motion-creative-strategy-library', 'foreplay', 'swipekit',
    ],
    '/guides/ad-swipe-file/': [
        'the-artoo-swipe-file', 'sprites-ads-library', 'swipe-worthy',
        'motion-creative-strategy-library', 'meta-ad-library',
        'tiktok-creative-center-top-ads', 'billo-creative-insider',
        'foreplay', 'swipekit', 'gethookd', 'trendtrack',
    ],
    '/guides/design-inspiration-mcp/': [
        'inspicado', 'mobbin', 'inspo-mcp', 'a1-gallery', 'curated', 'details-so',
        'one-page-love', 'landingfolio', 'refero', 'savee', 'devault-design-md',
        'penpot', 'mcp-for-blender', 'mcp-reference-servers',
    ],
    '/guides/design-md/': [
        'getdesign-md', 'getdesign-ai', 'devault-design-md', 'inspo-mcp',
        'curated', 'katagami',
    ],
    '/guides/frontend-design-skill/': [
        'anthropic-skills', 'impeccable', 'ui-ux-pro-max', 'taste-skill',
        'ui-skills', 'curated', 'skills-sh', 'awesome-agent-skills',
    ],
    '/guides/claude-skills-for-marketing/': [
        'marketing-skills', 'anthropic-skills', 'curated', 'impeccable',
        'taste-skill', 'ui-ux-pro-max', 'email-love', 'before-click',
        'gethookd', 'hookest', 'video-shotcraft', 'remotion', 'hyperframes',
    ],
    '/guides/mobbin-alternatives/': [
        'inspicado', 'mobbin', 'refero', 'ui-sources', 'nicelydone',
        'page-flows', 'appshots', 'pttrns', 'appllama',
    ],
    '/guides/what-is-a-swipe-file/': [
        'meta-ad-library', 'the-artoo-swipe-file', 'foreplay', 'swipekit',
        'gethookd', 'adspy',
    ],
    '/guides/facebook-ad-examples/': [
        'meta-ad-library', 'provenhits', 'adspy', 'gethookd', 'foreplay',
    ],
    '/guides/mobbin-mcp/': [
        'inspicado', 'refero', 'ui-sources', 'nicelydone', 'appllama',
    ],
    '/guides/claude-design/': None,
    '/guides/stitch-cli-design-skills/': None,
    '/guides/agent-skills-directory/': None,
    '/guides/sms-marketing-examples/': None,
    '/guides/do-agent-skills-help/': None,
    '/guides/21st-dev-mcp/': [
        'inspicado', 'mobbin', 'refero', 'curated', 'inspo-mcp',
    ],
    '/compare/remotion-vs-hyperframes/': ['remotion', 'hyperframes'],
    '/compare/impeccable-vs-ui-ux-pro-max/': ['impeccable', 'ui-ux-pro-max'],
}

# Job labels taken from catalog bestFor text. The phrase must appear in that field.
JOB_LABELS = (
    ('web-app', 'Best for web apps'),
    ('web app', 'Best for web apps'),
    ('recorded', 'Best for recorded flows'),
    ('journey', 'Best for recorded flows'),
    ('paywall', 'Best for paywalls'),
    ('onboarding', 'Best for onboarding'),
    ('email', 'Best for email'),
    ('landing', 'Best for landing pages'),
    ('product video', 'Best for product video'),
    ('skill', 'Best for agent skills'),
    ('mcp', 'Best for MCP'),
    ('flow', 'Best for flows'),
    ('screen', 'Best for screens'),
    ('ad', 'Best for ads'),
)


def slugs_for(path):
    listed = COMPARE_SLUGS.get(path)
    if listed:
        return listed
    if path == '/guides/claude-design/':
        from claude_design_guide import SLUGS
        return list(SLUGS)
    if path == '/guides/stitch-cli-design-skills/':
        from stitch_cli_guide import SLUGS
        return list(SLUGS)
    if path == '/guides/agent-skills-directory/':
        from agent_skills_directory import SLUGS
        return list(SLUGS)
    if path == '/guides/sms-marketing-examples/':
        from sms_marketing_examples import PICKS
        return list(PICKS)
    if path == '/guides/do-agent-skills-help/':
        from do_agent_skills_help_guide import SLUGS
        return list(SLUGS)
    return []


def _record(slug, catalog):
    record = catalog.get(slug)
    if not record:
        raise SystemExit(f'verdict references unknown slug {slug}')
    return record


def _mcp_documented(record):
    fact = ((record.get('workflow') or {}).get('capabilities') or {}).get('mcp') or {}
    return fact.get('status') == 'documented'


def _skill_documented(record):
    fact = ((record.get('workflow') or {}).get('capabilities') or {}).get('skills') or {}
    return fact.get('status') == 'documented'


def _reason(record):
    bits = []
    free = table_cells.free_access_label(record)
    if free == 'Yes':
        bits.append('free access')
    elif free == 'Limited':
        bits.append('a limited free preview')
    elif free == 'Trial':
        bits.append('a free trial')
    if _mcp_documented(record):
        mcp = ((record.get('workflow') or {}).get('capabilities') or {}).get('mcp') or {}
        if mcp.get('freeAccess') is True:
            bits.append('a free MCP')
        elif mcp.get('freeAccess') is False:
            bits.append('MCP on a paid plan')
        else:
            bits.append('a documented MCP')
    elif _skill_documented(record):
        bits.append('a documented agent skill')
    jobs = table_cells.best_for_lines(record)
    if jobs and len(bits) < 2:
        bits.append(jobs[0][0].lower() + jobs[0][1:])
    if not bits:
        bits.append(record.get('kind') or 'its catalog job')
    if len(bits) == 1:
        return bits[0]
    return f'{bits[0]} and {bits[1]}'


def _email_gated(record):
    pricing = ((record.get('workflow') or {}).get('pricing') or {})
    blob = ' '.join([
        record.get('editorialNote') or '',
        record.get('caveat') or '',
        pricing.get('summary') or '',
    ])
    return bool(
        re.search(r'\bemail\b', blob, re.I)
        and re.search(r'\b(?:opt-in|opts in|agreement|agree|messages|gated)\b', blob, re.I)
    )


def _does_not_fit(record):
    mcp = ((record.get('workflow') or {}).get('capabilities') or {}).get('mcp') or {}
    if mcp.get('status') == 'documented' and mcp.get('freeAccess') is False:
        return f'{record["name"]} is a weaker fit when you need MCP on a free plan.'
    free = table_cells.free_access_label(record)
    prices = table_cells.price_lines(record)
    if not free and prices:
        return f'{record["name"]} is a weaker fit when you need a free library.'
    if free == 'Limited':
        return f'{record["name"]} is a weaker fit when you need the full library for free.'
    return ''


def jump_items(slugs, catalog):
    """Best-for labels backed by catalog fields, unique per resource."""
    items = []
    used = set()
    used_labels = set()

    def add(label, slug):
        if slug in used or not label or label in used_labels:
            return
        used.add(slug)
        used_labels.add(label)
        items.append((label, slug, _record(slug, catalog)['name']))

    for slug in slugs:
        record = _record(slug, catalog)
        if table_cells.free_access_label(record) == 'Yes' and not _email_gated(record):
            add('Best free', slug)
            break
    for slug in slugs:
        record = _record(slug, catalog)
        mcp = ((record.get('workflow') or {}).get('capabilities') or {}).get('mcp') or {}
        if mcp.get('status') == 'documented' and mcp.get('freeAccess') is True:
            add('Best free MCP', slug)
            break
    pending = []
    for slug in slugs:
        if slug in used:
            continue
        record = _record(slug, catalog)
        blob = ' '.join(table_cells.best_for_lines(record)).lower()
        for needle, label in JOB_LABELS:
            if re.search(rf'\b{re.escape(needle)}', blob):
                pending.append((label, slug))
                break
    priority = [
        'Best for web apps',
        'Best for recorded flows',
        'Best for paywalls',
        'Best for onboarding',
        'Best for email',
        'Best for landing pages',
        'Best for product video',
        'Best for agent skills',
        'Best for MCP',
        'Best for flows',
        'Best for screens',
        'Best for ads',
    ]
    pending.sort(key=lambda item: priority.index(item[0]) if item[0] in priority else 99)
    for label, slug in pending:
        add(label, slug)
        if len(items) >= 5:
            break
    if len(items) < 3:
        for slug in slugs:
            if slug in used:
                continue
            jobs = table_cells.best_for_lines(_record(slug, catalog))
            if jobs:
                add(f'Best for {jobs[0][0].lower() + jobs[0][1:]}', slug)
            if len(items) >= 4:
                break
    return items[:5]


def verdict_sentences(slugs, catalog):
    if not slugs:
        return ''
    top = _record(slugs[0], catalog)
    runners = []
    for label, slug, name in jump_items(slugs, catalog):
        if slug == top['slug']:
            continue
        runners.append(f'{name} ({label[0].lower() + label[1:]})')
        if len(runners) == 2:
            break
    if not runners:
        for slug in slugs[1:3]:
            record = _record(slug, catalog)
            jobs = table_cells.best_for_lines(record)
            job = jobs[0] if jobs else record.get('kind') or 'another catalog job'
            runners.append(f'{record["name"]} for {job[0].lower() + job[1:]}')
    first = f'{top["name"]} is the top pick for {_reason(top)}.'
    unfit = _does_not_fit(top)
    if runners and unfit:
        second = f'{runners[0]} is a runner-up, and {unfit[0].lower() + unfit[1:]}'
    elif runners:
        if len(runners) == 1:
            second = f'{runners[0]} is the runner-up.'
        else:
            second = f'{runners[0]} and {runners[1]} are the runners-up.'
    elif unfit:
        second = unfit
    elif len(slugs) > 1:
        other = _record(slugs[1], catalog)
        jobs = table_cells.best_for_lines(other)
        job = jobs[0][0].lower() + jobs[0][1:] if jobs else (other.get('kind') or 'another catalog job')
        second = f'Open {other["name"]} when the job is {job}.'
    else:
        second = f'{top["name"]} matches the first catalog job on this page.'
    # Keep each sentence at 20 words or fewer when possible; never invent scores.
    return f'{first} {second}'


TWENTYFIRST_VERDICT = (
    'Use 21st MCP when an agent should search Inspiration, keep Taste, and draw on a canvas. '
    'Pick Inspicado when the job is a free MCP for app screens, flows, websites, and ads.'
)

AD_SWIPE_VERDICT = (
    'Meta Ad Library is free to browse without an email. '
    'The Artoo Swipe File asks for an email and vendor opt-in.'
)


def verdict_html(path, catalog):
    if path == '/guides/21st-dev-mcp/':
        return f'<p class="guide-verdict">{E(TWENTYFIRST_VERDICT)}</p>'
    if path == '/guides/ad-swipe-file/':
        return f'<p class="guide-verdict">{E(AD_SWIPE_VERDICT)}</p>'
    slugs = slugs_for(path)
    if not slugs:
        return ''
    text = verdict_sentences(slugs, catalog)
    if not text:
        return ''
    return f'<p class="guide-verdict">{E(text)}</p>'


def verdict_md(path, catalog):
    if path == '/guides/21st-dev-mcp/':
        return f'{TWENTYFIRST_VERDICT}\n\n'
    if path == '/guides/ad-swipe-file/':
        return f'{AD_SWIPE_VERDICT}\n\n'
    slugs = slugs_for(path)
    if not slugs:
        return ''
    text = verdict_sentences(slugs, catalog)
    return f'{text}\n\n' if text else ''


def jump_html(path, catalog):
    slugs = slugs_for(path)
    items = jump_items(slugs, catalog)
    if not items:
        return ''
    links = ''.join(
        f'<li><a href="#row-{E(slug)}">{E(label)}: {E(name)}</a></li>'
        for label, slug, name in items
    )
    return (
        '<nav class="best-for-jump" aria-label="Best for">'
        '<p class="best-for-jump-label">Best for</p>'
        f'<ul>{links}</ul></nav>'
    )


def jump_md(path, catalog):
    slugs = slugs_for(path)
    items = jump_items(slugs, catalog)
    if not items:
        return ''
    lines = ['## Best for', '']
    for label, slug, name in items:
        lines.append(f'- {label}: {name} (#row-{slug})')
    lines.append('')
    return '\n'.join(lines)


def insert_jump_list(body, path, catalog):
    block = jump_html(path, catalog)
    if not block or 'best-for-jump' in body:
        return body
    marker = '<div class="compare-wrap">'
    if marker not in body:
        return body
    return body.replace(marker, block + marker, 1)


def ensure_row_ids(html_text):
    """Give resource comparison rows a #row-<slug> anchor."""
    def repl(match):
        row = match.group(0)
        if 'id="row-' in row:
            return row
        href = re.search(r'href="/resources/([a-z0-9-]+)/"', row)
        if not href:
            return row
        return row.replace('<tr>', f'<tr id="row-{href.group(1)}">', 1).replace(
            '<tr ', f'<tr id="row-{href.group(1)}" ', 1
        )
    return re.sub(r'<tr\b[^>]*>[\s\S]*?</tr>', repl, html_text)


def choose_link_html():
    return (
        '<p class="choose-link"><a href="/about/#how-we-choose">'
        'How we choose and verify</a></p>'
    )


def choose_link_md():
    return 'How we choose and verify: /about/#how-we-choose\n'
