"""Setup, credits, and ad-workflow guide for Higgsfield MCP.

Facts come from Higgsfield, Anthropic, and Higgsfield X posts, read on 2026-12-26.
Catalog rows come from data/resources.json. Higgsfield is not a catalog record.
The Higgsfield CLI and skills were not installed or run.
"""
import re

PATH = '/guides/higgsfield-mcp/'
LIBRARY_SLUGS = [
    'meta-ad-library',
    'tiktok-creative-center-top-ads',
    'ugc-formats',
    'foreplay',
]
SHOT = '/images/higgsfield-mcp.webp'
SHOT_WIDTH = 1200
SHOT_HEIGHT = 1500

MCP = 'https://higgsfield.ai/mcp'
CONNECT = 'https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-connect-higgsfield-to-ai-agent'
WHAT = 'https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp'
CLI = 'https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-access-higgsfield-via-cli'
PRICING = 'https://higgsfield.ai/pricing.md'
MARKETING = 'https://higgsfield.ai/creator-hub/help-center/tools/how-do-i-use-marketing-studio-to-create-video-ads'
ADS_STUDIO = 'https://higgsfield.ai/creator-hub/help-center/tools/how-do-i-use-ads-studio'
MULTIPLIER = 'https://higgsfield.ai/ad-multiplier'
SKILLS = 'https://github.com/higgsfield-ai/skills'
OPUS = 'https://www.anthropic.com/news/claude-opus-5-6'
X_SHOOTER = 'https://x.com/higgsfield_ai/status/2136174087902748699'
X_SKATE = 'https://x.com/higgsfield_ai/status/2136478641848463818'
SERVER = 'https://mcp.higgsfield.ai/mcp'
CONNECTORS = 'https://claude.ai/customize/connectors'
PLUGINS = 'https://chatgpt.com/plugins'
APPROVE = 'Before generating anything, tell me the credit cost and wait for my confirmation.'
BALANCE = 'What is my Higgsfield credit balance?'
FREE_ASK = 'Use my free generations for this image.'
CLI_INSTALL = 'npm i -g @higgsfield/cli'
CLI_LOGIN = 'higgsfield auth login'
CLI_SKILLS = 'npx skills add higgsfield-ai/skills'
PLUGIN_MARKET = '/plugin marketplace add higgsfield-ai/skills'
PLUGIN_INSTALL = '/plugin install higgsfield@higgsfield'

SOURCES = [
    {'label': 'Higgsfield MCP', 'url': MCP, 'date': '2026-12-26'},
    {'label': 'Connect Higgsfield to an AI agent', 'url': CONNECT, 'date': '2026-12-26'},
    {'label': 'What is Higgsfield MCP', 'url': WHAT, 'date': '2026-12-26'},
    {'label': 'Higgsfield CLI', 'url': CLI, 'date': '2026-12-26'},
    {'label': 'Higgsfield pricing', 'url': PRICING, 'date': '2026-12-26'},
    {'label': 'Marketing Studio video ads', 'url': MARKETING, 'date': '2026-12-26'},
    {'label': 'Ads Studio', 'url': ADS_STUDIO, 'date': '2026-12-26'},
    {'label': 'Ad Multiplier', 'url': MULTIPLIER, 'date': '2026-12-26'},
    {'label': 'Higgsfield skills', 'url': SKILLS, 'date': '2026-12-26'},
    {'label': 'Claude Opus 5.6', 'url': OPUS, 'date': '2026-12-26'},
    {'label': 'Higgsfield 3v3 shooter post', 'url': X_SHOOTER, 'date': '2026-12-24'},
    {'label': 'Higgsfield skateboarding game post', 'url': X_SKATE, 'date': '2026-12-25'},
]

