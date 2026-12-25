"""Guide for the RELAI coding-agent skill benchmark.

Facts are the verified figures supplied for this guide, from the RELAI post
and the matching X announcement. No catalog records were added.
The eval tool was not installed and no skill was run.
The X post is a source line in the Markdown and JSON twins only.
GitHub star counts stay in the twins. Guide HTML cannot carry that word.
"""
import re

PATH = '/guides/do-agent-skills-help/'
SLUGS = [
    'skills-sh',
    'anthropic-skills',
    'impeccable',
    'ui-ux-pro-max',
    'taste-skill',
    'ui-skills',
]
PICK_SLUGS = list(SLUGS)

BLOG = 'https://relai.ai/blog/1-2m-github-stars-6-skills-most-made-claude-code-codex-and-antigravity-worse'
X_POST = 'https://x.com/FeiziSoheil/status/2133615160140992996'
EVAL = 'https://github.com/relai-ai/agent-eval-loop'

SKILLS = [
    ('mattpocock/skills', '348K'),
    ('superpowers', '339K'),
    ('andrej-karpathy-skills', '241K'),
    ('ponytail', '214K'),
    ('agent-skills', '125K'),
    ('pstack', '25K'),
]

# Merge-ready runs out of 45. Columns: no skills, then SKILLS order.
ROWS = [
    ('Claude Code, Opus 5.5', '20/45', '16', '22', '17', '17', '17', '17'),
    ('Claude Code, Sonnet 5.5', '5/45', '2', '2', '5', '2', '2', '7'),
    ('Codex, GPT-6.3 Astra', '20/45', '19', '18', '17', '24', '13', '22'),
    ('Antigravity, Gemini 4 Neon', '17/45', '17', '15', '15', '16', '14', '14'),
]

SOURCES = [
    {'label': 'RELAI blog post by Soheil Feizi', 'url': BLOG, 'date': '2026-12-17'},
    {'label': 'Soheil Feizi on X', 'url': X_POST, 'date': '2026-12-17'},
    {'label': 'relai-ai/agent-eval-loop', 'url': EVAL, 'date': '2026-12-17'},
]


def _lp():
    import landing_pages
    return landing_pages


def ext(url, label):
    return _lp().external('do-agent-skills-help', url, label)


def code(text):
    return f'<code>{_lp().E(text)}</code>'


def when(iso, label):
    return f'<time datetime="{iso}">{label}</time>'


def guard(fragment):
    """Keep guide prose inside the copy rules before it reaches the page."""
    L = _lp()
    if '\u2014' in fragment or '\u2013' in fragment:
        raise SystemExit('do-agent-skills-help copy contains a dash')
    visible = re.sub(r'href="[^"]*"', '', fragment)
    if re.search(r'\bstars?\b', visible, flags=re.I):
        raise SystemExit('do-agent-skills-help HTML copy contains a star count')
    for tag, pattern in (('p', r'<p>(.*?)</p>'), ('li', r'<li>(.*?)</li>')):
        for inner in re.findall(pattern, fragment, flags=re.S):
            text = L.plain(inner)
            parts = [part for part in re.split(r'(?<=[.!?])\s+', text) if part.strip()]
            if tag == 'p' and len(parts) > 2:
                raise SystemExit(f'do-agent-skills-help paragraph has {len(parts)} sentences: {text}')
            for part in parts:
                words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./-]*", part)
                if len(words) > 20:
                    raise SystemExit(f'do-agent-skills-help sentence is {len(words)} words: {part}')


def comparison_table():
    L = _lp()
    body = []
    for row in ROWS:
        cells = ''.join(f'<td>{L.E(cell)}</td>' for cell in row[1:])
        body.append(f'<tr><th scope="row">{L.E(row[0])}</th>{cells}</tr>')
    labels = ('Agent', 'No skills') + tuple(name for name, _count in SKILLS)
    head = ''.join(f'<th scope="col">{L.E(label)}</th>' for label in labels)
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        '<caption class="sr-only">Merge-ready runs out of 45 for four agents.</caption>'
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
        '<caption class="sr-only">Catalog skill directories and design skill packs.</caption>'
        '<thead><tr><th scope="col">Name</th><th scope="col">Type</th><th scope="col">Best for</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def comparison_markdown():
    labels = ['Agent', 'No skills'] + [name for name, _count in SKILLS]
    lines = [
        '| ' + ' | '.join(labels) + ' |',
        '| ' + ' | '.join(['---'] * len(labels)) + ' |',
    ]
    for row in ROWS:
        lines.append('| ' + ' | '.join(row) + ' |')
    return '\n'.join(lines)


