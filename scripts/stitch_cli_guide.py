"""Guide for the Stitch CLI design skills and Google OAuth sign-in.

Facts are the vendor pages listed in SOURCES. No catalog records were added.
The CLI was not installed and no skill was run.
The X posts are source lines in the Markdown and JSON twins only.
"""
import re

PATH = '/guides/stitch-cli-design-skills/'
SLUGS = [
    'getdesign-md',
    'devault-design-md',
    'anthropic-skills',
    'impeccable',
    'inspo-mcp',
    'inspicado',
]
PICK_SLUGS = list(SLUGS)

OVERVIEW = 'https://stitch.withgoogle.com/docs/cli/overview/'
NPM = 'https://www.npmjs.com/package/@google/stitch'
REPO = 'https://github.com/google-labs-code/stitch-sdk'
SKILLS = 'https://stitch.withgoogle.com/docs/cli/mcp-and-skills/'
TOOLS = 'https://stitch.withgoogle.com/docs/cli/reference/mcp-tools/'
SYSTEMS = 'https://stitch.withgoogle.com/docs/cli/design-systems/'
X_POST = 'https://x.com/stitchbygoogle/status/2133637083197776317'
X_REPLY = 'https://x.com/stitchbygoogle/status/2133637084443447655'

ROWS = [
    ('CLI and /stitch skill', 'stitch login', 'On', 'Project DESIGN.md'),
    ('Stitch MCP', 'stitch mcp start', 'On', 'Three calls fail'),
    ('Non-Canvas MCP', 'stitch mcp start', 'Off', 'After disable canvas'),
]

SOURCES = [
    {'label': 'Stitch on X', 'url': X_POST, 'date': '2026-12-17'},
    {'label': 'Stitch docs reply on X', 'url': X_REPLY, 'date': '2026-12-17'},
    {'label': 'CLI quickstart', 'url': OVERVIEW, 'date': '2026-12-18'},
    {'label': 'npm package @google/stitch', 'url': NPM, 'date': '2026-12-18'},
    {'label': 'stitch-sdk source', 'url': REPO, 'date': '2026-12-18'},
    {'label': 'Agent skills and MCP', 'url': SKILLS, 'date': '2026-12-18'},
    {'label': 'MCP tools reference', 'url': TOOLS, 'date': '2026-12-18'},
    {'label': 'Design systems', 'url': SYSTEMS, 'date': '2026-12-18'},
]


def _lp():
    import landing_pages
    return landing_pages


def ext(url, label):
    return _lp().external('stitch-cli-design-skills', url, label)


def code(text):
    return f'<code>{_lp().E(text)}</code>'


def when(iso, label):
    return f'<time datetime="{iso}">{label}</time>'


def guard(fragment):
    """Keep guide prose inside the copy rules before it reaches the page."""
    L = _lp()
    if '\u2014' in fragment or '\u2013' in fragment:
        raise SystemExit('stitch-cli copy contains a dash')
    for tag, pattern in (('p', r'<p>(.*?)</p>'), ('li', r'<li>(.*?)</li>')):
        for inner in re.findall(pattern, fragment, flags=re.S):
            text = L.plain(inner)
            parts = [part for part in re.split(r'(?<=[.!?])\s+', text) if part.strip()]
            if tag == 'p' and len(parts) > 2:
                raise SystemExit(f'stitch-cli paragraph has {len(parts)} sentences: {text}')
            for part in parts:
                words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.-]*", part)
                if len(words) > 20:
                    raise SystemExit(f'stitch-cli sentence is {len(words)} words: {part}')


def comparison_table():
    L = _lp()
    body = []
    for row in ROWS:
        cells = ''.join(f'<td>{L.E(cell)}</td>' if cell else '<td></td>' for cell in row[1:])
        body.append(f'<tr><th scope="row">{L.E(row[0])}</th>{cells}</tr>')
    head = ''.join(
        f'<th scope="col">{label}</th>'
        for label in ('Path', 'Auth', 'Canvas', 'Design system')
    )
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        '<caption class="sr-only">CLI skill, Stitch MCP, and non-Canvas MCP.</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
    )


