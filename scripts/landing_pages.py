"""Editorial guide and comparison pages. Facts are filled from the catalog at build time."""
from pathlib import Path
from datetime import date
import html
import re
import json
from display import public_text, mark
import table_cells

ROOT = Path(__file__).resolve().parents[1]
CHECKED = '2026-10-27'
E = lambda x: html.escape(str(x), quote=True)
STAR = re.compile(r'\bstars?\b|GitHub reported', re.I)
SKIP_LIMITS = {
    'Public vendor documentation reviewed; no authenticated integration test.',
    'A screenshot is a preview of the source page, not proof of access to its private library.',
    'A source preview does not establish access to a private library.',
    'Public source review only. No signup, purchase, integration execution or vendor account functionality tested.',
}
DEFERRED = [
    'Revideo', 'Motion Canvas', 'adswipefile.com', 'Atria', 'designtaste', 'inspoai',
    'Banani', 'Screenlane', 'designmd.co', 'designmd.sh', 'md-design.io', 'vawe',
    'snapcn', 'oxframe', 'videoflow', 'wireflow', 'Bassline', 'DataForSEO', 'CPC',
]
GUIDE_LINKS = {
    'ads': [
        ('/guides/ad-swipe-file/', 'Compare ad swipe files'),
        ('/guides/what-is-a-swipe-file/', 'What is a swipe file'),
        ('/guides/facebook-ad-examples/', 'Facebook ad examples'),
        ('/guides/creative-brief-template/', 'Creative brief template for ads'),
        ('/guides/higgsfield-mcp/', 'Higgsfield MCP setup and credits'),
    ],
    'ugc': [
        ('/guides/ad-swipe-file/', 'Compare ad swipe files'),
        ('/guides/creative-brief-template/', 'Creative brief template for ads'),
        ('/guides/ai-ugc-ad-workflow/', 'AI UGC ad workflow'),
    ],
    'websites': [('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers')],
    'apps': [('/guides/mobbin-mcp/', 'Set up the Mobbin MCP'), ('/guides/mobbin-alternatives/', 'Mobbin alternatives for screens and flows'), ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers'), ('/guides/ai-app-onboarding-paywall-workflow/', 'AI app onboarding workflow')],
    'context': [('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/design-md/', 'DESIGN.md')],
    'agent-skills': [('/guides/agent-skills-directory/', 'Agent skills directory'), ('/guides/skills-sh-malware/', 'skills.sh malware'), ('/guides/do-agent-skills-help/', 'Do agent skills help'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison'), ('/guides/claude-design/', 'Claude Design'), ('/guides/stitch-cli-design-skills/', 'Stitch CLI')],
    'design-context': [('/guides/design-md/', 'DESIGN.md'), ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers'), ('/guides/claude-design/', 'Claude Design'), ('/guides/stitch-cli-design-skills/', 'Stitch CLI')],
    'motion-interactions': [('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames')],
    'repos': [('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames')],
    'product-ui': [('/guides/mobbin-mcp/', 'Set up the Mobbin MCP'), ('/guides/mobbin-alternatives/', 'Mobbin alternatives for screens and flows'), ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers')],
    'design-systems': [('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison'), ('/guides/design-md/', 'DESIGN.md'), ('/guides/claude-design/', 'Claude Design'), ('/guides/stitch-cli-design-skills/', 'Stitch CLI')],
    'landing-pages': [('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers')],
    'website-sections': [('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers')],
}
LLMS = ''
COMPARISONS = []
BY_PATH = {}
PICKS = {}

def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.-]*", text)

def answer_ok(path, answer):
    parts = [part for part in re.split(r'(?<=[.!?])\s+', answer.strip()) if part.strip()]
    if not 1 <= len(parts) <= 2:
        raise SystemExit(f'{path} direct answer needs 1–2 sentences, got {len(parts)}: {answer}')
    count = len(words(answer))
    if count > 45:
        raise SystemExit(f'{path} direct answer is {count} words')

def clean(text):
    text = public_text(text)
    text = re.sub(r'GitHub stars\s+\d[\d,]*;?\s*', '', text)
    text = re.sub(r'\(\s*\d[\d,]*\s+stars[^)]*\)', '', text, flags=re.I)
    text = re.sub(r',?\s*has\s+\d[\d,]*\s+stars', '', text, flags=re.I)
    text = re.sub(r'GitHub reported\s+\d[\d,]*\s+stars[^.]*\.?', '', text, flags=re.I)
    text = re.sub(r'\s{2,}', ' ', text)
    text = re.sub(r'\(\s*;\s*', '(', text)
    text = re.sub(r';\s*\)', ')', text)
    text = re.sub(r'\(\s*\)', '', text)
    return text.strip()

def tracked(url, content):
    from enrich_catalog import tracked as tag
    return tag(url, content, 'guide')

def load():
    return {r['slug']: r for r in json.loads((ROOT / 'data/resources.json').read_text())}

RES = None

def resource(slug):
    if slug not in RES:
        raise SystemExit(f'Landing page references unknown catalog slug: {slug}')
    return RES[slug]

def cap_phrase(slug, key):
    fact = resource(slug)['workflow']['capabilities'].get(key)
    if not fact or fact.get('status') in (None, 'not_established'):
        return 'Not established'
    access = {True: 'free access documented', False: 'free access not included', None: 'free-access scope not established'}[fact.get('freeAccess')]
    return f"{fact['status'].replace('_', ' ')}; {access}"

def clients(slug):
    names = [p['platform'] for p in resource(slug)['workflow']['platforms'] if p.get('status') == 'documented' and p.get('scope') == 'resource']
    return ', '.join(names) if names else 'Not established'

def display(slug):
    shown = resource(slug)['workflow']['pricing'].get('display') or {}
    parts = [shown.get('headline'), shown.get('detail')]
    return ' '.join(p for p in parts if p) or resource(slug)['workflow']['pricing']['summary']

def field(slug, name):
    r = resource(slug)
    pricing = r['workflow']['pricing']
    if name == 'name': return r['name']
    if name == 'summary':
        text = clean(pricing['summary'])
        if text.startswith(PRICE_BOILER_PREFIX):
            return ''
        return text
    if name == 'checked': return r['checkedAt']
    if name == 'clients': return clients(slug)
    if name == 'count': return str(len([p for p in r['workflow']['platforms'] if p.get('status') == 'documented' and p.get('scope') == 'resource']))
    if name == 'description': return clean(r['description'])
    if name == 'kind': return r['kind']
    if name == 'display': return clean(display(slug))
    if name == 'note': return clean(r['editorialNote'])
    if name == 'scope': return pricing.get('scope') or 'not established'
    if name in ('mcp', 'skills', 'api', 'markdown'): return cap_phrase(slug, name)
    raise SystemExit(f'Unknown fact {slug}.{name}')

def fill(text):
    def repl(match):
        slug, name = match.group(1), match.group(2)
        if name == 'link':
            r = resource(slug)
            return f'<a href="/resources/{slug}/">{E(r["name"])}</a>'
        return E(field(slug, name))
    return re.sub(r'\{\{([a-z0-9-]+)\.([a-z_]+)\}\}', repl, text)

def external(page, url, label):
    return f'<a href="{E(tracked(url, page))}" target="_blank" rel="noopener">{E(label)}</a>'

def plain(value):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', value))).strip()

def table_cell_text(value):
    """Markdown table cell text. Stacked HTML lists become compact middots."""
    items = re.findall(r'<li[^>]*>([\s\S]*?)</li>', value)
    if items:
        return ' · '.join(plain(item) for item in items if plain(item))
    return plain(value)

def html_to_markdown(fragment):
    """Markdown from a slice of page HTML. Same words, tags removed."""
    blocks = []

    def take_pre(match):
        body = html.unescape(re.sub(r'<[^>]+>', '', match.group(1))).strip('\n')
        blocks.append(body)
        return f'\n\n@@PRE{len(blocks) - 1}@@\n\n'

    def take_fig(match):
        block = match.group(0)
        parts = []
        alt = re.search(r'\balt="([^"]*)"', block)
        cap = re.search(r'<figcaption>([\s\S]*?)</figcaption>', block)
        if alt:
            parts.append(html.unescape(alt.group(1)))
        if cap:
            parts.append(plain(cap.group(1)))
        return '\n\n' + '\n\n'.join(parts) + '\n\n'

    def take_table(match):
        rows = []
        for tr in re.findall(r'<tr[^>]*>([\s\S]*?)</tr>', match.group(0)):
            cells = [table_cell_text(cell).replace('|', '/') for cell in re.findall(r'<t[hd][^>]*>([\s\S]*?)</t[hd]>', tr)]
            if cells:
                rows.append(cells)
        if not rows:
            return '\n\n'
        width = max(len(row) for row in rows)
        rows = [row + [''] * (width - len(row)) for row in rows]
        lines = ['| ' + ' | '.join(rows[0]) + ' |', '| ' + ' | '.join('---' for _ in rows[0]) + ' |']
        for row in rows[1:]:
            lines.append('| ' + ' | '.join(row) + ' |')
        return '\n\n' + '\n'.join(lines) + '\n\n'

    text = re.sub(r'<pre[^>]*>([\s\S]*?)</pre>', take_pre, fragment)
    text = re.sub(r'<figure[\s\S]*?</figure>', take_fig, text)
    text = re.sub(r'<table[\s\S]*?</table>', take_table, text)
    text = re.sub(r'<h2[^>]*>([\s\S]*?)</h2>', lambda match: '\n\n## ' + plain(match.group(1)) + '\n\n', text)
    text = re.sub(r'<h3[^>]*>([\s\S]*?)</h3>', lambda match: '\n\n### ' + plain(match.group(1)) + '\n\n', text)
    text = re.sub(
        r'<a\b[^>]*href="([^"]*)"[^>]*>([\s\S]*?)</a>',
        lambda match: plain(match.group(2)) + ' (' + html.unescape(match.group(1)) + ')',
        text,
    )
    text = re.sub(r'<p[^>]*>([\s\S]*?)</p>', lambda match: plain(match.group(1)) + '\n\n', text)
    text = re.sub(r'<li[^>]*>([\s\S]*?)</li>', lambda match: '- ' + plain(match.group(1)) + '\n', text)
    text = html.unescape(re.sub(r'<[^>]+>', '', text))
    text = re.sub(r'\n{3,}', '\n\n', text).strip()
    text = re.sub(r'@@PRE(\d+)@@', lambda match: '```\n' + blocks[int(match.group(1))] + '\n```', text)
    return text

def saves_own(slug):
    r = resource(slug)
    text = ' '.join([r['description'], r['editorialNote'], *r['bestFor']]).lower()
    return bool(re.search(r'\bsav(?:e|ing)\b|\borganiz', text))

def plans(slug):
    rows = []
    for plan in resource(slug)['workflow']['pricing']['plans']:
        price = clean(plan['price'])
        billing = clean(re.sub(r'/mo\b', '/month', plan['billing']))
        bits = '. '.join(part for part in (price, billing) if part)
        rows.append(f"{plan['name']}: {bits}." if bits else f"{plan['name']}.")
    return ' '.join(rows)

CHIP_LABELS = {
    'mcp': 'MCP', 'api': 'API', 'skills': 'Skills', 'markdown': 'Markdown',
    'figmaPlugin': 'Figma', 'browserExtension': 'Extension',
}
PRICE_BOILER_PREFIX = 'Current amounts, billing terms and plan entitlements were not established'

def shown_price(slug):
    text = clean(resource(slug)['workflow']['pricing']['summary'])
    if text.startswith(PRICE_BOILER_PREFIX):
        return ''
    return text

def price_html(text):
    """One sentence in the cell. A second sentence stays in the page, behind More."""
    if not text:
        return ''
    parts = re.split(r'(?<=[.!?])\s+', text.strip(), maxsplit=1)
    if len(parts) == 2:
        return f'{E(parts[0])} <details class="cell-more"><summary>More</summary><span>{E(parts[1])}</span></details>'
    return E(text)

def rec_row(label, inner):
    return f'<div class="rec-row"><span class="rec-label">{E(label)}</span><div class="rec-val">{inner}</div></div>'

def limits(slug):
    kept = []
    for line in resource(slug)['workflow']['limitations']:
        if line in SKIP_LIMITS: continue
        line = clean(line)
        if not line or STAR.search(line): continue
        kept.append(line)
    return kept[:4]

def resource_block(slug):
    r = resource(slug)
    chips = []
    for key, fact in r['workflow']['capabilities'].items():
        if fact.get('status') == 'documented':
            chips.append(CHIP_LABELS.get(key, key))
    price = r['workflow']['pricing']
    icon = f'<img class="vendor-icon" src="{E(r["icon"])}" width="32" height="32" alt="">' if r.get('icon') else '<span class="vendor-icon" aria-hidden="true"></span>'
    chip_html = ''.join(f'<span class="rec-chip">{E(chip)}</span>' for chip in chips)
    note = clean(r['editorialNote'])
    desc = clean(r['description'])
    rows = []
    if note:
        rows.append(rec_row('How to use it', f'<p>{E(note)}</p>'))
    price_html_value = table_cells.price_html(r)
    if price_html_value:
        rows.append(rec_row('Pricing', price_html_value))
    best_html = table_cells.best_for_html(r)
    if best_html:
        rows.append(rec_row('Best for', best_html))
    mcp_html = table_cells.capability_html(r, 'mcp')
    if mcp_html:
        rows.append(rec_row('MCP', mcp_html))
    skill_html = table_cells.capability_html(r, 'skills')
    if skill_html:
        rows.append(rec_row('Agent skill', skill_html))
    free = table_cells.free_access_label(r)
    if free:
        rows.append(rec_row('Free access', E(free)))
    clients_html = table_cells.clients_html(r)
    if clients_html:
        rows.append(rec_row('Clients', clients_html))
    links = (
        f'<p class="rec-links"><a href="/resources/{slug}/">Resource page</a>'
        f' · <a href="{E(r["outboundUrl"])}" target="_blank" rel="noopener">Official source</a>'
        f' · <a href="{E(price["sourceUrl"])}" target="_blank" rel="noopener">Pricing source</a></p>'
    )
    body = (
        f'<details class="record" id="{E(slug)}"><summary>{icon}'
        f'<span class="rec-name">{E(r["name"])}</span><span class="rec-chips">{chip_html}</span>'
        f'<span class="rec-desc">{E(desc)}</span></summary>'
        f'<div class="rec-body">{"".join(rows)}{links}</div></details>'
    )
    md_rows = []
    if table_cells.price_md(r):
        md_rows.append(f'Pricing: {table_cells.price_md(r)}')
    if table_cells.best_for_md(r):
        md_rows.append(f'Best for: {table_cells.best_for_md(r)}')
    if table_cells.capability_md(r, 'mcp'):
        md_rows.append(f'MCP: {table_cells.capability_md(r, "mcp")}')
    if table_cells.capability_md(r, 'skills'):
        md_rows.append(f'Agent skill: {table_cells.capability_md(r, "skills")}')
    if free:
        md_rows.append(f'Free access: {free}')
    if table_cells.clients_md(r):
        md_rows.append(f'Clients: {table_cells.clients_md(r)}')
    text = (
        f'### {r["name"]}\n\n{desc}\n\n{note}\n\n'
        + '\n'.join(md_rows)
        + f'\n\nResource: /resources/{slug}/\nOfficial: {r["outboundUrl"]}\nPricing source: {price["sourceUrl"]}\n'
    )
    return body, text

def cell(slug, column):
    record = resource(slug)
    if column == 'name':
        icon = f'<img class="vendor-icon" src="{E(record["icon"])}" width="27" height="27" alt="">' if record.get('icon') else ''
        return f'<span class="name-cell">{icon}<a href="/resources/{slug}/">{E(record["name"])}</a></span>'
    if column == 'kind': return E(record['kind'])
    if column == 'job': return table_cells.best_for_html(record)
    if column == 'skill': return table_cells.capability_html(record, 'skills')
    if column == 'mcp': return table_cells.capability_html(record, 'mcp')
    if column == 'api': return table_cells.capability_html(record, 'api')
    if column == 'clients': return table_cells.clients_html(record)
    if column == 'price': return table_cells.price_html(record)
    if column == 'save': return E(table_cells.save_label(record))
    if column == 'free': return E(table_cells.free_access_label(record))
    raise SystemExit(column)

HEADINGS = {
    'name': 'Name', 'kind': 'Type', 'job': 'Best for', 'skill': 'Agent skill',
    'mcp': 'MCP', 'api': 'API', 'clients': 'Clients', 'price': 'Price',
    'save': 'Save or organize', 'free': 'Free access',
}

def table(slugs, columns):
    head = ''.join(f'<th scope="col">{E(HEADINGS[column])}</th>' for column in columns)
    body = []
    for slug in slugs:
        body.append(f'<tr id="row-{E(slug)}">' + ''.join(f'<td>{cell(slug, column)}</td>' for column in columns) + '</tr>')
    return f'<div class="compare-wrap"><table class="compare-table"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'

def scan_cell(slug, column):
    """Short human-table cells. Unknown facts stay blank."""
    return cell(slug, column)

def scan_table(slugs, columns):
    head = ''.join(f'<th scope="col">{E(HEADINGS[column])}</th>' for column in columns)
    body = []
    for slug in slugs:
        body.append(f'<tr id="row-{E(slug)}">' + ''.join(f'<td>{scan_cell(slug, column)}</td>' for column in columns) + '</tr>')
    return f'<div class="compare-wrap"><table class="compare-table"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'

def reader_cell(slug, column):
    """Human table cells. Unknown facts stay blank."""
    return cell(slug, column)

def reader_table(slugs, columns):
    head = ''.join(f'<th scope="col">{E(HEADINGS[column])}</th>' for column in columns)
    body = []
    for slug in slugs:
        body.append(f'<tr id="row-{E(slug)}">' + ''.join(f'<td>{reader_cell(slug, column)}</td>' for column in columns) + '</tr>')
    return f'<div class="compare-wrap"><table class="compare-table"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'

def table_markdown(slugs, columns):
    def cell_text(slug, column):
        record = resource(slug)
        if column == 'name':
            return record['name']
        if column == 'kind':
            return record['kind']
        if column == 'job':
            return table_cells.best_for_md(record)
        if column == 'skill':
            return table_cells.capability_md(record, 'skills')
        if column == 'mcp':
            return table_cells.capability_md(record, 'mcp')
        if column == 'api':
            return table_cells.capability_md(record, 'api')
        if column == 'clients':
            return table_cells.clients_md(record)
        if column == 'price':
            return table_cells.price_md(record)
        if column == 'save':
            return table_cells.save_label(record)
        if column == 'free':
            return table_cells.free_access_label(record)
        return table_cell_text(cell(slug, column)).replace('|', '/')
    header = '| ' + ' | '.join(HEADINGS[column] for column in columns) + ' |'
    rule = '| ' + ' | '.join('---' for _column in columns) + ' |'
    rows = ['| ' + ' | '.join(cell_text(slug, column).replace('|', '/') for column in columns) + ' |' for slug in slugs]
    return '\n'.join([header, rule, *rows])

def versus_value(slug, kind):
    record = resource(slug)
    if kind == 'price':
        return table_cells.price_html(record)
    if kind == 'mcp':
        return table_cells.capability_html(record, 'mcp')
    if kind == 'skill':
        return table_cells.capability_html(record, 'skills')
    if kind == 'clients':
        return table_cells.clients_html(record)
    if kind == 'job':
        return table_cells.best_for_html(record)
    raise SystemExit(kind)

def versus(left, right, rows):
    html_rows = []
    for row in rows:
        label = row[0]
        if len(row) == 4 and row[3] in {'price', 'mcp', 'skill', 'clients', 'job'}:
            left_html = versus_value(left, row[3])
            right_html = versus_value(right, row[3])
        else:
            left_html = fill(row[1])
            right_html = fill(row[2])
        html_rows.append(f'<tr><th scope="row">{E(label)}</th><td>{left_html}</td><td>{right_html}</td></tr>')
    pair = scan_table([left, right], ['name', 'job', 'free', 'mcp', 'skill', 'clients', 'price'])
    versus_html = f'<div class="compare-wrap"><table class="compare-table"><thead><tr><th scope="col">Attribute</th><th scope="col">{E(resource(left)["name"])}</th><th scope="col">{E(resource(right)["name"])}</th></tr></thead><tbody>{"".join(html_rows)}</tbody></table></div>'
    return pair + versus_html

def item_list(name, entries):
    return {'@type': 'ItemList', 'name': name, 'numberOfItems': len(entries), 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': label, 'url': url} for i, (label, url) in enumerate(entries, 1)
    ]}

def faq_schema(pairs):
    return {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in pairs
    ]}

def article(B, h1, answer, image=None):
    node = {'@type': 'Article', 'headline': h1, 'description': answer, 'author': {'@id': B.SITE + '/#publisher'}, 'publisher': {'@id': B.SITE + '/#publisher'}}
    if image:
        node['image'] = image if str(image).startswith('http') else B.SITE + image
    return node

def related_html(links, heading='Related pages', answer=None):
    lead = f'<p>{answer}</p>' if answer else ''
    return f'<section><h2>{E(heading)}</h2>{lead}<ul>' + ''.join(f'<li><a href="{E(href)}">{E(label)}</a></li>' for href, label in links) + '</ul></section>'

def toc_parts(body):
    titles = []
    def repl(match):
        titles.append(plain(match.group(1)))
        return f'<h2 id="s{len(titles)}">{match.group(1)}</h2>'
    body = re.sub(r'<h2>(.*?)</h2>', repl, body)
    if len(titles) < 2:
        return '', body
    nav = '<nav class="page-toc" aria-label="On this page">' + ''.join(f'<a href="#s{i}">{E(title)}</a>' for i, title in enumerate(titles, 1)) + '</nav>'
    return nav, body

def quick_picks(B, path, heading='Which resources should I open first?', answer=None):
    slugs = PICKS.get(path) or GROUPS.get(path, [])
    if not slugs:
        return ''
    cards = []
    for slug in slugs:
        r = resource(slug)
        icon = f'<img class="vendor-icon" src="{E(r["icon"])}" width="27" height="27" alt="">' if r.get('icon') else ''
        cards.append(f'<a class="quick-pick" href="/resources/{slug}/">{B.image(r, "quick-pick-shot", thumb=True)}<span class="quick-pick-meta">{icon}<strong>{E(r["name"])}</strong><em>{E(clean(r["description"]))}</em></span></a>')
    lead = f'<p>{E(answer)}</p>' if answer else ''
    return f'<section class="quick-picks"><h2>{E(heading)}</h2>{lead}<div class="quick-pick-row">' + ''.join(cards) + '</div></section>'

def guide_byline(B, page):
    """Per-guide byline when the page records its own update day. Other pages keep the site byline."""
    updated = page.get('updated')
    if not updated:
        return B.editorial_byline()
    day = date.fromisoformat(updated)
    months = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')
    label = f'{months[day.month - 1]} {day.day}, {day.year}'
    stamp = updated + 'T00:00:00Z'
    inner = f'Edited by <a href="/about/">Agent Swipe File</a> · Updated <time datetime="{stamp}">{label}</time>'
    return f'<p class="editorial-byline">{inner}</p>'


def page_shell(B, page, body, schemas, md):
    path = page['path']
    seo = B.PAGE_SEO.get(path, {})
    image = seo.get('image')
    crumb = [('Home', '/'), ('Field notes', '/guides/'), (page['nav'], None)] if path.startswith('/guides/') else [('Home', '/'), ('Compare', '/compare/'), (page['nav'], None)]
    answer_ok(path, page['answer'])
    phrase = page.get('phrase')
    if phrase:
        full_title = page['title'] if 'Agent Swipe File' in page['title'] else page['title'] + ' | Agent Swipe File'
        if len(full_title) >= 60:
            raise SystemExit(f'{path} title is {len(full_title)} characters')
        if len(page['meta']) >= 155:
            raise SystemExit(f'{path} meta is {len(page["meta"])} characters')
        fields = [('title', page['title']), ('h1', page['h1'])]
        if page.get('phrase_in_opening', True):
            fields.append(('opening', page['answer']))
        elif phrase in page['answer'].lower():
            raise SystemExit(f'{path} opening should not contain {phrase!r}')
        for label, text in fields:
            count = text.lower().count(phrase)
            if count != 1:
                raise SystemExit(f'{path} {label} contains {phrase!r} {count} times')
    label = 'In this guide' if path.startswith('/guides/') else 'On this page'
    pick_heading = page.get('quick_heading') or f'Which {page["h1"].split(":")[0].rstrip(".")} picks should I open first?'
    related_heading = page.get('related_heading') or 'Related pages'
    import verdict
    catalog = RES
    body = verdict.ensure_row_ids(body)
    body = verdict.insert_jump_list(body, path, catalog)
    choose = verdict.choose_link_html()
    nav, main = toc_parts(quick_picks(B, path, pick_heading, page.get('quick_answer')) + body + related_html(page['related'], related_heading, page.get('related_answer')) + choose)
    verdict_block = verdict.verdict_html(path, catalog)
    hero = f'''<div class="page-width">{B.breadcrumbs(crumb)}</div><section class="text-hero page-width guide-hero"><h1>{E(page["h1"])}</h1><p class="direct-answer tldr">{E(page["answer"])}</p>{verdict_block}{guide_byline(B, page)}</section>{B.guide_frame(nav, main, label)}'''
    B.write(path + 'index.html', B.layout(page['h1'], page['meta'], hero, path, [B.crumb_schema(crumb), article(B, page['h1'], page['answer'], image), *schemas], document_title=page['title'], markdown=True, share_image=image, share_alt=seo.get('imageAlt')))
    md_path = path.rstrip('/') + '.md'
    markdown = f'# {page["h1"]}\n\n{page["answer"]}\n\n{verdict.verdict_md(path, catalog)}{verdict.jump_md(path, catalog)}{md}\n\n{verdict.choose_link_md()}'
    B.write(md_path, markdown)
    if page.get('json'):
        document = {
            'url': B.SITE + path,
            'title': page['title'],
            'h1': page['h1'],
            'description': page['meta'],
            'answer': page['answer'],
            'markdown': markdown,
            'markdownUrl': B.SITE + md_path,
        }
        extra = page['json']
        if isinstance(extra, dict):
            document.update(extra)
        B.write(path.rstrip('/') + '.json', json.dumps(document, indent=2, ensure_ascii=False) + '\n')
    BY_PATH[path] = page

# Page bodies are built by functions so catalog placeholders stay in one place.

def claude(B):
    from claude_skills_marketing import build
    return build(B)

def faq_html(faqs, heading='FAQ', answer=None):
    rows = []
    for index, (question, item) in enumerate(faqs):
        opened = ' open' if index == 0 else ''
        rows.append(f'<details class="faq-item"{opened}><summary>{E(question)}</summary><p>{item}</p></details>')
    lead = f'<p>{E(answer)}</p>' if answer else ''
    return f'<section><h2>{E(heading)}</h2>{lead}' + ''.join(rows) + '</section>'

def ads(B):
    browse = ['the-artoo-swipe-file', 'sprites-ads-library', 'swipe-worthy', 'motion-creative-strategy-library', 'meta-ad-library', 'tiktok-creative-center-top-ads', 'billo-creative-insider']
    tools = ['foreplay', 'swipekit', 'gethookd', 'trendtrack']
    columns = ['name', 'free', 'save', 'mcp', 'api', 'clients', 'price']
    intro = '''<section><h2>Should I browse a library or save my own ads?</h2>
<p>Official libraries show what a platform publishes. Other records are study libraries you can save from.</p>
<p>The <a href="/libraries/ads/">ads library</a> is the full catalog list. <a href="/guides/choose-ad-inspiration/">Choosing an ad reference</a> is the research method. This page is the swipe-file job.</p>
<p>Next, read <a href="/guides/what-is-a-swipe-file/">what a swipe file is</a>, see <a href="/guides/facebook-ad-examples/">Facebook ad examples</a>, or fill a <a href="/guides/creative-brief-template/">creative brief template</a>.</p></section>'''
    blocks = []
    md = []
    for slug in browse + tools:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>How do these ad libraries compare?</h2><p>The table lists free access, save tools, MCP, API, clients, and price from each catalog record. Open a name when you need that library\'s full listing.</p>' + table(browse + tools, columns) + '</section><section><h2>What does each ad library record include?</h2><p>Each ad record keeps the catalog description, price, and documented agent tools. Open the listing when you need that library\'s access notes.</p>' + ''.join(blocks) + '</section>'
    lists = [
        item_list('Ad libraries to browse', [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in browse]),
        item_list('Ad tools with a documented connector or a described save workflow', [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in tools]),
    ]
    faqs = [
        ('What is an ad swipe file?', 'An ad swipe file is a set of ads you study before writing a new brief. {{the-artoo-swipe-file.link}} describes DTC static ads by format, awareness level, and emotion. {{meta-ad-library.link}} is the official place to inspect ads a brand is running. Studying an ad is not permission to copy it.'),
        ('Where can I find good DTC ad examples for free?', '{{the-artoo-swipe-file.link}} documents a free email-gated library. {{sprites-ads-library.link}} documents a free reference library, with the parent product priced separately. {{meta-ad-library.link}} and {{tiktok-creative-center-top-ads.link}} document free access, and the pricing scope is not established. Pick the library that matches the ad you need to study.'),
        ('What is the best tool to save Facebook and Instagram ads?', '{{foreplay.link}} is the pick for saving paid-social references, and its summary lists Basic at the price on the record. {{swipekit.link}} is the pick for saving ads into boards, and its price is not established. {{gethookd.link}} is the pick for organizing boards. Check the current plan before you rely on a connector.'),
        ('Is there a free alternative to Foreplay for saving ads?', 'A free browse library is not the same as a tool that saves your own file. {{meta-ad-library.link}} documents free access for looking up ads. A free way to save and tag your own ads is not established on these records.'),
        ('Where can I find static ad examples for ecommerce brands?', '{{the-artoo-swipe-file.link}} is the DTC static-ad record. {{motion-creative-strategy-library.link}} is a creative-strategy library, and its pricing scope is the wider vendor product, so those prices are not a library fee. {{swipe-worthy.link}} is an annotated archive, and its price is not established.'),
        ('Can I connect my ad swipe file to ChatGPT or Claude?', 'Only where the record says so. {{foreplay.link}} names ChatGPT and Claude. {{gethookd.link}} names Claude, ChatGPT, Gemini, Cursor, and Perplexity. {{swipekit.link}} documents an MCP and an API and names no clients.'),
        ('Is it OK to copy ads from a swipe file?', 'No. Use a reference to study the structure, then write from your own product facts. The original advertiser keeps the copy, claims, and assets. An active ad does not show that it was profitable.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    return body, lists + [faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def design_mcp(B):
    slugs = ['inspicado', 'mobbin', 'inspo-mcp', 'a1-gallery', 'curated', 'details-so', 'one-page-love', 'landingfolio', 'refero', 'savee', 'devault-design-md', 'penpot', 'mcp-for-blender', 'mcp-reference-servers']
    columns = ['name', 'job', 'mcp', 'skill', 'clients', 'price']
    penpot = external('design-inspiration-mcp', 'https://help.penpot.app/mcp/', 'Penpot MCP help')
    intro = f'''<section><h2>What does a design inspiration MCP do?</h2>
<p>These servers let an agent reach references or a design file. A screen library, a DESIGN.md file, and an editable design file are different jobs.</p>
<p>Inspicado is first. Its record documents a free MCP for app screens, flows, websites, and creator ads. Mobbin MCP is on Pro, Team, and Enterprise. The free plan does not include it.</p>
<p><a href="/guides/mobbin-mcp/">Set up the Mobbin MCP</a> for Claude, Cursor, ChatGPT, and the other documented clients. The order below groups jobs.</p>
<p>Stitch MCP is a separate server for Canvas projects. The <a href="/guides/stitch-cli-design-skills/">Stitch CLI guide</a> covers that server.</p>
<p>The <a href="/guides/21st-dev-mcp/">21st.dev MCP guide</a> covers setup, pricing, and the Magic MCP rename.</p></section>
<section><h2>Where is the current Penpot MCP documented?</h2>
<p>Penpot's current MCP is documented at {penpot}. The Penpot record covers that help page.</p>
<p>Only the older github.com/penpot/penpot-mcp repository was archived, on 2026-02-03. The help page says a connected agent can create, rename, move, delete, and restyle the focused page.</p></section>'''
    blocks = []
    md = ['## Penpot', 'Current docs: https://help.penpot.app/mcp/. The older penpot-mcp repository was archived on 2026-02-03.', '', 'Stitch MCP for Canvas projects: /guides/stitch-cli-design-skills/', '', '21st.dev MCP setup, pricing, and the Magic MCP rename: /guides/21st-dev-mcp/', '']
    for slug in slugs:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>How do these design inspiration MCP servers compare?</h2><p>The table lists the job, MCP, agent skill, clients, and price from each catalog record. Open a name when you need that server\'s setup notes.</p>' + table(slugs, columns) + '</section><section><h2>What does each MCP record include?</h2><p>Each MCP record keeps the catalog description, price, and documented clients. Open the listing when you need that server\'s plan notes.</p>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the best MCP server for design inspiration?', 'Pick {{inspicado.link}} for a free MCP over app screens, flows, websites, and creator ads. Pick {{mobbin.link}} for Mobbin, where MCP is on Pro, Team, and Enterprise. Pick {{inspo-mcp.link}} for a free hosted MCP. Pick {{refero.link}} for MCP on paid plans. The reference you need decides the server.'),
        ('Is there a free design inspiration MCP for Claude or Cursor?', '{{inspicado.link}} documents a free MCP that needs a free Inspicado account and no API key. It names Claude and Cursor. {{inspo-mcp.link}} documents a free hosted MCP with noauth, and it names Claude and Cursor. {{a1-gallery.link}} documents a free MCP allowance and a paid allowance. The Mobbin free plan does not include MCP. Plan access is on the <a href="/guides/mobbin-mcp/">Mobbin MCP setup guide</a>.'),
        ('Does Mobbin have an MCP server?', 'Yes. The {{mobbin.link}} record documents an MCP. <a href="/guides/mobbin-mcp/">Set up the Mobbin MCP</a> covers the clients, plans, and server URL. The clients named on the record are ChatGPT, Claude, Cursor, and Figma.'),
        ('How do I give Claude Code real website references when it builds a page?', 'Use a record that documents website references and an MCP. {{inspo-mcp.link}}, {{a1-gallery.link}}, {{curated.link}}, {{details-so.link}}, {{one-page-love.link}}, and {{landingfolio.link}} are the website records on this page. Read the plan and sign-in lines on each record.'),
        ('What is a DESIGN.md file, and which MCPs provide one?', 'DESIGN.md is a separate format, explained in the <a href="/guides/design-md/">DESIGN.md guide</a>. {{devault-design-md.link}} documents a DESIGN.md library, with MCP on the paid plan. {{inspo-mcp.link}} and {{curated.link}} also document DESIGN.md context.'),
        ('Is there a Figma MCP alternative that is open source?', 'This catalog has no official Figma MCP entry, so this page does not describe one. {{penpot.link}} is an MPL-2.0 design tool with a documented MCP. Its older penpot-mcp repository was archived on 2026-02-03. The current help page is the one linked above.'),
        ('Can a design MCP change my files?', 'Only the Penpot record says so. Its limitation says the agent can create, rename, move, delete, and restyle the focused page. The other records on this page do not say they edit your files.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in slugs]
    return body, [item_list('Design inspiration MCP records, grouped by job, not ranked', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def remotion(B):
    rows = [
        ('What you write', '{{remotion.description}}', '{{hyperframes.description}}'),
        ('License and price', '', '', 'price'),
        ('Agent skills', '', '', 'skill'),
        ('MCP', '', '', 'mcp'),
        ('Clients named', '', '', 'clients'),
    ]
    skills = ['video-shotcraft', 'lemo-opuscar', 'img2threejs']
    intro = '''<section><h2>Does Remotion publish a Claude skill?</h2>
<p>The Remotion record cites github.com/remotion-dev/skills. That citation is the Remotion Claude skill covered here.</p>
<p>The skills repository has no LICENSE file on the record. Remotion itself is not described as open source. The free license is an eligibility test for individuals, non-profits, non-commercial evaluation, and for-profits up to three employees.</p>
<p>HyperFrames is published by HeyGen. Its README includes HyperFrames' own comparison with Remotion. Studio and HeyGen media prices are not on the record.</p></section>'''
    blocks = []
    md = []
    for slug in ['remotion', 'hyperframes', *skills]:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>How do Remotion and HyperFrames compare?</h2><p>The table compares what you write, price, agent skills, MCP, and clients from the two catalog records. Open a listing when you need the longer license notes.</p>' + versus('remotion', 'hyperframes', rows) + '</section><section><h2>Related skills</h2><p>These records are cataloged video skills and alternatives. Open a listing when you need that project\'s license and install notes.</p>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the difference between Remotion and HyperFrames?', '{{remotion.link}} is a React framework for video. {{hyperframes.link}} renders HTML, CSS, and seekable animation to MP4. Both document agent skills. The Remotion MCP is needs review and the record calls it deprecated. HyperFrames MCP is not established.'),
        ('Is Remotion free for commercial use?', 'The record describes a free license for eligible entities, including for-profits of up to three people. Larger teams use paid licenses. The summary lists Automators, Creators, and Enterprise prices. Free use is an eligibility test, not a promise that every company qualifies.'),
        ('Is HyperFrames open source?', 'The {{hyperframes.link}} record describes an Apache-2.0 framework and says HeyGen publishes the repository. Studio and HeyGen media prices are not on the record. Apache-2.0 describes the framework license, not a hosted studio plan.'),
        ('Can Claude Code make videos with Remotion?', 'The Remotion record documents skills and names Claude Code among the clients on its skills material. The Remotion Claude skill repository is cited there.'),
        ('Does Remotion have an MCP server?', 'The record status is needs review, and a limitation says the MCP is deprecated. Do not treat it as a current connector. Use the documented skills path, and read it before installing.'),
        ('What are the best open-source alternatives to Remotion?', 'Cataloged projects are {{video-shotcraft.link}}, {{lemo-opuscar.link}}, and {{img2threejs.link}}. video-shotcraft is Apache-2.0 and uses Remotion under a separate license. Lemo-Opuscar documents MIT code and CC BY 4.0 demo media. img2threejs is Apache-2.0. Other names are not in the catalog, so they are not listed.'),
        ('Which is better for making product videos with AI agents?', 'Choose Remotion when the team wants React and fits the free-license rules, or when it will pay. Choose HyperFrames when the team wants HTML and CSS under Apache-2.0. The authoring model, the team size, and the license decide it.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in skills]
    return body, [item_list('Cataloged skills and alternatives', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def impeccable(B):
    rows = [
        ('What it gives the agent', '{{impeccable.description}}', '{{ui-ux-pro-max.description}}'),
        ('License and price', '', '', 'price'),
        ('Clients named', '', '', 'clients'),
        ('MCP', '', '', 'mcp'),
    ]
    alts = ['taste-skill', 'ui-skills', 'anthropic-skills', 'curated']
    intro = '''<section><h2>How do the Impeccable skill and Taste Skill differ?</h2>
<p>The Impeccable skill is the primary comparison. A detector result is not an accessibility or visual-quality proof. That limit is on the Impeccable record. UI UX Pro Max writes a per-project MASTER.md, which the record says is not a single published design system. On 2026-10-24 the README and the uupm.cc page disagreed on style, palette, and stack counts. Neither count was audited, so this page does not repeat the numbers.</p>
<p>Taste Skill is a separate MIT skill. Its clients are Claude Code and Codex. UI Skills names no clients.</p></section>'''
    blocks = []
    md = []
    for slug in ['impeccable', 'ui-ux-pro-max', *alts]:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>How do Impeccable and UI UX Pro Max compare?</h2><p>The table compares price, clients, and MCP from the two catalog records. Open a listing when you need the longer license notes.</p>' + versus('impeccable', 'ui-ux-pro-max', rows) + '</section><section><h2>Which other design skills are in the catalog?</h2><p>These records are cataloged alternatives to UI UX Pro Max. Open a listing when you need that skill\'s license and clients.</p>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the difference between the Impeccable skill and UI UX Pro Max?', 'The {{impeccable.link}} skill gives shared design rules, a detector, and project setup, under Apache-2.0, with no subscription price on the record. {{ui-ux-pro-max.link}} is MIT and searches a style database. It can write MASTER.md. Its premium tier has no public price on the record.'),
        ('Which design skill is best for Claude Code?', 'Pick Impeccable, UI UX Pro Max, or {{taste-skill.link}} when the record names Claude Code. Taste Skill names Claude Code and Codex only. Read the source and the license before installing.'),
        ('Is UI UX Pro Max free?', 'The repository is MIT, and the record says the Basic tier is the repository. A premium tier is described and no premium price was found. Treat the price as unknown.'),
        ('Does the Impeccable skill work with Cursor or Codex?', 'The Impeccable record names Cursor and Codex CLI among 17 clients. Install adds a hook on Cursor, Claude Code, Codex, GitHub Copilot, and Grok Build.'),
        ('What are good alternatives to UI UX Pro Max?', 'Cataloged alternatives here are {{taste-skill.link}}, {{ui-skills.link}}, {{anthropic-skills.link}}, and {{curated.link}}. Taste Skill is MIT. UI Skills documents an MCP, and its paid price is not established. Pick the record whose license and connector match the job.'),
        ('Can I use the Impeccable skill and UI UX Pro Max together?', 'The two records do not document combined use. Check both READMEs before you install them together. This page does not say that the combination works.'),
        ('How do I make Claude Code frontend designs look less generic?', 'The <a href="/guides/frontend-design-skill/">frontend design skill</a> guide covers Anthropic\'s skill and these alternatives. A skill can add rules or a file. It does not prove the result is better. Keep your own brand facts in the brief.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in alts]
    return body, [item_list('Cataloged alternatives to UI UX Pro Max', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def design_md(B):
    spec = external('design-md', 'https://github.com/google-labs-code/design.md', "Google's DESIGN.md repository")
    slugs = ['getdesign-md', 'getdesign-ai', 'devault-design-md', 'inspo-mcp', 'curated', 'katagami']
    columns = ['name', 'job', 'free', 'mcp', 'skill', 'clients', 'price']
    figure = B.page_figure(B.PAGE_SEO.get('/guides/design-md/', {}))
    intro = f'''<section><h2>What is DESIGN.md?</h2>
<p>DESIGN.md is a file that tells coding agents how an interface should look. The format below is from {spec}, and the LICENSE file is Apache 2.0.</p>
<p>For interface work, read the <a href="/guides/frontend-design-skill/">frontend design skill guide</a>.</p>
<p>Canvas projects keep the design system in DESIGN.md. The steps are on the <a href="/guides/stitch-cli-design-skills/">Stitch CLI guide</a>.</p>
<p>The README describes DESIGN.md as YAML tokens plus Markdown prose. The token schema comment says the current version is alpha, and the Status section says the format is at version alpha. The LICENSE file begins with Apache License Version 2.0.</p>
<p>Token types named in the README are Color, Dimension, Token Reference, and Typography. Sections may be omitted. Sections that are present must follow this order: Overview (alias Brand and Style), Colors, Typography, Layout (alias Layout and Spacing), Elevation and Depth (alias Elevation), Shapes, Components, and Do's and Don'ts.</p>
<p>The README documents <code>npx @google/design.md lint DESIGN.md</code>, a diff command, and export formats json-tailwind, css-tailwind, tailwind, and dtcg.</p>
<p>DESIGN.md is a design-system file. A project README, CLAUDE.md, or AGENTS.md has a different job. It is not a standard this catalog says every agent vendor has adopted.</p>
{figure}</section>
<section><h2>What does a DESIGN.md example look like?</h2>
<p>Northwind Pantry is fictional. This fragment shows the kind of sections the spec names.</p>
<pre class="prompt-copy">## Overview
Northwind Pantry is a mail-order pantry. The page should feel like a printed label.

## Colors
Ink #1C1915 for the name. Jar green #2F6B4F for the one action. Flour #F6F1E6 for the page.

## Typography
A serif for the name. A plain sans for the ingredients. Prices stay in sentence case.

## Do's and Don'ts
Do show the product name before the offer. Don't borrow another brand's label or claims.</pre>
</section>'''
    mention = '''<section><h2>Is MASTER.md the same as DESIGN.md?</h2>
<p>UI UX Pro Max writes MASTER.md, and the record says that file is not a single published design system. See the <a href="/compare/impeccable-vs-ui-ux-pro-max/">Impeccable skill comparison</a>.</p></section>'''
    blocks = []
    records = []
    for slug in slugs:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        records.append(text)
    body = intro + '<section class="compare-section"><h2>Which DESIGN.md examples are in the catalog?</h2><p>getdesign.md and getdesign.ai are separate products. The table lists best for, free access, MCP, agent skill, clients, and price from each record.</p>' + table(slugs, columns) + '</section>' + mention + '<section><h2>What does each DESIGN.md record include?</h2><p>Each DESIGN.md record keeps the catalog description, price, and documented agent tools. Open the listing when you need that library\'s access notes.</p>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is a DESIGN.md file?', 'It is a plain-text design description for coding agents. The Google repository README, read on 2026-10-27, says it pairs YAML tokens with Markdown prose. The version comment says alpha. The LICENSE file begins with Apache License Version 2.0.'),
        ('Who created the DESIGN.md format?', f'The spec this page cites is {spec}. There is no catalog entry for that repository. This page does not call the format a standard that agent vendors have adopted.'),
        ('What should a DESIGN.md file include?', 'The README says sections that are present must follow Overview, Colors, Typography, Layout, Elevation and Depth, Shapes, Components, and Do\'s and Don\'ts. Sections may be omitted. Token types named there are Color, Dimension, Token Reference, and Typography.'),
        ('How do I use DESIGN.md with Claude Code or Cursor?', 'Put the file where your agent can read it, then check the client against the library record. {{inspo-mcp.link}} names Claude, Cursor, and Codex. {{curated.link}} names Claude, Cursor, Codex, and OpenCode. A file does not by itself prove the agent will follow it.'),
        ('Where can I find DESIGN.md examples for real brands?', 'Catalog records that mention the format are {{getdesign-md.link}}, {{getdesign-ai.link}}, {{devault-design-md.link}}, {{inspo-mcp.link}}, {{curated.link}}, and {{katagami.link}}. Devault lists a count of design systems on a free plan.'),
        ('Is DESIGN.md the same as CLAUDE.md or AGENTS.md?', 'This page does not say they are the same. DESIGN.md, as the Google README describes it, is a design-system file. A project instruction file has a different job. Compare the files you actually use.'),
        ('How do I check whether my DESIGN.md file is valid?', 'The README documents a lint command, a diff command, and export formats. A passing lint is the tool\'s own check.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in slugs]
    faq_md = '\n\n'.join(f'### {question}\n\n{html_to_markdown(answer)}' for question, answer in faqs)
    markdown = '\n\n'.join([
        '## Spec',
        'Read from github.com/google-labs-code/design.md on 2026-10-27. Apache-2.0 LICENSE. Version alpha.',
        html_to_markdown(intro),
        '## Which DESIGN.md examples are in the catalog?\n\ngetdesign.md and getdesign.ai are separate products.\n\n' + table_markdown(slugs, columns),
        html_to_markdown(mention),
        '## What does each DESIGN.md record include?\n\n' + '\n\n'.join(records),
        '## FAQ\n\n' + faq_md,
    ])
    markdown = re.sub(r'\n{3,}', '\n\n', markdown).strip() + '\n'
    return body, [item_list('DESIGN.md examples in the catalog', entries), faq_schema(faqs)], markdown, faq_html(faqs)

def frontend(B):
    skill = external('frontend-design-skill', 'https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md', 'frontend-design SKILL.md')
    license = external('frontend-design-skill', 'https://github.com/anthropics/skills/blob/main/skills/frontend-design/LICENSE.txt', 'LICENSE.txt')
    readme = external('frontend-design-skill', 'https://github.com/anthropics/skills', 'anthropics/skills README')
    quote = "Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, and making choices that don't read as templated defaults."
    slugs = ['anthropic-skills', 'impeccable', 'ui-ux-pro-max', 'taste-skill', 'ui-skills', 'curated', 'skills-sh', 'awesome-agent-skills']
    columns = ['name', 'job', 'skill', 'mcp', 'clients', 'price']
    intro = f'''<section class="compare-section"><h2>How do frontend design skills compare?</h2>
<p>Anthropic's frontend-design file is the skill people usually mean. Impeccable, UI UX Pro Max, and Taste Skill are separate catalog records.</p>
{scan_table(slugs, columns)}</section>
<section><h2>What is the frontend design skill?</h2>
<p>The frontend design skill is Anthropic's frontend-design SKILL.md for distinctive UI work. The catalog has no separate entry for that folder.</p>
<p>Its description says: "{E(quote)}"</p>
<p>The file lives at {skill}. Its frontmatter says "Complete terms in LICENSE.txt". That {license} begins with Apache License Version 2.0. The {readme} says many skills are Apache 2.0 and that document skills are source-available. It also documents <code>/plugin marketplace add anthropics/skills</code> and install commands for document-skills and example-skills.</p>
<p>The SKILL.md does not name Cursor or Codex. @@anthropic-skills.link@@ is the catalog record for the repository. It names Claude Code and Claude. The frontend-design folder is one of 19 folders in that repository.</p></section>'''
    intro = intro.replace('@@anthropic-skills.link@@', '{{anthropic-skills.link}}')
    blocks = []
    for slug in slugs:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
    body = fill(intro) + '<section><h2>Which frontend design skill fits which job?</h2><p>Read Anthropic\'s SKILL.md first when you need visual direction for a new page. Compare Impeccable when you want a detector, and use the DESIGN.md guide when you need a brand file.</p><p>For live interface references, use the <a href="/guides/design-inspiration-mcp/">design inspiration MCP comparison</a>. The Impeccable record says the detector is not an accessibility proof. A longer side-by-side is on the <a href="/guides/design-md/">DESIGN.md guide</a>.</p></section><section><h2>What does each skill record include?</h2><p>Each record below keeps the catalog description, price, and documented clients. Open the listing when you need the install notes for that skill.</p>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the frontend design skill?', 'The name usually points at Anthropic\'s frontend-design SKILL.md. Its description line is quoted above. {{anthropic-skills.link}} is the catalog record for the repository that contains that folder.'),
        ('Is Anthropic\'s frontend-design skill free?', 'The folder\'s LICENSE.txt begins with Apache License Version 2.0, and the repository is public to read. The Anthropic Skills summary says example skills on Claude.ai are for paid plans, without prices.'),
        ('How do I install the frontend-design skill in Claude Code?', 'The skills README documents a marketplace add command and install commands for document-skills and example-skills. Read the SKILL.md and install from that source.'),
        ('Does the frontend-design skill work in Cursor or Codex?', 'The SKILL.md does not name Cursor or Codex. {{impeccable.link}} names both Cursor and Codex CLI. {{taste-skill.link}} names Claude Code and Codex, and does not name Cursor.'),
        ('What is the best Claude skill for frontend design?', 'Read Anthropic\'s file, then compare {{impeccable.link}}, {{ui-ux-pro-max.link}}, and {{taste-skill.link}} by the job. Impeccable adds a detector. UI UX Pro Max writes MASTER.md. Taste Skill names a browser check and Node 22+.'),
        ('What is the difference between frontend-design and the Impeccable skill?', 'Anthropic\'s file is guidance for visual direction, quoted above. The Impeccable skill adds rules, a detector, and hooks on named hosts. The detector is not an accessibility proof.'),
        ('Can I use more than one design skill at a time?', 'The records and the SKILL.md do not document a combined install. Check each README before you add a second skill.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [('Anthropic frontend-design', 'https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md')]
    entries += [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in slugs]
    faq_block = faq_html(faqs, 'FAQ', 'These answers use the SKILL.md quote and the catalog records on this page. Open a listing when you need that skill\'s install notes.')
    markdown = html_to_markdown(body) + '\n\n## FAQ\n\n' + faq_markdown(faqs) + '\n'
    return body, [item_list('Frontend design skill reading order, not a score', entries), faq_schema(faqs)], markdown, faq_block

def mobbin_alts(B):
    alts = ['refero', 'ui-sources', 'nicelydone', 'page-flows', 'appshots', 'pttrns', 'appllama']
    niche = ['saasframe', '60fps-design', 'detail', 'adapty-paywall-library', 'paywall-screens-superwall', 'paywallpro', 'before-click']
    columns = ['name', 'job', 'free', 'mcp', 'skill', 'clients', 'price']
    intro = '''<section class="compare-section"><h2>How do Mobbin alternatives compare?</h2>
<p>Inspicado is first because the public library is free and covers screens, flows, websites, and creator ads. Mobbin stays in the table so you can compare jobs.</p>
''' + scan_table(['inspicado', 'mobbin', *alts], columns) + '''
<p>The <a href="/resources/mobbin/">Mobbin library page</a> covers the product and the plans. Refero documents a skill on paid plans. <a href="/guides/mobbin-mcp/">Set up the Mobbin MCP</a> for Claude, Cursor, ChatGPT, and the other documented clients.</p>
<p>The <a href="/guides/design-inspiration-mcp/">design inspiration MCP comparison</a> covers other servers.</p></section>'''
    blocks = []
    for slug in ['inspicado', 'mobbin', *alts, *niche]:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
    body = intro + '''<section><h2>Which Mobbin alternatives work best for AI agents?</h2>
<p>Inspicado, Refero, ScreensDesign, Nicelydone, and Appllama document an MCP on their catalog records. Inspicado's MCP needs a free Inspicado account, and Refero and Appllama keep MCP on paid plans.</p>
<p>Page Flows, Appshots, and Pttrns do not document an MCP. Use those libraries in the browser when you only need screens or recorded journeys.</p></section>
<section><h2>Is there a free Mobbin alternative?</h2>
<p>Inspicado's public library is free, and Pttrns is free with an account. Refero documents a limited free preview and keeps MCP off that preview.</p>
<p>A free library and a free MCP are different facts. Check the price and MCP cells in the table before you connect an agent.</p></section>
<section><h2>Which Mobbin alternative is best for web apps?</h2>
<p>Nicelydone is the record for web-app UI and flows. SaaSFrame is a narrower SaaS marketing and product-UI library, and Page Flows holds recorded journeys.</p>
<p>Pick the library whose catalog job matches the screens you need. The records section below keeps each listing's price and access notes.</p></section>
<section class="compare-section"><h2>Which narrower libraries cover paywalls and motion?</h2>
<p>These catalog records cover a narrower job than a full Mobbin alternative. Use them for paywalls, motion, or SaaS marketing pages.</p>
''' + scan_table(niche, columns) + '''</section>
<section><h2>What does each library listing include?</h2>
<p>Each record below keeps the catalog description, price, and documented agent tools. Open the listing when you need that library's full access notes.</p>''' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the best alternative to Mobbin?', 'For app screens, flows, websites, and creator ads, start with {{inspicado.link}}. The public library is free, and its MCP needs a free Inspicado account. For web and iOS screens and flows, see {{refero.link}}. For iOS journeys, see {{ui-sources.link}}, which the record calls ScreensDesign. For SaaS web apps, see {{nicelydone.link}}. For recorded journeys, see {{page-flows.link}}.'),
        ('Is there a free Mobbin alternative?', '{{pttrns.link}} is free with an account, with no card or upgrade. {{refero.link}} documents a limited free preview and keeps MCP off that preview. A free library and a free MCP are different facts.'),
        ('Is Refero better than Mobbin?', '{{refero.link}} documents web and iOS flows, a limited free preview, and MCP on paid plans, plus a Refero Skill on the Pro included list. {{mobbin.link}} documents app and web references and an MCP. The free plan does not include that MCP.'),
        ('Which Mobbin alternatives have an MCP server?', 'The records that document an MCP are {{inspicado.link}}, {{refero.link}}, {{ui-sources.link}}, {{nicelydone.link}}, and {{appllama.link}}. Inspicado says the MCP is free with an Inspicado account. Refero and Appllama say the MCP is on paid plans. {{page-flows.link}}, {{appshots.link}}, and {{pttrns.link}} do not document an MCP.'),
        ('What happened to UI Sources?', 'The {{ui-sources.link}} record says the former UI Sources URL redirects to ScreensDesign. Use the current product name and read its MCP and plan notes. The Pro price on the record is the annual amount shown there.'),
        ('Which Mobbin alternative is best for web apps?', 'For web-app UI and flows, {{nicelydone.link}} is the record that says so. {{saasframe.link}} is a narrower SaaS marketing and product-UI library. {{page-flows.link}} is recorded journeys.'),
        ('Can I use Mobbin with Claude or Cursor?', 'The Mobbin record names Claude and Cursor among its clients, and it documents an MCP. The plan limits say the beta usage terms can change. <a href="/guides/mobbin-mcp/">Set up the Mobbin MCP</a> for the client steps.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in ['inspicado', *alts]]
    faq_block = faq_html(faqs, 'FAQ', 'These answers use the catalog records on this page. Open a listing when you need that library\'s current plan notes.')
    markdown = html_to_markdown(body) + '\n\n## FAQ\n\n' + faq_markdown(faqs) + '\n'
    return body, [item_list('Mobbin alternatives in reading order', entries), faq_schema(faqs)], markdown, faq_block

SWIPE_SLUGS = ['meta-ad-library', 'the-artoo-swipe-file', 'foreplay', 'swipekit', 'gethookd', 'adspy']
FACEBOOK_SLUGS = ['meta-ad-library', 'provenhits', 'adspy', 'gethookd', 'foreplay']
BRIEF_MD_URL = '/briefs/ad-creative-brief.md'
BRIEF_TXT_URL = '/briefs/ad-creative-brief.txt'
BRIEF_TITLE = 'Creative brief for an ad'
BRIEF_BLOCKS = [
    ('Job', ['Product:', 'Who it is for:', 'One job for this ad:', 'Primary action:']),
    ('Facts you can use', ['Offer:', 'Claims you can support:', 'Claims you will not make:', 'Brand rules that stay fixed:']),
    ('Reference', ['Example URL:', 'What to study:', 'What to leave out of the draft:']),
    ('Deliverable', ['Format:', 'Length:', 'Where it will run:']),
    ('Check before you ship', [
        'The draft uses only the claims above.',
        "Another brand's wording, footage, and likeness stay out of the draft.",
    ]),
]


def brief_files():
    md_lines = [f'# {BRIEF_TITLE}', '']
    text_lines = [BRIEF_TITLE, '']
    for heading, rows in BRIEF_BLOCKS:
        md_lines += [f'## {heading}', '']
        md_lines += rows
        md_lines.append('')
        text_lines.append(heading)
        text_lines += rows
        text_lines.append('')
    markdown = '\n'.join(md_lines).rstrip() + '\n'
    text = '\n'.join(text_lines).rstrip() + '\n'
    return markdown, text


def twin_links(path):
    stem = path.rstrip('/')
    return f'<p><a href="{stem}.md">Markdown for this page</a>. <a href="{stem}.json">JSON for this page</a>.</p>'


def faq_markdown(faqs):
    return '\n\n'.join(f'### {question}\n\n{html_to_markdown("<p>" + answer + "</p>")}' for question, answer in faqs)


def swipe_file(B):
    wiki = external('what-is-a-swipe-file', 'https://en.wikipedia.org/wiki/Swipe_file', "Wikipedia's swipe file article")
    columns = ['name', 'job', 'free', 'save', 'price']
    intro = f'''<section><h2>How do people keep a swipe file?</h2>
<p>{wiki} says copywriters and creative directors keep a swipe file as a reference of ideas for projects. Agent Swipe File lists these libraries in one place.</p>
<p>You open a library, save the examples you want to study, and write the next piece from your own facts.</p></section>
<section class="compare-section"><h2>Which library should I open for which job?</h2>
<p>Pick the Meta Ad Library when you need the live ad. Pick a save tool when you need a board.</p>
{reader_table(SWIPE_SLUGS, columns)}</section>'''
    faqs = [
        ('What should I save?', 'Save the source link and the part you want to study, such as the hook or the offer. The original wording and footage stay with their owners.'),
        ('Which library should I open first?', 'Open {{meta-ad-library.link}} for a brand\'s live Meta ads, or {{the-artoo-swipe-file.link}} for DTC static ads. Use {{foreplay.link}} or {{swipekit.link}} when you want a board of saved ads.'),
        ('Is Agent Swipe File a swipe file?', 'Agent Swipe File is a directory of creative libraries. A swipe file is the set of examples you save from those libraries.'),
    ]
    faqs = [(question, fill(answer)) for question, answer in faqs]
    body = intro + twin_links('/guides/what-is-a-swipe-file/')
    entries = [(resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in SWIPE_SLUGS]
    markdown = '\n\n'.join([
        '## How do people keep a swipe file?',
        "Wikipedia's swipe file article (https://en.wikipedia.org/wiki/Swipe_file) says copywriters and creative directors keep a swipe file as a reference of ideas for projects.",
        'Agent Swipe File lists these libraries in one place. You open a library, save the examples you want to study, and write the next piece from your own facts.',
        '## Which library should I open for which job?',
        'Pick the Meta Ad Library when you need the live ad. Pick a save tool when you need a board.',
        table_markdown(SWIPE_SLUGS, columns),
        '## FAQ',
        faq_markdown(faqs),
    ]) + '\n'
    return body, [item_list('Libraries for building a swipe file', entries), faq_schema(faqs)], markdown, faq_html(faqs)


def facebook_ads(B):
    tools = external('facebook-ad-examples', 'https://transparency.meta.com/researchtools/ad-library-tools/', 'Ad Library tools')
    columns = ['name', 'job', 'free', 'save', 'price']
    profit = 'Active status does not tell you an ad\'s profitability.'
    note = clean(resource('meta-ad-library')['editorialNote'])
    if profit not in note:
        raise SystemExit('Meta Ad Library caveat moved')
    intro = f'''<section><h2>Where is the official Facebook ad library?</h2>
<p>{{{{meta-ad-library.link}}}} is the official library. {{{{meta-ad-library.description}}}}</p>
<p>Meta's {tools} page describes ads with an impression in the EU or associated territories. Those ads stay in the library while active, then for one year after the last impression.</p>
<p>The same page lists a search for active public branded content on Facebook and Instagram with a paid partnership label.</p>
<p>{E(profit)} Use a specific advertiser and market to keep the research manageable.</p></section>
<section class="compare-section"><h2>Which catalog libraries show Facebook ad examples?</h2>
<p>These records name Facebook, Instagram, or Meta ads, or a way to save paid-social ads. The full ads list is the <a href="/libraries/ads/">ads library</a>.</p>
{reader_table(FACEBOOK_SLUGS, columns)}
<p>{{{{tiktok-creative-center-top-ads.link}}}} is the official library for TikTok ads. The <a href="/guides/ad-swipe-file/">ad swipe file</a> guide compares more libraries.</p></section>'''
    faqs = [
        ('Where do I see a brand\'s current Facebook ads?', 'Use {{meta-ad-library.link}} and search the advertiser. ' + profit),
        ('Which catalog libraries name Facebook or Meta ads?', '{{provenhits.link}} ranks Facebook, Instagram, and Google ads, and {{adspy.link}} researches public Meta and Google ads. {{gethookd.link}} lists Meta ad references.'),
        ('Where do I put what I learn?', 'Fill a <a href="/guides/creative-brief-template/">creative brief template</a> with your product, your offer, and claims you can support.'),
    ]
    faqs = [(question, fill(answer)) for question, answer in faqs]
    body = fill(intro.replace('{{{{', '{{').replace('}}}}', '}}')) + twin_links('/guides/facebook-ad-examples/')
    entries = [(resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in FACEBOOK_SLUGS]
    markdown = '\n\n'.join([
        '## Where is the official Facebook ad library?',
        resource('meta-ad-library')['name'] + ': ' + clean(resource('meta-ad-library')['description']),
        'Record: /resources/meta-ad-library/',
        'Meta Ad Library tools: https://transparency.meta.com/researchtools/ad-library-tools/',
        'Ads with an impression in the EU or associated territories stay in the library while active, then for one year after the last impression.',
        'The same page lists a search for active public branded content on Facebook and Instagram with a paid partnership label.',
        profit + ' Use a specific advertiser and market to keep the research manageable.',
        '## Which catalog libraries show Facebook ad examples?',
        table_markdown(FACEBOOK_SLUGS, columns),
        'TikTok Creative Center Top Ads is the official library for TikTok ads: /resources/tiktok-creative-center-top-ads/',
        '## FAQ',
        faq_markdown(faqs),
    ]) + '\n'
    return body, [item_list('Places to see Facebook and Meta ad examples', entries), faq_schema(faqs)], markdown, faq_html(faqs)


def creative_brief(B):
    markdown_file, text_file = brief_files()
    B.write(BRIEF_MD_URL, markdown_file)
    B.write(BRIEF_TXT_URL, text_file)
    BRIEF_PAGE['json'] = {
        'template': {
            'title': BRIEF_TITLE,
            'markdown': markdown_file,
            'text': text_file,
            'markdownUrl': B.SITE + BRIEF_MD_URL,
            'textUrl': B.SITE + BRIEF_TXT_URL,
        },
    }
    rows = [
        ('Audience', 'Who the ad is for', 'The reference brand\'s customer'),
        ('Offer', 'The offer you can make', 'The offer in the reference'),
        ('Claims', 'Claims you can support', 'Claims in the reference'),
        ('Reference', 'The URL and what to study', 'Wording, footage, and likeness'),
    ]
    body_rows = ''.join(
        f'<tr><th scope="row">{E(field)}</th><td>{E(yours)}</td><td>{E(reference)}</td></tr>'
        for field, yours, reference in rows
    )
    table_html = (
        '<div class="compare-wrap"><table class="compare-table"><thead><tr>'
        '<th scope="col">Field</th><th scope="col">In your brief</th><th scope="col">Leave in the reference</th>'
        f'</tr></thead><tbody>{body_rows}</tbody></table></div>'
    )
    shown = E(markdown_file)
    intro = f'''<section class="compare-section"><h2>What do I write in the brief?</h2>
<p>Write your audience, your offer, and claims you can support. The reference keeps its wording, footage, and likeness.</p>
{table_html}</section>
<section><h2>Where do I download the brief file?</h2>
<p>This file is original to Agent Swipe File. Fill the blanks with your product facts.</p>
<div class="resource-actions"><a class="button button-dark" href="{BRIEF_MD_URL}" download>Download Markdown</a><a class="button button-white" href="{BRIEF_TXT_URL}" download>Download plain text</a></div>
<pre class="prompt-copy">{shown}</pre>
<p>The <a href="/briefs/creative-research.md">research brief</a> is a separate file for comparing sources. See <a href="/guides/facebook-ad-examples/">Facebook ad examples</a> and <a href="/guides/what-is-a-swipe-file/">what a swipe file is</a> when you pick a reference.</p></section>'''
    faqs = [
        ('What do I write in the brief?', 'Write the audience, the offer, and claims you can support. Add the reference URL and the part you want to study.'),
        ('Can I paste a reference ad into the brief?', 'Put the URL and what to study. Leave the reference\'s wording, footage, and likeness out of the draft.'),
        ('Where do the examples come from?', 'Start with the <a href="/libraries/ads/">ads library</a> or the <a href="/libraries/ugc/">UGC examples</a> hub, then open the record that matches the ad.'),
    ]
    body = intro + twin_links('/guides/creative-brief-template/')
    md_table = [
        '| Field | In your brief | Leave in the reference |',
        '| --- | --- | --- |',
    ]
    md_table += [f'| {field} | {yours} | {reference} |' for field, yours, reference in rows]
    markdown = '\n\n'.join([
        '## What do I write in the brief?',
        'Write your audience, your offer, and claims you can support. The reference keeps its wording, footage, and likeness.',
        '\n'.join(md_table),
        '## Where do I download the brief file?',
        'This file is original to Agent Swipe File. Fill the blanks with your product facts.',
        f'Markdown: {BRIEF_MD_URL}',
        f'Plain text: {BRIEF_TXT_URL}',
        '```',
        markdown_file.rstrip('\n'),
        '```',
        'Research brief: /briefs/creative-research.md',
        '## FAQ',
        faq_markdown([(question, answer) for question, answer in faqs]),
    ]) + '\n'
    return body, [faq_schema(faqs)], markdown, faq_html(faqs)


SWIPE_PAGE = {
    'path': '/guides/what-is-a-swipe-file/',
    'nav': 'What is a swipe file',
    'quick_heading': 'Which swipe-file libraries should I open first?',
    'related_heading': 'Related pages',
    'title': 'What is a swipe file',
    'h1': 'What is a swipe file',
    'meta': 'A swipe file is a saved collection of ads, emails and pages you study before you make new work.',
    'answer': 'A swipe file is a saved collection of ads, emails and pages you study before you make new work. Agent Swipe File is a directory of the libraries you build one from.',
    'phrase': 'what is a swipe file',
    'phrase_in_opening': False,
    'related': [
        ('/guides/ad-swipe-file/', 'Ad swipe file'),
        ('/guides/facebook-ad-examples/', 'Facebook ad examples'),
        ('/guides/creative-brief-template/', 'Creative brief template'),
        ('/libraries/ads/', 'Ads library'),
    ],
    'build': swipe_file,
    'deck': 'How a swipe file is used, and which catalog libraries help you keep one.',
    'json': True,
}

FACEBOOK_PAGE = {
    'path': '/guides/facebook-ad-examples/',
    'nav': 'Facebook ad examples',
    'quick_heading': 'Which Facebook ad libraries should I open first?',
    'related_heading': 'Related pages',
    'title': 'Facebook ad examples',
    'h1': 'Facebook ad examples to study',
    'meta': 'Facebook ad examples are live ads you can look up in the Meta Ad Library. Other catalog libraries also keep Meta ads you can study.',
    'answer': 'Facebook ad examples are live ads you can look up in the Meta Ad Library. Other catalog libraries also keep Meta ads you can study.',
    'phrase': 'facebook ad examples',
    'related': [
        ('/guides/what-is-a-swipe-file/', 'What is a swipe file'),
        ('/guides/ad-swipe-file/', 'Ad swipe file'),
        ('/guides/creative-brief-template/', 'Creative brief template'),
        ('/libraries/ads/', 'Ads library'),
    ],
    'build': facebook_ads,
    'deck': 'Where to see Meta ads, from the official library to catalog records.',
    'json': True,
}

BRIEF_PAGE = {
    'path': '/guides/creative-brief-template/',
    'nav': 'Creative brief template',
    'quick_heading': 'Which ad libraries should I open before the brief?',
    'related_heading': 'Related pages',
    'title': 'Creative brief template',
    'h1': 'Creative brief template for ads',
    'meta': 'A creative brief template for an ad names the product, the offer, and claims you can support. Download the original file and fill it in.',
    'answer': 'A creative brief template for an ad names the product, the offer, and claims you can support. Download the original file and fill it in.',
    'phrase': 'creative brief template',
    'related': [
        ('/guides/what-is-a-swipe-file/', 'What is a swipe file'),
        ('/guides/facebook-ad-examples/', 'Facebook ad examples'),
        ('/guides/ugc-reference-to-brief/', 'Turn UGC examples into an original brief'),
        ('/libraries/ads/', 'Ads library'),
        ('/libraries/ugc/', 'UGC examples'),
    ],
    'build': creative_brief,
    'deck': 'An original ad brief you can download as Markdown or plain text.',
    'json': True,
}

PAGES = [
    {'path': '/guides/claude-skills-for-marketing/', 'nav': 'Claude skills for marketing', 'title': 'Claude Skills for Marketing', 'h1': 'Claude skills for marketing, by job', 'quick_heading': 'Which Claude marketing skills should I open first?', 'quick_answer': 'Start with the skill that matches the job: copy, landing pages, brand, email, ads, or product video. Each card opens the catalog listing for that record.', 'related_heading': 'Related guides', 'related_answer': 'These pages cover the agent skills directory, ad swipe files, and the frontend design skill. Open the marketing guide\'s related skill pages when you need another job.', 'meta': 'Claude skills for marketing are instruction folders grouped by job: copy, pages, brand, email, ads, and product video.', 'answer': 'Claude skills for marketing are instruction folders, not one official DTC pack. This page groups catalog records by the job, from copy to product video.', 'related': [('/guides/agent-skills-directory/', 'Agent skills directory'), ('/guides/ad-swipe-file/', 'Ad swipe file'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/email-inspiration-by-campaign/', 'Email inspiration by campaign'), ('/guides/sms-marketing-examples/', 'SMS marketing examples for DTC brands'), ('/guides/choose-ad-inspiration/', 'Choosing an ad reference'), ('/skill/', 'The directory skill')], 'build': claude, 'deck': 'A DTC reading order of catalog records for copy, landing pages, brand design, email, ads, and product video.', 'json': True},
    {'path': '/guides/ad-swipe-file/', 'nav': 'Ad swipe file', 'quick_heading': 'Which ad swipe file libraries should I open first?', 'related_heading': 'Related pages', 'title': 'Ad Swipe File: Static and DTC Ad Libraries Compared', 'h1': 'Ad swipe file: where to find DTC ad examples and how to keep your own', 'meta': 'Where to find DTC and static ad examples, and which swipe file tools let you save, tag and hand ads to an AI agent. Free and paid options compared.', 'answer': 'An ad swipe file is a set of ads you study before a new brief. This page compares DTC libraries, official ad libraries, and tools for saving your own.', 'related': [('/libraries/ads/', 'Ads library'), ('/guides/what-is-a-swipe-file/', 'What is a swipe file'), ('/guides/facebook-ad-examples/', 'Facebook ad examples'), ('/guides/creative-brief-template/', 'Creative brief template'), ('/guides/choose-ad-inspiration/', 'Choosing an ad reference'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing')], 'build': ads, 'deck': 'Browse official and curated ad libraries, and see which records describe saving your own.'},
    {'path': '/guides/design-inspiration-mcp/', 'nav': 'Design MCP servers', 'quick_heading': 'Which design MCP servers should I open first?', 'related_heading': 'Related pages', 'title': 'Design inspiration MCP servers', 'h1': 'Design inspiration MCP servers', 'meta': 'Compare design inspiration MCP servers for Claude, Cursor, and Codex. Inspicado MCP is free. Mobbin MCP needs Pro, Team, or Enterprise.', 'answer': 'A design inspiration MCP lets an agent pull screens, flows, or website references. Inspicado is free, and Mobbin MCP needs a paid plan.', 'updated': '2026-12-25', 'related': [('/guides/mobbin-mcp/', 'Set up the Mobbin MCP'), ('/guides/21st-dev-mcp/', '21st.dev MCP setup and pricing'), ('/guides/mobbin-alternatives/', 'Mobbin alternatives for screens and flows'), ('/guides/design-md/', 'DESIGN.md'), ('/guides/stitch-cli-design-skills/', 'Stitch CLI'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/libraries/apps/', 'App libraries'), ('/collections/product-ui/', 'Product UI'), ('/guides/agent-skills-directory/', 'Agent skills directory')], 'build': design_mcp, 'deck': 'Inspicado first, then Mobbin MCP and other cataloged design MCP servers, including Penpot.'},
    {'path': '/compare/remotion-vs-hyperframes/', 'nav': 'Remotion vs HyperFrames', 'quick_heading': 'Which Remotion or HyperFrames resources should I open first?', 'related_heading': 'Related pages', 'title': 'Remotion vs HyperFrames: Code-to-Video for AI Agents', 'h1': 'Remotion vs HyperFrames: which code-to-video framework should your agent use?', 'meta': 'Remotion vs HyperFrames for AI video: how each works, license and pricing facts, the Remotion Claude skill, and which fits your team.', 'answer': 'Remotion and HyperFrames both turn code into video and publish agent skills. HyperFrames is Apache-2.0 from HeyGen, and Remotion\'s MCP is marked needs review.', 'related': [('/collections/repos/', 'Repos'), ('/collections/motion-interactions/', 'Motion and interaction'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing')], 'build': remotion, 'deck': 'A side-by-side of Remotion and HyperFrames from catalog records.'},
    {'path': '/compare/impeccable-vs-ui-ux-pro-max/', 'nav': 'Impeccable skill', 'quick_heading': 'Which Impeccable alternatives should I open first?', 'related_heading': 'Related pages', 'title': 'Impeccable vs UI UX Pro Max skills', 'h1': 'Impeccable vs UI UX Pro Max for coding agents', 'meta': 'Impeccable is a free Apache-2.0 design skill with a detector. UI UX Pro Max is MIT and can write MASTER.md. Compare license and clients.', 'answer': 'Impeccable is a free Apache-2.0 design skill with a detector. UI UX Pro Max is an MIT skill that can write MASTER.md.', 'related': [('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/design-md/', 'DESIGN.md'), ('/guides/claude-design/', 'Claude Design'), ('/guides/do-agent-skills-help/', 'Do agent skills help'), ('/collections/agent-skills/', 'Agent skills'), ('/collections/design-systems/', 'Design systems')], 'build': impeccable, 'deck': 'The Impeccable skill beside UI UX Pro Max and other cataloged design skills.'},
    {'path': '/guides/design-md/', 'nav': 'DESIGN.md', 'quick_heading': 'Which DESIGN.md examples should I open first?', 'related_heading': 'Related pages', 'title': 'DESIGN.md examples and the spec', 'h1': 'DESIGN.md examples and the spec', 'meta': "DESIGN.md is a file that tells coding agents how your interface should look. Google's spec is alpha, and the license is Apache 2.0.", 'answer': "DESIGN.md is a file that tells coding agents how your interface should look.", 'related': [('/guides/stitch-cli-design-skills/', 'Stitch CLI'), ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers'), ('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/claude-design/', 'Claude Design'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/guides/ad-swipe-file/', 'Ad swipe file'), ('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames')], 'build': design_md, 'deck': 'What DESIGN.md is, from the Google spec, plus cataloged examples.'},
    {'path': '/guides/frontend-design-skill/', 'nav': 'Frontend design skill', 'title': 'Frontend design skill guide', 'h1': 'Frontend design skill for interface work', 'quick_heading': 'Which frontend design skills should I open first?', 'quick_answer': 'Start with Anthropic Skills, then compare Impeccable, UI UX Pro Max, and Taste Skill. Each card opens the catalog listing for that skill.', 'related_heading': 'Related guides', 'related_answer': 'These pages cover nearby jobs: DESIGN.md, Claude skills for marketing, and other design-skill comparisons. Open the frontend-design comparison when that is the next job.', 'meta': "A frontend design skill is a SKILL.md for UI work. Compare Anthropic's file with Impeccable, UI UX Pro Max, and Taste Skill.", 'answer': "A frontend design skill is a SKILL.md for distinctive UI, and Anthropic's file is Apache 2.0. Impeccable, UI UX Pro Max, and Taste Skill are separate options.", 'related': [('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison'), ('/guides/design-md/', 'DESIGN.md'), ('/guides/claude-design/', 'Claude Design'), ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames'), ('/guides/ad-swipe-file/', 'Ad swipe file'), ('/guides/agent-skills-directory/', 'Agent skills directory')], 'build': frontend, 'deck': "Anthropic's frontend-design skill beside cataloged alternatives.", 'json': True},
    {'path': '/guides/mobbin-alternatives/', 'nav': 'Mobbin alternatives', 'title': 'Mobbin alternatives compared', 'h1': 'Mobbin alternatives for screens and flows', 'quick_heading': 'Which Mobbin alternatives should I open first?', 'quick_answer': 'Start with Inspicado for a free library of screens, flows, websites, and creator ads. The other cards open catalog listings for Refero, ScreensDesign, and the other compared libraries.', 'related_heading': 'Related guides', 'related_answer': 'These pages cover Mobbin MCP setup, app libraries, and other design MCP servers. Open the Mobbin MCP guide when you need client setup steps.', 'meta': 'Inspicado, Refero, ScreensDesign, Nicelydone, Page Flows, Appshots, Pttrns, and Appllama are Mobbin alternatives for app and web UI.', 'answer': 'Inspicado is a free library of app screens, flows, websites, and creator ads. Other Mobbin alternatives include Refero, ScreensDesign, Nicelydone, and Appllama, which publish an MCP.', 'updated': '2026-12-24', 'related': [('/guides/mobbin-mcp/', 'Set up the Mobbin MCP'), ('/libraries/apps/', 'App libraries'), ('/collections/product-ui/', 'Product UI'), ('/collections/motion-interactions/', 'Motion and interaction'), ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers'), ('/guides/design-md/', 'DESIGN.md'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/guides/ad-swipe-file/', 'Ad swipe file'), ('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames'), ('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison')], 'build': mobbin_alts, 'deck': 'Inspicado first, then Mobbin and seven cataloged UI libraries.', 'json': True},
]

GROUPS = {
    '/guides/claude-skills-for-marketing/': [],
    '/guides/ad-swipe-file/': ['the-artoo-swipe-file', 'sprites-ads-library', 'swipe-worthy', 'motion-creative-strategy-library', 'meta-ad-library', 'tiktok-creative-center-top-ads', 'billo-creative-insider', 'foreplay', 'swipekit', 'gethookd', 'trendtrack'],
    '/guides/design-inspiration-mcp/': ['inspicado', 'mobbin', 'inspo-mcp', 'a1-gallery', 'curated', 'details-so', 'one-page-love', 'landingfolio', 'refero', 'savee', 'devault-design-md', 'penpot', 'mcp-for-blender', 'mcp-reference-servers'],
    '/compare/remotion-vs-hyperframes/': ['remotion', 'hyperframes', 'video-shotcraft', 'lemo-opuscar', 'img2threejs'],
    '/compare/impeccable-vs-ui-ux-pro-max/': ['impeccable', 'ui-ux-pro-max', 'taste-skill', 'ui-skills', 'anthropic-skills', 'curated'],
    '/guides/design-md/': ['getdesign-md', 'getdesign-ai', 'devault-design-md', 'inspo-mcp', 'curated', 'katagami', 'ui-ux-pro-max'],
    '/guides/frontend-design-skill/': ['anthropic-skills', 'impeccable', 'ui-ux-pro-max', 'taste-skill', 'ui-skills', 'curated', 'skills-sh', 'awesome-agent-skills'],
    '/guides/mobbin-alternatives/': ['inspicado', 'mobbin', 'refero', 'ui-sources', 'nicelydone', 'page-flows', 'appshots', 'pttrns', 'appllama', 'saasframe', '60fps-design', 'detail', 'adapty-paywall-library', 'paywall-screens-superwall', 'paywallpro', 'before-click'],
    '/guides/what-is-a-swipe-file/': list(SWIPE_SLUGS),
    '/guides/facebook-ad-examples/': list(FACEBOOK_SLUGS) + ['tiktok-creative-center-top-ads'],
    '/guides/creative-brief-template/': ['meta-ad-library', 'the-artoo-swipe-file', 'foreplay'],
}

def mentions():
    found = {}
    groups = GROUPS
    for path, slugs in groups.items():
        label = next(p['nav'] for p in PAGES if p['path'] == path)
        for slug in slugs:
            found.setdefault(slug, []).append((path, label))
    return found

def guide_links(key):
    pairs = GUIDE_LINKS.get(key, [])
    if not pairs:
        return ''
    return ' ' + ' '.join(f'<a href="{E(href)}">{E(label)}</a>' for href, label in pairs)

def blender_copy():
    answer = 'MCP for Blender is a third-party MIT addon and MCP server for creating and editing a 3D scene. It is not a Blender Foundation product.'
    title = 'Blender MCP: MCP for Blender for Coding Agents'
    meta = 'A third-party Blender addon and MCP server for coding agents. It is not a Blender Foundation product.'
    answer_ok('mcp-for-blender', answer)
    return title, meta, answer

def check_page(path, html_text):
    lowered = html_text.lower()
    for name in DEFERRED:
        if name.lower() in lowered:
            raise SystemExit(f'{path} contains deferred or excluded name {name}')
    if re.search(r'\bstars?\b', html_text):
        raise SystemExit(f'{path} contains a star count')
    if re.search(r'search volume|\bCPC\b|DataForSEO|searches/mo', html_text):
        raise SystemExit(f'{path} contains a search-volume figure')
    if 'Bassline' in html_text:
        raise SystemExit(f'{path} mentions Bassline')
    from display import voice_violations
    banned = voice_violations(html_text)
    if banned:
        raise SystemExit(f'{path} breaks the voice rule: {", ".join(banned)}')

def publish(B):
    global RES, LLMS, COMPARISONS
    RES = {r['slug']: r for r in B.RES}
    cards = []
    compare = []
    comparisons = []
    for page in PAGES:
        body, schemas, md, faqs = page['build'](B)
        page_shell(B, page, body + faqs, schemas, md)
        written = (B.OUT / page['path'].strip('/') / 'index.html').read_text()
        check_page(page['path'], written)
        if page['path'].startswith('/guides/'):
            cards.append((page['path'], page['nav'], page['deck']))
        else:
            compare.append(page)
            comparisons.append((page['path'], page['h1'], page['meta']))
    # Compare index is a WebPage. Its ItemList is not a collection of resource cards.
    items = ''.join(f'<a class="guide-card" href="{E(p["path"])}"><h2>{E(p["nav"])}</h2><p>{E(p["deck"])}</p><span class="text-link">Read the comparison</span></a>' for p in compare)
    listing = item_list('Comparisons', [(p['nav'], B.SITE + p['path']) for p in compare])
    body = f'<div class="page-width">{B.breadcrumbs([("Home","/"),("Compare",None)])}</div><section class="text-hero page-width"><h1>Compare cataloged tools</h1><p class="tldr">Side-by-side notes on cataloged creative tools.</p></section><div class="prose page-width"><div class="guide-grid">{items}</div></div>'
    B.write('/compare/index.html', B.layout('Compare', 'Side-by-side notes on cataloged creative tools.', body, '/compare/', [B.crumb_schema([('Home', '/'), ('Compare', None)]), listing], document_title='Compare Creative Tools'))
    LLMS = ''
    COMPARISONS = comparisons
    return cards

# Registered after PAGES so this guide stays an appended entry.
# GROUPS feeds the shared quick picks and the resource-page backlinks.
from agent_skills_directory import PAGE as AGENT_SKILLS_PAGE, SLUGS as AGENT_SKILLS_SLUGS
from claude_design_guide import PAGE as CLAUDE_DESIGN_PAGE, SLUGS as CLAUDE_DESIGN_SLUGS, PICK_SLUGS as CLAUDE_DESIGN_PICKS
from stitch_cli_guide import PAGE as STITCH_CLI_PAGE, SLUGS as STITCH_CLI_SLUGS, PICK_SLUGS as STITCH_CLI_PICKS
from do_agent_skills_help_guide import PAGE as SKILLS_HELP_PAGE, SLUGS as SKILLS_HELP_SLUGS, PICK_SLUGS as SKILLS_HELP_PICKS
from claude_skills_marketing import MENTION_SLUGS as MARKETING_SLUGS, PICKS as MARKETING_PICKS
from mobbin_mcp_guide import PAGE as MOBBIN_MCP_PAGE, LIBRARY_SLUGS as MOBBIN_MCP_LIBRARIES
from twentyfirst_mcp_guide import PAGE as TWENTYFIRST_MCP_PAGE, LIBRARY_SLUGS as TWENTYFIRST_MCP_LIBRARIES
from ai_ugc_ad_workflow import PAGE as AI_UGC_PAGE, LIBRARY_SLUGS as AI_UGC_LIBRARIES
from static_meta_ad_workflow import PAGE as STATIC_META_PAGE, LIBRARY_SLUGS as STATIC_META_LIBRARIES
from lifecycle_email_workflow import PAGE as LIFECYCLE_EMAIL_PAGE, LIBRARY_SLUGS as LIFECYCLE_EMAIL_LIBRARIES
from landing_page_workflow import PAGE as LANDING_PAGE_PAGE, LIBRARY_SLUGS as LANDING_PAGE_LIBRARIES
from video_product_ad_workflow import PAGE as VIDEO_AD_PAGE, LIBRARY_SLUGS as VIDEO_AD_LIBRARIES
from app_onboarding_paywall_workflow import PAGE as APP_ONBOARDING_PAGE, LIBRARY_SLUGS as APP_ONBOARDING_LIBRARIES
from higgsfield_mcp_guide import PAGE as HIGGSFIELD_MCP_PAGE, LIBRARY_SLUGS as HIGGSFIELD_MCP_LIBRARIES
from skills_sh_malware_guide import PAGE as SKILLS_SH_MALWARE_PAGE, SLUGS as SKILLS_SH_MALWARE_SLUGS, PICK_SLUGS as SKILLS_SH_MALWARE_PICKS
PAGES.append(AGENT_SKILLS_PAGE)
PAGES.append(CLAUDE_DESIGN_PAGE)
PAGES.append(STITCH_CLI_PAGE)
PAGES.append(SKILLS_HELP_PAGE)
PAGES.append(MOBBIN_MCP_PAGE)
PAGES.append(TWENTYFIRST_MCP_PAGE)
PAGES.append(AI_UGC_PAGE)
PAGES.append(STATIC_META_PAGE)
PAGES.append(LIFECYCLE_EMAIL_PAGE)
PAGES.append(LANDING_PAGE_PAGE)
PAGES.append(VIDEO_AD_PAGE)
PAGES.append(APP_ONBOARDING_PAGE)
PAGES.append(HIGGSFIELD_MCP_PAGE)
PAGES.append(SKILLS_SH_MALWARE_PAGE)
PAGES.append(SWIPE_PAGE)
PAGES.append(FACEBOOK_PAGE)
PAGES.append(BRIEF_PAGE)
GROUPS[AGENT_SKILLS_PAGE['path']] = list(AGENT_SKILLS_SLUGS)
GROUPS[CLAUDE_DESIGN_PAGE['path']] = list(CLAUDE_DESIGN_SLUGS)
GROUPS[STITCH_CLI_PAGE['path']] = list(STITCH_CLI_SLUGS)
GROUPS[SKILLS_HELP_PAGE['path']] = list(SKILLS_HELP_SLUGS)
GROUPS[MOBBIN_MCP_PAGE['path']] = list(MOBBIN_MCP_LIBRARIES)
PICKS[CLAUDE_DESIGN_PAGE['path']] = list(CLAUDE_DESIGN_PICKS)
PICKS[STITCH_CLI_PAGE['path']] = list(STITCH_CLI_PICKS)
PICKS[SKILLS_HELP_PAGE['path']] = list(SKILLS_HELP_PICKS)
PICKS[TWENTYFIRST_MCP_PAGE['path']] = list(TWENTYFIRST_MCP_LIBRARIES)
GROUPS[AI_UGC_PAGE['path']] = list(AI_UGC_LIBRARIES)
PICKS[AI_UGC_PAGE['path']] = list(AI_UGC_LIBRARIES)
GROUPS[STATIC_META_PAGE['path']] = list(STATIC_META_LIBRARIES)
PICKS[STATIC_META_PAGE['path']] = list(STATIC_META_LIBRARIES)
GROUPS[LIFECYCLE_EMAIL_PAGE['path']] = list(LIFECYCLE_EMAIL_LIBRARIES)
PICKS[LIFECYCLE_EMAIL_PAGE['path']] = list(LIFECYCLE_EMAIL_LIBRARIES)
GROUPS[LANDING_PAGE_PAGE['path']] = list(LANDING_PAGE_LIBRARIES)
PICKS[LANDING_PAGE_PAGE['path']] = list(LANDING_PAGE_LIBRARIES)
GROUPS[VIDEO_AD_PAGE['path']] = list(VIDEO_AD_LIBRARIES)
PICKS[VIDEO_AD_PAGE['path']] = list(VIDEO_AD_LIBRARIES)
GROUPS[APP_ONBOARDING_PAGE['path']] = list(APP_ONBOARDING_LIBRARIES)
PICKS[APP_ONBOARDING_PAGE['path']] = list(APP_ONBOARDING_LIBRARIES)
GROUPS[HIGGSFIELD_MCP_PAGE['path']] = list(HIGGSFIELD_MCP_LIBRARIES)
PICKS[HIGGSFIELD_MCP_PAGE['path']] = list(HIGGSFIELD_MCP_LIBRARIES)
GROUPS[SKILLS_SH_MALWARE_PAGE['path']] = list(SKILLS_SH_MALWARE_SLUGS)
PICKS[SKILLS_SH_MALWARE_PAGE['path']] = list(SKILLS_SH_MALWARE_PICKS)
_quick_picks = quick_picks

def quick_picks(B, path, heading='Which resources should I open first?', answer=None):
    if path in (MOBBIN_MCP_PAGE['path'], BRIEF_PAGE['path']):
        return ''
    page = next((item for item in PAGES if item['path'] == path), {})
    return _quick_picks(B, path, page.get('quick_heading', heading), page.get('quick_answer', answer))
GROUPS['/guides/claude-skills-for-marketing/'] = list(MARKETING_SLUGS)
PICKS['/guides/claude-skills-for-marketing/'] = [slug for slug, _job in MARKETING_PICKS]
PICKS['/guides/what-is-a-swipe-file/'] = list(SWIPE_SLUGS)
PICKS['/guides/facebook-ad-examples/'] = list(FACEBOOK_SLUGS)
