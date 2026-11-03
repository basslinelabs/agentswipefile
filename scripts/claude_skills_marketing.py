"""Claude skills for marketing. Facts are read from the catalog at build time."""
import re

PATH = '/guides/claude-skills-for-marketing/'
# Reading order inside each marketing job. Not a quality rank.
JOBS = [
    ('Copy and content', ['marketing-skills']),
    ('Official Claude skill files', ['anthropic-skills']),
    ('Landing pages', ['curated']),
    ('Brand and interface design', ['impeccable', 'taste-skill', 'ui-ux-pro-max']),
    ('Email', ['email-love']),
    ('Ads and short-form creative', ['before-click', 'gethookd', 'hookest']),
    ('Product video', ['video-shotcraft', 'remotion', 'hyperframes']),
]
# Linked because a DTC reader will look for them, and the record does not establish a Claude client.
MENTIONED = ['ui-skills', 'marketing-mcp']
TABLE_SLUGS = [slug for _label, slugs in JOBS for slug in slugs]
MENTION_SLUGS = TABLE_SLUGS + MENTIONED
PICKS = [
    ('marketing-skills', 'Copy and content'),
    ('curated', 'Landing pages'),
    ('impeccable', 'Brand and interface design'),
    ('email-love', 'Email'),
    ('before-click', 'App Store creative'),
    ('gethookd', 'Meta ad references'),
    ('video-shotcraft', 'Product video'),
    ('anthropic-skills', 'Official skill files'),
]
STAR = re.compile(r'\bstars?\b', re.I)


def _lp():
    import landing_pages
    return landing_pages


def limitation(slug, needle):
    hits = []
    for line in _lp().resource(slug)['workflow']['limitations']:
        if needle in line and not STAR.search(line):
            hits.append(_lp().clean(line))
    if len(hits) != 1:
        raise SystemExit(f'{slug} limitation {needle!r} matched {len(hits)}')
    return hits[0]


def filed_under(B, slug):
    names = [B.CATEGORIES[key][0] for key in _lp().resource(slug)['categories']]
    if len(names) < 2:
        raise SystemExit(f'{slug} needs at least two categories')
    return ', '.join(names[:-1]) + ', and ' + names[-1]


def require_client(slug, name):
    named = _lp().clients(slug).split(', ')
    if name not in named:
        raise SystemExit(f'{slug} does not name {name}')


