"""Catalog-backed '[Tool] alternatives' pages at /compare/<slug>-alternatives/.

Each page names one catalog tool, then compares it with libraries that do the
same job. Prices, access, and MCP/API facts are read from data/resources.json.
"""
from __future__ import annotations

import catalog_tables

PATHS = []
PAGES = []
RELATED = {}

SPECS = [
    {
        'slug': 'foreplay',
        'path': '/compare/foreplay-alternatives/',
        'nav': 'Foreplay alternatives',
        'title': 'Foreplay alternatives',
        'h1': 'Foreplay alternatives',
        'meta': 'Foreplay alternatives in this catalog are Meta Ad Library, Swipekit, and GetHookd. See pricing, free access, and MCP or API for each ad library.',
        'answer': 'Meta Ad Library, Swipekit, and GetHookd are the closest Foreplay alternatives for live ads, saved boards, and hook research.',
        'deck': 'Foreplay beside catalog ad libraries for live ads, saved boards, and hooks.',
        'peers': [
            'foreplay', 'meta-ad-library', 'swipekit', 'gethookd',
            'sprites-ads-library', 'the-artoo-swipe-file', 'adspy', 'provenhits',
        ],
        'lead': 'Foreplay is a paid-social research board with a free trial, documented MCP, and a documented API.',
        'compare': 'The table keeps Foreplay in the first row, then libraries that save ads, show live ads, or research hooks.',
        'picks': [
            ('Meta Ad Library', 'meta-ad-library', 'you need the live Meta ad and the advertiser, free to open.'),
            ('Swipekit', 'swipekit', 'the job is saving ads into boards, folders, and tags.'),
            ('GetHookd', 'gethookd', 'you need Meta ad references, hook research, and MCP on a paid plan.'),
            ('Sprites Ads Library', 'sprites-ads-library', 'you want free cross-platform ads with hook and CTA context.'),
            ('The Artoo Swipe File', 'the-artoo-swipe-file', 'the brief is a DTC static ad by format and awareness level.'),
            ('Adspy', 'adspy', 'an agent should read public Meta and Google ads through MCP.'),
        ],
        'related': [
            ('/libraries/ads/', 'Ads library'),
            ('/guides/ad-swipe-file/', 'Ad swipe file'),
            ('/guides/facebook-ad-examples/', 'Facebook ad examples'),
            ('/compare/adspy-alternatives/', 'Adspy alternatives'),
            ('/guides/social-media-ad-examples/', 'Social media ad examples'),
        ],
        'hubs': ['ads'],
    },
    {
        'slug': 'really-good-emails',
        'path': '/compare/really-good-emails-alternatives/',
        'nav': 'Really Good Emails alternatives',
        'title': 'Really Good Emails alternatives',
        'h1': 'Really Good Emails alternatives',
        'meta': 'Really Good Emails alternatives here are Email Love, Milled, and Email Inspire. See pricing, free access, and MCP or API for each email library.',
        'answer': 'Email Love, Milled, and Email Inspire are the closest Really Good Emails alternatives for journeys, brand archives, and layout study.',
        'deck': 'Really Good Emails beside catalog email libraries for campaigns, brands, and journeys.',
        'peers': [
            'really-good-emails', 'email-love', 'milled', 'email-inspire',
            'mailcharts', 'klaviyo-flow-library', 'saasframe-email-flows',
        ],
        'lead': 'Really Good Emails organizes email design inspiration around welcome messages, launches, newsletters, and lifecycle moments.',
        'compare': 'The table keeps Really Good Emails first, then archives that cover brand history, journeys, or flow structure.',
        'picks': [
            ('Email Love', 'email-love', 'you want campaign journeys plus a free MCP with an account.'),
            ('Milled', 'milled', 'the job is a brand newsletter archive and seasonal timing.'),
            ('Email Inspire', 'email-inspire', 'you are comparing message layouts across brand campaigns.'),
            ('MailCharts', 'mailcharts', 'you need lifecycle research across email and SMS.'),
            ('Klaviyo Flow Library', 'klaviyo-flow-library', 'the brief is a welcome, cart, or post-purchase sequence.'),
            ('SaaSFrame Email Flows', 'saasframe-email-flows', 'the product is SaaS and the job is onboarding email.'),
        ],
        'related': [
            ('/libraries/emails/', 'Email library'),
            ('/guides/email-inspiration-by-campaign/', 'Email inspiration by campaign'),
            ('/guides/email-marketing-examples/', 'Email marketing examples'),
            ('/compare/milled-alternatives/', 'Milled alternatives'),
        ],
        'hubs': ['emails'],
    },
    {
        'slug': 'milled',
        'path': '/compare/milled-alternatives/',
        'nav': 'Milled alternatives',
        'title': 'Milled alternatives',
        'h1': 'Milled alternatives',
        'meta': 'Milled alternatives in this catalog are Really Good Emails, Email Love, and MailCharts. See brand-archive pricing, free access, and MCP or API notes.',
        'answer': 'Really Good Emails, Email Love, and MailCharts are the closest Milled alternatives for lifecycle galleries, journeys, and campaign history.',
        'deck': 'Milled beside catalog email libraries for brand archives, journeys, and lifecycle research.',
        'peers': [
            'milled', 'really-good-emails', 'email-love', 'email-inspire',
            'mailcharts', 'panoramata', 'swipe-worthy',
        ],
        'lead': 'Milled is a brand email archive for promotional timing, messaging, offers, and visual treatments.',
        'compare': 'The table keeps Milled first, then galleries that cover the same campaign job from another angle.',
        'picks': [
            ('Really Good Emails', 'really-good-emails', 'you want emails grouped by welcome, launch, or newsletter.'),
            ('Email Love', 'email-love', 'you need the customer journey around each campaign.'),
            ('MailCharts', 'mailcharts', 'you are comparing email and SMS strategy over time.'),
            ('Email Inspire', 'email-inspire', 'the task is brand campaign research and layout comparison.'),
            ('Panoramata', 'panoramata', 'you need email beside SMS and ads for one brand.'),
            ('Swipe-Worthy', 'swipe-worthy', 'you want annotated copy structure, not only the visual.'),
        ],
        'related': [
            ('/libraries/emails/', 'Email library'),
            ('/guides/email-marketing-examples/', 'Email marketing examples'),
            ('/guides/email-inspiration-by-campaign/', 'Email inspiration by campaign'),
            ('/compare/really-good-emails-alternatives/', 'Really Good Emails alternatives'),
        ],
        'hubs': ['emails'],
    },
    {
        'slug': 'adspy',
        'path': '/compare/adspy-alternatives/',
        'nav': 'Adspy alternatives',
        'title': 'Adspy alternatives',
        'h1': 'Adspy alternatives',
        'meta': 'Adspy alternatives in this catalog are Foreplay, GetHookd, and Meta Ad Library. See spy-tool pricing, free access, and MCP or API for each record.',
        'answer': 'Foreplay, GetHookd, and Meta Ad Library are the closest Adspy alternatives for saved boards, Meta hooks, and free official ads.',
        'deck': 'Adspy beside catalog ad-research tools for Meta, Google, and paid-social creative.',
        'peers': [
            'adspy', 'foreplay', 'gethookd', 'meta-ad-library',
            'bigspy', 'pipiads', 'minea', 'trendtrack', 'provenhits',
        ],
        'lead': 'Adspy at adspy.sh researches public Meta and Google ads, plus organic TikTok, YouTube, and Instagram posts, through MCP.',
        'compare': 'The table keeps Adspy first, then spy tools, swipe boards, and the official Meta library.',
        'picks': [
            ('Foreplay', 'foreplay', 'you want a research board with a free trial and documented MCP.'),
            ('GetHookd', 'gethookd', 'the job is Meta ad references and hook research.'),
            ('Meta Ad Library', 'meta-ad-library', 'you need the official live ad and advertiser, free to open.'),
            ('BigSpy', 'bigspy', 'you are searching ads across platforms for message and format.'),
            ('PiPiADS', 'pipiads', 'the brief covers TikTok and Meta-oriented ad libraries.'),
            ('Minea', 'minea', 'you need ecommerce ads tied to the product behind them.'),
            ('TrendTrack', 'trendtrack', 'you want ecommerce ads, brands, and email in one research tool.'),
        ],
        'related': [
            ('/libraries/ads/', 'Ads library'),
            ('/guides/ad-swipe-file/', 'Ad swipe file'),
            ('/compare/foreplay-alternatives/', 'Foreplay alternatives'),
            ('/guides/tiktok-ad-examples/', 'TikTok ad examples'),
            ('/guides/social-media-ad-examples/', 'Social media ad examples'),
        ],
        'hubs': ['ads', 'social'],
    },
    {
        'slug': 'darkugc',
        'path': '/compare/darkugc-alternatives/',
        'nav': 'DarkUGC alternatives',
        'title': 'DarkUGC alternatives',
        'h1': 'DarkUGC alternatives',
        'meta': 'DarkUGC alternatives in this catalog are UGC Formats, Inspicado, and Monroe. See creator-video pricing, free access, and MCP or API for each library.',
        'answer': 'UGC Formats, Inspicado, and Monroe are the closest DarkUGC alternatives for hook search, creator ads, and brand-to-creator posts.',
        'deck': 'DarkUGC beside catalog UGC libraries for app videos, hooks, and creator formats.',
        'peers': [
            'darkugc', 'ugc-formats', 'inspicado', 'monroe',
            'hookest', 'billo-creative-insider', 'tiktok-creative-center-top-ads',
        ],
        'lead': 'DarkUGC is an app UGC video library you browse by brand, creator, and creative format.',
        'compare': 'The table keeps DarkUGC first, then libraries that hold creator videos, hooks, or official TikTok ads.',
        'picks': [
            ('UGC Formats', 'ugc-formats', 'you need TikTok and Instagram posts by hook, style, brand, and creator.'),
            ('Inspicado', 'inspicado', 'the job is creator video ads for a similar app, with a free library.'),
            ('Monroe', 'monroe', 'you want creator posts connected to brands, by platform and format.'),
            ('Hookest', 'hookest', 'the brief starts with opening hooks for short-form scripts.'),
            ('Billo Creative Insider', 'billo-creative-insider', 'you need UGC script ideas and product demonstration references.'),
            ('TikTok Creative Center Top Ads', 'tiktok-creative-center-top-ads', 'you want official TikTok ad examples by market and creative style.'),
        ],
        'related': [
            ('/libraries/ugc/', 'UGC examples'),
            ('/guides/ugc-ad-examples/', 'UGC ad examples'),
            ('/guides/ugc-reference-to-brief/', 'Turn UGC examples into an original brief'),
            ('/guides/ai-ugc-ad-workflow/', 'AI UGC ad workflow'),
        ],
        'hubs': ['ugc', 'social'],
    },
]


