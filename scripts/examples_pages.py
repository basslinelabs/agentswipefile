"""Catalog-backed '<channel> examples' hubs at /guides/<channel>-examples/.

Each hub lists catalog libraries that hold those examples. Filter notes appear
only when the catalog record already names that search or browse path.
"""
from __future__ import annotations

import catalog_tables

SLUGS = []
PATHS = []
RELATED = {}

SPECS = [
    {
        'slug': 'email-marketing-examples',
        'path': '/guides/email-marketing-examples/',
        'nav': 'Email marketing examples',
        'title': 'Email marketing examples',
        'h1': 'Email marketing examples',
        'meta': 'Email marketing examples live in Really Good Emails, Milled, and Email Love. Filter by campaign job, brand archive, or customer journey, then open a listing.',
        'answer': 'Really Good Emails, Milled, and Email Love hold real email marketing examples you can browse by campaign job, brand, or journey.',
        'deck': 'Catalog email libraries for campaign examples, brand archives, and lifecycle journeys.',
        'peers': [
            'really-good-emails', 'milled', 'email-love',
            'mailcharts', 'klaviyo-flow-library', 'saasframe-email-flows', 'inboox-ai',
        ],
        'filters': {
            'really-good-emails': 'Welcome, launches, newsletters, lifecycle',
            'milled': 'Brand campaigns and seasonal timing',
            'email-love': 'Campaigns and customer journeys',
            'mailcharts': 'Lifecycle campaigns, email and SMS',
            'klaviyo-flow-library': 'Welcome, cart, post-purchase flows',
            'saasframe-email-flows': 'SaaS welcome and onboarding sequences',
            'inboox-ai': '',
        },
        'lead': 'Start with the job the email has to do, then open the library that already groups that job.',
        'compare': 'Really Good Emails groups welcome, launch, newsletter, and lifecycle examples. Milled keeps brand campaign history.',
        'steps': [
            'Name the lifecycle job, such as a welcome, a cart reminder, or a launch.',
            'Open Really Good Emails for that job, or Milled when you need one brand over time.',
            'Use Email Love when the surrounding journey matters more than one isolated send.',
            'Keep three original links, then draft a new message in your brand voice.',
        ],
        'workflow_html': 'For examples sorted by campaign type, see <a href="/guides/email-inspiration-by-campaign/">Email inspiration by campaign</a>.',
        'workflow_md': 'For examples sorted by campaign type, see Email inspiration by campaign: /guides/email-inspiration-by-campaign/',
        'ugc_workflow': False,
        'related': [
            ('/libraries/emails/', 'Email library'),
            ('/guides/email-inspiration-by-campaign/', 'Email inspiration by campaign'),
            ('/compare/really-good-emails-alternatives/', 'Really Good Emails alternatives'),
            ('/compare/milled-alternatives/', 'Milled alternatives'),
            ('/guides/sms-marketing-examples/', 'SMS marketing examples'),
        ],
        'hubs': ['emails'],
    },
    {
        'slug': 'tiktok-ad-examples',
        'path': '/guides/tiktok-ad-examples/',
        'nav': 'TikTok ad examples',
        'title': 'TikTok ad examples',
        'h1': 'TikTok ad examples',
        'meta': 'TikTok ad examples live in Creative Center Top Ads, the Commercial Content Library, and UGC Formats. Filter by market, advertiser, hook, or brand.',
        'answer': 'TikTok Creative Center Top Ads, the Commercial Content Library, and UGC Formats hold real TikTok ad and brand-video examples.',
        'deck': 'Official TikTok libraries and catalog tools for short-form ad and brand-video examples.',
        'peers': [
            'tiktok-creative-center-top-ads', 'tiktok-commercial-content-library',
            'ugc-formats', 'pipiads', 'adspy', 'hookest',
        ],
        'filters': {
            'tiktok-creative-center-top-ads': 'Market and creative style',
            'tiktok-commercial-content-library': 'Advertiser and commercial content',
            'ugc-formats': 'Hook, style, brand, and creator',
            'pipiads': 'TikTok and Meta-oriented ad libraries',
            'adspy': 'Organic TikTok posts and public ads',
            'hookest': 'Opening hooks',
        },
        'lead': 'Open an official TikTok library when you need the original ad or advertiser record.',
        'compare': 'Top Ads is organized by market and creative style. The Commercial Content Library is the advertiser check.',
        'steps': [
            'Open TikTok Creative Center Top Ads and set the market and creative style.',
            'Use the Commercial Content Library when you need the advertiser record.',
            'Search UGC Formats by hook, style, brand, or creator for nearby brand posts.',
            'Write a new script from your product facts.',
        ],
        'workflow_html': 'Turn a reference into a finished ad with the <a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a>.',
        'workflow_md': 'Turn a reference into a finished ad with the AI UGC ad workflow: /guides/ai-ugc-ad-workflow/',
        'ugc_workflow': True,
        'related': [
            ('/libraries/ads/', 'Ads library'),
            ('/libraries/ugc/', 'UGC examples'),
            ('/guides/facebook-ad-examples/', 'Facebook ad examples'),
            ('/guides/ugc-ad-examples/', 'UGC ad examples'),
            ('/guides/ai-ugc-ad-workflow/', 'AI UGC ad workflow'),
        ],
        'hubs': ['ads', 'ugc'],
    },
    {
        'slug': 'ugc-ad-examples',
        'path': '/guides/ugc-ad-examples/',
        'nav': 'UGC ad examples',
        'title': 'UGC ad examples',
        'h1': 'UGC ad examples',
        'meta': 'UGC ad examples live in UGC Formats, DarkUGC, and Billo Creative Insider. Filter by hook, brand, creator, or format, then write an original brief.',
        'answer': 'UGC Formats, DarkUGC, and Billo Creative Insider hold real UGC ad examples by hook, brand, creator, and format.',
        'deck': 'Catalog UGC libraries for creator ads, app videos, hooks, and product demonstrations.',
        'peers': [
            'ugc-formats', 'darkugc', 'billo-creative-insider', 'hookest',
            'tiktok-creative-center-top-ads', 'tiktok-commercial-content-library',
            'motion-creative-strategy-library', 'meta-ad-library',
        ],
        'filters': {
            'ugc-formats': 'Hook, style, brand, and creator',
            'darkugc': 'Brand, creator, and creative format',
            'billo-creative-insider': 'Hooks, demonstrations, and briefs',
            'hookest': 'Opening hooks',
            'tiktok-creative-center-top-ads': 'Market and creative style',
            'tiktok-commercial-content-library': 'Advertiser and commercial content',
            'motion-creative-strategy-library': 'Ad formats and brand creative strategies',
            'meta-ad-library': 'Advertiser and live Meta ads',
        },
        'lead': 'UGC ad examples are creator-style videos you study before you write a new script.',
        'compare': 'UGC Formats searches TikTok and Instagram brand posts. DarkUGC groups app videos by brand, creator, and format.',
        'steps': [
            'Pick the product category and the creator format you need to study.',
            'Search UGC Formats by hook, style, brand, or creator.',
            'Open DarkUGC when the brief is an app video grouped by brand or format.',
            'Note the opening, the product reveal, and the close, then write an original shot list.',
        ],
        'workflow_html': 'Turn the brief into a finished video with the <a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a>.',
        'workflow_md': 'Turn the brief into a finished video with the AI UGC ad workflow: /guides/ai-ugc-ad-workflow/',
        'ugc_workflow': True,
        'related': [
            ('/libraries/ugc/', 'UGC examples'),
            ('/guides/ugc-reference-to-brief/', 'Turn UGC examples into an original brief'),
            ('/guides/ai-ugc-ad-workflow/', 'AI UGC ad workflow'),
            ('/compare/darkugc-alternatives/', 'DarkUGC alternatives'),
            ('/guides/tiktok-ad-examples/', 'TikTok ad examples'),
        ],
        'hubs': ['ugc'],
    },
    {
        'slug': 'saas-landing-page-examples',
        'path': '/guides/saas-landing-page-examples/',
        'nav': 'SaaS landing page examples',
        'title': 'SaaS landing page examples',
        'h1': 'SaaS landing page examples',
        'meta': 'SaaS landing page examples live in SaaS Landing Page, SaaSFrame, and Lapa Ninja. Compare positioning, page structure, and industry layouts before you brief.',
        'answer': 'SaaS Landing Page, SaaSFrame, and Lapa Ninja hold real SaaS landing page examples for positioning, structure, and industry layouts.',
        'deck': 'Catalog website libraries for SaaS landing pages, full-page structure, and section references.',
        'peers': [
            'saas-landing-page', 'saasframe', 'lapa-ninja', 'landingfolio',
            'land-book', 'one-page-love', 'godly',
        ],
        'filters': {
            'saas-landing-page': 'SaaS sites and page patterns',
            'saasframe': 'SaaS marketing pages, filtering and search',
            'lapa-ninja': 'Industry-specific landing pages',
            'landingfolio': 'Pages and component sections',
            'land-book': 'Landing-page visual research',
            'one-page-love': 'Single-page websites',
            'godly': 'Web design direction',
        },
        'lead': 'SaaS landing page examples show positioning, section order, and the path to the next action.',
        'compare': 'SaaS Landing Page is the SaaS-only gallery. SaaSFrame adds marketing pages with filtering and search.',
        'steps': [
            'Name the SaaS job: positioning, pricing, or a single launch page.',
            'Open SaaS Landing Page for SaaS sites and page patterns.',
            'Use SaaSFrame when you need marketing pages with filtering and search.',
            'Keep three live URLs, then brief an original page from your product facts.',
        ],
        'workflow_html': 'For hero, pricing and other single sections, browse <a href="/libraries/websites/">Website libraries</a>.',
        'workflow_md': 'For hero, pricing and other single sections, browse Website libraries: /libraries/websites/',
        'ugc_workflow': False,
        'related': [
            ('/libraries/websites/', 'Website libraries'),
            ('/collections/landing-pages/', 'Landing pages and websites'),
            ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers'),
        ],
        'hubs': ['websites', 'landing-pages'],
    },
    {
        'slug': 'social-media-ad-examples',
        'path': '/guides/social-media-ad-examples/',
        'nav': 'Social media ad examples',
        'title': 'Social media ad examples',
        'h1': 'Social media ad examples',
        'meta': 'Social media ad examples live in Meta Ad Library, TikTok Creative Center Top Ads, and Sprites Ads Library. Filter by advertiser, market, hook, or niche.',
        'answer': 'Meta Ad Library, TikTok Creative Center Top Ads, and Sprites Ads Library hold real social media ad examples across paid-social channels.',
        'deck': 'Official and catalog ad libraries for Facebook, Instagram, TikTok, and cross-platform social ads.',
        'peers': [
            'meta-ad-library', 'tiktok-creative-center-top-ads', 'sprites-ads-library',
            'provenhits', 'foreplay', 'gethookd', 'adspy', 'posts-design',
        ],
        'filters': {
            'meta-ad-library': 'Advertiser and live Meta ads',
            'tiktok-creative-center-top-ads': 'Market and creative style',
            'sprites-ads-library': 'Hook, CTA, and creative context',
            'provenhits': 'Niche, format, angle, and offer',
            'foreplay': 'Brand or creative angle',
            'gethookd': 'Meta ads and hooks',
            'adspy': 'Public Meta and Google ads',
            'posts-design': 'Social posts, launch graphics, share images',
        },
        'lead': 'Social media ad examples are live or saved paid-social creatives you study before a new brief.',
        'compare': 'Meta Ad Library is the official Facebook and Instagram record. Top Ads covers TikTok by market and style.',
        'steps': [
            'Name the channel and the advertiser or niche you need to study.',
            'Open Meta Ad Library for live Facebook and Instagram ads.',
            'Open TikTok Creative Center Top Ads for short-form ads by market and style.',
            'Save three comparable ads, then brief a new creative from your offer and claims.',
        ],
        'workflow_html': 'When the social ad is a UGC video, use the <a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a>.',
        'workflow_md': 'When the social ad is a UGC video, use the AI UGC ad workflow: /guides/ai-ugc-ad-workflow/',
        'ugc_workflow': True,
        'related': [
            ('/libraries/ads/', 'Ads library'),
            ('/libraries/social/', 'Social library'),
            ('/guides/facebook-ad-examples/', 'Facebook ad examples'),
            ('/guides/tiktok-ad-examples/', 'TikTok ad examples'),
            ('/guides/ad-swipe-file/', 'Ad swipe file'),
        ],
        'hubs': ['ads', 'social'],
    },
]


