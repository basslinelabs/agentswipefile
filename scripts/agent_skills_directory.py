"""Agent skills directory guide. Facts are read from the catalog at build time."""
import re

PATH = '/guides/agent-skills-directory/'
# Reading order inside each job. Not a quality rank.
JOBS = [
    ('Where to browse skills', ['skills-sh', 'awesome-agent-skills', 'awesome-copilot']),
    ('Official skill repos', ['anthropic-skills']),
    ('Marketing and design skill packs', ['marketing-skills', 'ui-skills', 'impeccable', 'taste-skill', 'ui-ux-pro-max']),
    ('Claude Code lists', ['awesome-claude-code']),
    ('MCP server lists', ['awesome-mcp-servers']),
    ('Subagent lists', ['awesome-claude-code-subagents']),
    ('A documented design MCP', ['inspo-mcp']),
    ('Official Claude API notebooks', ['claude-cookbooks']),
]
SLUGS = [slug for _label, slugs in JOBS for slug in slugs]
PICKS = [
    ('skills-sh', 'Where to browse skills'),
    ('anthropic-skills', 'Official skill repo'),
    ('marketing-skills', 'Marketing pack'),
    ('impeccable', 'Design skill pack'),
    ('awesome-claude-code', 'Claude Code list'),
    ('awesome-mcp-servers', 'MCP server list'),
    ('awesome-claude-code-subagents', 'Subagent list'),
]
WARNING = re.compile(r'Review before installing\.?\s*', re.I)


def _lp():
    import landing_pages
    return landing_pages


def note_text(slug):
    text = WARNING.sub('', _lp().clean(_lp().resource(slug)['editorialNote'])).strip()
    if WARNING.search(text):
        raise SystemExit(f'{slug} note still contains the install warning')
    return text


def sentences(slug, count):
    parts = re.split(r'(?<=[.])\s+', note_text(slug))
    kept = [part for part in parts if part][:count]
    if len(kept) < count:
        raise SystemExit(f'{slug} note has fewer than {count} sentences')
    return ' '.join(kept)


def limitation(slug, needle):
    for line in _lp().resource(slug)['workflow']['limitations']:
        if needle in line and not WARNING.search(line):
            return _lp().clean(line)
    raise SystemExit(f'{slug} has no limitation containing {needle}')


def icon_table(B):
    L = _lp()
    rows = []
    for label, slugs in JOBS:
        rows.append(f'<tr class="job-band"><th colspan="3" scope="colgroup">{L.E(label)}</th></tr>')
        for slug in slugs:
            record = L.resource(slug)
            job = '; '.join(record['bestFor'])
            rows.append(
                '<tr>'
                f'<td><span class="name-cell">{B.vendor_icon(record)}<a href="/resources/{slug}/">{L.E(record["name"])}</a></span></td>'
                f'<td>{L.E(record["kind"])}</td>'
                f'<td>{L.E(job)}</td>'
                '</tr>'
            )
    head = '<th scope="col">Name</th><th scope="col">Type</th><th scope="col">What the record says it helps with</th>'
    caption = 'Catalog records grouped by job. The order is a reading order, not a rank.'
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        f'<caption class="sr-only">{L.E(caption)}</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def quick_picks(B):
    L = _lp()
    cards = []
    for slug, job in PICKS:
        record = L.resource(slug)
        cards.append(
            f'<a class="quick-pick" href="/resources/{slug}/">{B.image(record, "quick-pick-shot")}'
            f'<span class="quick-pick-meta">{B.vendor_icon(record)}<strong>{L.E(record["name"])}</strong>'
            f'<em>{L.E(job)}</em></span></a>'
        )
    return (
        '<section class="quick-picks"><h2>Quick picks</h2>'
        '<p>Each card opens a catalog record. The strip follows the same job order as the table.</p>'
        f'<div class="quick-pick-row">{"".join(cards)}</div></section>'
    )


