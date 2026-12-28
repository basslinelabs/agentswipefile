"""Review-style copy for resource pages, built only from catalog fields."""
from __future__ import annotations

import html
import re

import table_cells

E = lambda x: html.escape(str(x), quote=True)

CATEGORY_GUIDE = {
    'ads': ('/guides/ad-swipe-file/', 'ad swipe file guide'),
    'ugc': ('/guides/ugc-reference-to-brief/', 'UGC brief guide'),
    'emails': ('/guides/email-inspiration-by-campaign/', 'email inspiration guide'),
    'sms': ('/guides/sms-marketing-examples/', 'SMS marketing examples guide'),
    'websites': ('/guides/design-inspiration-mcp/', 'design inspiration MCP guide'),
    'apps': ('/guides/mobbin-alternatives/', 'Mobbin alternatives guide'),
    'presentations': ('/libraries/presentations/', 'presentations library'),
    'design': ('/guides/frontend-design-skill/', 'frontend design skill guide'),
}

COLLECTION_GUIDE = {
    'product-ui': ('/guides/mobbin-alternatives/', 'Mobbin alternatives guide'),
    'agent-skills': ('/guides/agent-skills-directory/', 'agent skills directory'),
    'design-systems': ('/guides/design-md/', 'DESIGN.md guide'),
    'design-context': ('/guides/design-md/', 'DESIGN.md guide'),
    'motion-interactions': ('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames comparison'),
}


def _caps(record):
    return (record.get('workflow') or {}).get('capabilities') or {}


def _documented(record, key):
    return (_caps(record).get(key) or {}).get('status') == 'documented'


def _pricing_blob(record):
    pricing = (record.get('workflow') or {}).get('pricing') or {}
    parts = [pricing.get('summary') or '', record.get('pricing') or '']
    for plan in pricing.get('plans') or []:
        parts.extend([plan.get('name') or '', plan.get('price') or '', plan.get('billing') or '', plan.get('limits') or ''])
        parts.extend(plan.get('included') or [])
    return ' '.join(parts)


def _free_plan_mentioned(record):
    blob = re.sub(
        r'\b(?:no|not a|without a)\s+free plan\b',
        ' ',
        _pricing_blob(record),
        flags=re.I,
    )
    return bool(re.search(r'\bfree plan\b', blob, re.I))


def _plain_join(items):
    items = [item for item in items if item]
    if not items:
        return ''
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f'{items[0]} and {items[1]}'
    return f'{", ".join(items[:-1])}, and {items[-1]}'


def why_use(record):
    name = record['name']
    kind = (record.get('kind') or 'catalog resource').strip()
    jobs = table_cells.best_for_lines(record)
    job = jobs[0] if jobs else kind
    article = 'an' if kind[:1].lower() in 'aeiou' and not kind[:2].isupper() else 'a'
    return f'{name} is {article} {kind} for {job[0].lower() + job[1:]}.'


def pros(record):
    items = []
    free = table_cells.free_access_label(record)
    name = record['name']
    if free == 'Yes':
        items.append(f'{name} lists free access.')
    elif _free_plan_mentioned(record):
        items.append(f'{name} lists a free plan.')
    elif free == 'Limited':
        items.append(f'{name} lists a limited free preview.')
    elif free == 'Trial':
        items.append(f'{name} lists a free trial.')
    if _documented(record, 'mcp'):
        mcp = _caps(record).get('mcp') or {}
        if mcp.get('freeAccess') is True:
            items.append(f'{name} documents an MCP with free access.')
        else:
            items.append(f'{name} documents an MCP.')
    if _documented(record, 'skills'):
        items.append(f'{name} documents an agent skill.')
    clients = table_cells.client_names(record)
    if clients:
        items.append(f'{name} names {_plain_join(clients[:3])} as clients.')
    jobs = table_cells.best_for_lines(record)
    if jobs:
        items.append(f'{name} is used for {jobs[0][0].lower() + jobs[0][1:]}.')
    # Unique, short bullets. Keep at most four.
    seen = []
    for item in items:
        if item not in seen:
            seen.append(item)
        if len(seen) == 4:
            break
    return seen


def cons(record):
    items = []
    name = record['name']
    free = table_cells.free_access_label(record)
    prices = table_cells.price_lines(record)
    mcp = _caps(record).get('mcp') or {}
    if free == 'Limited':
        items.append(f'{name} free access is a limited preview.')
    elif not free and prices and not _free_plan_mentioned(record):
        items.append(f'{name} lists paid plans and no free library.')
    if _free_plan_mentioned(record) and re.search(r'free plan does not include MCP', _pricing_blob(record), re.I):
        items.append(f'{name} MCP is not on the free plan.')
    if mcp.get('status') == 'documented' and mcp.get('freeAccess') is False:
        items.append(f'{name} MCP needs a paid plan.')
    elif mcp.get('status') != 'documented':
        items.append(f'{name} does not document an MCP.')
    caveat = (record.get('caveat') or '').strip()
    if caveat and caveat not in items:
        items.append(caveat)
    return items[:3]


