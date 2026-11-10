"""SMS marketing examples guide. Facts are read from the catalog at build time.

Job cells also use the public pages named in the copy, read on 2026-11-10.
A cell stays "Not stated" when neither source names that job.
"""

PATH = '/guides/sms-marketing-examples/'
READ_ON = '2026-11-10'
# Reading order. Not a quality rank.
PICKS = [
    'attentive-texts-we-love',
    'recart-campaign-library',
    'tiny-texts',
    'messageduck',
    'klaviyo-flow-library',
    'postscript-flow-templates',
    'panoramata-sms',
    'mailcharts',
]
# Parent Panoramata is linked in prose. It is not a second SMS gallery card.
SLUGS = PICKS + ['panoramata']
JOBS = ['Welcome', 'Abandoned cart', 'Launch / drop', 'BFCM / promo', 'Win-back', 'Flows']
# Short labels taken from the public page or the catalog record. Empty means not stated.
CELLS = {
    'attentive-texts-we-love': {
        'Welcome': 'Sign-up flow',
        'Abandoned cart': 'Cart/browse abandonment',
        'Launch / drop': 'Product launch',
        'BFCM / promo': 'BFCM',
        'Flows': 'Journeys and triggered',
    },
    'recart-campaign-library': {
        'Launch / drop': 'Product launch',
        'BFCM / promo': 'Flash sale',
    },
    'messageduck': {
        'BFCM / promo': 'Black Friday, Cyber Monday, Christmas',
    },
    'klaviyo-flow-library': {
        'Welcome': 'Welcome series, email or SMS',
        'Abandoned cart': 'Email and/or SMS reminder',
        'Flows': 'Email, SMS, and push',
    },
    'postscript-flow-templates': {
        'Welcome': 'Subscribing to texts',
        'Abandoned cart': 'Abandoning a cart',
        'Flows': 'Automation templates',
    },
}


def _lp():
    import landing_pages
    return landing_pages


def install(landing_pages):
    if PAGE not in landing_pages.PAGES:
        landing_pages.PAGES.append(PAGE)
    landing_pages.GROUPS[PATH] = list(SLUGS)
    if getattr(landing_pages.quick_picks, '_sms_cards', False):
        return
    original = landing_pages.quick_picks

    def quick_picks(B, path):
        if path == PATH:
            return card_row(B)
        return original(B, path)

    quick_picks._sms_cards = True
    landing_pages.quick_picks = quick_picks


def card_row(B):
    L = _lp()
    cards = ''.join(B.card(L.resource(slug)) for slug in PICKS)
    return '<section class="quick-picks"><h2>Quick picks</h2><div class="resource-grid related-grid">' + cards + '</div></section>'


def official(slug, label='official page'):
    L = _lp()
    record = L.resource(slug)
    return f'<a href="{L.E(record["outboundUrl"])}" target="_blank" rel="noopener">{L.E(label)}</a>'


def limitation(slug, needle):
    L = _lp()
    hits = [L.clean(line) for line in L.resource(slug)['workflow']['limitations'] if needle in line]
    if len(hits) != 1:
        raise SystemExit(f'{slug} limitation {needle!r} matched {len(hits)}')
    return hits[0]