def build(B):
    L = _lp()
    claude_note = L.E(note_text('awesome-claude-code'))
    mcp_note = L.E(sentences('awesome-mcp-servers', 2))
    cookbook = L.E(limitation('claude-cookbooks', 'skill marketplace'))
    intro = '''<section class="compare-section"><h2>Best agent skills, grouped by job</h2>
<p>Best, on this page, means a reading order. It is not a quality rank. Names, types, and jobs are copied from the current catalog records.</p>
''' + icon_table(B) + f'''<p>Claude Cookbooks is in its own group. {cookbook}</p></section>
<section><h2>Awesome Claude Code</h2>
<p>{{{{awesome-claude-code.description}}}}</p>
<p>{claude_note}</p>
<p>The subagent list is a separate record. {{{{awesome-claude-code-subagents.description}}}} Open {{{{awesome-claude-code.link}}}} and {{{{awesome-claude-code-subagents.link}}}}.</p></section>
<section><h2>Awesome MCP Servers</h2>
<p>{{{{awesome-mcp-servers.description}}}}</p>
<p>{mcp_note}</p>
<p>{{{{awesome-mcp-servers.summary}}}}</p>
<p>{{{{inspo-mcp.link}}}} is not that list. {{{{inspo-mcp.description}}}} Its pricing summary says: {{{{inspo-mcp.summary}}}} Clients named on the record: {{{{inspo-mcp.clients}}}}. Design inspiration servers are on the <a href="/guides/design-inspiration-mcp/">Mobbin MCP guide</a>.</p></section>
<section><h2>For a DTC brand team</h2>
<p>{{{{marketing-skills.link}}}} is the marketing record. {{{{marketing-skills.description}}}}</p>
<p>The design skill records are {{{{ui-skills.link}}}}, {{{{impeccable.link}}}}, {{{{taste-skill.link}}}}, and {{{{ui-ux-pro-max.link}}}}.</p>
<p>Use those records when the job is copy, content, or interface direction. This page did not install a skill or connect a server.</p></section>'''
    # Doubled braces keep catalog placeholders intact until fill().
    body = quick_picks(B) + L.fill(intro.replace('{{{{', '{{').replace('}}}}', '}}'))
    if WARNING.search(body):
        raise SystemExit('agent skills directory rendered the install warning')
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in SLUGS]
    faqs = [
        ('What is an agent skills directory?', 'An agent skills directory is a catalog you browse before you add a skill. {{skills-sh.link}} and {{awesome-agent-skills.link}} are the browse records. {{anthropic-skills.link}} is the official examples repository. The groups on this page are a reading order, not a rank.'),
        ('What are the best agent skills?', 'This page does not name a best skill. {{marketing-skills.link}} is the record for marketing instructions. {{impeccable.link}}, {{taste-skill.link}}, {{ui-ux-pro-max.link}}, and {{ui-skills.link}} are the design skill records. Licenses and clients stay on each resource page.'),
        ('What is Awesome Claude Code?', '{{awesome-claude-code.description}} ' + L.E(note_text('awesome-claude-code')) + ' {{awesome-claude-code.link}} is the resource page. {{awesome-claude-code-subagents.link}} is the separate subagent list.'),
        ('What are Awesome MCP Servers?', '{{awesome-mcp-servers.description}} ' + L.E(sentences('awesome-mcp-servers', 2)) + ' {{awesome-mcp-servers.summary}} {{awesome-mcp-servers.link}} is the resource page. {{inspo-mcp.link}} is a separate documented design server.'),
    ]
    faqs = [(question, L.fill(answer)) for question, answer in faqs]
    md_lines = ['## Quick picks', '']
    for slug, job in PICKS:
        record = L.resource(slug)
        md_lines.append(f'- {record["name"]} ({job}): /resources/{slug}/')
    md_lines += ['', '## Grouped by job', '']
    for label, slugs in JOBS:
        md_lines.append(f'### {label}')
        for slug in slugs:
            record = L.resource(slug)
            md_lines.append(f'- {record["name"]}: {L.clean(record["description"])} /resources/{slug}/')
        md_lines.append('')
    md_lines += ['## Awesome Claude Code', '', L.clean(L.resource('awesome-claude-code')['description']), '', note_text('awesome-claude-code'), '', '## Awesome MCP Servers', '', L.clean(L.resource('awesome-mcp-servers')['description']), '', sentences('awesome-mcp-servers', 2), '']
    return body, [L.item_list('Agent skills directory, grouped by job, not ranked', entries), L.faq_schema(faqs)], '\n'.join(md_lines), L.faq_html(faqs)


PAGE = {
    'path': PATH,
    'nav': 'Agent skills directory',
    'title': 'Agent Skills Directory: Claude Code and MCP',
    'h1': 'Agent skills directory: browse skills, Claude Code lists, and MCP servers',
    'meta': 'Browse an agent skills directory built from catalog records, grouped by job: skill indexes, official repos, design packs, Awesome Claude Code, and Awesome MCP Servers.',
    'answer': 'An agent skills directory is where you browse skill folders and lists before you add one. This page groups catalog records by job: browse indexes, official skill repos, marketing and design packs, Awesome Claude Code, Awesome MCP Servers, and a subagent list. The order is a reading order, not a quality rank.',
    'method': 'Facts come from each resource record. The groups are a reading order, not a rank. We did not install a skill, clone a list, or connect a server.',
    'related': [
        ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing'),
        ('/guides/frontend-design-skill/', 'Frontend design skill'),
        ('/guides/design-inspiration-mcp/', 'Mobbin MCP and design MCP servers'),
        ('/collections/agent-skills/', 'Agent skills'),
        ('/skill/', 'The directory skill'),
    ],
    'build': build,
    'deck': 'A reading order of cataloged skill directories, design packs, Claude Code lists, and MCP lists.',
    'tldr': True,
}