PROMPTS = {
    'approve': APPROVE,
    'balance': BALANCE,
    'brief': '''Write a beat sheet for [product] aimed at [audience].
Use this reference only for structure: [library listing or notes].
Fields: hook, reveal, proof, close.
Keep the structure. Do not reuse the footage, voice, likeness, or claims.
Use only these product facts: [facts].''',
    'upload': '''I have a product photo on my computer.
Open the Higgsfield upload window for that file.
Use the uploaded image as the product reference.''',
    'ugc': '''/ugc-flow
Create a complete UGC flow for [product] using the uploaded product photo.
Follow this beat sheet: hook [hook], reveal [reveal], proof [proof], close [close].
Use only these approved claims: [claims].
Go from concept and script to a finished 9:16 video.''',
    'multiplier': '''Multiply this video ad that I own: [asset or upload].
Make [N] variants.
On each variant, swap the character, outfit, location, or objects as specified: [changes].
Keep the cut, pacing, and original audio.
Remove burned-in captions.''',
    'resize': '''/marketing-resize-ads
Adapt this static ad for 1:1, 4:5, and 9:16 placements.
Keep the copy and branding clear.''',
}


def _lp():
    import landing_pages
    return landing_pages


def ext(url, label):
    return _lp().external('higgsfield-mcp', url, label)


def code(text):
    return f'<code>{_lp().E(text)}</code>'


def pre(key):
    return f'<pre class="prompt-copy" id="prompt-{key}"><code>{_lp().E(PROMPTS[key])}</code></pre>'


def copy_btn(key):
    return (
        f'<button class="button button-white" type="button" '
        f'data-copy-target="prompt-{key}" data-copy-kind="snippet">Copy prompt</button>'
    )


def when(iso, label):
    return f'<time datetime="{iso}">{label}</time>'


def catalog_link(slug):
    record = _lp().resource(slug)
    return f'<a href="/resources/{slug}/">{_lp().E(record["name"])}</a>'


def table(headers, rows, caption):
    head = ''.join(f'<th scope="col">{_lp().E(label)}</th>' for label in headers)
    body = []
    for row in rows:
        cells = ''.join(f'<td>{cell}</td>' for cell in row)
        body.append(f'<tr>{cells}</tr>')
    return (
        '<div class="compare-wrap"><table class="compare-table">'
        f'<caption class="sr-only">{_lp().E(caption)}</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
    )


def guard(fragment):
    L = _lp()
    if '\u2014' in fragment:
        raise SystemExit('higgsfield-mcp copy contains an em dash')
    banned = (
        'not tested',
        'we checked',
        'as of',
        'Last checked',
        'We did not',
        'not X but',
    )
    for phrase in banned:
        if phrase.lower() in fragment.lower():
            raise SystemExit(f'higgsfield-mcp copy contains banned hedge: {phrase}')
    stripped = re.sub(r'<pre[\s\S]*?</pre>', '', fragment)
    for tag, pattern in (('p', r'<p>(.*?)</p>'), ('li', r'<li>(.*?)</li>')):
        for inner in re.findall(pattern, stripped, flags=re.S):
            text = L.plain(inner)
            parts = [part for part in re.split(r'(?<=[.!?])\s+', text) if part.strip()]
            if tag == 'p' and len(parts) > 2:
                raise SystemExit(f'higgsfield-mcp paragraph has {len(parts)} sentences: {text}')
            for part in parts:
                words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./:@+-]*", part)
                if len(words) > 20:
                    raise SystemExit(f'higgsfield-mcp sentence is {len(words)} words: {part}')


def figure_html():
    L = _lp()
    caption = (
        'Official Higgsfield MCP page at '
        + ext(MCP, 'higgsfield.ai/mcp')
        + ', captured '
        + when('2026-12-26', '26 December 2026')
        + '.'
    )
    return (
        f'<figure class="page-figure"><img src="{L.E(SHOT)}" loading="lazy" decoding="async" '
        f'width="{SHOT_WIDTH}" height="{SHOT_HEIGHT}" '
        f'alt="The Higgsfield MCP page, with Claude connector steps and the MCP server URL.">'
        f'<figcaption>{caption}</figcaption></figure>'
    )