def icon_table(B):
    L = _lp()
    rows = []
    for slug in PICKS:
        record = L.resource(slug)
        cells = CELLS.get(slug, {})
        body = ''.join(f'<td>{L.mark("Not stated") if not cells.get(job) else L.E(cells[job])}</td>' for job in JOBS)
        rows.append(
            '<tr>'
            f'<td><span class="name-cell">{B.vendor_icon(record)}<a href="/resources/{slug}/">{L.E(record["name"])}</a></span></td>'
            f'{body}</tr>'
        )
    head = '<th scope="col">Library</th>' + ''.join(f'<th scope="col">{L.E(job)}</th>' for job in JOBS)
    caption = 'Which library names which SMS job. Not stated means the catalog record and the public page did not name it. The order is a reading order, not a rank.'
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        f'<caption class="sr-only">{L.E(caption)}</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def build(B):
    L = _lp()
    legacy = L.E(limitation('mailcharts', 'Legacy resource'))
    pages = {slug: official(slug) for slug in SLUGS}
    pages['postscript-flow-templates'] = official('postscript-flow-templates', 'help page')
    intro = f'''<section class="compare-section"><h2>Which library for which SMS job</h2>
<p>Each cell is a job the catalog record or the public page names. Not stated means those sources did not name it. The order is a reading order, not a rank. Public pages for this table were read on {READ_ON}.</p>
{icon_table(B)}
<p>Win-back was not a label on these records or on the page text used for the cells. A price-drop reminder and a back-in-stock reminder are named on the Klaviyo flows page. They are not listed as a product launch.</p></section>
<section><h2>Campaign galleries</h2>
<p>{{{{attentive-texts-we-love.description}}}} {{{{attentive-texts-we-love.summary}}}} On {READ_ON} the {pages["attentive-texts-we-love"]} showed category filters that include BFCM, cart/browse abandonment, product launch, and sign-up flow. Open {{{{attentive-texts-we-love.link}}}}.</p>
<p>{{{{recart-campaign-library.description}}}} {{{{recart-campaign-library.summary}}}} On {READ_ON} the {pages["recart-campaign-library"]} said you can search by brand, industry, or keyword, and it named a flash sale and a product launch. Open {{{{recart-campaign-library.link}}}}.</p>
<p>{{{{tiny-texts.description}}}} On {READ_ON} the {pages["tiny-texts"]} said you can follow, save, and share texts, and it showed categories such as apparel, beauty, footwear, food, and home. {{{{tiny-texts.summary}}}} Open {{{{tiny-texts.link}}}}.</p>
<p>{{{{messageduck.description}}}} {{{{messageduck.summary}}}} Record checked {{{{messageduck.checked}}}}. On {READ_ON} the {pages["messageduck"]} named Black Friday, Cyber Monday, and Christmas as SMS campaigns you can search for. Open {{{{messageduck.link}}}}.</p></section>
<section><h2>Flow templates</h2>
<p>{{{{klaviyo-flow-library.description}}}} The record's tasks include welcome-flow planning, cart and post-purchase journeys, and email and SMS sequencing. {{{{klaviyo-flow-library.summary}}}} On {READ_ON} the {pages["klaviyo-flow-library"]} described a welcome series as an email or SMS flow, an abandoned-cart reminder that can send email and/or SMS, and flows that combine email, SMS, and push. Open {{{{klaviyo-flow-library.link}}}}.</p>
<p>{{{{postscript-flow-templates.description}}}} {{{{postscript-flow-templates.summary}}}} The {pages["postscript-flow-templates"]} is dated August 18, 2026. It describes automation flow templates and gives subscribing to texts and abandoning a cart as example triggers. That page does not list every template name. This directory did not open the dashboard. Open {{{{postscript-flow-templates.link}}}}.</p></section>
<section><h2>Competitor SMS research</h2>
<p>{{{{panoramata-sms.description}}}} {{{{panoramata-sms.summary}}}} On {READ_ON} the {pages["panoramata-sms"]} said it monitors competitors' email and SMS/WhatsApp. A welcome flow and a lost checkout flow are named there under email flows, so they are not filled in as SMS jobs. Open {{{{panoramata-sms.link}}}}.</p>
<p>{{{{panoramata.description}}}} That is the separate cross-channel record. Open {{{{panoramata.link}}}} and the {pages["panoramata"]}.</p>
<p>{{{{mailcharts.description}}}} {{{{mailcharts.summary}}}} {legacy} On {READ_ON} the {pages["mailcharts"]} said it has curated collections of text-message examples. It did not name welcome, cart, launch, BFCM, win-back, or flows. Open {{{{mailcharts.link}}}}.</p></section>
<section><h2>BFCM and launch texts</h2>
<p>Black Friday in 2026 falls on November 27. The Attentive gallery page has a BFCM category. MessageDuck's homepage names Black Friday, Cyber Monday, and Christmas. Recart's library page names a flash sale and a product launch. This page does not count the examples behind those labels.</p>
<p>Email sequences are a different shelf. See <a href="/guides/email-inspiration-by-campaign/">email inspiration by campaign</a>.</p></section>
<section><h2>From a saved text to an original brief</h2>
<p>Save an example, then brief the agent on the pattern. Name the job, what the reference assumes the reader already knows, and the next action. Give your own offer and only claims you can support. Ask for a new message in your voice.</p>
<p>Do not send another brand's wording, discount, or product claim. A saved text is not a consent record. Brands have to follow their own opt-in and TCPA rules, and the rules of the provider they send through. This page is not those rules.</p>
<pre class="prompt-copy">I saved an SMS example for a [job] message.
Study the pattern only: the reason for sending, the offer shape, and the next action.
Our brand: [brand]. Our offer: [offer we can make]. Claims we can support: [facts].
Write one original text. Do not reuse the reference wording.
If the offer or our opt-in status is missing, ask before you draft.</pre>
<p><a href="/briefs/creative-research.md">Research brief template</a></p></section>'''
    body = L.fill(intro.replace('{{{{', '{{').replace('}}}}', '}}'))
    if 'Review before installing' in body:
        raise SystemExit('sms guide rendered the install warning')
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in PICKS]
    faqs = [
        ('Where can I find SMS marketing examples for a DTC brand?', '{{attentive-texts-we-love.link}} is a curated collection of brand texts by vertical and marketing moment. {{recart-campaign-library.link}} browses real ecommerce texts. {{tiny-texts.link}} is a source of short campaign examples. {{messageduck.link}} compares real brand texts, offers, and cadence. The order is a reading order, not a rank.'),
        ('Which page names Black Friday or BFCM texts?', 'The Attentive texts-we-love page has a BFCM category. MessageDuck\'s homepage names Black Friday, Cyber Monday, and Christmas as campaigns you can search for. Recart\'s library page names a flash sale. This page does not count the examples.'),
        ('Which records are flow templates rather than a gallery of sent texts?', '{{klaviyo-flow-library.description}} {{postscript-flow-templates.description}} The Postscript help page names subscribing to texts and abandoning a cart as example triggers. It does not list every template name. This directory did not open the dashboard.'),
        ('Can I hand a saved SMS example to an agent?', 'Yes, as a pattern. Name the job, your own offer, and claims you can support, and ask for a new message. Do not reuse another brand\'s wording. A saved text is not a consent record. Brands have to follow their own opt-in and TCPA rules. This page is not those rules.'),
    ]
    faqs = [(question, L.fill(answer)) for question, answer in faqs]
    md_lines = ['## Quick picks', '']
    for slug in PICKS:
        record = L.resource(slug)
        md_lines.append(f'- {record["name"]}: /resources/{slug}/')
    md_lines += ['', '## Which library for which SMS job', '', 'Not stated means the record and the public page did not name that job.', '']
    for slug in PICKS:
        record = L.resource(slug)
        cells = CELLS.get(slug, {})
        named = [f'{job}: {cells[job]}' for job in JOBS if cells.get(job)]
        md_lines.append(f'- {record["name"]}: {"; ".join(named) if named else "No job label in the sources used here."}')
    md_lines += ['', '## From a saved text to an original brief', '', 'Use the pattern, your own offer, and claims you can support. Follow your own opt-in and TCPA rules.', '']
    return body, [L.item_list('SMS marketing examples, grouped for DTC teams, not ranked', entries), L.faq_schema(faqs)], '\n'.join(md_lines), L.faq_html(faqs)


PAGE = {
    'path': PATH,
    'nav': 'SMS marketing examples',
    'title': 'SMS Marketing Examples: Libraries for DTC Brands',
    'h1': 'SMS marketing examples: libraries for DTC brands',
    'meta': 'SMS marketing examples for DTC brands: catalog libraries for welcome, cart, launch, and BFCM texts, and how to brief an agent.',
    'answer': "SMS marketing examples are short brand texts and flow templates for DTC teams. This page lists catalog records: campaign galleries, competitor SMS research, and automation templates. Attentive's gallery page names BFCM, cart abandonment, and product launch. Klaviyo's flows page names a welcome series and an abandoned-cart reminder. We did not sign in or copy a message.",
    'method': 'Job cells come from each resource record or from the public page named in the note, read on 2026-11-10. Not stated means those sources did not name the job. We did not sign in, copy a message, or run a connector.',
    'related': [
        ('/guides/email-inspiration-by-campaign/', 'Email inspiration by campaign'),
        ('/libraries/sms/', 'SMS library'),
        ('/libraries/emails/', 'Email library'),
    ],
    'build': build,
    'deck': 'Catalog libraries of SMS examples and flow templates for DTC brands.',
}
