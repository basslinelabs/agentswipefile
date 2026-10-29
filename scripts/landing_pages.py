"""Editorial guide and comparison pages. Facts are filled from the catalog at build time."""
from pathlib import Path
import html
import re
import json
from display import public_text, mark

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
    'ads': [('/guides/ad-swipe-file/', 'Compare ad swipe files')],
    'ugc': [('/guides/ad-swipe-file/', 'Compare ad swipe files')],
    'websites': [('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers')],
    'apps': [('/guides/mobbin-alternatives/', 'Mobbin alternatives'), ('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers')],
    'context': [('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/design-md/', 'DESIGN.md')],
    'agent-skills': [('/guides/agent-skills-directory/', 'Agent skills directory'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison')],
    'design-context': [('/guides/design-md/', 'DESIGN.md'), ('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers')],
    'motion-interactions': [('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames')],
    'repos': [('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames')],
    'product-ui': [('/guides/mobbin-alternatives/', 'Mobbin alternatives'), ('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers')],
    'design-systems': [('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison'), ('/guides/design-md/', 'DESIGN.md')],
    'landing-pages': [('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers')],
    'website-sections': [('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers')],
}
LLMS = ''
BY_PATH = {}

def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.-]*", text)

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
    if name == 'summary': return clean(pricing['summary'])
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

def saves_own(slug):
    r = resource(slug)
    text = ' '.join([r['description'], r['editorialNote'], *r['bestFor']]).lower()
    return bool(re.search(r'\bsav(?:e|ing)\b|\borganiz', text))

def plans(slug):
    rows = []
    for plan in resource(slug)['workflow']['pricing']['plans']:
        billing = re.sub(r'/mo\b', '/month', plan['billing'])
        rows.append(f"{plan['name']}: {plan['price']}. {billing}.")
    return ' '.join(rows) if rows else 'No plan rows on the record.'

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
    caps = []
    for key, fact in r['workflow']['capabilities'].items():
        if fact.get('status') == 'not_established': continue
        caps.append(f"{key}: {cap_phrase(slug, key)}")
    cap_html = ''.join(f'<li>{E(item)}</li>' for item in caps) or '<li>No documented connector on the record.</li>'
    limit_html = ''.join(f'<li>{E(item)}</li>' for item in limits(slug))
    ints = []
    for item in r['workflow']['integrations']:
        if item.get('scope') == 'resource' and item.get('status') == 'documented':
            ints.append(f"<li>{E(item['label'])}: {E(clean(item.get('requirements') or ''))}</li>")
    price = r['workflow']['pricing']
    icon = f'<img class="vendor-icon" src="{E(r["icon"])}" width="27" height="27" alt="">' if r.get('icon') else ''
    body = f'''<h3 id="{E(slug)}">{icon}{E(r["name"])}</h3>
<p>{E(clean(r["description"]))}</p>
<p>{E(clean(r["editorialNote"]))}</p>
<p>Pricing summary, as listed on {E(r["checkedAt"])}. Scope: {E(price.get("scope") or "not established")}. {E(clean(price["summary"]))}</p>
<p>{E(plans(slug))}</p>
<ul>{cap_html}</ul>
<p>Clients named on the record: {E(clients(slug))}.</p>
{('<ul>'+limit_html+'</ul>') if limit_html else ''}
{('<ul>'+''.join(ints)+'</ul>') if ints else ''}
<p><a href="/resources/{slug}/">Resource page</a> · <a href="{E(r["outboundUrl"])}" target="_blank" rel="noopener">Official source</a> · <a href="{E(price["sourceUrl"])}" target="_blank" rel="noopener">Pricing source</a></p>'''
    text = f'### {r["name"]}\n\n{clean(r["description"])}\n\n{clean(r["editorialNote"])}\n\n{clean(price["summary"])}\n\nResource: /resources/{slug}/\n'
    return body, text

def cell(slug, column):
    if column == 'name':
        r = resource(slug)
        icon = f'<img class="vendor-icon" src="{E(r["icon"])}" width="27" height="27" alt="">' if r.get('icon') else ''
        return f'<span class="name-cell">{icon}<a href="/resources/{slug}/">{E(r["name"])}</a></span>'
    if column == 'kind': return E(resource(slug)['kind'])
    if column == 'job': return E('; '.join(resource(slug)['bestFor']))
    if column == 'skill': return mark(E(cap_phrase(slug, 'skills')))
    if column == 'mcp': return mark(E(cap_phrase(slug, 'mcp')))
    if column == 'api': return mark(E(cap_phrase(slug, 'api')))
    if column == 'clients': return E(clients(slug))
    if column == 'price': return E(clean(resource(slug)['workflow']['pricing']['summary']) + f" As listed on {resource(slug)['checkedAt']}.")
    if column == 'checked': return E(resource(slug)['checkedAt'])
    if column == 'save': return mark('Described on the record' if saves_own(slug) else 'Not established')
    if column == 'spec': return mark('Not stated')
    if column == 'free':
        value = resource(slug)['workflow']['pricing'].get('freeAccess')
        return mark({True: 'Free access documented', False: 'Free access not included', None: 'Not established'}[value])
    raise SystemExit(column)

HEADINGS = {
    'name': 'Name', 'kind': 'Type', 'job': 'What the record says it helps with', 'skill': 'Agent skill',
    'mcp': 'MCP', 'api': 'API', 'clients': 'Clients named', 'price': 'Price summary', 'checked': 'Record checked',
    'save': 'Save or organize, as described', 'spec': "Follows Google's spec?", 'free': 'Free access on the record',
}

def table(slugs, columns):
    head = ''.join(f'<th scope="col">{E(HEADINGS[column])}</th>' for column in columns)
    body = []
    for slug in slugs:
        body.append('<tr>' + ''.join(f'<td>{cell(slug, column)}</td>' for column in columns) + '</tr>')
    return f'<div class="compare-wrap"><table class="compare-table"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'

def versus(left, right, rows):
    html_rows = [f'<tr><th scope="row">{E(label)}</th><td>{fill(a)}</td><td>{fill(b)}</td></tr>' for label, a, b in rows]
    return f'<div class="compare-wrap"><table class="compare-table"><thead><tr><th scope="col">Attribute</th><th scope="col">{E(resource(left)["name"])}</th><th scope="col">{E(resource(right)["name"])}</th></tr></thead><tbody>{"".join(html_rows)}</tbody></table></div>'

def item_list(name, entries):
    return {'@type': 'ItemList', 'name': name, 'numberOfItems': len(entries), 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': label, 'url': url} for i, (label, url) in enumerate(entries, 1)
    ]}

def faq_schema(pairs):
    return {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in pairs
    ]}

def article(B, h1, answer):
    return {'@type': 'Article', 'headline': h1, 'description': answer, 'author': {'@id': B.SITE + '/#publisher'}, 'publisher': {'@id': B.SITE + '/#publisher'}}

def related_html(links):
    return '<section><h2>Related on this site</h2><ul>' + ''.join(f'<li><a href="{E(href)}">{E(label)}</a></li>' for href, label in links) + '</ul></section>'