def _lp():
    import landing_pages
    return landing_pages


def _records(catalog, slugs):
    return [catalog[slug] for slug in slugs]


def _pick_html(picks):
    items = []
    for name, slug, reason in picks:
        items.append(
            f'<li>Pick <a href="/resources/{slug}/">{catalog_tables.E(name)}</a> if {catalog_tables.E(reason)}</li>'
        )
    return '<ul>' + ''.join(items) + '</ul>'


def _pick_md(picks):
    return '\n'.join(f'- Pick {name} if {reason} /resources/{slug}/' for name, slug, reason in picks)


def build_for(spec):
    def build(B):
        L = _lp()
        catalog_tables.require_slugs(L.RES, spec['peers'], spec['path'])
        records = _records(L.RES, spec['peers'])
        table = catalog_tables.table_html(records, catalog_tables.ALT_COLUMNS)
        links = ', '.join(
            f'<a href="/resources/{slug}/">{catalog_tables.E(L.resource(slug)["name"])}</a>'
            for slug in spec['peers']
        )
        body = (
            f'<section class="compare-section"><h2>Comparison</h2>'
            f'<p>{catalog_tables.E(spec["lead"])}</p>'
            f'<p>{catalog_tables.E(spec["compare"])}</p>'
            f'{table}'
            f'<p>Open a listing for the full record: {links}.</p></section>'
            f'<section><h2>Pick a library</h2>{_pick_html(spec["picks"])}</section>'
        )
        entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in spec['peers']]
        markdown = '\n\n'.join([
            '## Comparison',
            spec['lead'],
            spec['compare'],
            catalog_tables.table_md(records, catalog_tables.ALT_COLUMNS),
            'Listings: ' + ', '.join(f'/resources/{slug}/' for slug in spec['peers']),
            '## Pick a library',
            _pick_md(spec['picks']),
        ]) + '\n'
        return body, [L.item_list(spec['h1'], entries)], markdown, ''
    return build


