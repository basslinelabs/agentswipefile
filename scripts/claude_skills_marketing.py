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
# Linked beside the table. The catalog does not list a Claude client for either.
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
            import table_cells
            rows.append(
                f'<tr id="row-{slug}">'
                f'<td><span class="name-cell">{B.vendor_icon(record)}<a href="/resources/{slug}/">{L.E(record["name"])}</a></span></td>'
                f'<td>{L.E(record["kind"])}</td>'
                f'<td>{table_cells.best_for_html(record)}</td>'
                '</tr>'
            )
    head = '<th scope="col">Name</th><th scope="col">Type</th><th scope="col">Best for</th>'
    caption = 'Catalog records grouped by marketing job, in reading order.'
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        f'<caption class="sr-only">{L.E(caption)}</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def build(B):
    L = _lp()
    for slug in ('impeccable', 'taste-skill', 'ui-ux-pro-max', 'curated', 'email-love', 'gethookd', 'hookest', 'video-shotcraft', 'remotion', 'hyperframes', 'anthropic-skills'):
        require_client(slug, 'Claude Code' if slug not in ('curated', 'email-love', 'gethookd', 'hookest') else 'Claude')
    folders = limitation('anthropic-skills', 'brand-guidelines')
    if 'brand-guidelines' not in folders or '19' not in folders:
        raise SystemExit('anthropic skill-folder fact moved')
    remotion_mcp = L.E(limitation('remotion', 'deprecated'))
    remotion_free = L.E(limitation('remotion', 'eligibility test'))
    filed = L.E(filed_under(B, 'marketing-skills'))
    intro = f'''<section class="compare-section"><h2>Which Claude skills cover which marketing job?</h2>
<p>The table groups catalog records by the marketing job, in reading order for a DTC brand team. Open a name to see that record's price, clients, and install notes.</p>
{icon_table(B)}</section>
<section><h2>Which skill is for copy and content?</h2>
<p>{{{{marketing-skills.description}}}} It publishes an agent skill for copy, content strategy, SEO, and related tasks.</p>
<p>It is filed under {filed}. Read the license on {{{{marketing-skills.link}}}} before you add it.</p></section>
<section><h2>Does Anthropic publish official Claude skill files?</h2>
<p>{{{{anthropic-skills.description}}}} It names {{{{anthropic-skills.clients}}}}.</p>
<p>The repository includes brand-guidelines, frontend-design, and pdf among 19 skill folders. It is Anthropic's examples repository.</p></section>
<section><h2>Which skills cover landing pages and brand design?</h2>
<p>Curated covers landing-page research, and Impeccable gives a coding agent design rules plus a detector. Taste Skill and UI UX Pro Max are the other brand-and-interface records in the table.</p>
<p>{{{{curated.description}}}} It names {{{{curated.clients}}}}, and it publishes an MCP and an agent skill. {{{{impeccable.description}}}} It names Claude Code among {{{{impeccable.count}}}} clients.</p>
<p>{{{{taste-skill.description}}}} It names {{{{taste-skill.clients}}}}. {{{{ui-ux-pro-max.description}}}} It names Claude Code among {{{{ui-ux-pro-max.count}}}} clients. A longer design-skill comparison is on the <a href="/guides/frontend-design-skill/">frontend design skill</a> guide.</p></section>
<section><h2>Which skill covers email?</h2>
<p>Email Love is the table record for email campaign research. Marketing Skills is also filed under Emails, which is a catalog category.</p>
<p>{{{{email-love.description}}}} It names {{{{email-love.clients}}}}. {{{{email-love.summary}}}}</p>
<p>Campaign archives are on the <a href="/guides/email-inspiration-by-campaign/">email inspiration</a> note. Text-message examples are on the <a href="/guides/sms-marketing-examples/">SMS marketing examples</a> guide.</p></section>
<section><h2>Which skills cover ads and short-form creative?</h2>
<p>before.click covers App Store creative, and GetHookd covers Meta ad references. Hookest is the table record for opening hooks.</p>
<p>{{{{before-click.description}}}} It publishes an ASO research skill. {{{{gethookd.description}}}} It names {{{{gethookd.clients}}}}.</p>
<p>{{{{hookest.description}}}} It names {{{{hookest.clients}}}}. Other ad libraries are on the <a href="/guides/ad-swipe-file/">ad swipe file</a> guide.</p></section>
<section><h2>Which skills cover product video?</h2>
<p>video-shotcraft, Remotion, and HyperFrames are the product-video records in the table. Each one publishes agent skills for a different production path.</p>
<p>{{{{video-shotcraft.description}}}} It names {{{{video-shotcraft.clients}}}} and publishes an agent skill.</p>
<p>{{{{remotion.description}}}} {remotion_free} {remotion_mcp} It names {{{{remotion.clients}}}}.</p>
<p>{{{{hyperframes.description}}}} It names {{{{hyperframes.clients}}}} and publishes agent skills.</p></section>
<section><h2>Why are some skills left off the table?</h2>
<p>UI Skills and Marketing MCP stay off the table because neither listing includes a Claude client. Open those records if you still want the skill or MCP notes.</p>
<p>{{{{ui-skills.description}}}} It publishes agent skills and an MCP. {{{{marketing-mcp.description}}}} It publishes an MCP for marketing guidance.</p>
<p>Open {{{{ui-skills.link}}}} and {{{{marketing-mcp.link}}}}. Skill directories for other jobs are on the <a href="/guides/agent-skills-directory/">agent skills directory</a>.</p></section>'''
    body = L.fill(intro.replace('{{{{', '{{').replace('}}}}', '}}'))
    if STAR.search(L.plain(body)) or 'Review before installing' in body or 'Not established' in body or 'Not stated' in body:
        raise SystemExit('marketing guide rendered a star count, an install warning, or an empty-fact label')
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in TABLE_SLUGS]
    faqs = [
        ('What are Claude skills for marketing?', 'They are instruction folders a coding agent can read. This page groups them by job: copy, landing pages, brand, email, ads, and product video. {{marketing-skills.link}} is the record for marketing instructions. {{anthropic-skills.link}} is the official examples repository.'),
        ('Does Anthropic publish a DTC marketing skill?', '{{anthropic-skills.link}} is the official examples repository, including brand-guidelines, frontend-design, and pdf among 19 skill folders. {{marketing-skills.description}}'),
        ('How do I add a marketing skill to Claude Code?', 'Read the skill folder and its license, then follow that repository\'s install notes. {{anthropic-skills.link}} names Claude Code and Claude. {{marketing-skills.link}} publishes the marketing instructions in a public GitHub repository.'),
        ('Which records cover landing pages, email, and ads?', '{{curated.description}} It names {{curated.clients}}. {{email-love.description}} It names {{email-love.clients}}. {{before-click.description}} {{gethookd.link}} and {{hookest.link}} publish an MCP for ad and hook research.'),
        ('Which records document product-video skills?', '{{video-shotcraft.description}} It names {{video-shotcraft.clients}}. {{remotion.description}} It names {{remotion.clients}}. {{hyperframes.description}} It names {{hyperframes.clients}}.'),
    ]
    faqs = [(question, L.fill(answer)) for question, answer in faqs]
    faq_block = L.faq_html(faqs, 'What else do people ask about Claude skills for marketing?', 'These answers use the catalog records grouped on this page. Open a listing when you need that skill\'s license and install notes.')
    markdown = L.html_to_markdown(body) + '\n\n## What else do people ask about Claude skills for marketing?\n\n' + L.faq_markdown(faqs) + '\n'
    return body, [L.item_list('Claude skills for marketing, grouped by job, not ranked', entries), L.faq_schema(faqs)], markdown, faq_block