def plan_table():
    rows = [
        ('Free', '0', 'Free', 'Free'),
        ('Starter', '270', '$19/mo', '$19/mo'),
        ('Plus', '1,200', '$30/mo', '$47 first month, then $59/mo'),
        ('Ultra', '3,000', '$45/mo', '$79 first month, then $129/mo'),
        ('Team', '1,000 per seat', '$45 per seat/mo', '$55 per seat/mo'),
    ]
    body = ''.join(
        '<tr>'
        f'<th scope="row">{name}</th>'
        f'<td>{credits}</td><td>{yearly}</td><td>{monthly}</td>'
        '</tr>'
        for name, credits, yearly, monthly in rows
    )
    head = ''.join(
        f'<th scope="col">{label}</th>'
        for label in ('Plan', 'Credits a month', 'Billed yearly', 'Billed monthly')
    )
    return (
        '<div class="plan-wrap"><table class="compare-table">'
        '<caption class="sr-only">Higgsfield individual and Team plans in US dollars.</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    )


def mcp_cli_table():
    rows = [
        ('Best for', 'Chat agents', 'Coding agents'),
        ('Token overhead', 'Full schema per call', 'Minimal'),
        ('Credits', 'Same account and rates', 'Same account and rates'),
        ('Unlimited and free generations', 'Claude, Cowork, ChatGPT', 'Credits deducted'),
        ('API key', 'None', 'None'),
    ]
    return table(
        ('', 'MCP', 'CLI'),
        rows,
        'Higgsfield MCP beside the CLI for chat and coding agents.',
    )


def body_html():
    what = f'''<section><h2>What it is</h2>
{figure_html()}
<p>Higgsfield MCP connects Claude, ChatGPT, Cursor, and other MCP clients to Higgsfield. Those clients generate images, video, 3D models, and audio with your account and credits.</p>
<p>The server URL is {code(SERVER)}. Sign-in uses OAuth, with no API key.</p>
<p>Sources: {ext(CONNECT, "connect guide")}, {ext(WHAT, "MCP overview")}.</p>
<p>You need an active Higgsfield subscription. The Free plan has 0 credits a month.</p>
<p>Source: {ext(PRICING, "pricing")}.</p>
<p>Open {ext(MCP, "Higgsfield MCP")} to start from the vendor page.</p>
</section>'''
    changed = f'''<section><h2>What changed</h2>
<p>Claude Opus 5.6 launched on {when("2026-12-21", "December 21, 2026")}. Anthropic says it improves at front-end web work.</p>
<p>Anthropic also says Opus 5.6 improves at producing 3D models, simulations, and visualizations. Source: {ext(OPUS, "Anthropic")}.</p>
<p>Higgsfield then posted playable browser games built with Claude Opus 5.6 and Higgsfield MCP. Those builds are covered under Games and 3D.</p>
</section>'''
    setup = f'''<section><h2>Setup</h2>
<p>You need an active Higgsfield subscription and an account in the agent. The {ext(CONNECT, "connect guide")} is the source for these steps.</p>
<h3>Claude</h3>
<p>This path covers claude.ai, Claude Desktop, and Cowork.</p>
<ol>
<li>Open {ext(CONNECTORS, "claude.ai/customize/connectors")}.</li>
<li>Click Add custom connector. Name it Higgsfield and paste {code(SERVER)}.</li>
<li>Click Add, then Connect, and sign in with your Higgsfield account.</li>
</ol>
<h3>ChatGPT</h3>
<ol>
<li>Open {ext(PLUGINS, "chatgpt.com/plugins")} and search for Higgsfield.</li>
<li>Click Add and sign in.</li>
<li>Mention {code("@Higgsfield")} in a chat.</li>
</ol>
<h3>Cursor</h3>
<ol>
<li>Open the Plugins tab and search for Higgsfield.</li>
<li>Click Connect and approve the sign-in.</li>
</ol>
<h3>Claude Code and Codex</h3>
<p>Higgsfield documents the CLI and skills for these agents. The commands below are for you to run.</p>
<p>Sources: {ext(CONNECT, "connect guide")}, {ext(CLI, "CLI guide")}, {ext(SKILLS, "skills repository")}.</p>
{pre_cli()}
<p>Claude Code can also add the plugin with {code(PLUGIN_MARKET)}, then {code(PLUGIN_INSTALL)}.</p>
<h3>Check the connection</h3>
<p>Ask {code(BALANCE)}. If no tool is called, start a new chat, name Higgsfield, and check that the connector is on.</p>
<p>If the agent says authorization with the MCP server failed, the sign-in expired. Disconnect, connect again, and sign in.</p>
</section>'''
    compare = f'''<section><h2>MCP or CLI</h2>
<p>MCP is for chat agents. The CLI is for coding agents.</p>
<p>Both use the same account and credit rates, with no API key. Source: {ext(CLI, "CLI guide")}.</p>
{mcp_cli_table()}
<p>Unlimited models and free generations work through MCP in Claude, Cowork, and ChatGPT. CLI and Claude Code generations deduct credits.</p>
<p>Voice cloning, Meta Ads, TikTok, and the Higgsfield Apps catalog work only in Claude. Canvas works only in ChatGPT.</p>
<p>Source: {ext(CONNECT, "connect guide")}.</p>
<p>Mangaka and Face Swap work only on the website. Source: {ext(WHAT, "MCP overview")}.</p>
</section>'''
    credits = f'''<section><h2>Credits and plans</h2>
<p>MCP generations use the same credit rates as the website.</p>
<p>A free generation is used only when you ask for it: {code(FREE_ASK)}</p>
<p>Otherwise credits are deducted. Sources: {ext(CONNECT, "connect guide")}, {ext(WHAT, "MCP overview")}.</p>
<p>Agents have no built-in credit cap. Start each session with this prompt.</p>
{pre("approve")}
{copy_btn("approve")}
<p>Subscription credits do not roll over. Individual and Team prices below are US dollars for US customers.</p>
<p>Source: {ext(PRICING, "pricing")}.</p>
{plan_table()}
<p>Ultra also comes in 6,000 and 9,000 credit sizes. Team is 2 to 9 seats.</p>
<p>See {ext(PRICING, "Higgsfield pricing")} for those rows.</p>
</section>'''
    workflow = f'''<section><h2>Workflow</h2>
<p>This sequence takes an ad reference from the catalog to a finished ad in Claude or ChatGPT.</p>
<ol>
<li>Pick references from the catalog listings below.</li>
<li>Write a beat sheet with hook, reveal, proof, and close.</li>
<li>Start the session with the credit-approval prompt and a balance check.</li>
<li>Upload the product photo and name its role.</li>
<li>Generate the ad with {code("/ugc-flow")}.</li>
<li>Make variants of an ad you own with Ad Multiplier.</li>
<li>Resize static ads with {code("/marketing-resize-ads")}.</li>
<li>Open Assets on higgsfield.ai for the results.</li>
</ol>
<h3>1. Pick references</h3>
<p>Open {catalog_link("meta-ad-library")} for a competitor's live ads and the original creative. Open {catalog_link("tiktok-creative-center-top-ads")} for short-form hooks and pacing by market.</p>
<p>Open {catalog_link("ugc-formats")} for brand posts filtered by hook, style, or brand, plus transcripts. Open {catalog_link("foreplay")} to save paid-social references on a research board.</p>
<h3>2. Write a beat sheet</h3>
<p>Use the fields on the <a href="/guides/ugc-reference-to-brief/">UGC reference guide</a>: hook, product reveal, proof, and close.</p>
<p>Take the structure from someone else's ad. Leave the footage, voice, and likeness with the original.</p>
{pre("brief")}
{copy_btn("brief")}
<h3>3. Start the session</h3>
<p>Paste the credit-approval prompt from Credits and plans. Then ask {code(BALANCE)}.</p>
{pre("balance")}
{copy_btn("balance")}
<h3>4. Upload the product photo</h3>
<p>The agent opens a Higgsfield upload window. Name the role of each file.</p>
<p>In Claude, a direct image URL can be imported. Source: {ext(CONNECT, "connect guide")}.</p>
{pre("upload")}
{copy_btn("upload")}
<h3>5. Generate the ad</h3>
<p>{code("/ugc-flow")} takes a concept and script to a finished 9:16 video. Source: {ext(MCP, "Higgsfield MCP")}.</p>
{pre("ugc")}
{copy_btn("ugc")}
<h3>6. Make variants</h3>
<p>Ad Multiplier swaps character, outfit, location, or objects. It keeps the cut, pacing, and original audio.</p>
<p>Captions can be removed. Use it on an ad you own.</p>
<p>Source: {ext(MULTIPLIER, "Ad Multiplier")}.</p>
{pre("multiplier")}
{copy_btn("multiplier")}
<h3>7. Resize static ads</h3>
<p>{code("/marketing-resize-ads")} adapts a static ad for 1:1, 4:5, and 9:16. Source: {ext(MCP, "Higgsfield MCP")}.</p>
{pre("resize")}
{copy_btn("resize")}
<h3>8. Find the results</h3>
<p>Results land in Assets on higgsfield.ai. Source: {ext(CONNECT, "connect guide")}.</p>
</section>'''
    games = f'''<section><h2>Games and 3D</h2>
<p>On {when("2026-12-24", "December 24, 2026")}, Higgsfield posted a playable 3v3 shooter. The build used Claude Opus 5.6 and Higgsfield MCP and took around 3 hours.</p>
<p>Source: {ext(X_SHOOTER, "Higgsfield on X")}.</p>
<p>Higgsfield said Opus wrote the game logic, movement physics, and combat. Three.js renders the game in the browser.</p>
<p>On {when("2026-12-25", "December 25, 2026")}, Higgsfield posted a playable skateboarding game. Source: {ext(X_SKATE, "Higgsfield on X")}.</p>
<p>Higgsfield said Claude handled logic, physics, and tricks. Higgsfield MCP generated characters, textures, and environment assets.</p>
<p>Claude writes the code. Higgsfield supplies characters, textures, and environment assets.</p>
<p>Websites, web apps, and browser games can be built and published from the chat in Claude and ChatGPT.</p>
<p>Publishing a game to Higgsfield works only in Claude. Source: {ext(CONNECT, "connect guide")}.</p>
</section>'''
    source_items = ''.join(
        f'<li>{ext(item["url"], item["label"])}</li>' for item in SOURCES
    )
    catalog_items = ''.join(
        f'<li>{catalog_link(slug)}</li>' for slug in LIBRARY_SLUGS
    )
    sources = f'''<section><h2>Sources</h2>
<ul>{source_items}</ul>
<ul>
<li><a href="/guides/ugc-reference-to-brief/">UGC reference to brief</a></li>
{catalog_items}
</ul>
</section>'''
    fragment = what + changed + setup + compare + credits + workflow + games + sources
    guard(fragment)
    return fragment


def pre_cli():
    text = '\n'.join((CLI_INSTALL, CLI_LOGIN, CLI_SKILLS))
    return f'<pre class="prompt-copy" id="prompt-cli"><code>{_lp().E(text)}</code></pre>'


def sources_markdown():
    lines = ['## Sources', '']
    for item in SOURCES:
        lines.append(f'- {item["label"]}: {item["url"]}')
    lines += [
        '',
        '- UGC reference to brief: /guides/ugc-reference-to-brief/',
        '',
    ]
    return '\n'.join(lines)


def build(B):
    L = _lp()
    body = body_html()
    faqs = [
        (
            'Do I need an API key?',
            'No. Higgsfield MCP uses OAuth sign-in, so you do not need an API key.',
        ),
        (
            'Do Unlimited models and free generations work through MCP?',
            'Yes, in Claude, Cowork, and ChatGPT. Through the CLI or Claude Code, generations deduct credits.',
        ),
        (
            'Can I limit how many credits the agent uses?',
            'Agents have no built-in credit cap. Give the agent a spend rule in the conversation.',
        ),
        (
            'Does it work in Claude Code?',
            'Yes. Claude Code uses the Higgsfield CLI and skills.',
        ),
        (
            'Where do my generations appear?',
            'They land in Assets on higgsfield.ai, with generations made on the website.',
        ),
    ]
    for _question, answer in faqs:
        guard(f'<p>{answer}</p>')
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in LIBRARY_SLUGS]
    PAGE['json'] = {
        'prompts': PROMPTS,
        'sources': SOURCES,
        'serverUrl': SERVER,
        'screenshot': {
            'src': SHOT,
            'sourceUrl': MCP,
            'captured': '2026-12-26',
            'width': SHOT_WIDTH,
            'height': SHOT_HEIGHT,
        },
        'libraries': LIBRARY_SLUGS,
        'plans': [
            {'plan': 'Free', 'credits': '0', 'billedYearly': 'Free', 'billedMonthly': 'Free'},
            {'plan': 'Starter', 'credits': '270', 'billedYearly': '$19/mo', 'billedMonthly': '$19/mo'},
            {'plan': 'Plus', 'credits': '1,200', 'billedYearly': '$30/mo', 'billedMonthly': '$47 first month, then $59/mo'},
            {'plan': 'Ultra', 'credits': '3,000', 'billedYearly': '$45/mo', 'billedMonthly': '$79 first month, then $129/mo'},
            {'plan': 'Team', 'credits': '1,000 per seat', 'billedYearly': '$45 per seat/mo', 'billedMonthly': '$55 per seat/mo'},
        ],
    }
    md_parts = [
        L.html_to_markdown(body),
        '## FAQ',
        '',
        L.faq_markdown(faqs),
    ]
    markdown = re.sub(r'\n{3,}', '\n\n', '\n\n'.join(md_parts)).strip() + '\n'
    for key, text in PROMPTS.items():
        first = text.splitlines()[0]
        if first not in markdown:
            raise SystemExit(f'higgsfield-mcp markdown is missing prompt {key}')
        if first not in body:
            raise SystemExit(f'higgsfield-mcp HTML is missing prompt {key}')
    if X_SHOOTER not in markdown or X_SKATE not in markdown:
        raise SystemExit('higgsfield-mcp markdown is missing an X source')
    return body, [L.item_list('Ad libraries that start this workflow', entries), L.faq_schema(faqs)], markdown, L.faq_html(faqs, 'FAQ')


