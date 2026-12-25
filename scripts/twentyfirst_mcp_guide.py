"""Setup and pricing guide for the 21st.dev MCP.

Facts come from 21st's public pages, read on 2026-12-25.
Catalog rows come from data/resources.json. 21st.dev is not a catalog record.
The 21st CLI was not installed or run. The X post is a source line in the twins only.
"""
import re

PATH = '/guides/21st-dev-mcp/'
LIBRARY_SLUGS = ['inspicado', 'mobbin', 'refero', 'curated', 'inspo-mcp']
ICON = '/icons/21st-dev-61cbdcf260.webp'
SHOT = '/images/21st-dev-mcp.webp'
SHOT_WIDTH = 1200
SHOT_HEIGHT = 1331

HOME = 'https://21st.dev/'
MCP = 'https://21st.dev/mcp'
MCP_MD = 'https://21st.dev/mcp.md'
PRICING = 'https://21st.dev/pricing'
PRICING_MD = 'https://21st.dev/pricing.md'
CHANGELOG = 'https://21st.dev/changelog'
CONNECT = 'https://21st.dev/docs/connect'
CLI = 'https://21st.dev/docs/cli'
INSPIRATION = 'https://21st.dev/docs/inspiration'
TASTE = 'https://21st.dev/docs/taste'
CANVAS = 'https://21st.dev/docs/canvas'
BUG_BOT = 'https://21st.dev/docs/design-bug-bot'
TEAMS = 'https://21st.dev/docs/teams'
LLMS = 'https://21st.dev/llms.txt'
SKILL = 'https://21st.dev/.well-known/skills/21st/SKILL.md'
AI = 'https://21st.dev/ai.md'
X_POST = 'https://x.com/korablev/status/2135846288990347456'
SERVER = 'https://21st.dev/api/mcp'
SETUP = 'npx -y @21st-dev/cli@latest setup'

VERDICT = (
    'Use 21st MCP when an agent should search Inspiration, keep Taste, and draw on a canvas. '
    'Pick Inspicado when the job is a free MCP for app screens, flows, websites, and ads.'
)

SOURCES = [
    {'label': '21st MCP', 'url': MCP, 'date': '2026-12-25'},
    {'label': '21st MCP markdown', 'url': MCP_MD, 'date': '2026-12-25'},
    {'label': '21st pricing', 'url': PRICING, 'date': '2026-12-25'},
    {'label': '21st pricing markdown', 'url': PRICING_MD, 'date': '2026-12-25'},
    {'label': '21st changelog', 'url': CHANGELOG, 'date': '2026-12-25'},
    {'label': 'Connect your agent', 'url': CONNECT, 'date': '2026-12-25'},
    {'label': 'CLI and MCP', 'url': CLI, 'date': '2026-12-25'},
    {'label': 'Inspiration', 'url': INSPIRATION, 'date': '2026-12-25'},
    {'label': 'Taste', 'url': TASTE, 'date': '2026-12-25'},
    {'label': 'Canvas', 'url': CANVAS, 'date': '2026-12-25'},
    {'label': 'Design Bug Bot', 'url': BUG_BOT, 'date': '2026-12-25'},
    {'label': 'Teams and plans', 'url': TEAMS, 'date': '2026-12-25'},
    {'label': '21st llms.txt', 'url': LLMS, 'date': '2026-12-25'},
    {'label': '21st agent skill', 'url': SKILL, 'date': '2026-12-25'},
    {'label': '21st Canvas markdown', 'url': AI, 'date': '2026-12-25'},
    {'label': 'Serafim Korablev on X', 'url': X_POST, 'date': '2026-12-23'},
]


def _lp():
    import landing_pages
    return landing_pages


def ext(url, label):
    return _lp().external('21st-dev-mcp', url, label)


def code(text):
    return f'<code>{_lp().E(text)}</code>'


def pre(text):
    return f'<pre class="prompt-copy"><code>{_lp().E(text)}</code></pre>'


def when(iso, label):
    return f'<time datetime="{iso}">{label}</time>'


def guard(fragment):
    L = _lp()
    if '\u2014' in fragment:
        raise SystemExit('21st-dev-mcp copy contains an em dash')
    for tag, pattern in (('p', r'<p>(.*?)</p>'), ('li', r'<li>(.*?)</li>')):
        for inner in re.findall(pattern, fragment, flags=re.S):
            text = L.plain(inner)
            parts = [part for part in re.split(r'(?<=[.!?])\s+', text) if part.strip()]
            if tag == 'p' and len(parts) > 2:
                raise SystemExit(f'21st-dev-mcp paragraph has {len(parts)} sentences: {text}')
            for part in parts:
                words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./:-]*", part)
                if len(words) > 20:
                    raise SystemExit(f'21st-dev-mcp sentence is {len(words)} words: {part}')