def skills_markdown():
    lines = ['## Skill repos RELAI named', '']
    for name, count in SKILLS:
        extra = ''
        if name == 'andrej-karpathy-skills':
            extra = '. Community project, not by Andrej Karpathy'
        elif name == 'pstack':
            extra = ". In Cursor's plugins repo"
        lines.append(f'- {name}: {count} GitHub stars{extra}')
    lines.append('')
    lines.append('RELAI cited over 1.2 million combined GitHub stars for these six repos.')
    lines.append('')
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
    eval_tool = ext(EVAL, 'agent-eval-loop')
    setup = f'''<section><h2>What did RELAI test?</h2>
<p>On {dec17}, RELAI published a benchmark of six popular coding-agent skill repos.</p>
<p>Soheil Feizi wrote the RELAI post that reports the scores below.</p>
<p>The six repos are {code('mattpocock/skills')}, {code('superpowers')}, {code('andrej-karpathy-skills')}, {code('ponytail')}, {code('agent-skills')}, and {code('pstack')}.</p>
<p>{code('andrej-karpathy-skills')} is a community project. The author is not Andrej Karpathy.</p>
<p>{code('pstack')} lives in Cursor's plugins repo.</p>
<p>The tasks were 15 real bug fixes from MergeReady-Bench. Each source repository contributed one task, across five languages.</p>
<p>Each task ran three times, for 1,260 runs in total.</p>
<p>Claude Code ran with Opus 5.5 and with Sonnet 5.5. Codex ran GPT-6.3 Astra at medium effort.</p>
<p>Antigravity ran Gemini 4 Neon at high effort. The four agents came from three vendors.</p>
<p>A merge-ready fix passes hidden tests, project build, lint, and type checks, plus a code review.</p>
<p>That review covers scope, codebase fit, and test quality.</p>
</section>'''
    table_html = comparison_table()
    results = f'''<section><h2>What were the merge-ready scores?</h2>
<p>18 of 24 skill-agent combinations produced fewer merge-ready fixes than no skills.</p>
<p>Two combinations tied. Four improved.</p>
<p>No skill came out ahead on more than two of the four agents.</p>
{table_html}
<p>On Opus 5.5, no skills reached 20 of 45 merge-ready runs. Superpowers reached 22.</p>
<p>On Sonnet 5.5, no skills reached 5 of 45. Pstack reached 7.</p>
<p>Andrej-karpathy-skills tied the Sonnet baseline at 5.</p>
<p>On Codex, no skills reached 20 of 45. Ponytail reached 24.</p>
<p>Pstack reached 22 on Codex.</p>
<p>On Antigravity, no skills reached 17 of 45. Mattpocock/skills tied at 17.</p>
</section>'''
    cost = '''<section><h2>How did skills change cost and token use?</h2>
<p>On Opus 5.5, four of six skills raised run cost. Pstack rose 48 percent, superpowers 29 percent, agent-skills 23 percent, and mattpocock/skills 14 percent.</p>
<p>On Codex, all six skills raised cost. The range ran from 6 percent for andrej-karpathy-skills to 138 percent for pstack.</p>
<p>Pstack used about 80 percent more tokens per run on Opus and Sonnet, and 184 percent more on Codex.</p>
<p>On Antigravity, five of six skills used 4 percent to 11 percent fewer tokens. Ponytail used 30 percent fewer.</p>
<p>Those Antigravity token drops came with no gain in merge-readiness.</p>
</section>'''
    reports = f'''<section><h2>Did a TDD skill improve report accuracy?</h2>
<p>With the TDD skill from {code('mattpocock/skills')}, Sonnet reports were accurate in 81 percent of runs.</p>
<p>Without skills, Sonnet reports were accurate in 94 percent of runs.</p>
<p>In five runs the agent said the new tests failed before the fix. Its own test runs showed otherwise.</p>
</section>'''
    why = '''<section><h2>Why did generic process skills miss?</h2>
<p>These skills teach a general process: reproduce the bug, write a failing test, fix, then verify.</p>
<p>Frontier models already follow that process.</p>
<p>Agents failed on repo-specific knowledge instead. That includes project rules, formatters, and existing helpers.</p>
</section>'''
    caveat = '''<section><h2>What did the benchmark leave out?</h2>
<p>RELAI tested 15 unattended bug-fix tasks only.</p>
<p>The set left out interactive sessions, planning skills, and review skills.</p>
<p>It also left out domain-specific design and reference skills, such as DESIGN.md specs, UI component rules, and visual swipe files.</p>
</section>'''
    measure = f'''<section><h2>How do I measure a skill on my own repo?</h2>
<p>RELAI open-sourced {eval_tool} for this job.</p>
<p>The tool builds evals from your merged pull requests.</p>
<p>It compares your coding agent with and without a candidate skill.</p>
</section>'''
    catalog_html = catalog_table(B)
    catalog = f'''<section><h2>Where do design skills fit in Agent Swipe File?</h2>
<p>Domain design skills and reference libraries sit in the catalog. They were outside RELAI's bug-fix set.</p>
{catalog_html}
<p>Read the <a href="/guides/agent-skills-directory/">agent skills directory</a>, the <a href="/guides/design-md/">DESIGN.md guide</a>, and the <a href="/guides/frontend-design-skill/">frontend design skill guide</a>.</p>
<p>Compare packs on the <a href="/compare/impeccable-vs-ui-ux-pro-max/">Impeccable skill comparison</a>. Setup for Stitch is on the <a href="/guides/stitch-cli-design-skills/">Stitch CLI guide</a>.</p>
<p>Open <a href="/resources/skills-sh/">skills.sh</a>, <a href="/resources/anthropic-skills/">Anthropic Skills</a>, <a href="/resources/impeccable/">Impeccable</a>, <a href="/resources/ui-ux-pro-max/">UI UX Pro Max</a>, <a href="/resources/taste-skill/">Taste Skill</a>, and <a href="/resources/ui-skills/">UI Skills</a>.</p>
{L.twin_links(PATH)}
</section>'''
    for fragment in (setup, results, cost, reports, why, caveat, measure, catalog):
        guard(fragment)
    if table_html not in results or catalog_html not in catalog:
        raise SystemExit('do-agent-skills-help table markup drifted')
    faqs = [
        (
            'Did popular coding-agent skills help on these bug fixes?',
            'In 18 of 24 skill-agent combinations, merge-ready fixes fell below the no-skill baseline. Two tied and four improved.',
        ),
        (
            'What did the RELAI benchmark leave out?',
            'RELAI tested 15 unattended bug-fix tasks. Interactive sessions, planning skills, review skills, and domain design skills were outside that set.',
        ),
        (
            'How do I test a skill on my own repo?',
            'Use <a href="' + L.E(L.tracked(EVAL, 'do-agent-skills-help')) + '" target="_blank" rel="noopener">agent-eval-loop</a>. It builds evals from merged pull requests and compares the agent with and without the skill.',
        ),
    ]
    for _question, answer in faqs:
        guard(f'<p>{answer}</p>')
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in SLUGS]
    keys = ('agent', 'noSkills', 'mattpocockSkills', 'superpowers', 'andrejKarpathySkills', 'ponytail', 'agentSkills', 'pstack')
    PAGE['json'] = {
        'comparison': [dict(zip(keys, row)) for row in ROWS],
        'skills': [
            {
                'name': name,
                'githubStarsCited': count,
                **(
                    {'note': 'Community project, not by Andrej Karpathy'}
                    if name == 'andrej-karpathy-skills'
                    else {'note': "In Cursor's plugins repo"}
                    if name == 'pstack'
                    else {}
                ),
            }
            for name, count in SKILLS
        ],
        'combinedGithubStarsCited': 'over 1.2 million',
        'sources': SOURCES,
    }
    catalog_lines = ['']
    for slug in SLUGS:
        record = L.resource(slug)
        catalog_lines.append(f'- {record["name"]} ({record["kind"]}): /resources/{slug}/')
    catalog_lines.append('')
    html = setup + results + cost + reports + why + caveat + measure + catalog
    if X_POST in html or 'x.com' in html:
        raise SystemExit('do-agent-skills-help HTML includes an X URL')
    md_parts = [
        L.html_to_markdown(setup),
        skills_markdown(),
        L.html_to_markdown(results.replace(table_html, '\n\n' + comparison_markdown() + '\n\n')),
        L.html_to_markdown(cost),
        L.html_to_markdown(reports),
        L.html_to_markdown(why),
        L.html_to_markdown(caveat),
        L.html_to_markdown(measure),
        L.html_to_markdown(catalog.replace(catalog_html, '\n'.join(catalog_lines))),
        '## FAQ',
        '',
        L.faq_markdown(faqs),
        sources_markdown(),
    ]
    markdown = re.sub(r'\n{3,}', '\n\n', '\n\n'.join(md_parts)).strip() + '\n'
    if X_POST not in markdown:
        raise SystemExit('do-agent-skills-help markdown is missing the X source')
    if '348K GitHub stars' not in markdown:
        raise SystemExit('do-agent-skills-help markdown is missing cited GitHub counts')
    return html, [L.item_list('Catalog skill directories and design skill packs', entries), L.faq_schema(faqs)], markdown, L.faq_html(faqs)


