"""SMS marketing examples guide. Facts are read from the catalog at build time.

Job labels also use the public pages linked in the copy, read on 2026-11-10.
A blank cell means that job is not named for that library.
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

    def quick_picks(B, path, heading='Which SMS libraries should I open first?', answer=None):
        if path == PATH:
            return card_row(B)
        return original(B, path, heading, answer)

    quick_picks._sms_cards = True
    landing_pages.quick_picks = quick_picks


def card_row(B):
    L = _lp()
    cards = ''.join(B.card(L.resource(slug)) for slug in PICKS)
    return '<section class="quick-picks"><h2>Which SMS libraries should I open first?</h2><p>These cards are catalog SMS libraries, in reading order. Open a card when you want that library before you compare the table.</p><div class="resource-grid related-grid">' + cards + '</div></section>'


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
        body = ''.join(f'<td>{L.E(cells[job]) if cells.get(job) else ""}</td>' for job in JOBS)
        rows.append(
            f'<tr id="row-{slug}">'
            f'<td><span class="name-cell">{B.vendor_icon(record)}<a href="/resources/{slug}/">{L.E(record["name"])}</a></span></td>'
            f'{body}</tr>'
        )
    head = '<th scope="col">Library</th>' + ''.join(f'<th scope="col">{L.E(job)}</th>' for job in JOBS)
    caption = 'SMS jobs named for each library, in reading order.'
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
    intro = f'''<section class="compare-section"><h2>Which library covers which SMS job?</h2>
<p>Jobs named for each library, in reading order. Open a name when you need that library\'s listing.</p>
{icon_table(B)}
<p>A price-drop reminder and a back-in-stock reminder are on the Klaviyo flows page. They are not a product launch.</p></section>
<section><h2>Which campaign galleries should I browse?</h2>
<p>{{{{attentive-texts-we-love.description}}}} {{{{attentive-texts-we-love.summary}}}} The {pages["attentive-texts-we-love"]} includes BFCM, cart and browse abandonment, product launch, and sign-up flow. See {{{{attentive-texts-we-love.link}}}}.</p>
<p>{{{{recart-campaign-library.description}}}} {{{{recart-campaign-library.summary}}}} The {pages["recart-campaign-library"]} can be searched by brand, industry, or keyword, and it includes a flash sale and a product launch. See {{{{recart-campaign-library.link}}}}.</p>
<p>{{{{tiny-texts.description}}}} The {pages["tiny-texts"]} lets you follow, save, and share texts, with categories such as apparel, beauty, footwear, food, and home. {{{{tiny-texts.summary}}}} See {{{{tiny-texts.link}}}}.</p>
<p>{{{{messageduck.description}}}} {{{{messageduck.summary}}}} The {pages["messageduck"]} includes Black Friday, Cyber Monday, and Christmas as SMS campaigns you can search for. See {{{{messageduck.link}}}}.</p></section>
<section><h2>Where do I find SMS flow templates?</h2>
<p>{{{{klaviyo-flow-library.description}}}} The record's tasks include welcome-flow planning, cart and post-purchase journeys, and email and SMS sequencing. {{{{klaviyo-flow-library.summary}}}} The {pages["klaviyo-flow-library"]} describes a welcome series as an email or SMS flow, an abandoned-cart reminder that can send email and/or SMS, and flows that combine email, SMS, and push. See {{{{klaviyo-flow-library.link}}}}.</p>
<p>{{{{postscript-flow-templates.description}}}} {{{{postscript-flow-templates.summary}}}} The {pages["postscript-flow-templates"]} is dated August 18, 2026. It describes automation flow templates, with subscribing to texts and abandoning a cart as example triggers. See {{{{postscript-flow-templates.link}}}}.</p></section>
<section><h2>How do I research competitor SMS?</h2>
<p>{{{{panoramata-sms.description}}}} {{{{panoramata-sms.summary}}}} The {pages["panoramata-sms"]} monitors competitors' email and SMS/WhatsApp. A welcome flow and a lost checkout flow are listed under email flows. See {{{{panoramata-sms.link}}}}.</p>
<p>{{{{panoramata.description}}}} is the separate cross-channel record. See {{{{panoramata.link}}}} and the {pages["panoramata"]}.</p>
<p>{{{{mailcharts.description}}}} {{{{mailcharts.summary}}}} {legacy} The {pages["mailcharts"]} has curated collections of text-message examples. See {{{{mailcharts.link}}}}.</p></section>
<section><h2>Where do I find BFCM and launch texts?</h2>
<p>Black Friday in 2026 falls on November 27. The Attentive gallery has a BFCM category. MessageDuck includes Black Friday, Cyber Monday, and Christmas. Recart's library includes a flash sale and a product launch.</p>
<p>Email sequences are a different shelf. DTC retention programs run email and SMS together. See <a href="/guides/email-inspiration-by-campaign/">email inspiration by campaign</a> and the <a href="/libraries/emails/">email libraries</a> for the same jobs.</p></section>
<section><h2>How do I turn a saved text into an original brief?</h2>
<p>Save an example, then brief the agent on the pattern. Name the job, what the reference assumes the reader already knows, and the next action. Give your own offer and only claims you can support. Ask for a new message in your voice.</p>
<p>Do not send another brand's wording, discount, or product claim. A saved text is not a consent record. Follow your own opt-in and TCPA rules, and the rules of the provider you send through.</p>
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
        ('Where can I find SMS marketing examples for a DTC brand?', '{{attentive-texts-we-love.link}} is a curated collection of brand texts by vertical and marketing moment. {{recart-campaign-library.link}} browses real ecommerce texts. {{tiny-texts.link}} is a source of short campaign examples. {{messageduck.link}} compares real brand texts, offers, and cadence. Pick the library whose jobs match the message.'),
        ('Which libraries include Black Friday or BFCM texts?', 'The Attentive texts-we-love gallery has a BFCM category. MessageDuck includes Black Friday, Cyber Monday, and Christmas. Recart\'s library includes a flash sale.'),
        ('Which records are flow templates rather than a gallery of sent texts?', '{{klaviyo-flow-library.description}} {{postscript-flow-templates.description}} The Postscript help page uses subscribing to texts and abandoning a cart as example triggers.'),
        ('Can I hand a saved SMS example to an agent?', 'Yes, as a pattern. Name the job, your own offer, and claims you can support, and ask for a new message. Do not reuse another brand\'s wording. A saved text is not a consent record. Follow your own opt-in and TCPA rules.'),
    ]
    faqs = [(question, L.fill(answer)) for question, answer in faqs]
    md_lines = ['## Which SMS libraries should I open first?', '']
    for slug in PICKS:
        record = L.resource(slug)
        md_lines.append(f'- {record["name"]}: /resources/{slug}/')
    md_lines += ['', '## Which library for which SMS job', '']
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
    'quick_heading': 'Which SMS libraries should I open first?',
    'related_heading': 'Which pages sit next to the SMS examples guide?',
    'title': 'SMS Marketing Examples: Libraries for DTC Brands',
    'h1': 'SMS marketing examples: libraries for DTC brands',
    'meta': 'SMS marketing examples for DTC brands: catalog libraries for welcome, cart, launch, and BFCM texts, and how to brief an agent.',
    'answer': 'SMS marketing examples are short brand texts and flow templates for DTC teams. This page covers campaign galleries, competitor research, and automation templates.',
    'related': [
        ('/guides/email-inspiration-by-campaign/', 'Email inspiration by campaign'),
        ('/libraries/sms/', 'SMS library'),
        ('/libraries/emails/', 'Email library'),
    ],
    'build': build,
    'deck': 'Catalog libraries of SMS examples and flow templates for DTC brands.',
}