def with_toc(body):
    titles = []
    def repl(match):
        titles.append(plain(match.group(1)))
        return f'<h2 id="s{len(titles)}">{match.group(1)}</h2>'
    body = re.sub(r'<h2>(.*?)</h2>', repl, body)
    if len(titles) < 2:
        return body
    nav = '<nav class="page-toc" aria-label="On this page">' + ''.join(f'<a href="#s{i}">{E(title)}</a>' for i, title in enumerate(titles, 1)) + '</nav>'
    return nav + body

def quick_picks(B, path):
    slugs = GROUPS.get(path, [])
    if not slugs:
        return ''
    cards = []
    for slug in slugs:
        r = resource(slug)
        icon = f'<img class="vendor-icon" src="{E(r["icon"])}" width="27" height="27" alt="">' if r.get('icon') else ''
        cards.append(f'<a class="quick-pick" href="/resources/{slug}/">{B.image(r, "quick-pick-shot", thumb=True)}<span class="quick-pick-meta">{icon}<strong>{E(r["name"])}</strong><em>{E(clean(r["description"]))}</em></span></a>')
    return '<section class="quick-picks"><h2>Quick picks</h2><div class="quick-pick-row">' + ''.join(cards) + '</div></section>'

def page_shell(B, page, body, schemas, md):
    path = page['path']
    crumb = [('Home', '/'), ('Field notes', '/guides/'), (page['nav'], None)] if path.startswith('/guides/') else [('Home', '/'), ('Compare', '/compare/'), (page['nav'], None)]
    hero = f'''<div class="page-width">{B.breadcrumbs(crumb)}</div><section class="text-hero page-width"><h1>{E(page["h1"])}</h1><p class="direct-answer tldr">{E(page["answer"])}</p><p class="checked-line">Last checked {CHECKED}.</p><p class="callout">{E(page["method"])}</p>{B.editorial_byline()}</section><div class="prose page-width">{with_toc(quick_picks(B, path) + body)}{related_html(page["related"])}</div>'''
    B.write(path + 'index.html', B.layout(page['h1'], page['meta'], hero, path, [B.crumb_schema(crumb), article(B, page['h1'], page['answer']), *schemas], document_title=page['title']))
    md_path = path.rstrip('/') + '.md'
    B.write(md_path, f'# {page["h1"]}\n\n{page["answer"]}\n\nLast checked {CHECKED}.\n\n{page["method"]}\n\n{md}\n')
    count = len(words(page['answer']))
    if not 40 <= count <= 60:
        raise SystemExit(f'{path} direct answer is {count} words')
    BY_PATH[path] = page

# Page bodies are built by functions so catalog placeholders stay in one place.