PAGE = {
    'path': PATH,
    'nav': 'Do agent skills help',
    'quick_heading': 'Which skill directories should I open first?',
    'related_heading': 'Which pages sit next to the agent skills benchmark?',
    'title': 'Do agent skills help? RELAI scores',
    'h1': 'Do agent skills help on real bug-fix PRs',
    'meta': 'RELAI tested six coding-agent skills on 15 bug-fix tasks. In 18 of 24 skill-agent pairs, merge-ready fixes fell below the no-skill baseline.',
    'answer': 'Most popular coding-agent skills produced fewer merge-ready fixes than no skills. RELAI found 18 of 24 skill-agent pairs below the no-skill baseline.',
    'updated': '2026-12-24',
    'related': [
        ('/guides/agent-skills-directory/', 'Agent skills directory'),
        ('/guides/design-md/', 'DESIGN.md'),
        ('/guides/frontend-design-skill/', 'Frontend design skill'),
        ('/compare/impeccable-vs-ui-ux-pro-max/', 'Impeccable skill comparison'),
        ('/guides/stitch-cli-design-skills/', 'Stitch CLI'),
        ('/collections/agent-skills/', 'Agent skills'),
    ],
    'build': build,
    'deck': 'RELAI scores for six popular coding-agent skills on 15 bug-fix tasks.',
    'json': True,
}