def catalog_table(B):
    L = _lp()
    rows = []
    for slug in SLUGS:
        record = L.resource(slug)
        import table_cells
        rows.append(
            f'<tr id="row-{slug}">'
            f'<td><span class="name-cell">{B.vendor_icon(record)}'
            f'<a href="/resources/{slug}/">{L.E(record["name"])}</a></span></td>'
            f'<td>{L.E(record["kind"])}</td>'
            f'<td>{table_cells.best_for_html(record)}</td>'
            '</tr>'
        )
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        '<caption class="sr-only">Catalog DESIGN.md files, design skills, and design MCPs.</caption>'
        '<thead><tr><th scope="col">Name</th><th scope="col">Type</th><th scope="col">Best for</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def comparison_markdown():
    lines = [
        '| Path | Auth | Canvas | Design system |',
        '| --- | --- | --- | --- |',
    ]
    for row in ROWS:
        cells = [cell.replace('|', '/') if cell else '' for cell in row]
        lines.append('| ' + ' | '.join(cells) + ' |')
    return '\n'.join(lines)


def sources_markdown():
    lines = ['## Sources', '']
    for source in SOURCES:
        lines.append(f'- {source["label"]} ({source["date"]}): {source["url"]}')
    lines.append('')
    return '\n'.join(lines)