def _page(spec):
    return {
        'path': spec['path'],
        'nav': spec['nav'],
        'title': spec['title'],
        'h1': spec['h1'],
        'meta': spec['meta'],
        'answer': spec['answer'],
        'related': spec['related'],
        'related_heading': 'Related pages',
        'build': build_for(spec),
        'deck': spec['deck'],
        'json': {
            'tool': spec['slug'],
            'libraries': spec['peers'],
        },
        'updated': '2026-12-30',
    }


def _validate():
    for spec in SPECS:
        full = spec['title'] + ' | Agent Swipe File'
        if len(full) >= 60:
            raise SystemExit(f'{spec["path"]} title is {len(full)} characters')
        if not 140 <= len(spec['meta']) <= 158:
            raise SystemExit(f'{spec["path"]} meta is {len(spec["meta"])} characters')
        if spec['slug'] not in spec['peers']:
            raise SystemExit(f'{spec["path"]} must include the named tool')
        if not 6 <= len(spec['peers']) <= 9:
            raise SystemExit(f'{spec["path"]} needs the tool plus 5-8 peers')


def install(landing_pages):
    _validate()
    existing = {page['path'] for page in landing_pages.PAGES}
    for spec in SPECS:
        page = _page(spec)
        if page['path'] not in existing:
            landing_pages.PAGES.append(page)
            existing.add(page['path'])
        landing_pages.GROUPS[page['path']] = [
            slug for slug in spec['peers'] if slug != 'darkugc'
        ]
        PATHS.append(spec['path'])
        for slug in spec['peers']:
            if slug == 'darkugc':
                continue
            RELATED.setdefault(slug, []).append((spec['path'], spec['nav']))
        for hub in spec['hubs']:
            links = landing_pages.GUIDE_LINKS.setdefault(hub, [])
            pair = (spec['path'], spec['nav'])
            if pair not in links:
                links.append(pair)
    original = landing_pages.quick_picks

    def quick_picks(B, path, heading='Which resources should I open first?', answer=None):
        if path in {spec['path'] for spec in SPECS}:
            return ''
        return original(B, path, heading, answer)

    if not getattr(landing_pages.quick_picks, '_alternatives', False):
        quick_picks._alternatives = True
        landing_pages.quick_picks = quick_picks


PAGES = [_page(spec) for spec in SPECS]
PATHS = [spec['path'] for spec in SPECS]
SLUGS = [spec['slug'] for spec in SPECS]