def claude(B):
    slugs = ['marketing-skills', 'before-click', 'anthropic-skills', 'awesome-agent-skills', 'skills-sh', 'marketing-mcp', 'hookest', 'foreplay', 'gethookd', 'trendtrack']
    columns = ['name', 'kind', 'job', 'skill', 'mcp', 'clients', 'free', 'price', 'checked']
    intro = '''<section><h2>What a Claude skill is, and what it is not</h2>
<p>On this site, a skill is a documented instruction folder. An MCP server is a documented connector. A prompt library is a set of prompts. Those are different records, and a documented connection was not run.</p>
<table class="compare-table"><thead><tr><th>Kind</th><th>What the catalog means</th><th>Example</th></tr></thead><tbody>
<tr><td>Skill</td><td>Instructions a host can read</td><td><a href="/resources/marketing-skills/">Marketing Skills</a></td></tr>
<tr><td>MCP</td><td>A connector the vendor documents</td><td><a href="/resources/foreplay/">Foreplay</a></td></tr>
<tr><td>Prompt library</td><td>Prompts, without a documented connector</td><td><a href="/resources/adpromptlab/">AdPromptLab</a></td></tr>
</tbody></table>
<p>Anthropic Skills is the official examples repository in the catalog. Awesome Agent Skills and skills.sh are directories. Marketing Skills is a public GitHub collection whose summary says to read the current license.</p></section>'''
    setup = '''<section><h2>A simple DTC setup</h2>
<p>For copy, start with Marketing Skills and keep the claims your own. For paid social, use an ad record that documents an MCP, such as Foreplay, GetHookd, or TrendTrack, and read the plan limits on that record. For app screenshots and paywalls, before.click documents a skill and a public gallery. Paid tiers for before.click are not established.</p>
<p>Before you install, read the source, the license, and what the skill can run. Records that flag an install say to read the source first. The free <a href="/skill/">Agent Swipe File skill</a> only shortlists this directory. It does not install these tools.</p></section>'''
    blocks = []
    md = ['## Shortlist', '']
    for slug in slugs:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    prompt = resource_block('adpromptlab')[0]
    body = intro + '<section class="compare-section"><h2>The shortlist at a glance</h2><p>The order is a reading order for DTC research. It is not a rank.</p>' + table(slugs, columns) + '</section><section><h2>Records in the shortlist</h2>' + ''.join(blocks) + '<h3>AdPromptLab</h3>' + prompt + '</section>' + setup
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in slugs]
    faqs = [
        ('What are the best Claude skills for marketing?', 'This page does not rank skills. {{marketing-skills.link}} is a public collection for copy and content work. {{anthropic-skills.link}} is the official examples repository, and its summary says many skills are Apache 2.0 while document skills are source-available. Pair a skill with an ad record that documents an MCP, such as {{foreplay.link}}.'),
        ('How do I add a marketing skill to Claude Code?', 'This directory did not run an installer, and the records do not share one command. {{anthropic-skills.link}} names Claude Code as a documented client. Read that README and the skill folder, and read the source where the record says an install needs a closer look.'),
        ('What is the difference between a Claude skill and an MCP server?', 'A skill is instructions the agent reads. An MCP server is a connector the vendor documents. {{marketing-skills.link}} documents a skill and does not document an MCP. {{foreplay.link}} documents an MCP and does not document a skill.'),
        ('Are there free Claude skills for marketing on GitHub?', '{{marketing-skills.link}} publishes instructions in a public GitHub repository, and the summary says to read the current license. {{awesome-agent-skills.link}} is a public MIT list. Free to read is not a license for every tool a list links to.'),
        ('Can Claude skills help with Meta ads or ad creative?', 'No record in this shortlist is only a Meta ads skill. {{gethookd.link}} documents ad references, and its pricing display says API and MCP depend on tier and billing cycle. {{meta-ad-library.link}} is the official library. An active ad is not proof that it performed.'),
        ('Do Claude skills work in Codex, Cursor, or other agents?', '{{anthropic-skills.link}} names Claude Code and Claude. {{skills-sh.link}} names Claude, Cursor, Codex, GitHub Copilot, Windsurf, Gemini, and Cline. A client list is what the record documents. This directory did not test those hosts.'),
        ('Is it safe to install a Claude skill from GitHub?', 'Read the files and the license first. {{anthropic-skills.link}} and {{awesome-agent-skills.link}} say to read the files before an install. This directory did not install them. Keep your own product claims and brand assets.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    return body, [item_list('Claude skills for marketing shortlist', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def faq_html(faqs):
    return '<section><h2>FAQ</h2>' + ''.join(f'<article class="faq-item"><h3>{E(q)}</h3><p>{a}</p></article>' for q, a in faqs) + '</section>'

def ads(B):
    browse = ['the-artoo-swipe-file', 'sprites-ads-library', 'swipe-worthy', 'motion-creative-strategy-library', 'meta-ad-library', 'tiktok-creative-center-top-ads', 'billo-creative-insider']
    tools = ['foreplay', 'swipekit', 'gethookd', 'trendtrack']
    columns = ['name', 'free', 'save', 'mcp', 'api', 'clients', 'price', 'checked']
    intro = '''<section><h2>Browse a library, or save your own</h2>
<p>Official libraries show what a platform publishes. Other records are study libraries. A save-or-organize cell is filled only when the description, editorial note, or best-for lines say save or organize. Otherwise the cell stays "Not established".</p>
<p>The <a href="/libraries/ads/">ads library</a> is the full catalog list. <a href="/guides/choose-ad-inspiration/">Choosing an ad reference</a> is the research method. This page is the swipe-file job.</p></section>'''
    blocks = []
    md = []
    for slug in browse + tools:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>The comparison</h2>' + table(browse + tools, columns) + '</section><section><h2>Records</h2>' + ''.join(blocks) + '</section>'
    lists = [
        item_list('Ad libraries to browse', [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in browse]),
        item_list('Ad tools with a documented connector or a described save workflow', [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in tools]),
    ]
    faqs = [
        ('What is an ad swipe file?', 'An ad swipe file is a set of ads you study before writing a new brief. {{the-artoo-swipe-file.link}} describes DTC static ads by format, awareness level, and emotion. {{meta-ad-library.link}} is the official place to inspect ads a brand is running. Studying an ad is not permission to copy it.'),
        ('Where can I find good DTC ad examples for free?', '{{the-artoo-swipe-file.link}} documents a free email-gated library. {{sprites-ads-library.link}} documents a free reference library, with the parent product priced separately. {{meta-ad-library.link}} and {{tiktok-creative-center-top-ads.link}} document free access, and the pricing scope is not established. This page does not rank the examples.'),
        ('What is the best tool to save Facebook and Instagram ads?', 'There is no winner on this page. {{foreplay.link}} describes saving paid-social references, and its summary lists Basic at the price on the record. {{swipekit.link}} describes saving ads into boards, and its price is not established. {{gethookd.link}} describes organizing boards. Check the current plan before you rely on a connector.'),
        ('Is there a free alternative to Foreplay for saving ads?', 'A free browse library is not the same as a tool that saves your own file. {{meta-ad-library.link}} documents free access for looking up ads. A free way to save and tag your own ads is not established on these records.'),
        ('Where can I find static ad examples for ecommerce brands?', '{{the-artoo-swipe-file.link}} is the DTC static-ad record. {{motion-creative-strategy-library.link}} is a creative-strategy library, and its pricing scope is the wider vendor product, so those prices are not a library fee. {{swipe-worthy.link}} is an annotated archive, and its price is not established.'),
        ('Can I connect my ad swipe file to ChatGPT or Claude?', 'Only where the record says so. {{foreplay.link}} names ChatGPT and Claude. {{gethookd.link}} names Claude, ChatGPT, Gemini, Cursor, and Perplexity. {{swipekit.link}} documents an MCP and an API and names no clients. None of these connections was tested.'),
        ('Is it OK to copy ads from a swipe file?', 'No. Use a reference to study the structure, then write from your own product facts. The original advertiser keeps the copy, claims, and assets. An active ad does not show that it was profitable.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    return body, lists + [faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def design_mcp(B):
    slugs = ['mobbin', 'inspo-mcp', 'a1-gallery', 'curated', 'details-so', 'one-page-love', 'landingfolio', 'refero', 'savee', 'devault-design-md', 'penpot', 'mcp-for-blender', 'mcp-reference-servers']
    columns = ['name', 'job', 'mcp', 'skill', 'clients', 'price', 'checked']
    penpot = external('design-inspiration-mcp', 'https://help.penpot.app/mcp/', 'Penpot MCP help')
    intro = f'''<section><h2>What a design inspiration MCP does</h2>
<p>These servers are documented ways for an agent to reach references or a design file. A screen library, a DESIGN.md file, and an editable design file are different jobs. This directory did not connect to any server.</p>
<p>Mobbin MCP is the lead because the Mobbin record documents an MCP, and the Pro plan limits say MCP beta usage terms can change. The order below groups jobs. It is not a quality rank.</p></section>
<section><h2>Penpot MCP</h2>
<p>Penpot's current MCP is documented at {penpot}. The Penpot record covers that help page. Only the older github.com/penpot/penpot-mcp repository was archived, on 2026-02-03. The help page says a connected agent can create, rename, move, delete, and restyle the focused page. That edit access was not tested.</p></section>'''
    blocks = []
    md = ['## Penpot', 'Current docs: https://help.penpot.app/mcp/. The older penpot-mcp repository was archived on 2026-02-03.', '']
    for slug in slugs:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>The comparison</h2>' + table(slugs, columns) + '</section><section><h2>Records</h2>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the best MCP server for design inspiration?', 'There is no single best server on this page. {{mobbin.link}} documents an MCP for app screens, with beta usage terms that can change. {{inspo-mcp.link}} documents a free hosted MCP. {{refero.link}} documents MCP on paid plans. Pick by the reference you need.'),
        ('Is there a free design inspiration MCP for Claude or Cursor?', '{{inspo-mcp.link}} documents a free hosted MCP with noauth, and it names Claude and Cursor. {{a1-gallery.link}} documents a free MCP allowance and a paid allowance. Free access for {{mobbin.link}} MCP is not established. A documented client was not tested.'),
        ('Does Mobbin have an MCP server?', 'Yes. The {{mobbin.link}} record documents an MCP, and the Pro plan limits say MCP beta usage terms can change. API access is planned, not documented as available. The clients named are ChatGPT, Claude, Cursor, and Figma.'),
        ('How do I give Claude Code real website references when it builds a page?', 'Use a record that documents website references and an MCP. {{inspo-mcp.link}}, {{a1-gallery.link}}, {{curated.link}}, {{details-so.link}}, {{one-page-love.link}}, and {{landingfolio.link}} are the website records on this page. Read the plan and sign-in lines on each record. This page did not connect one.'),
        ('What is a DESIGN.md file, and which MCPs provide one?', 'DESIGN.md is a separate format, explained in the <a href="/guides/design-md/">DESIGN.md guide</a>. {{devault-design-md.link}} documents a DESIGN.md library, with MCP on the paid plan. {{inspo-mcp.link}} and {{curated.link}} also document DESIGN.md context. Whether a file follows the Google spec is not stated on these records.'),
        ('Is there a Figma MCP alternative that is open source?', 'This catalog has no official Figma MCP entry, so this page does not describe one. {{penpot.link}} is an MPL-2.0 design tool with a documented MCP. Its older penpot-mcp repository was archived on 2026-02-03. The current help page is the one linked above.'),
        ('Can a design MCP change my files?', 'Only the Penpot record says so. Its limitation says the agent can create, rename, move, delete, and restyle the focused page. The other records on this page do not say they edit your files. None of this was tested.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in slugs]
    return body, [item_list('Design inspiration MCP records, grouped by job, not ranked', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def remotion(B):
    rows = [
        ('What you write', '{{remotion.description}}', '{{hyperframes.description}}'),
        ('License and price', '{{remotion.summary}} {{remotion.display}}', '{{hyperframes.display}} {{hyperframes.summary}}'),
        ('Agent skills', '{{remotion.skills}} The skills repository is cited on the record. Its license is not established.', '{{hyperframes.skills}} The record says install was not run.'),
        ('MCP', '{{remotion.mcp}} The record says the MCP is deprecated. Do not treat it as a current connector.', '{{hyperframes.mcp}}'),
        ('Clients named', '{{remotion.clients}}', '{{hyperframes.clients}}'),
        ('Record checked', '{{remotion.checked}}', '{{hyperframes.checked}}'),
    ]
    skills = ['video-shotcraft', 'lemo-opuscar', 'img2threejs']
    intro = '''<section><h2>Remotion Claude skill</h2>
<p>The Remotion record cites github.com/remotion-dev/skills and says the install was not run. That citation is the Remotion Claude skill covered here. The same record says the skills repository has no LICENSE file established. Remotion itself is not described as open source. The free license is an eligibility test for individuals, non-profits, non-commercial evaluation, and for-profits up to three employees.</p>
<p>HyperFrames is published by HeyGen. Its README comparison with Remotion is the project's own comparison, not an independent test. Studio and HeyGen media prices are not established.</p></section>'''
    blocks = []
    md = []
    for slug in ['remotion', 'hyperframes', *skills]:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>Side by side</h2><p>These rows are attributes. They do not pick a winner.</p>' + versus('remotion', 'hyperframes', rows) + '</section><section><h2>Cataloged skills and alternatives</h2><p>Only cataloged projects are listed. This directory did not render a video.</p>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the difference between Remotion and HyperFrames?', '{{remotion.link}} is a React framework for video. {{hyperframes.link}} renders HTML, CSS, and seekable animation to MP4. Both document agent skills. The Remotion MCP is needs review and the record calls it deprecated. HyperFrames MCP is not established.'),
        ('Is Remotion free for commercial use?', 'The record describes a free license for eligible entities, including for-profits of up to three people. Larger teams use paid licenses. The summary lists Automators, Creators, and Enterprise prices. Free use is an eligibility test, not a promise that every company qualifies.'),
        ('Is HyperFrames open source?', 'The {{hyperframes.link}} record describes an Apache-2.0 framework and says HeyGen publishes the repository. Studio and HeyGen media prices were not on the pages reviewed. Apache-2.0 describes the framework license, not a hosted studio plan.'),
        ('Can Claude Code make videos with Remotion?', 'The Remotion record documents skills and names Claude Code among the clients on its skills material. The Remotion Claude skill repository is cited there. This directory did not install the skill or render a video.'),
        ('Does Remotion have an MCP server?', 'The record status is needs review, and a limitation says the MCP is deprecated. Do not treat it as a current connector. Use the documented skills path, and read it before installing.'),
        ('What are the best open-source alternatives to Remotion?', 'This page does not rank alternatives. Cataloged projects are {{video-shotcraft.link}}, {{lemo-opuscar.link}}, and {{img2threejs.link}}. video-shotcraft is Apache-2.0 and uses Remotion under a separate license. Lemo-Opuscar documents MIT code and CC BY 4.0 demo media. img2threejs is Apache-2.0. Other names are not in the catalog, so they are not listed.'),
        ('Which is better for making product videos with AI agents?', 'It depends on the authoring model, the team size, and the license. Choose Remotion when the team wants React and fits the free-license rules, or when it will pay. Choose HyperFrames when the team wants HTML and CSS under Apache-2.0. This page does not name a winner.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in skills]
    return body, [item_list('Cataloged skills and alternatives', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def impeccable(B):
    rows = [
        ('What it gives the agent', '{{impeccable.description}}', '{{ui-ux-pro-max.description}}'),
        ('License and price', '{{impeccable.summary}}', '{{ui-ux-pro-max.summary}}'),
        ('Clients named', '{{impeccable.count}} clients: {{impeccable.clients}}', '{{ui-ux-pro-max.count}} clients: {{ui-ux-pro-max.clients}}'),
        ('MCP', '{{impeccable.mcp}}', '{{ui-ux-pro-max.mcp}}'),
        ('Record checked', '{{impeccable.checked}}', '{{ui-ux-pro-max.checked}}'),
    ]
    alts = ['taste-skill', 'ui-skills', 'anthropic-skills', 'curated']
    intro = '''<section><h2>Frontend design skill, and Taste Skill for Claude Code</h2>
<p>The Impeccable skill is the primary comparison. A detector result is not an accessibility or visual-quality proof. That limit is on the Impeccable record. UI UX Pro Max writes a per-project MASTER.md, which the record says is not a single published design system. On 2026-10-24 the README and the uupm.cc page disagreed on style, palette, and stack counts. Neither count was audited, so this page does not repeat the numbers.</p>
<p>Taste Skill is a separate MIT skill. Its documented clients are Claude Code and Codex. The README did not document Cursor. UI Skills names no clients.</p></section>'''
    blocks = []
    md = []
    for slug in ['impeccable', 'ui-ux-pro-max', *alts]:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>Side by side</h2>' + versus('impeccable', 'ui-ux-pro-max', rows) + '</section><section><h2>Other cataloged skills</h2>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the difference between the Impeccable skill and UI UX Pro Max?', 'The {{impeccable.link}} skill gives shared design rules, a detector, and project setup, under Apache-2.0, with no subscription price on the record. {{ui-ux-pro-max.link}} is MIT and searches a style database. It can write MASTER.md. Its premium tier has no public price on the record.'),
        ('Which design skill is best for Claude Code?', 'This page does not pick a best skill. Impeccable, UI UX Pro Max, and {{taste-skill.link}} all name Claude Code. Taste Skill names Claude Code and Codex only. Read the source and the license before installing.'),
        ('Is UI UX Pro Max free?', 'The repository is MIT, and the record says the Basic tier is the repository. A premium tier is described and no premium price was found. Treat the price as unknown.'),
        ('Does the Impeccable skill work with Cursor or Codex?', 'The Impeccable record names Cursor and Codex CLI among 17 clients. It also says install adds a hook on Cursor, Claude Code, Codex, GitHub Copilot, and Grok Build. The installer was not run.'),
        ('What are good alternatives to UI UX Pro Max?', 'Cataloged alternatives here are {{taste-skill.link}}, {{ui-skills.link}}, {{anthropic-skills.link}}, and {{curated.link}}. Taste Skill is MIT. UI Skills documents an MCP, and its paid price is not established. This is not a rank.'),
        ('Can I use the Impeccable skill and UI UX Pro Max together?', 'The two records do not document combined use. Check both READMEs before you install them together. This page does not say that the combination works.'),
        ('How do I make Claude Code frontend designs look less generic?', 'The <a href="/guides/frontend-design-skill/">frontend design skill</a> guide covers Anthropic\'s skill and these alternatives. A skill can add rules or a file. It does not prove the result is better. Keep your own brand facts in the brief.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in alts]
    return body, [item_list('Cataloged alternatives to UI UX Pro Max', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def design_md(B):
    spec = external('design-md', 'https://github.com/google-labs-code/design.md', "Google's DESIGN.md repository")
    slugs = ['getdesign-md', 'getdesign-ai', 'devault-design-md', 'inspo-mcp', 'curated', 'katagami']
    columns = ['name', 'job', 'free', 'mcp', 'skill', 'clients', 'price', 'spec', 'checked']
    intro = f'''<section><h2>What DESIGN.md is</h2>
<p>Format facts in this section were read from {spec} on {CHECKED}. Library facts come from catalog records. This directory did not run the CLI or lint a file.</p>
<p>The README describes DESIGN.md as YAML tokens plus Markdown prose. The token schema comment says the current version is alpha, and the Status section says the format is at version alpha. The LICENSE file begins with Apache License Version 2.0.</p>
<p>Token types named in the README are Color, Dimension, Token Reference, and Typography. Sections may be omitted. Sections that are present must follow this order: Overview (alias Brand and Style), Colors, Typography, Layout (alias Layout and Spacing), Elevation and Depth (alias Elevation), Shapes, Components, and Do's and Don'ts.</p>
<p>The README documents <code>npx @google/design.md lint DESIGN.md</code>, a diff command, and export formats json-tailwind, css-tailwind, tailwind, and dtcg. Those commands were not run.</p>
<p>DESIGN.md is not the same file as a project README. This site does not claim it is the same as CLAUDE.md or AGENTS.md, because those files were not compared line by line. It is also not a standard this catalog says every agent vendor has adopted.</p></section>
<section><h2>An original example for a fictional brand</h2>
<p>Northwind Pantry is fictional. This fragment shows the kind of sections the spec names. It is not a vendor file, and it was not linted.</p>
<pre class="prompt-copy">## Overview
Northwind Pantry is a mail-order pantry. The page should feel like a printed label.

## Colors
Ink #1C1915 for the name. Jar green #2F6B4F for the one action. Flour #F6F1E6 for the page.

## Typography
A serif for the name. A plain sans for the ingredients. Prices stay in sentence case.

## Do's and Don'ts
Do show the product name before the offer. Don't borrow another brand's label or claims.</pre>
<p>Follows Google's spec? Not stated. The column on every catalog row says the same thing, because none of these records says the file matches that spec.</p></section>'''
    mention = '''<section><h2>A similar file that is not DESIGN.md</h2>
<p>UI UX Pro Max writes MASTER.md, and the record says that file is not a single published design system. See the <a href="/compare/impeccable-vs-ui-ux-pro-max/">Impeccable skill comparison</a>.</p></section>'''
    blocks = []
    md = ['## Spec', 'Read from github.com/google-labs-code/design.md on 2026-10-27. Apache-2.0 LICENSE. Version alpha.', '']
    for slug in slugs:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>Examples in the catalog</h2><p>getdesign.md and getdesign.ai are separate products.</p>' + table(slugs, columns) + '</section>' + mention + '<section><h2>Records</h2>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is a DESIGN.md file?', 'It is a plain-text design description for coding agents. The Google repository README, read on 2026-10-27, says it pairs YAML tokens with Markdown prose. The version comment says alpha. The LICENSE file begins with Apache License Version 2.0.'),
        ('Who created the DESIGN.md format?', f'The spec this page cites is {spec}. There is no catalog entry for that repository. This page does not call the format a standard that agent vendors have adopted.'),
        ('What should a DESIGN.md file include?', 'The README says sections that are present must follow Overview, Colors, Typography, Layout, Elevation and Depth, Shapes, Components, and Do\'s and Don\'ts. Sections may be omitted. Token types named there are Color, Dimension, Token Reference, and Typography.'),
        ('How do I use DESIGN.md with Claude Code or Cursor?', 'Put the file where your agent can read it, then check the client against the library record. {{inspo-mcp.link}} names Claude, Cursor, and Codex. {{curated.link}} names Claude, Cursor, Codex, and OpenCode. A file does not by itself prove the agent will follow it.'),
        ('Where can I find DESIGN.md examples for real brands?', 'Catalog records that mention the format are {{getdesign-md.link}}, {{getdesign-ai.link}}, {{devault-design-md.link}}, {{inspo-mcp.link}}, {{curated.link}}, and {{katagami.link}}. getdesign.md pricing is not established. Devault lists a count of design systems on a free plan. Whether those files follow the Google spec is not stated.'),
        ('Is DESIGN.md the same as CLAUDE.md or AGENTS.md?', 'This page does not say they are the same. DESIGN.md, as the Google README describes it, is a design-system file. A project instruction file has a different job. Compare the files you actually use.'),
        ('How do I check whether my DESIGN.md file is valid?', 'The README documents a lint command, a diff command, and export formats. This directory did not run them. A passing lint, if you run one, is the tool\'s own check. It is not a promise of a better design.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in slugs]
    return body, [item_list('DESIGN.md examples in the catalog', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def frontend(B):
    skill = external('frontend-design-skill', 'https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md', 'frontend-design SKILL.md')
    license = external('frontend-design-skill', 'https://github.com/anthropics/skills/blob/main/skills/frontend-design/LICENSE.txt', 'LICENSE.txt')
    readme = external('frontend-design-skill', 'https://github.com/anthropics/skills', 'anthropics/skills README')
    quote = "Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, and making choices that don't read as templated defaults."
    slugs = ['anthropic-skills', 'impeccable', 'ui-ux-pro-max', 'taste-skill', 'ui-skills', 'curated', 'skills-sh', 'awesome-agent-skills']
    columns = ['name', 'job', 'skill', 'mcp', 'clients', 'price', 'checked']
    intro = f'''<section><h2>Anthropic's frontend-design skill</h2>
<p>The skill people usually mean is Anthropic's frontend-design file. There is no catalog entry for that folder. The description line, read on {CHECKED}, says: "{E(quote)}"</p>
<p>The file lives at {skill}. Its frontmatter says "Complete terms in LICENSE.txt". That {license} begins with Apache License Version 2.0. The {readme} says many skills are Apache 2.0 and that document skills are source-available. It also documents <code>/plugin marketplace add anthropics/skills</code> and install commands for document-skills and example-skills. This page did not confirm which plugin bundle contains frontend-design.</p>
<p>The SKILL.md that was read does not name Cursor or Codex. @@anthropic-skills.link@@ is the catalog record for the repository. It names Claude Code and Claude, and it says the frontend-design folder is one of 19 folders reviewed on 2026-10-23. The skill bodies were not executed.</p></section>'''
    intro = intro.replace('@@anthropic-skills.link@@', '{{anthropic-skills.link}}')
    blocks = []
    md = [f'## Anthropic frontend-design', quote, '']
    for slug in slugs:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = fill(intro) + '<section class="compare-section"><h2>The list</h2><p>The order is a reading order, not a score. The first row is the official file, which has no resource page.</p>' + table(slugs, columns) + '</section><section><h2>Which job, without a score</h2><p>For a new page, start by reading the official SKILL.md, then compare the Impeccable skill if you want a detector. For an audit, the Impeccable record says the detector is not an accessibility proof. For a brand file, use the <a href="/guides/design-md/">DESIGN.md guide</a>. For live references, use the <a href="/guides/design-inspiration-mcp/">Mobbin MCP guide</a>.</p></section><section><h2>Records</h2>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the frontend design skill?', f'The name usually points at Anthropic\'s frontend-design SKILL.md. Its description line, read on {CHECKED}, is quoted above. {{anthropic-skills.link}} is the catalog record for the repository that contains that folder.'),
        ('Is Anthropic\'s frontend-design skill free?', f'The folder\'s LICENSE.txt begins with Apache License Version 2.0, and the repository is public to read. The Anthropic Skills summary says example skills on Claude.ai are for paid plans, without prices. This page does not set a price for the file itself.'),
        ('How do I install the frontend-design skill in Claude Code?', 'The skills README documents a marketplace add command and install commands for document-skills and example-skills. This page did not confirm which bundle contains frontend-design. Read the SKILL.md and install from the source you have checked. This directory did not install it.'),
        ('Does the frontend-design skill work in Cursor or Codex?', 'The SKILL.md read on 2026-10-27 does not name Cursor or Codex. This page does not add hosts the file does not name. Other skills on this page name their own clients. {{impeccable.link}} names both Cursor and Codex CLI. {{taste-skill.link}} names Claude Code and Codex, and does not name Cursor.'),
        ('What is the best Claude skill for frontend design?', 'This page does not score skills. Read Anthropic\'s file, then compare {{impeccable.link}}, {{ui-ux-pro-max.link}}, and {{taste-skill.link}} by the job. Impeccable adds a detector. UI UX Pro Max writes MASTER.md. Taste Skill names a browser check and Node 22+.'),
        ('What is the difference between frontend-design and the Impeccable skill?', 'Anthropic\'s file is guidance for visual direction, quoted above. The Impeccable skill adds rules, a detector, and hooks on named hosts. The detector is not an accessibility proof. They are separate projects.'),
        ('Can I use more than one design skill at a time?', 'The records and the SKILL.md that were read do not document a combined install. Check each README before you add a second skill. This page does not say the combination works.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [('Anthropic frontend-design', 'https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md')]
    entries += [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in slugs]
    return body, [item_list('Frontend design skill reading order, not a score', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

def mobbin_alts(B):
    alts = ['refero', 'ui-sources', 'nicelydone', 'page-flows', 'appshots', 'pttrns', 'appllama']
    niche = ['saasframe', '60fps-design', 'detail', 'adapty-paywall-library', 'paywall-screens-superwall', 'paywallpro', 'before-click']
    columns = ['name', 'job', 'free', 'mcp', 'skill', 'clients', 'price', 'checked']
    intro = '''<section><h2>Mobbin is the baseline row</h2>
<p>Mobbin stays in the table so you can compare jobs. It is not a quality rank, and the alternatives are not ordered by score. Agent Swipe File does not sell these tools. Nothing on this page was signed into or connected.</p>
<p>Refero documents a skill on paid plans. That skill is on the catalog record and was not installed. One connector note for Mobbin MCP is on the <a href="/guides/design-inspiration-mcp/">design MCP guide</a>.</p></section>'''
    blocks = []
    md = []
    for slug in ['mobbin', *alts, *niche]:
        html_block, text = resource_block(slug)
        blocks.append(html_block)
        md.append(text)
    body = intro + '<section class="compare-section"><h2>Seven libraries, plus the Mobbin row</h2>' + table(['mobbin', *alts], columns) + '</section><section><h2>Narrower libraries</h2><p>These are in the catalog for a narrower job. They are not part of the seven.</p>' + table(niche, columns) + '</section><section><h2>Records</h2>' + ''.join(blocks) + '</section>'
    faqs = [
        ('What is the best alternative to Mobbin?', 'It depends on the job. For web and iOS screens and flows, start with {{refero.link}}. For iOS journeys, see {{ui-sources.link}}, which the record calls ScreensDesign. For SaaS web apps, see {{nicelydone.link}}. For recorded journeys, see {{page-flows.link}}. This is not a winner.'),
        ('Is there a free Mobbin alternative?', '{{pttrns.link}} says it is free with an account, with no card or upgrade. {{refero.link}} documents a limited free preview and keeps MCP off that preview. A free library and a free MCP are different facts. Check the record.'),
        ('Is Refero better than Mobbin?', 'This page does not say one is better. {{refero.link}} documents web and iOS flows, a limited free preview, and MCP on paid plans, plus a Refero Skill on the Pro included list. {{mobbin.link}} documents app and web references and an MCP whose beta terms can change. Choose by the platform and the connector you need.'),
        ('Which Mobbin alternatives have an MCP server?', 'The records that document an MCP are {{refero.link}}, {{ui-sources.link}}, {{nicelydone.link}}, and {{appllama.link}}. Refero and Appllama say the MCP is on paid plans. {{page-flows.link}}, {{appshots.link}}, and {{pttrns.link}} do not document an MCP. None was tested.'),
        ('What happened to UI Sources?', 'The {{ui-sources.link}} record says the former UI Sources URL redirects to ScreensDesign. Use the current product name and read its MCP and plan notes. The Pro price on the record is the annual amount shown there.'),
        ('Which Mobbin alternative is best for web apps?', 'For web-app UI and flows, {{nicelydone.link}} is the record that says so, and its price is not established. {{saasframe.link}} is a narrower SaaS marketing and product-UI library. {{page-flows.link}} is recorded journeys. Match the job, not a rank.'),
        ('Can I use Mobbin with Claude or Cursor?', 'The Mobbin record names Claude and Cursor among its clients, and it documents an MCP. The plan limits say the beta usage terms can change. Details are on the <a href="/guides/design-inspiration-mcp/">Mobbin MCP guide</a>. This page did not connect it.'),
    ]
    faqs = [(q, fill(a)) for q, a in faqs]
    entries = [(resource(s)['name'], B.SITE + f'/resources/{s}/') for s in alts]
    return body, [item_list('Mobbin alternatives in reading order', entries), faq_schema(faqs)], '\n'.join(md), faq_html(faqs)

PAGES = [
    {'path': '/guides/claude-skills-for-marketing/', 'nav': 'Claude skills for marketing', 'title': "Claude Skills for Marketing: A DTC Team's Shortlist", 'h1': 'Claude skills for marketing: a shortlist for DTC teams', 'meta': 'Claude skills and MCP tools for marketing, compared for DTC teams: what each does, what is free, and how to pair them with real ad references.', 'answer': 'Claude skills for marketing are reusable SKILL.md folders, not one official marketing pack. This shortlist starts with Marketing Skills for copy and content, Anthropic Skills for the file format, and cataloged ad libraries whose records document an MCP. Every price and access cell comes from that resource record. We did not install or run these tools.', 'method': 'Facts in the tables come from each resource record. We did not install, sign in, or run these tools.', 'related': [('/guides/ad-swipe-file/', 'Ad swipe file'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/libraries/ads/', 'Ads library'), ('/guides/choose-ad-inspiration/', 'Choosing an ad reference'), ('/skill/', 'The directory skill'), ('/guides/agent-skills-directory/', 'Agent skills directory')], 'build': claude, 'deck': 'A DTC shortlist of cataloged marketing skills and ad connectors.'},
    {'path': '/guides/ad-swipe-file/', 'nav': 'Ad swipe file', 'title': 'Ad Swipe File: Static and DTC Ad Libraries Compared', 'h1': 'Ad swipe file: where to find DTC ad examples and how to keep your own', 'meta': 'Where to find DTC and static ad examples, and which swipe file tools let you save, tag and hand ads to an AI agent. Free and paid options compared.', 'answer': 'An ad swipe file is a set of ads you study before a new brief. The Artoo Swipe File records DTC static ads by format, awareness, and emotion. Meta Ad Library is the official source for current ads. Foreplay, Swipekit, and GetHookd describe saving or organizing and document a connector. We did not sign in or embed ads.', 'method': 'Facts come from each resource record. A save cell is filled only when the record says save or organize. We did not sign in, embed ads, or test a connector.', 'related': [('/libraries/ads/', 'Ads library'), ('/guides/choose-ad-inspiration/', 'Choosing an ad reference'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing')], 'build': ads, 'deck': 'Browse official and curated ad libraries, and see which records describe saving your own.'},
    {'path': '/guides/design-inspiration-mcp/', 'nav': 'Mobbin MCP', 'title': 'Mobbin MCP and Design Inspiration MCP Servers Compared', 'h1': 'Mobbin MCP and other design inspiration MCP servers', 'meta': 'Mobbin MCP and other design inspiration MCP servers for Claude, Cursor, or Codex, including what is free, what needs a plan, and Penpot MCP.', 'answer': "Mobbin MCP is a documented connector for Mobbin's app and web references, and the record says its beta usage terms can change. This page compares other cataloged design servers, including Penpot's current Help Center MCP. The older penpot-mcp repository is a separate archived repo. Table cells come from each record. We did not connect a server.", 'method': 'Facts come from each resource record. We did not connect, authenticate, or test a server. The list order groups jobs. It is not a rank.', 'related': [('/guides/design-md/', 'DESIGN.md'), ('/guides/mobbin-alternatives/', 'Mobbin alternatives'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/libraries/apps/', 'App libraries'), ('/collections/product-ui/', 'Product UI'), ('/guides/agent-skills-directory/', 'Agent skills directory')], 'build': design_mcp, 'deck': 'Mobbin MCP and other cataloged design MCP servers, including Penpot.'},
    {'path': '/compare/remotion-vs-hyperframes/', 'nav': 'Remotion vs HyperFrames', 'title': 'Remotion vs HyperFrames: Code-to-Video for AI Agents', 'h1': 'Remotion vs HyperFrames: which code-to-video framework should your agent use?', 'meta': 'Remotion vs HyperFrames for AI video: how each works, license and pricing facts, the Remotion Claude skill, and which fits your team.', 'answer': 'Remotion and HyperFrames both turn code into video, and both document agent skills. The Remotion Claude skill is a separate repository cited on the Remotion record. Remotion\'s MCP is marked needs review and described as deprecated. HyperFrames is Apache-2.0 and published by HeyGen. This comparison uses catalog records. We did not render a video.', 'method': 'Facts come from each resource record. We did not install either project or render a video. HyperFrames\' own comparison is labeled as its own claim.', 'related': [('/collections/repos/', 'Repos'), ('/collections/motion-interactions/', 'Motion and interaction'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing')], 'build': remotion, 'deck': 'A side-by-side of Remotion and HyperFrames from catalog records.'},
    {'path': '/compare/impeccable-vs-ui-ux-pro-max/', 'nav': 'Impeccable skill', 'title': 'Impeccable Skill vs UI UX Pro Max: Design Skills Compared', 'h1': 'Impeccable skill vs UI UX Pro Max for coding agents', 'meta': 'The Impeccable skill vs UI UX Pro Max for Claude Code, Cursor, and Codex, plus Taste Skill and other cataloged design skills.', 'answer': 'The Impeccable skill is a free Apache-2.0 frontend design skill with a detector the record says is not an accessibility proof. UI UX Pro Max is an MIT skill that can write a MASTER.md file. Taste Skill is a separate MIT skill for Claude Code and Codex. This comparison uses catalog records. We did not install either skill.', 'method': 'Facts come from each resource record. We did not run an installer. Client counts are the length of each record\'s client list.', 'related': [('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/design-md/', 'DESIGN.md'), ('/collections/agent-skills/', 'Agent skills'), ('/collections/design-systems/', 'Design systems')], 'build': impeccable, 'deck': 'The Impeccable skill beside UI UX Pro Max and other cataloged design skills.'},
    {'path': '/guides/design-md/', 'nav': 'DESIGN.md', 'title': 'DESIGN.md: What It Is, How It Works, and Examples', 'h1': 'DESIGN.md: what it is and where to find good examples', 'meta': "What a DESIGN.md file is, the sections in Google's spec, how to lint one, and where to find cataloged DESIGN.md examples.", 'answer': "DESIGN.md is a YAML-and-Markdown design file described in Google's design.md repository. The token schema comment calls the current version alpha, and the LICENSE file is Apache 2.0. This page lists cataloged tools that mention the format. Following that spec is not stated unless a record says so. We did not lint a file.", 'method': "Format facts were read from the Google repository README and LICENSE on 2026-10-27. Library facts come from catalog records. We did not run the CLI.", 'related': [('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers'), ('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/guides/ad-swipe-file/', 'Ad swipe file'), ('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames')], 'build': design_md, 'deck': 'What DESIGN.md is, from the Google spec, plus cataloged examples.'},
    {'path': '/guides/frontend-design-skill/', 'nav': 'Frontend design skill', 'title': "Frontend Design Skill: Anthropic's vs the Alternatives", 'h1': "Frontend design skill: Anthropic's version and the best alternatives", 'meta': "What Anthropic's frontend-design skill does, where the files live, and how Impeccable, UI UX Pro Max, Taste Skill, and other design skills compare.", 'answer': "Anthropic's frontend-design skill is a SKILL.md for distinctive UI work, and that folder's LICENSE.txt is Apache 2.0. The catalog's Anthropic Skills record includes the folder among 19 reviewed on 2026-10-23. Impeccable, UI UX Pro Max, and Taste Skill are separate cataloged skills. The list order is not a score. We did not install them.", 'method': 'The Anthropic description and license were read from the official folder on 2026-10-27. Other facts come from catalog records. We did not install or run a skill.', 'related': [('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison'), ('/guides/design-md/', 'DESIGN.md'), ('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames'), ('/guides/ad-swipe-file/', 'Ad swipe file'), ('/guides/agent-skills-directory/', 'Agent skills directory')], 'build': frontend, 'deck': "Anthropic's frontend-design skill beside cataloged alternatives."},
    {'path': '/guides/mobbin-alternatives/', 'nav': 'Mobbin alternatives', 'title': 'Mobbin Alternatives: 7 UI Libraries, Free and With MCP', 'h1': 'Mobbin alternatives: 7 UI reference libraries compared', 'meta': 'Refero, ScreensDesign, Nicelydone, Page Flows, Appshots, Pttrns, and Appllama compared with Mobbin on price, free access, flows, and MCP.', 'answer': 'These Mobbin alternatives are other cataloged UI libraries, with Mobbin kept as the baseline row. Refero, ScreensDesign, Nicelydone, and Appllama document an MCP. Pttrns is free with an account. Page Flows and Appshots do not document a connector. Prices come from each record. We did not sign in or test a connection.', 'method': 'Facts come from each resource record. Mobbin is the baseline row, not a rank. We did not sign in or test a connector.', 'related': [('/libraries/apps/', 'App libraries'), ('/collections/product-ui/', 'Product UI'), ('/collections/motion-interactions/', 'Motion and interaction'), ('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers'), ('/guides/design-md/', 'DESIGN.md'), ('/guides/frontend-design-skill/', 'Frontend design skill'), ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'), ('/guides/ad-swipe-file/', 'Ad swipe file'), ('/compare/remotion-vs-hyperframes/', 'Remotion vs HyperFrames'), ('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison')], 'build': mobbin_alts, 'deck': 'Seven cataloged UI libraries compared with Mobbin as the baseline.'},
]

GROUPS = {
    '/guides/claude-skills-for-marketing/': ['marketing-skills', 'before-click', 'anthropic-skills', 'awesome-agent-skills', 'skills-sh', 'marketing-mcp', 'hookest', 'foreplay', 'gethookd', 'trendtrack', 'adpromptlab', 'meta-ad-library'],
    '/guides/ad-swipe-file/': ['the-artoo-swipe-file', 'sprites-ads-library', 'swipe-worthy', 'motion-creative-strategy-library', 'meta-ad-library', 'tiktok-creative-center-top-ads', 'billo-creative-insider', 'foreplay', 'swipekit', 'gethookd', 'trendtrack'],
    '/guides/design-inspiration-mcp/': ['mobbin', 'inspo-mcp', 'a1-gallery', 'curated', 'details-so', 'one-page-love', 'landingfolio', 'refero', 'savee', 'devault-design-md', 'penpot', 'mcp-for-blender', 'mcp-reference-servers'],
    '/compare/remotion-vs-hyperframes/': ['remotion', 'hyperframes', 'video-shotcraft', 'lemo-opuscar', 'img2threejs'],
    '/compare/impeccable-vs-ui-ux-pro-max/': ['impeccable', 'ui-ux-pro-max', 'taste-skill', 'ui-skills', 'anthropic-skills', 'curated'],
    '/guides/design-md/': ['getdesign-md', 'getdesign-ai', 'devault-design-md', 'inspo-mcp', 'curated', 'katagami', 'ui-ux-pro-max'],
    '/guides/frontend-design-skill/': ['anthropic-skills', 'impeccable', 'ui-ux-pro-max', 'taste-skill', 'ui-skills', 'curated', 'skills-sh', 'awesome-agent-skills'],
    '/guides/mobbin-alternatives/': ['mobbin', 'refero', 'ui-sources', 'nicelydone', 'page-flows', 'appshots', 'pttrns', 'appllama', 'saasframe', '60fps-design', 'detail', 'adapty-paywall-library', 'paywall-screens-superwall', 'paywallpro', 'before-click'],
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
    answer = 'MCP for Blender is a third-party MIT addon and MCP server for creating and editing a 3D scene. It is not a Blender Foundation product. The record names Claude Desktop, Claude Code, Codex, Cursor, Visual Studio Code, OpenCode, and Antigravity. The installer was not run. Review the README before installing.'
    title = 'Blender MCP: MCP for Blender for Coding Agents'
    meta = 'A third-party Blender addon and MCP server for coding agents. Not a Blender Foundation product. Review the README before installing.'
    count = len(words(answer))
    if not 40 <= count <= 60:
        raise SystemExit(f'Blender intro is {count} words')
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

def publish(B):
    global RES, LLMS
    RES = {r['slug']: r for r in B.RES}
    lines = []
    cards = []
    compare = []
    for page in PAGES:
        body, schemas, md, faqs = page['build'](B)
        page_shell(B, page, body + faqs, schemas, md)
        written = (B.OUT / page['path'].strip('/') / 'index.html').read_text()
        check_page(page['path'], written)
        lines.append(f'- [{page["h1"]}]({B.SITE}{page["path"].rstrip("/")}.md): {page["meta"]}')
        if page['path'].startswith('/guides/'):
            cards.append((page['path'], page['nav'], page['deck']))
        else:
            compare.append(page)
    # Compare index is a WebPage. Its ItemList is not a collection of resource cards.
    items = ''.join(f'<a class="guide-card" href="{E(p["path"])}"><h2>{E(p["nav"])}</h2><p>{E(p["deck"])}</p><span class="text-link">Read the comparison</span></a>' for p in compare)
    listing = item_list('Comparisons', [(p['nav'], B.SITE + p['path']) for p in compare])
    body = f'<div class="page-width">{B.breadcrumbs([("Home","/"),("Compare",None)])}</div><section class="text-hero page-width"><h1>Compare cataloged tools</h1><p class="tldr">Side-by-side notes from resource records. They do not name a winner.</p></section><div class="prose page-width"><div class="guide-grid">{items}</div></div>'
    B.write('/compare/index.html', B.layout('Compare', 'Side-by-side notes on cataloged creative tools.', body, '/compare/', [B.crumb_schema([('Home', '/'), ('Compare', None)]), listing], document_title='Compare Creative Tools'))
    lines.insert(0, f'- [Compare]({B.SITE}/compare/): Side-by-side notes on cataloged creative tools.')
    LLMS = '\n## Guides and comparisons\n\n' + '\n'.join(lines) + '\n'
    return cards

# Registered after PAGES so this guide stays an appended entry.
# GROUPS feeds the shared quick picks and the resource-page backlinks.
from agent_skills_directory import PAGE as AGENT_SKILLS_PAGE, SLUGS as AGENT_SKILLS_SLUGS
PAGES.append(AGENT_SKILLS_PAGE)
GROUPS[AGENT_SKILLS_PAGE['path']] = list(AGENT_SKILLS_SLUGS)
