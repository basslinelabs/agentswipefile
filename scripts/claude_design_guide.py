"""Guide for where Claude Design, Figma skills, and Framer skills live.

Facts are taken from the vendor pages listed in SOURCES, read on 2026-12-15.
No catalog records were added. No skill was installed and no page script was run.
The X post is a source line in the Markdown and JSON twins only.
"""
import re

PATH = '/guides/claude-design/'
SLUGS = [
    'anthropic-skills',
    'impeccable',
    'ui-ux-pro-max',
    'taste-skill',
    'getdesign-md',
    'devault-design-md',
]
PICK_SLUGS = list(SLUGS)

CHANGELOG = 'https://claude.com/changelog/claude-design-built-into-claude'
START = 'https://support.claude.com/en/articles/14604416-get-started-with-claude-design'
SETUP = 'https://support.claude.com/en/articles/14604397-set-up-your-design-system-in-claude-design'
FIGMA = 'https://help.figma.com/hc/en-us/articles/40283639496599-Create-and-manage-custom-skills-in-Figma'
FIGMA_NOTES = 'https://www.figma.com/release-notes/'
FRAMER_UPDATES = 'https://www.framer.com/updates'
FRAMER_SKILLS = 'https://www.framer.com/skills'
FRAMER_ACADEMY = 'https://www.framer.com/academy/lessons/framer-project-skills'
X_POST = 'https://x.com/nateparrott/status/2132527775705932024'

# Short cells. A blank plans cell stays blank. Prose under the table holds the longer facts.
ROWS = [
    (
        'Claude Design',
        'Repo, design files, uploads, or local code',
        'Ask, Output then Design, or /design',
        'Any chat, Claude Code, or Artifacts',
        'Free, Pro, Max, Ultra, Team, Enterprise',
    ),
    (
        'Figma agent',
        'Markdown file, Agent Skills spec',
        'Slash command',
        'All files, in Figma Design and Figma Make',
        'Starter, Professional, Education (not K-12), Organization, Enterprise',
    ),
    (
        'Framer Agent',
        'Name, description, and instructions',
        'Always apply, or on demand',
        'Every project in the workspace',
        '',
    ),
]

SOURCES = [
    {'label': 'Claude changelog', 'url': CHANGELOG, 'date': '2026-12-14'},
    {'label': 'Get started with Claude Design', 'url': START, 'date': '2026-12-15'},
    {'label': 'Set up your design system in Claude Design', 'url': SETUP, 'date': '2026-12-15'},
    {'label': 'Create and manage custom skills in Figma', 'url': FIGMA, 'date': '2026-12-15'},
    {'label': 'Figma release notes', 'url': FIGMA_NOTES, 'date': '2026-11-30'},
    {'label': 'Framer updates', 'url': FRAMER_UPDATES, 'date': '2026-12-08'},
    {'label': 'Framer skills', 'url': FRAMER_SKILLS, 'date': '2026-12-15'},
    {'label': 'Framer Academy, project skills', 'url': FRAMER_ACADEMY, 'date': '2026-09-28'},
    {'label': 'Nate Parrott on X', 'url': X_POST, 'date': '2026-12-14'},
]


def _lp():
    import landing_pages
    return landing_pages


def ext(url, label):
    return _lp().external('claude-design', url, label)


def when(iso, label):
    return f'<time datetime="{iso}">{label}</time>'


def guard(fragment):
    """Keep guide prose inside the copy rules before it reaches the page."""
    L = _lp()
    if '\u2014' in fragment:
        raise SystemExit('claude-design copy contains an em dash')
    for tag, pattern in (('p', r'<p>(.*?)</p>'), ('li', r'<li>(.*?)</li>')):
        for inner in re.findall(pattern, fragment, flags=re.S):
            text = L.plain(inner)
            parts = [part for part in re.split(r'(?<=[.!?])\s+', text) if part.strip()]
            if tag == 'p' and len(parts) > 2:
                raise SystemExit(f'claude-design paragraph has {len(parts)} sentences: {text}')
            for part in parts:
                words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./-]*", part)
                if len(words) > 20:
                    raise SystemExit(f'claude-design sentence is {len(words)} words: {part}')