def figure_html():
    L = _lp()
    caption = (
        'Official 21st MCP page at '
        + ext(MCP, '21st.dev/mcp')
        + ', captured '
        + when('2026-12-25', '25 December 2026')
        + '.'
    )
    return (
        f'<figure class="page-figure"><img src="{L.E(SHOT)}" loading="lazy" decoding="async" '
        f'width="{SHOT_WIDTH}" height="{SHOT_HEIGHT}" '
        f'alt="The 21st MCP page, with Inspiration, Taste, Canvas, and Design Bug Bot.">'
        f'<figcaption>{caption}</figcaption></figure>'
    )


def library_picks(B):
    L = _lp()
    cards = []
    for slug in LIBRARY_SLUGS:
        record = L.resource(slug)
        icon = (
            f'<img class="vendor-icon" src="{L.E(record["icon"])}" width="27" height="27" alt="">'
            if record.get('icon') else ''
        )
        cards.append(
            f'<a class="quick-pick" href="/resources/{slug}/">{B.image(record, "quick-pick-shot", thumb=True)}'
            f'<span class="quick-pick-meta">{icon}<strong>{L.E(record["name"])}</strong>'
            f'<em>{L.E(L.clean(record["description"]))}</em></span></a>'
        )
    return '<div class="quick-pick-row">' + ''.join(cards) + '</div>'


def jump_html():
    import verdict
    L = _lp()
    return verdict.jump_html(PATH, L.RES)


def twentyfirst_cells():
    import table_cells
    return {
        'pricing': table_cells.list_html(['Free', 'Professional: $10/mo (billed yearly)', 'MCP: free account']),
        'best': table_cells.list_html([
            'Search real apps, sites, and components',
            'Keep project Taste with a reason',
            'Draw directions on a canvas',
        ]),
        'free': 'Limited',
        'mcp': table_cells.list_html(['Documented', 'Free']),
        'skill': table_cells.list_html(['Documented', 'Free']),
        'clients': table_cells.list_html(
            ['Claude Code', 'Claude Desktop', 'Codex', 'Cursor', 'VS Code', 'Lovable', 'Devin'],
            'cell-tags',
        ),
    }