def build(B):
    L = _lp()
    dec17 = when('2026-12-17', 'December 17, 2026')
    overview = ext(OVERVIEW, 'CLI quickstart')
    npm = ext(NPM, '@google/stitch')
    repo = ext(REPO, 'stitch-sdk')
    skills = ext(SKILLS, 'skills docs')
    tools = ext(TOOLS, 'MCP tools')
    systems = ext(SYSTEMS, 'design systems doc')
    changed = f'''<section><h2>What changed in Stitch CLI design skills?</h2>
<p>On {dec17}, Google Stitch updated the design skills in its CLI.</p>
<p>Interactive use works with {code('stitch login')}, one Google OAuth sign-in.</p>
<p>Agents can leave or act on Canvas comments, tidy screens, and adjust layouts.</p>
<p>They can make direct visual edits and prompt the Stitch design agent.</p>
<p>The export menu adds one-click agent handoff.</p>
<p>Read the {overview}, the {skills}, the {tools}, and the {systems}.</p>
</section>'''
    sign = f'''<section><h2>How do I sign in and install Stitch CLI?</h2>
<p>The package is {npm}.</p>
<p>The source repo is {repo}.</p>
<p>It needs Node.js 20 or later.</p>
<p>The quickstart names v0.14.1.</p>
<p>Install with {code('npm install -g @google/stitch')}, or run {code('npx @google/stitch@latest')}.</p>
<p>{code('stitch login')} uses browser Google OAuth.</p>
<p>It covers Canvas projects, agent conversations, comment attribution, and workspace workflows.</p>
<p>Comment attribution uses the label {code('Agent on behalf of')}.</p>
<p>Set {code('STITCH_API_KEY')}, or run {code('stitch config set apiKey --global')}.</p>
<p>The key stays optional for headless and CI file, node, and comment work.</p>
</section>'''
    skill = f'''<section><h2>What does the bundled Stitch skill include?</h2>
<p>Install it with {code('stitch agent-skills add')}. That writes {code('.agents/skills/stitch/')}.</p>
<p>For a user folder, run {code('stitch agent-skills add --user')}. That writes {code('~/.agents/skills/stitch/')}.</p>
<p>Pass {code('--target claude')}, {code('--target antigravity')}, {code('--target all')}, or {code('--dir')}.</p>
<p>Documented clients are Claude Code, Codex, Gemini CLI, Cursor, OpenCode, and Antigravity.</p>
<ol>
<li>Canvas and screen design is {code('.agents/skills/stitch/SKILL.md')}. It covers projects, {code('stitch create message --wait')}, files, DESIGN.md, nodes, comments, and assets.</li>
<li>Design system sync is {code('.agents/skills/stitch/flows/design.md')}. It authors DESIGN.md from a codebase or a brief, then syncs the design_system node.</li>
<li>Local UI review is {code('.agents/skills/stitch/flows/review.md')}. It captures a live route from a local dev server, then audits the DOM and a screenshot against DESIGN.md.</li>
</ol>
<p>{code('stitch enable loop')} adds codebase prototyping in {code('flows/prototype.md')}.</p>
<p>{code('stitch agent-skills list')} shows what is installed. {code('stitch agent-skills update')} keeps local edits.</p>
</section>'''
    nouns = f'''<section><h2>Which Canvas commands does Stitch CLI use?</h2>
<ul>
<li>{code('file')} stores HTML screens, DESIGN.md, and assets.</li>
<li>{code('--etag')} on file handles concurrency.</li>
<li>{code('node')} places and arranges items on the 2D Canvas.</li>
<li>{code('comment')} holds anchored comment threads.</li>
<li>{code('conversation')} and {code('message')} send a prompt with {code('stitch create message --wait')}.</li>
</ul>
</section>'''
    table_html = comparison_table()
    compare = f'''<section><h2>How do the CLI skill, Stitch MCP, and non-Canvas MCP compare?</h2>
<p>The table compares auth, Canvas, and design-system support for the three paths. Use the CLI or the /stitch skill on a default Canvas project.</p>
{table_html}
<p>On a Canvas project, the design system is the project's {ext(SYSTEMS, 'DESIGN.md')} file.</p>
<p>The file appears as a design_system node.</p>
<p>The Stitch agent follows that file on each turn.</p>
<p>From @google/stitch 0.14.0, default projects set experiments.canvas to true.</p>
<p>While Canvas is on, design-system calls in the {tools} fail with {code('VALIDATION_ERROR')}.</p>
<p>{code('stitch_create')} fails for a design system.</p>
<p>{code('stitch_edit')} fails for a design system or for {code('patch.designSystem')}.</p>
<p>{code('stitch_generate')} fails for newProject without a project.</p>
<p>For default Canvas projects, use the CLI or the /stitch skill.</p>
<p>Run {code('stitch disable canvas')}, then restart {code('stitch mcp start')}, before those calls.</p>
<p>The seven verb tools are {code('stitch_find')}, {code('stitch_get')}, {code('stitch_create')}, {code('stitch_edit')}, {code('stitch_generate')}, {code('stitch_delete')}, and {code('stitch_url')}.</p>
<p>Register it with {code('stitch mcp install')}, or run {code('stitch mcp start')} over stdio.</p>
<p>The default install registers Antigravity, Claude Code, Claude Desktop, Cursor, and VS Code.</p>
<p>Pass {code('--target antigravity')}, {code('--target claude')}, {code('--target cursor')}, or {code('--target vscode')}.</p>
<p>Pass {code('--dry-run')} to preview the install.</p>
</section>'''
    checklist = f'''<section><h2>How do I set up Stitch CLI?</h2>
<p>These steps follow the {overview} and the {skills}.</p>
<ol>
<li>Install {code('@google/stitch')} on Node.js 20 or later.</li>
<li>Run {code('stitch login')} for Google OAuth in the browser.</li>
<li>Run {code('stitch agent-skills add')} for the project, or pass {code('--user')}.</li>
<li>Run {code('stitch mcp install')}, or run {code('stitch mcp start')} over stdio.</li>
<li>On a default Canvas project, use the CLI or the /stitch skill.</li>
<li>For the three blocked calls, run {code('stitch disable canvas')} and restart {code('stitch mcp start')}.</li>
</ol>
</section>'''
    catalog_html = catalog_table(B)
    catalog = f'''<section><h2>Which catalog records sit next to Stitch?</h2>
<p>These records cover DESIGN.md files, design skills, and design inspiration MCPs. Open a name when you need that record's listing.</p>
{catalog_html}
<p>Read the <a href="/guides/design-md/">DESIGN.md guide</a> and the <a href="/guides/design-inspiration-mcp/">design inspiration MCP guide</a>.</p>
<p>Open the <a href="/guides/agent-skills-directory/">agent skills directory</a> and the <a href="/collections/agent-skills/">agent skills</a> collection.</p>
<p>The <a href="/collections/design-systems/">design systems</a> and <a href="/collections/design-context/">design context</a> collections list related records.</p>
{L.twin_links(PATH)}
</section>'''
    for fragment in (changed, sign, skill, nouns, compare, checklist, catalog):
        guard(fragment)
    if table_html not in compare or catalog_html not in catalog:
        raise SystemExit('stitch-cli table markup drifted')
    faqs = [
        (
            'When do I use the /stitch skill?',
            'Use the <code>/stitch</code> skill on a default Canvas project. Use Stitch MCP after Canvas is off.',
        ),
        (
            'When do the Stitch MCP design calls work?',
            'Three calls fail with <code>VALIDATION_ERROR</code> while Canvas is on. Run <code>stitch disable canvas</code>, then restart <code>stitch mcp start</code>.',
        ),
        (
            'How does Stitch CLI sign-in work?',
            'Run <code>stitch login</code> for browser Google OAuth. That sign-in covers Canvas projects, conversations, comments, and workspace workflows.',
        ),
    ]
    for _question, answer in faqs:
        guard(f'<p>{answer}</p>')
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in SLUGS]
    keys = ('path', 'auth', 'canvas', 'designSystem')
    PAGE['json'] = {
        'comparison': [dict(zip(keys, row)) for row in ROWS],
        'sources': SOURCES,
    }
    catalog_lines = ['']
    for slug in SLUGS:
        record = L.resource(slug)
        catalog_lines.append(f'- {record["name"]} ({record["kind"]}): /resources/{slug}/')
    catalog_lines.append('')
    html = changed + sign + skill + nouns + compare + checklist + catalog
    if X_POST in html or X_REPLY in html or 'x.com' in html:
        raise SystemExit('stitch-cli HTML includes an X URL')
    md_parts = [
        L.html_to_markdown(changed),
        L.html_to_markdown(sign),
        L.html_to_markdown(skill),
        L.html_to_markdown(nouns),
        L.html_to_markdown(compare.replace(table_html, '\n\n' + comparison_markdown() + '\n\n')),
        L.html_to_markdown(checklist),
        L.html_to_markdown(catalog.replace(catalog_html, '\n'.join(catalog_lines))),
        '## FAQ',
        '',
        L.faq_markdown(faqs),
        sources_markdown(),
    ]
    markdown = re.sub(r'\n{3,}', '\n\n', '\n\n'.join(md_parts)).strip() + '\n'
    if X_POST not in markdown or X_REPLY not in markdown:
        raise SystemExit('stitch-cli markdown is missing an X source')
    return html, [L.item_list('Catalog DESIGN.md files, design skills, and design MCPs', entries), L.faq_schema(faqs)], markdown, L.faq_html(faqs)