def comparison_table():
    L = _lp()
    body = []
    for row in ROWS:
        cells = ''.join(f'<td>{L.E(cell)}</td>' if cell else '<td></td>' for cell in row[1:])
        body.append(f'<tr><th scope="row">{L.E(row[0])}</th>{cells}</tr>')
    head = ''.join(
        f'<th scope="col">{label}</th>'
        for label in ('Tool', 'Format', 'Invoke', 'Scope', 'Plans')
    )
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        '<caption class="sr-only">Format, invoke, scope, and plans.</caption>'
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
        '<caption class="sr-only">Catalog design skills and design-system files.</caption>'
        '<thead><tr><th scope="col">Name</th><th scope="col">Type</th><th scope="col">Best for</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def comparison_markdown():
    lines = [
        '| Tool | Format | Invoke | Scope | Plans |',
        '| --- | --- | --- | --- | --- |',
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
    closed = when('2026-12-14', 'December 14, 2026')
    nov30 = when('2026-11-30', 'November 30, 2026')
    dec8 = when('2026-12-08', 'December 8, 2026')
    where = f'''<section><h2>Where does Claude Design live now?</h2>
<p>{ext(CHANGELOG, "Claude Design")} is built into Claude. You can start a design in any chat, in Claude Code, or from the Artifacts page.</p>
<p>New designs open on a full canvas. Claude Design is on Free, Pro, Max, Ultra, Team, and Enterprise plans.</p>
<p>Anthropic closed claude.ai/design on {closed}. That address now opens Claude.</p>
<p>{ext(START, "Design")} is one of the templates you start an artifact from. In a chat, ask for a design, or select Output, then Design.</p>
<p>In Claude Code, <code>/design</code> creates a design. <code>/design-sync</code> pulls a design system from a GitHub repo, design files, raw uploads, or a local codebase.</p>
<p><code>/design-sync</code> needs Claude Code 2.1.329 or later. From the design's name menu, choose Hand off to Claude Code.</p>
<p>{ext(SETUP, "Design systems")} are in beta on Pro, Max, Ultra, Team, and Enterprise. They are on by default on Pro, Max, Ultra, and Team.</p>
<p>On Enterprise, design systems stay off until an owner turns them on. The path is Organization settings, then Artifacts.</p>
<p>On Team and Enterprise, only an Owner or Primary Owner can share a design system. The same role sets the organization default.</p>
</section>'''
    compare = f'''<section><h2>How do Claude Design, Figma, and Framer skills compare?</h2>
<p>The table compares format, invoke, scope, and plans for the three tools. A blank plans cell stays blank.</p>
{comparison_table()}
<p>The Free plan does not include design systems in Claude. You can download design systems you own.</p>
<p>{ext(FIGMA, "Figma skills")} are Markdown files that follow the Agent Skills specification. You invoke one with a slash command.</p>
<p>Create one in the chat sidebar, ask the agent to write one, or upload a Markdown file. The upload is a single Markdown file.</p>
<p>Custom skills do not support scripts, references, or assets folders. The Figma agent is not available on Government plans.</p>
<p>{ext(FIGMA_NOTES, "Enterprise plans")} can publish skills to a workspace. That release is dated {nov30}.</p>
<p>{ext(FRAMER_UPDATES, "Workspace Skills")} shipped on {dec8}. Write a skill once, and the Framer Agent uses it in every project in the workspace.</p>
<p>A skill can always apply, or run on demand. Admins and editors add one under Workspace Settings, then Skills, or ask the Agent to create one.</p>
<p>A Framer skill has a {ext(FRAMER_SKILLS, "name, a short description, and instructions")} in a Content field. The {ext(FRAMER_ACADEMY, "title is the slash command")}.</p>
</section>'''
    checklist = f'''<section><h2>What if I used claude.ai/design?</h2>
<p>These steps are from the {ext(CHANGELOG, "Claude changelog")} and the {ext(SETUP, "design system setup")}.</p>
<ol>
<li>Anthropic closed claude.ai/design on {closed}, and that address now opens Claude.</li>
<li>Chats and comments from claude.ai/design do not move, and they can no longer be read.</li>
<li>The Help Center covers moving or downloading projects before they are deleted.</li>
<li>On a paid plan, choose Move to Claude from the design system's menu on the Artifacts page.</li>
<li>On the Free plan, download design systems you own.</li>
<li>Under the HIPAA-ready configuration, only an Owner or Primary Owner can use Move everything.</li>
</ol>
</section>'''
    catalog = f'''<section><h2>Which design skills are already in the catalog?</h2>
<p>These records are design skills and design-system files already in the catalog. Anthropic Skills is the catalog record for example Agent Skills and the specification.</p>
{catalog_table(B)}
<p>Read the <a href="/guides/design-md/">DESIGN.md guide</a>, the <a href="/guides/frontend-design-skill/">frontend design skill guide</a>, and the <a href="/compare/impeccable-vs-ui-ux-pro-max/">Impeccable skill comparison</a>.</p>
<p>Open the <a href="/guides/agent-skills-directory/">agent skills directory</a> and the <a href="/collections/agent-skills/">agent skills</a>, <a href="/collections/design-systems/">design systems</a>, and <a href="/collections/design-context/">design context</a> collections.</p>
{L.twin_links(PATH)}
</section>'''
    for fragment in (where, compare, checklist, catalog):
        guard(fragment)
    table_html = comparison_table()
    catalog_html = catalog_table(B)
    if table_html not in compare or catalog_html not in catalog:
        raise SystemExit('claude-design table markup drifted')
    faqs = [
        (
            'Where do I start a design in Claude?',
            'Start in any chat, in Claude Code, or from the Artifacts page. In Claude Code, run <code>/design</code> to create a design.',
        ),
        (
            'How do I invoke a Figma custom skill?',
            'Type a slash command in the prompt box, such as <code>/follow-ds-guidelines</code>. The skill name is that command.',
        ),
        (
            'What does a Framer skill contain?',
            'Give it a name and a short description, then add instructions in the Content field. You can also ask the Agent to create one.',
        ),
    ]
    for _question, answer in faqs:
        guard(f'<p>{answer}</p>')
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in SLUGS]
    keys = ('tool', 'format', 'invoke', 'scope', 'plans')
    PAGE['json'] = {
        'comparison': [dict(zip(keys, row)) for row in ROWS],
        'sources': SOURCES,
    }
    catalog_lines = ['']
    for slug in SLUGS:
        record = L.resource(slug)
        catalog_lines.append(f'- {record["name"]} ({record["kind"]}): /resources/{slug}/')
    catalog_lines.append('')
    md_parts = [
        L.html_to_markdown(where),
        L.html_to_markdown(compare.replace(table_html, '\n\n' + comparison_markdown() + '\n\n')),
        L.html_to_markdown(checklist),
        L.html_to_markdown(catalog.replace(catalog_html, '\n'.join(catalog_lines))),
        '## FAQ',
        '',
        L.faq_markdown(faqs),
        sources_markdown(),
    ]
    markdown = re.sub(r'\n{3,}', '\n\n', '\n\n'.join(md_parts)).strip() + '\n'
    if X_POST not in markdown:
        raise SystemExit('claude-design markdown is missing the X source')
    return where + compare + checklist + catalog, [L.item_list('Catalog design skills and design-system files', entries), L.faq_schema(faqs)], markdown, L.faq_html(faqs)


PAGE = {
    'path': PATH,
    'nav': 'Claude Design',
    'quick_heading': 'Which Claude Design resources should I open first?',
    'related_heading': 'Which pages sit next to the Claude Design guide?',
    'title': 'Claude Design moved into Claude',
    'h1': 'Claude Design moved into Claude',
    'meta': 'Claude Design now lives inside Claude. This page compares design systems and design skills in Claude, Figma, and Framer.',
    'answer': 'Claude Design now lives inside Claude. This page compares design systems and design skills in Claude, Figma, and Framer.',
    'updated': '2026-12-15',
    'related': [
        ('/guides/design-md/', 'DESIGN.md'),
        ('/guides/frontend-design-skill/', 'Frontend design skill'),
        ('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison'),
        ('/guides/agent-skills-directory/', 'Agent skills directory'),
        ('/collections/agent-skills/', 'Agent skills'),
        ('/collections/design-systems/', 'Design systems'),
        ('/collections/design-context/', 'Design context'),
    ],
    'build': build,
    'deck': 'Where a design system and a design skill go in Claude, Figma, and Framer.',
    'json': True,
}