def icon_table(B):
    L = _lp()
    rows = []
    for label, slugs in JOBS:
        rows.append(f'<tr class="job-band"><th colspan="3" scope="colgroup">{L.E(label)}</th></tr>')
        for slug in slugs:
            record = L.resource(slug)
            if not record.get('icon') or not (record.get('image') or (record.get('workflow') or {}).get('screenshot')):
                raise SystemExit(f'{slug} is missing an icon or preview')
            job = '; '.join(record['bestFor'])
            rows.append(
                '<tr>'
                f'<td><span class="name-cell">{B.vendor_icon(record)}<a href="/resources/{slug}/">{L.E(record["name"])}</a></span></td>'
                f'<td>{L.E(record["kind"])}</td>'
                f'<td>{L.E(job)}</td>'
                '</tr>'
            )
    head = '<th scope="col">Name</th><th scope="col">Type</th><th scope="col">What the record says it helps with</th>'
    caption = 'Catalog records grouped by marketing job. The order is a reading order, not a rank.'
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        f'<caption class="sr-only">{L.E(caption)}</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def build(B):
    L = _lp()
    for slug in ('impeccable', 'taste-skill', 'ui-ux-pro-max', 'curated', 'email-love', 'gethookd', 'hookest', 'video-shotcraft', 'remotion', 'hyperframes', 'anthropic-skills'):
        require_client(slug, 'Claude Code' if slug not in ('curated', 'email-love', 'gethookd', 'hookest') else 'Claude')
    folders = L.E(limitation('anthropic-skills', 'brand-guidelines'))
    remotion_mcp = L.E(limitation('remotion', 'deprecated'))
    remotion_free = L.E(limitation('remotion', 'eligibility test'))
    filed = L.E(filed_under(B, 'marketing-skills'))
    intro = f'''<section class="compare-section"><h2>Grouped by marketing job</h2>
<p>The order is a reading order for a DTC brand team building a creative system. It is not a rank. The type column is the record's kind.</p>
{icon_table(B)}</section>
<section><h2>Copy and content</h2>
<p>{{{{marketing-skills.description}}}}</p>
<p>The record is filed under {filed}. {{{{marketing-skills.summary}}}} Agent skill: {{{{marketing-skills.skills}}}}. MCP: {{{{marketing-skills.mcp}}}}. Clients named on the record: {{{{marketing-skills.clients}}}}.</p></section>
<section><h2>Official Claude skill files</h2>
<p>{{{{anthropic-skills.description}}}} {{{{anthropic-skills.summary}}}} Clients named on the record: {{{{anthropic-skills.clients}}}}.</p>
<p>{folders}</p></section>
<section><h2>Landing pages and brand design</h2>
<p>{{{{curated.description}}}} Clients named on the record: {{{{curated.clients}}}}. {{{{curated.summary}}}} Agent skill: {{{{curated.skills}}}}. MCP: {{{{curated.mcp}}}}.</p>
<p>{{{{impeccable.description}}}} {{{{impeccable.summary}}}} The record names {{{{impeccable.count}}}} clients, including Claude Code. The names are on the {{{{impeccable.link}}}} page.</p>
<p>{{{{taste-skill.description}}}} Clients named on the record: {{{{taste-skill.clients}}}}. {{{{taste-skill.summary}}}}</p>
<p>{{{{ui-ux-pro-max.description}}}} {{{{ui-ux-pro-max.summary}}}} The record names {{{{ui-ux-pro-max.count}}}} clients, including Claude Code. The names are on the {{{{ui-ux-pro-max.link}}}} page.</p>
<p>A longer design-skill comparison is on the <a href="/guides/frontend-design-skill/">frontend design skill</a> guide.</p></section>
<section><h2>Email</h2>
<p>Marketing Skills is filed under Emails, as well as the other categories above. That filing is the catalog category. It is not a list of email skill titles.</p>
<p>{{{{email-love.description}}}} Clients named on the record: {{{{email-love.clients}}}}. Agent skill: {{{{email-love.skills}}}}. MCP: {{{{email-love.mcp}}}}. {{{{email-love.summary}}}}</p>
<p>Campaign archives are on the <a href="/guides/email-inspiration-by-campaign/">email inspiration</a> note.</p></section>
<section><h2>Ads and short-form</h2>
<p>{{{{before-click.description}}}} {{{{before-click.summary}}}} Agent skill: {{{{before-click.skills}}}}. MCP: {{{{before-click.mcp}}}}. Clients named on the record: {{{{before-click.clients}}}}.</p>
<p>{{{{gethookd.description}}}} Agent skill: {{{{gethookd.skills}}}}. MCP: {{{{gethookd.mcp}}}}. Clients named on the record: {{{{gethookd.clients}}}}. {{{{gethookd.summary}}}}</p>
<p>{{{{hookest.description}}}} Agent skill: {{{{hookest.skills}}}}. MCP: {{{{hookest.mcp}}}}. Clients named on the record: {{{{hookest.clients}}}}. {{{{hookest.summary}}}}</p>
<p>Other ad libraries are on the <a href="/guides/ad-swipe-file/">ad swipe file</a> guide.</p></section>
<section><h2>Product video</h2>
<p>{{{{video-shotcraft.description}}}} Clients named on the record: {{{{video-shotcraft.clients}}}}. Agent skill: {{{{video-shotcraft.skills}}}}. {{{{video-shotcraft.summary}}}}</p>
<p>{{{{remotion.description}}}} {remotion_free} {remotion_mcp} Clients named on the record: {{{{remotion.clients}}}}.</p>
<p>{{{{hyperframes.description}}}} Clients named on the record: {{{{hyperframes.clients}}}}. Agent skill: {{{{hyperframes.skills}}}}. {{{{hyperframes.summary}}}}</p></section>
<section><h2>Left off the table</h2>
<p>{{{{ui-skills.description}}}} Agent skill: {{{{ui-skills.skills}}}}. Clients named on the record: {{{{ui-skills.clients}}}}.</p>
<p>{{{{marketing-mcp.description}}}} Agent skill: {{{{marketing-mcp.skills}}}}. MCP: {{{{marketing-mcp.mcp}}}}. Clients named on the record: {{{{marketing-mcp.clients}}}}.</p>
<p>A Claude client is not established on either record, so neither is in the table. Open {{{{ui-skills.link}}}} and {{{{marketing-mcp.link}}}}. Skill directories for other jobs are on the <a href="/guides/agent-skills-directory/">agent skills directory</a>.</p></section>'''
    body = L.fill(intro.replace('{{{{', '{{').replace('}}}}', '}}'))
    if STAR.search(L.plain(body)) or 'Review before installing' in body:
        raise SystemExit('marketing guide rendered a star count or the install warning')
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in TABLE_SLUGS]
    faqs = [
        ('What are Claude skills for marketing?', 'They are instruction folders a coding agent can read. This page does not treat them as one official DTC pack. {{marketing-skills.link}} is the catalog record for marketing instructions. {{anthropic-skills.link}} is the official examples repository. The groups are a reading order, not a rank.'),
        ('Does Anthropic publish a DTC marketing skill?', '{{anthropic-skills.link}} is the official examples repository. ' + folders + ' {{marketing-skills.description}}'),
        ('How do I add a marketing skill to Claude Code?', 'This directory did not run an installer, and the records do not share one command. {{anthropic-skills.link}} names Claude Code and Claude. Clients named on Marketing Skills: {{marketing-skills.clients}}. {{marketing-skills.summary}}'),
        ('Which records cover landing pages, email, and ads?', '{{curated.description}} Clients named on the record: {{curated.clients}}. {{email-love.description}} Clients named on the record: {{email-love.clients}}. {{before-click.description}} Clients named on the record: {{before-click.clients}}. Agent skill on {{gethookd.link}}: {{gethookd.skills}}. Agent skill on {{hookest.link}}: {{hookest.skills}}.'),
        ('Which records document product-video skills?', '{{video-shotcraft.description}} Clients named on the record: {{video-shotcraft.clients}}. {{remotion.description}} Clients named on the record: {{remotion.clients}}. {{hyperframes.description}} Clients named on the record: {{hyperframes.clients}}. This page did not render a video.'),
    ]
    faqs = [(question, L.fill(answer)) for question, answer in faqs]
    md_lines = ['## Quick picks', '']
    for slug, job in PICKS:
        record = L.resource(slug)
        md_lines.append(f'- {record["name"]} ({job}): /resources/{slug}/')
    md_lines += ['', '## Grouped by marketing job', '']
    for label, slugs in JOBS:
        md_lines.append(f'### {label}')
        for slug in slugs:
            record = L.resource(slug)
            md_lines.append(f'- {record["name"]}: {L.clean(record["description"])} /resources/{slug}/')
        md_lines.append('')
    md_lines += ['## Left off the table', '', 'UI Skills and Marketing MCP do not name a Claude client on the record.', '']
    return body, [L.item_list('Claude skills for marketing, grouped by job, not ranked', entries), L.faq_schema(faqs)], '\n'.join(md_lines), L.faq_html(faqs)