def comparison_table():
    L = _lp()
    import table_cells
    cells = twentyfirst_cells()
    icon = f'<img class="vendor-icon" src="{L.E(ICON)}" width="27" height="27" alt="">'
    name = (
        f'<span class="name-cell">{icon}'
        + ext(HOME, '21st.dev')
        + '</span>'
    )
    rows = [
        '<tr id="row-21st-dev">'
        f'<td>{name}</td>'
        f'<td>{cells["pricing"]}</td>'
        f'<td>{cells["best"]}</td>'
        f'<td>{cells["free"]}</td>'
        f'<td>{cells["mcp"]}</td>'
        f'<td>{cells["skill"]}</td>'
        f'<td>{cells["clients"]}</td>'
        '</tr>'
    ]
    for slug in LIBRARY_SLUGS:
        record = L.resource(slug)
        lib_icon = (
            f'<img class="vendor-icon" src="{L.E(record["icon"])}" width="27" height="27" alt="">'
            if record.get('icon') else ''
        )
        lib_name = f'<span class="name-cell">{lib_icon}<a href="/resources/{slug}/">{L.E(record["name"])}</a></span>'
        rows.append(
            f'<tr id="row-{slug}">'
            f'<td>{lib_name}</td>'
            f'<td>{table_cells.price_html(record)}</td>'
            f'<td>{table_cells.best_for_html(record)}</td>'
            f'<td>{L.E(table_cells.free_access_label(record))}</td>'
            f'<td>{table_cells.capability_html(record, "mcp")}</td>'
            f'<td>{table_cells.capability_html(record, "skills")}</td>'
            f'<td>{table_cells.clients_html(record)}</td>'
            '</tr>'
        )
    head = ''.join(
        f'<th scope="col">{label}</th>'
        for label in ('Library', 'Pricing', 'Best for', 'Free access', 'MCP', 'Agent skill', 'Clients')
    )
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        '<caption class="sr-only">21st.dev beside catalog libraries that document an MCP.</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def pricing_table():
    rows = [
        ('Starter', '$0', '2 projects', '2 a day', '5 reviews once', 'None'),
        ('Professional monthly', '$15 a month', 'Unlimited', '20 a day', 'Uses AI credits', '300 per editor'),
        ('Professional quarterly', '$15 a month, $45 every 3 months', 'Unlimited', 'Unlimited', 'Uses AI credits', '300 per editor'),
        ('Professional yearly', '$10 a month, $120 a year', 'Unlimited', 'Unlimited', 'Uses AI credits', '300 per editor'),
    ]
    body = ''.join(
        '<tr>'
        f'<th scope="row">{name}</th>'
        f'<td>{price}</td><td>{projects}</td><td>{unlocks}</td><td>{bot}</td><td>{credits}</td>'
        '</tr>'
        for name, price, projects, unlocks, bot, credits in rows
    )
    head = ''.join(
        f'<th scope="col">{label}</th>'
        for label in ('Plan', 'Price', 'Projects', 'Unlocks', 'Design Bug Bot', 'AI credits')
    )
    return (
        '<div class="plan-wrap"><table class="compare-table icon-table">'
        '<caption class="sr-only">21st plans, unlocks, and AI credits.</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    )


def body_html(B):
    changed = f'''<section><h2>What changed</h2>
{figure_html()}
<p>On {when("2026-12-23", "December 23, 2026")}, 21st shipped a new workspace for coding agents. The {ext(CHANGELOG, "changelog")} names Inspiration, Taste, and Canvas.</p>
<p>The {ext(MCP, "MCP page")} lists four parts. Design Bug Bot is the fourth.</p>
<ul>
<li>Inspiration: real apps, landing pages, videos, effects, icons, themes, and React components.</li>
<li>Taste: what you like, and why, kept per project for the agent to read.</li>
<li>Canvas: directions side by side, with comments, versions, and a share link.</li>
<li>Design Bug Bot: reviews interface code in commits and pull requests, then suggests a fix.</li>
</ul>
<p>On {when("2026-12-24", "December 24, 2026")}, Settings lost the switch back to Classic 21st. Signed-in work stays in the new workspace.</p>
</section>'''
    magic = f'''<section><h2>Magic MCP</h2>
<p>The 21st MCP is Magic MCP under a new name. The {ext(MCP, "MCP page")} says configs with {code("@21st-dev/magic")} keep working.</p>
<p>API keys from the old Magic console were reset and no longer work. Setup now uses a browser sign-in.</p>
<p>The {ext(LLMS, "21st agent index")} records that key reset.</p>
</section>'''
    setup = f'''<section><h2>Setup</h2>
<p>The documented command is {code(SETUP)}. Run it in the project folder.</p>
<p>The {ext(CONNECT, "connect guide")} is the source for these steps.</p>
{pre(SETUP)}
<p>It adds the plugin, the MCP server, and the {code("21st")} CLI to the agents on this computer. It signs in once in the browser, with no API key.</p>
<p>Restart the agent afterwards. It reads new tools only at start.</p>
<p>If the tools are missing, run {code("21st doctor")}.</p>
<p>A client that takes a config file can use {code(SERVER)}. Sign in with OAuth, or send an API key from 21st settings.</p>
<p>Documented clients are Claude Code, Claude Desktop, Codex, Cursor, VS Code, Lovable, Devin, and any other MCP client.</p>
</section>'''
    pricing = f'''<section><h2>Pricing</h2>
<p>Starter is free. Professional is $10 per editor a month billed yearly, or $15 billed quarterly or monthly.</p>
<p>The {ext(PRICING, "pricing table")} is the detailed source.</p>
{pricing_table()}
<p>Professional billed monthly is capped at 20 unlocks a day. Quarterly and yearly unlocks are unlimited, and Starter gets 2 a day.</p>
<p>Taste and Canvas use no AI credits, because your own agent draws. Design Bug Bot reviews in 21st's cloud use AI credits.</p>
<p>Professional includes 300 AI credits per editor a month, in one shared balance. Extra credits are 100 for $5 while the plan is active.</p>
</section>'''
    alts = (
        '<section><h2>Alternatives</h2>'
        '<p>These catalog libraries document an MCP. Open a name for that listing.</p>'
        + comparison_table()
        + '<p>A wider set of design servers is on the <a href="/guides/design-inspiration-mcp/">design inspiration MCP comparison</a>. Mobbin setup is on the <a href="/guides/mobbin-mcp/">Mobbin MCP guide</a>.</p>'
        '</section>'
    )
    workflow = f'''<section><h2>Workflow</h2>
<p>These prompts are the ones 21st documents. Use them after setup, in this order.</p>
<ol>
<li>Find a reference: {code("Find a pricing section with a yearly switch")}.</li>
<li>Save it to Taste with a reason: {code("Remember: one card per row on phones")}.</li>
<li>Ask for two directions: {code("Recall my Taste and draw two directions for pricing")}.</li>
<li>Check the commit: {code("Check my last commit for UI bugs")}.</li>
</ol>
<p>The {ext(INSPIRATION, "Inspiration")}, {ext(TASTE, "Taste")}, {ext(CANVAS, "Canvas")}, and {ext(BUG_BOT, "Design Bug Bot")} docs describe those jobs.</p>
</section>'''
    for fragment in (changed, magic, setup, pricing, alts, workflow):
        guard(fragment)
    return changed + magic + setup + pricing + alts + workflow


def sources_markdown():
    lines = ['## Sources', '']
    for item in SOURCES:
        lines.append(f'- {item["label"]}: {item["url"]}')
    lines.append('')
    return '\n'.join(lines)


def build(B):
    L = _lp()
    body = body_html(B)
    faqs = [
        (
            'Is the 21st MCP the same as Magic MCP?',
            'Yes. Configs with the @21st-dev/magic package keep working, and old Magic console API keys no longer work.',
        ),
        (
            'What is the 21st.dev Magic MCP server command?',
            'The documented setup command is npx -y @21st-dev/cli@latest setup. A client that takes a config file can use https://21st.dev/api/mcp.',
        ),
        (
            'How much does 21st.dev cost?',
            'Starter is $0. Professional is $10 a month billed yearly, $15 billed quarterly or monthly, $45 a quarter, or $120 a year.',
        ),
        (
            'What are 21st.dev alternatives?',
            'Catalog libraries with a documented MCP include Inspicado, Mobbin, Refero, Curated, and Inspo MCP. Inspicado documents a free MCP, and Mobbin MCP needs a paid plan.',
        ),
        (
            'How do I set up 21st MCP in Claude Code?',
            'Run npx -y @21st-dev/cli@latest setup in the project folder, sign in once in the browser, then restart Claude Code. If the tools are missing, run 21st doctor.',
        ),
    ]
    for _question, answer in faqs:
        guard(f'<p>{answer}</p>')
    entries = [('21st.dev', 'https://21st.dev/')] + [
        (L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in LIBRARY_SLUGS
    ]
    PAGE['json'] = {
        'comparison': comparison_json(),
        'sources': SOURCES,
        'screenshot': {
            'src': SHOT,
            'sourceUrl': MCP,
            'captured': '2026-12-25',
            'width': SHOT_WIDTH,
            'height': SHOT_HEIGHT,
        },
        'icon': {
            'src': ICON,
            'sourceUrl': 'https://21st.dev/apple-touch-icon.png',
            'captured': '2026-12-25',
        },
    }
    md_parts = [
        L.html_to_markdown(body),
        '## FAQ',
        '',
        L.faq_markdown(faqs),
        sources_markdown(),
    ]
    markdown = re.sub(r'\n{3,}', '\n\n', '\n\n'.join(md_parts)).strip() + '\n'
    if X_POST not in markdown:
        raise SystemExit('21st-dev-mcp markdown is missing the X source')
    return body, [L.item_list('21st.dev and catalog libraries with a documented MCP', entries), L.faq_schema(faqs)], markdown, L.faq_html(faqs, 'FAQ')


def comparison_json():
    L = _lp()
    import table_cells
    cells = twentyfirst_cells()
    rows = [{
        'name': '21st.dev',
        'url': HOME,
        'pricing': L.table_cell_text(cells['pricing']),
        'bestFor': L.table_cell_text(cells['best']),
        'freeAccess': cells['free'],
        'mcp': L.table_cell_text(cells['mcp']),
        'agentSkill': L.table_cell_text(cells['skill']),
        'clients': L.table_cell_text(cells['clients']),
    }]
    for slug in LIBRARY_SLUGS:
        record = L.resource(slug)
        rows.append({
            'name': record['name'],
            'url': B_SITE_PATH(slug),
            'pricing': table_cells.price_md(record),
            'bestFor': table_cells.best_for_md(record),
            'freeAccess': table_cells.free_access_label(record),
            'mcp': table_cells.capability_md(record, 'mcp'),
            'agentSkill': table_cells.capability_md(record, 'skills'),
            'clients': table_cells.clients_md(record),
        })
    return rows


def B_SITE_PATH(slug):
    return f'/resources/{slug}/'


PAGE = {
    'path': PATH,
    'nav': '21st.dev MCP',
    'quick_heading': 'Catalog libraries with an MCP',
    'related_heading': 'Related guides',
    'title': '21st.dev MCP setup and pricing',
    'h1': '21st.dev MCP: setup, pricing, and what changed',
    'meta': '21st.dev MCP is the renamed Magic MCP. Setup uses one command, Starter is free, and Professional starts at $10 a month billed yearly.',
    'answer': 'The 21st MCP connects Inspiration, Taste, Canvas, and Design Bug Bot to a coding agent. Starter is free, and Professional starts at $10 a month billed yearly.',
    'updated': '2026-12-25',
    'related': [
        ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers'),
        ('/guides/mobbin-mcp/', 'Set up the Mobbin MCP'),
        ('/guides/mobbin-alternatives/', 'Mobbin alternatives for screens and flows'),
        ('/libraries/apps/', 'App libraries'),
        ('/collections/product-ui/', 'Product UI'),
    ],
    'build': build,
    'deck': 'Setup, pricing, the Magic MCP rename, and catalog libraries with an MCP.',
    'json': True,
}