def _lp():
    import landing_pages
    return landing_pages


def _records(catalog, slugs):
    return [catalog[slug] for slug in slugs]


def build_for(spec):
    def build(B):
        L = _lp()
        catalog_tables.require_slugs(L.RES, spec['peers'], spec['path'])
        for slug, note in spec['filters'].items():
            catalog_tables.require_filter(L.RES, slug, note, spec['path'])
        records = _records(L.RES, spec['peers'])
        table = catalog_tables.table_html(records, catalog_tables.EX_COLUMNS, spec['filters'])
        steps = ''.join(f'<li>{catalog_tables.E(step)}</li>' for step in spec['steps'])
        workflow = f'<p>{spec["workflow_html"]}</p>'
        links = ', '.join(
            f'<a href="/resources/{slug}/">{catalog_tables.E(L.resource(slug)["name"])}</a>'
            for slug in spec['peers']
        )
        body = (
            f'<section class="compare-section"><h2>Libraries</h2>'
            f'<p>{catalog_tables.E(spec["lead"])}</p>'
            f'<p>{catalog_tables.E(spec["compare"])}</p>'
            f'{table}'
            f'<p>Open a listing for the full record: {links}.</p></section>'
            f'<section><h2>Use as a reference</h2><ol>{steps}</ol>{workflow}</section>'
        )
        entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in spec['peers']]
        markdown = '\n\n'.join([
            '## Libraries',
            spec['lead'],
            spec['compare'],
            catalog_tables.table_md(records, catalog_tables.EX_COLUMNS, spec['filters']),
            'Listings: ' + ', '.join(f'/resources/{slug}/' for slug in spec['peers']),
            '## Use as a reference',
            '\n'.join(f'{i}. {step}' for i, step in enumerate(spec['steps'], 1)),
            spec['workflow_md'],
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
            'channel': spec['slug'],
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
        if not 3 <= len(spec['steps']) <= 5:
            raise SystemExit(f'{spec["path"]} needs 3-5 workflow steps')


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

    if not getattr(landing_pages.quick_picks, '_examples', False):
        quick_picks._examples = True
        landing_pages.quick_picks = quick_picks


SLUGS = [spec['slug'] for spec in SPECS]
PATHS = [spec['path'] for spec in SPECS]