def matching_guide(record):
    for key in record.get('collections') or []:
        if key in COLLECTION_GUIDE:
            return COLLECTION_GUIDE[key]
    for key in record.get('categories') or []:
        if key in CATEGORY_GUIDE:
            return CATEGORY_GUIDE[key]
    return ('/guides/', 'guides')


def faq_pairs(record, related):
    name = record['name']
    pairs = []
    free = table_cells.free_access_label(record)
    prices = table_cells.price_lines(record)
    pricing = (record.get('workflow') or {}).get('pricing') or {}
    has_price = bool(free or prices or pricing.get('freeAccess') is False or (record.get('pricing') or '').strip() or _free_plan_mentioned(record))
    if has_price:
        question = f'Is {name} free?'
        if free == 'Yes' or _free_plan_mentioned(record):
            extra = f' {name} MCP is not on the free plan.' if re.search(r'free plan does not include MCP', _pricing_blob(record), re.I) else ''
            answer = f'Yes. {name} has a free plan.{extra}'
        elif free == 'Limited':
            answer = f'{name} has a limited free preview. Full {name} access is on the paid plans listed for this record.'
        elif free == 'Trial':
            answer = f'{name} has a free trial. Paid plans are listed after the trial.'
        elif prices:
            answer = f'No. {name} is listed with paid plans: {table_cells.price_md(record)}.'
        else:
            answer = f'No free library is listed for {name} on the catalog record.'
        pairs.append((question, answer, answer))

    mcp = _documented(record, 'mcp')
    skill = _documented(record, 'skills')
    question = f'Does {name} have an MCP or agent skill?'
    if mcp and skill:
        answer = f'Yes. {name} documents an MCP and an agent skill.'
    elif mcp:
        mcp_fact = _caps(record).get('mcp') or {}
        extra = ' MCP needs a paid plan.' if mcp_fact.get('freeAccess') is False else ''
        answer = f'Yes. {name} documents an MCP.{extra}'
    elif skill:
        answer = f'Yes. {name} documents an agent skill. The {name} catalog record does not document an MCP.'
    else:
        answer = f'No. The {name} catalog record does not document an MCP or an agent skill.'
    pairs.append((question, answer, answer))

    jobs = table_cells.best_for_lines(record)
    question = f'What is {name} best for?'
    if jobs:
        answer = f'{name} is best for {_plain_join(jobs)}.'
    else:
        answer = f'{name} is a {(record.get("kind") or "catalog resource")}.'
    pairs.append((question, answer, answer))

    href, label = matching_guide(record)
    related = [item for item in related if item.get('slug') != record['slug']][:3]
    question = f'What are the best {name} alternatives?'
    if related:
        names = []
        html_bits = []
        for item in related:
            names.append(item['name'])
            html_bits.append(f'<a href="/resources/{E(item["slug"])}/">{E(item["name"])}</a>')
        answer_html = (
            f'{_plain_join(html_bits)} sit near {E(name)} in the catalog. '
            f'Compare more {E(name)} options on the <a href="{E(href)}">{E(label)}</a>.'
        )
        answer_plain = (
            f'{_plain_join(names)} sit near {name} in the catalog. '
            f'Compare more {name} options on the {label}.'
        )
    else:
        answer_html = f'Compare {E(name)} with nearby catalog options on the <a href="{E(href)}">{E(label)}</a>.'
        answer_plain = f'Compare {name} with nearby catalog options on the {label}.'
    pairs.append((question, answer_html, answer_plain))
    return pairs[:4]


def review_html(record, related):
    why = why_use(record)
    pro_items = pros(record)
    con_items = cons(record)
    blocks = [
        '<section class="r-review page-width">',
        '<h2>Why use it</h2>',
        f'<p>{E(why)}</p>',
    ]
    if pro_items:
        blocks.append('<h2>Pros</h2><ul class="r-pros">' + ''.join(f'<li>{E(item)}</li>' for item in pro_items) + '</ul>')
    if con_items:
        blocks.append('<h2>Cons</h2><ul class="r-cons">' + ''.join(f'<li>{E(item)}</li>' for item in con_items) + '</ul>')
    blocks.append('</section>')
    faqs = faq_pairs(record, related)
    faq_html = ['<section class="r-faq page-width">']
    for question, answer_html, _plain in faqs:
        faq_html.append(f'<h2>{E(question)}</h2><p>{answer_html}</p>')
    faq_html.append('</section>')
    return ''.join(blocks) + ''.join(faq_html), faqs


def review_md(record, related):
    lines = [table_cells.fact_strip_md(record), '## Why use it', '', why_use(record), '']
    pro_items = pros(record)
    if pro_items:
        lines += ['## Pros', ''] + [f'- {item}' for item in pro_items] + ['']
    con_items = cons(record)
    if con_items:
        lines += ['## Cons', ''] + [f'- {item}' for item in con_items] + ['']
    for question, _html, plain in faq_pairs(record, related):
        lines += [f'## {question}', '', plain, '']
    return '\n'.join(lines)


def faq_schema(faqs):
    return {
        '@type': 'FAQPage',
        'mainEntity': [
            {
                '@type': 'Question',
                'name': question,
                'acceptedAnswer': {'@type': 'Answer', 'text': plain},
            }
            for question, _html, plain in faqs
        ],
    }


def word_count(text):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.-]*", text))