PAGE = {
    'path': PATH,
    'nav': 'Higgsfield MCP',
    'quick_heading': 'Reference libraries',
    'quick_answer': 'Start with these catalog libraries. Open a card for that listing.',
    'related_heading': 'Related guides',
    'title': 'Higgsfield MCP setup and credits',
    'h1': 'Higgsfield MCP: setup, credits, and an ad workflow',
    'meta': 'Higgsfield MCP lets Claude, ChatGPT, and Cursor generate images and video with your credits. Setup uses OAuth, and agents have no credit cap.',
    'answer': 'Higgsfield MCP connects Claude, ChatGPT, Cursor, and other MCP clients to your Higgsfield account for images, video, 3D, and audio. Agents have no credit cap, so ask for the cost and wait before each generation.',
    'updated': '2026-12-26',
    'related': [
        ('/guides/ai-ugc-ad-workflow/', 'AI UGC ad workflow'),
        ('/guides/ugc-reference-to-brief/', 'Turn UGC examples into an original brief'),
        ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'),
        ('/guides/21st-dev-mcp/', '21st.dev MCP setup and pricing'),
        ('/libraries/ads/', 'Ads library'),
    ],
    'build': build,
    'deck': 'Setup, credits, and a path from catalog ad references to a finished ad.',
    'json': True,
}