PAGE = {
    'path': PATH,
    'nav': 'Stitch CLI',
    'quick_heading': 'Which Stitch CLI resources should I open first?',
    'related_heading': 'Which pages sit next to the Stitch CLI guide?',
    'title': 'Stitch CLI design skills',
    'h1': 'Stitch CLI design skills use Google sign-in',
    'meta': 'Stitch CLI design skills now use one Google sign-in. Use the /stitch skill on Canvas projects, and use Stitch MCP after Canvas is off.',
    'answer': 'Stitch CLI design skills now use one Google sign-in. Use the /stitch skill on Canvas projects, and use Stitch MCP after Canvas is off.',
    'updated': '2026-12-18',
    'related': [
        ('/guides/design-md/', 'DESIGN.md'),
        ('/guides/design-inspiration-mcp/', 'Design inspiration MCP'),
        ('/guides/agent-skills-directory/', 'Agent skills directory'),
        ('/guides/frontend-design-skill/', 'Frontend design skill'),
        ('/guides/claude-design/', 'Claude Design'),
        ('/collections/design-systems/', 'Design systems'),
        ('/collections/design-context/', 'Design context'),
        ('/collections/agent-skills/', 'Agent skills'),
    ],
    'build': build,
    'deck': 'When to use the Stitch CLI skill on Canvas, and when Stitch MCP needs Canvas off.',
    'json': True,
}
