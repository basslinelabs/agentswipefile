"""Playbook: static Meta ad workflow from catalog references to a finished ad set.

Catalog rows come from data/resources.json. Generation tools are named as
workflow steps, not catalog listings. Specs and prices cite the linked sources.
"""
from pathlib import Path
import html
import json
import re

PATH = '/guides/static-meta-ad-workflow/'
LIBRARY_SLUGS = [
    'the-artoo-swipe-file',
    'meta-ad-library',
    'sprites-ads-library',
    'foreplay',
    'provenhits',
    'adspy',
    'motion-creative-strategy-library',
]
ROOT = Path(__file__).resolve().parents[1]

SOURCES = [
    {'id': 'S-GEMINI-IMG', 'label': 'Gemini API image generation', 'url': 'https://ai.google.dev/gemini-api/docs/image-generation'},
    {'id': 'S-NB3-CLOUD', 'label': 'Google Cloud Gemini Nano Banana 3', 'url': 'https://docs.cloud.google.com/gemini/platform/models/gemini/nano-banana-3'},
    {'id': 'S-GEMINI-PRICE', 'label': 'Gemini API pricing', 'url': 'https://ai.google.dev/gemini-api/docs/pricing'},
    {'id': 'S-OAI-IMG', 'label': 'OpenAI image generation guide', 'url': 'https://developers.openai.com/api/docs/guides/image-generation'},
    {'id': 'S-OAI-SUN', 'label': 'OpenAI GPT-Image-2.6 Sunburst', 'url': 'https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst'},
    {'id': 'S-OAI-FLARE', 'label': 'OpenAI GPT-Image-2.6 Flare', 'url': 'https://developers.openai.com/api/docs/models/gpt-image-2.6-flare'},
    {'id': 'S-IDEO-46', 'label': 'Ideogram 4.6', 'url': 'https://ideogram.ai/models/4.6/'},
    {'id': 'S-BFL-NOTES', 'label': 'Black Forest Labs release notes', 'url': 'https://docs.bfl.ai/release-notes'},
    {'id': 'S-BFL-31', 'label': 'FLUX 3.1 Image', 'url': 'https://docs.bfl.ai/flux_3_1/flux31_image_overview'},
    {'id': 'S-BP-MODELS', 'label': 'BytePlus ModelArk model list', 'url': 'https://docs.byteplus.com/en/docs/ModelArk/model-list'},
    {'id': 'S-META-FB-FEED', 'label': 'Meta Ads Guide, Facebook Feed image ads', 'url': 'https://www.facebook.com/business/ads-guide/update/image/facebook-feed'},
    {'id': 'S-META-IG-FEED', 'label': 'Meta Ads Guide, Instagram Feed image ads', 'url': 'https://www.facebook.com/business/ads-guide/update/image/instagram-feed'},
    {'id': 'S-META-IG-STORIES', 'label': 'Meta Ads Guide, Instagram Stories image ads', 'url': 'https://www.facebook.com/business/ads-guide/update/image/instagram-story'},
    {'id': 'S-META-IG-REELS', 'label': 'Meta Ads Guide, Instagram Reels image ads', 'url': 'https://www.facebook.com/business/ads-guide/update/image/instagram-reels'},
    {'id': 'S-META-FB-STORIES', 'label': 'Meta Ads Guide, Facebook Stories image ads', 'url': 'https://www.facebook.com/business/ads-guide/update/image/facebook-story'},
    {'id': 'S-META-FB-REELS', 'label': 'Meta Ads Guide, Facebook Reels image ads', 'url': 'https://www.facebook.com/business/ads-guide/update/image/facebook-facebook-reels'},
    {'id': 'S-META-AI', 'label': 'Meta AI-generated images in ads', 'url': 'https://www.meta.com/help/artificial-intelligence/355108217670024/'},
    {'id': 'X-ADRIANO', 'label': '@adrianowhoscale', 'url': 'https://x.com/adrianowhoscale/status/2136524946444603626'},
    {'id': 'X-OLIM', 'label': '@olimabane', 'url': 'https://x.com/olimabane/status/2130742439681884517'},
    {'id': 'X-MIKE-MONID', 'label': '@mikefutia static ads from a library link', 'url': 'https://x.com/mikefutia/status/2127447575251050577'},
    {'id': 'X-MIKE-LAYERS', 'label': '@mikefutia layer edits', 'url': 'https://x.com/mikefutia/status/2134666253532868995'},
    {'id': 'X-MIKE-LAYERS-2', 'label': '@mikefutia layer follow-up', 'url': 'https://x.com/mikefutia/status/2136206182960312387'},
    {'id': 'X-LORENZO', 'label': '@lorenzo_pravata', 'url': 'https://x.com/lorenzo_pravata/status/2132282233742373174'},
    {'id': 'X-STREUR', 'label': '@streur', 'url': 'https://x.com/streur/status/2135786172102095048'},
    {'id': 'X-OMA', 'label': '@oma_delveroin', 'url': 'https://x.com/oma_delveroin/status/2126649547254616302'},
    {'id': 'X-VIOLET', 'label': '@violetdoesecom', 'url': 'https://x.com/violetdoesecom/status/2122816296588873870'},
    {'id': 'X-HIERARCHY', 'label': '@creativeroom___', 'url': 'https://x.com/creativeroom___/status/2136635103916839344'},
    {'id': 'X-MAXX', 'label': '@maxxmalist', 'url': 'https://x.com/maxxmalist/status/2132550506275107145'},
]

PROMPTS = {
    'extract': '''Attached are [N] static ads from [category] brands, saved from ad libraries.
For each ad, fill one row:
1. Format: image is the proof, avatar picker, pain callout, native objection-killer, pattern interrupt, text-only offer, caught-on-camera post, or other (name it)
2. Hook: the exact text on the image
3. Word count of the text on the image
4. Layout: list the zones top to bottom and left to right (product, headline, proof, offer, CTA, logo)
5. Offer: discount, bundle, trial, guarantee, free shipping, or none
6. Proof: review quote, rating, press, result shown in the image, or none
7. Visual style: studio product shot, phone photo, flat color, illustration, screenshot
8. Days running or versions, if shown
Then list the 3 formats and the 3 layout patterns that repeat across the set.
Describe patterns only. Do not reuse any brand's exact wording, logo, photos, reviews, or claims.''',
    'concept': '''My product: [product name], [what it does in one sentence], price [price], offer [offer], guarantee [guarantee].
My buyer: [who], their main pain: [pain in their words], their desired result: [result].
Approved claims I can use: [list].
Approved review quotes I can use: [list, or "none"].
Brand: colors [hex codes], fonts [font names], logo file attached.

Using the 3 repeating formats from the table, write 4 static ad concepts. Make each concept a different format.
For each concept give:
- Concept name and format
- Text on the image: headline (12 words max), optional subline, optional proof line, CTA
- What the image shows: product placement, background, props, lighting
- Primary text for the post (under 125 characters)
- Post headline (under 27 characters)
- Which reference row inspired the structure
Use my customer's words. Use only the approved claims and review quotes.''',
    'product': '''Create a reference sheet of the attached subject from multiple angles, preserve the exact appearance, proportions, colours and every identifying detail across all panels''',
    'master_text': '''Make a 4:5 static ad for Meta feed.
Image 1 is the product sheet: use the exact product, same shape, cap, color, and label text.
Image 2 is our logo: place it small in [corner].
Image 3 is a layout reference only: copy its layout zones and visual hierarchy, not its brand, product, photos, or words.

Concept: [concept name], format: [format].
Scene: [what the image shows: background, surface, props, lighting].
Product: [position, e.g. center lower third, upright, label facing camera].

Render this text exactly, spelled exactly as written:
Headline: "[headline]"
Subline: "[subline or leave out]"
Proof line: "[review quote or leave out]"
CTA: "[CTA]"

Type: headline in [brand font style], bold, [brand hex] or white, the largest text on the image. High contrast against the background.
Layout: keep a clear margin on every edge. Leave clean space around the headline.
No other text, no extra logos, no watermark, no invented badges or ratings.''',
    'master_editor': '''Make a 4:5 static ad background for Meta feed.
Image 1 is the product sheet: use the exact product, same shape, cap, color, and label text.
Image 2 is a layout reference only: copy its layout zones, not its brand, product, photos, or words.

Concept: [concept name], format: [format].
Scene: [background, surface, props, lighting].
Product: [position], upright, label facing camera and readable.

Leave empty space for text:
- [top third / left half / bottom band]: plain, low-detail area for a headline
- [area]: plain area for a price or offer badge
- [area]: plain area for a CTA button
Do not render any headline, price, offer, review, CTA, logo, or watermark. Product label text stays as in the product photo.''',
    'placement': '''Recreate the attached 4:5 ad as a [1:1 / 9:16] version.
Keep the same product, background, colors, lighting, and every text element exactly as written.
Recompose for the new canvas: [1:1: keep the headline above the product / 9:16: move the headline into the upper-middle area and the product into the center].
For 9:16, keep the top 14%, the bottom 35%, and 6% on each side free of text, logos, and the product label.
Do not add new text, badges, or logos.''',
    'fix': '''Keep everything the same, but [make the bottle smaller / change the CTA button to #hex / move the headline up].
Keep the product label text and all headline text exactly as they are.''',
    'layers': '''Split this static ad into layers: the background, the product, the headline text, the CTA button, and the logo.
Return the background as Layer 0 with the removed areas filled in, and each other element as its own full-canvas transparent PNG.''',
    'copy': '''For each concept below, write:
- Primary text, under 125 characters: the promise from the image, one proof point, one reason to act
- Post headline, under 27 characters
- A short version of the primary text, under 40 characters, for Reels placements
Repeat the image's promise in the same words. Use only these approved claims: [list].

Concepts:
[paste concept table]''',
    'naming': '''[brand]_[concept#]-[format]_[headline#]_[ratio]_[yyyymmdd]
serum_c1-proof_h1_4x5_20270104
serum_c1-proof_h2_4x5_20270104
serum_c1-proof_h1_9x16_20270104
serum_c3-pain_h1_1x1_20270104''',
}

VISUALS = json.loads(
    (ROOT / 'data' / 'playbooks' / 'static-meta-ad-workflow-visuals.json').read_text()
)
FIGURES = {
    image['file']: image
    for section in VISUALS['steps'].values()
    for image in section['images']
}
EXTRA_PROMPTS = json.loads(
    (ROOT / 'data' / 'playbooks' / 'static-meta-ad-workflow-prompts.json').read_text()
)
EXTRA_BY_KEY = {item['key']: item for item in EXTRA_PROMPTS}
for item in EXTRA_PROMPTS:
    if item['key'] in PROMPTS:
        raise SystemExit(f"duplicate prompt key: {item['key']}")
    PROMPTS[item['key']] = item['text']


def _lp():
    import landing_pages
    return landing_pages


def ext(url, label):
    return _lp().external('static-meta-ad-workflow', url, label)


def code(text):
    return f'<code>{_lp().E(text)}</code>'


def pre(key):
    return f'<pre class="prompt-copy" id="prompt-{key}"><code>{_lp().E(PROMPTS[key])}</code></pre>'


def copy_btn(key):
    return f'<button class="button button-white" type="button" data-copy-target="prompt-{key}" data-copy-kind="snippet">Copy prompt</button>'


def figure(filename):
    image = FIGURES[filename]
    E = _lp().E
    slug = filename.removesuffix('.webp')
    return (
        f'<figure class="page-figure playbook-figure" id="figure-{slug}">'
        f'<img src="{E(image["sitePath"])}" loading="lazy" decoding="async" '
        f'width="{image["width"]}" height="{image["height"]}" '
        f'alt="{E(image["alt"])}">'
        f'<figcaption>{E(image["caption"])}</figcaption>'
        '</figure>'
    )


def extra_prompt(key):
    label = _lp().E(EXTRA_BY_KEY[key]['label'])
    return f'<p><strong>{label}</strong></p>' + pre(key) + copy_btn(key)


def when(iso, label):
    return f'<time datetime="{iso}">{label}</time>'


def src(source_id):
    item = next(row for row in SOURCES if row['id'] == source_id)
    return ext(item['url'], item['label'])


def table(headers, rows, caption):
    head = ''.join(f'<th scope="col">{_lp().E(label)}</th>' for label in headers)
    body = []
    for row in rows:
        cells = ''.join(f'<td>{cell}</td>' for cell in row)
        body.append(f'<tr>{cells}</tr>')
    return (
        '<div class="compare-wrap"><table class="compare-table">'
        f'<caption class="sr-only">{_lp().E(caption)}</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
    )


def catalog_link(slug):
    record = _lp().resource(slug)
    return f'<a href="/resources/{slug}/">{_lp().E(record["name"])}</a>'


def guard(fragment):
    if '\u2014' in fragment:
        raise SystemExit('static-meta-ad-workflow copy contains an em dash')
    banned = (
        'Documented from sources',
        'not yet run end-to-end',
        'nothing in this draft',
        'untested',
        'unverified',
        'We did not',
        'not tested',
        'not checked',
        'Last checked',
        'we have not run',
    )
    for phrase in banned:
        if phrase.lower() in fragment.lower():
            raise SystemExit(f'static-meta-ad-workflow copy contains banned hedge: {phrase}')


def body_html():
    job = f'''<section><h2>Job and output</h2>
<p>Make one finished, launch-ready set of DTC static ads for Meta. Start from real static ads in the catalog.</p>
<p>The set covers Facebook and Instagram feed, Stories, and Reels. The example product in the templates is a 30 ml amber serum bottle.</p>
<p>Swap in your own product photos, product facts, and approved claims.</p>
{table(
    ('Deliverable', 'Spec', 'Why this spec'),
    [
        ('Feed statics, 4:5', '1440 x 1800 px, JPG or PNG, up to 30 MB', src('S-META-FB-FEED') + ', ' + src('S-META-IG-FEED')),
        ('Feed statics, 1:1', '2048 x 2048 px from Nano Banana 3 at 2K, JPG or PNG', src('S-META-IG-FEED') + ', ' + src('S-META-FB-FEED')),
        ('Stories and Reels statics, 9:16', '1440 x 2560 px, JPG or PNG', src('S-META-IG-STORIES') + ', ' + src('S-META-IG-REELS') + ', ' + src('S-META-FB-STORIES') + ', ' + src('S-META-FB-REELS')),
        ('Concept set', '4 concepts, each from a different reference pattern, each in 4:5, 1:1, and 9:16', '4 concepts x 3 ratios = 12 files per launch set'),
        ('Hook variants', '2 extra headlines per concept on the 4:5 master', src('X-ADRIANO')),
        ('Ad copy', 'Primary text and headline per concept, written to Meta character guidance', src('S-META-FB-FEED') + ', ' + src('S-META-IG-FEED')),
        ('Text layers', 'Headline, price, offer, review quote, and CTA as editor text, or generated text checked letter by letter', src('X-MIKE-LAYERS') + ', ' + src('S-GEMINI-IMG')),
    ],
    'Deliverables for one Meta static ad set.',
)}
</section>'''

    models = f'''<section><h2>Model check</h2>
<p>Nano Banana 3 is the default image model for this chain.</p>
{table(
    ('Name people use', 'Current version', 'Model ID', 'Source'),
    [
        ('Nano Banana', 'Nano Banana 3, announced by Google DeepMind ' + when('2026-12-08', 'Dec 8, 2026'), code('gemini-nano-banana-3'), src('S-GEMINI-IMG') + ', ' + src('S-NB3-CLOUD')),
        ('Older Nano Banana', 'Nano Banana 2.1, Nano Banana 2, Nano Banana Pro, Nano Banana 2 Lite, Nano Banana (legacy) still listed. Google says to use Nano Banana 3 for new projects', code('gemini-nano-banana-2.1') + ', ' + code('gemini-3.1-flash-image') + ', ' + code('gemini-3-pro-image') + ', ' + code('gemini-3.1-flash-lite-image') + ', ' + code('gemini-2.5-flash-image'), src('S-GEMINI-IMG')),
        ('GPT Image', 'GPT-Image-2.6, in two variants: Sunburst for detailed image editing and Flare for fast iteration. GPT-Image-2.5 and GPT-Image-2 still listed', code('gpt-image-2.6-sunburst') + ', ' + code('gpt-image-2.6-flare'), src('S-OAI-IMG') + ', ' + src('S-OAI-SUN') + ', ' + src('S-OAI-FLARE')),
    ],
    'Current model names, versions, and IDs.',
)}
<h3>Specs for this playbook</h3>
{table(
    ('Spec', 'Nano Banana 3', 'GPT-Image-2.6 Sunburst and Flare'),
    [
        ('1:1 output', '1K 1024x1024, 2K 2048x2048, 4K 4096x4096', 'recommended 1024x1024'),
        ('4:5 output', '1K 895x1120, 2K 1817x2272, 4K 3634x4544', 'custom size, e.g. 1024x1280 or 1440x1808'),
        ('9:16 output', '1K 756x1344, 2K 1530x2720, 4K 3060x5440', 'custom size, e.g. 1152x2048 or 1440x2560'),
        ('Resolution tiers', '1K (default), 2K, 4K, 8K', 'quality low, medium, high, xhigh, max, auto'),
        ('References', 'up to 14 reference images', 'image inputs on the edits endpoint'),
        ('Layers and edits', 'layer decomposition into 3 to 6 PNG layers, object segmentation, mask edit, native alpha', 'markup-guided edits, SVG output'),
        ('Price (API list)', '$0.0336 per 1K image, $0.0504 per 2K, $0.113 per 4K, $0.3402 per 8K (paid tier)', 'token based: $30 per 1M image output tokens'),
    ],
    'Nano Banana 3 and GPT-Image-2.6 specs.',
)}
<p>Sources: {src('S-GEMINI-IMG')}, {src('S-NB3-CLOUD')}, {src('S-GEMINI-PRICE')}, {src('S-OAI-IMG')}.</p>
<p>Nano Banana 3 lists 4:5 and 9:16 as native aspect ratios. Generate each ratio directly.</p>
{figure('00-model-docs.webp')}
{extra_prompt('plan_settings')}
<p>GPT-Image-2.6 custom sizes must be multiples of 16. The ratio sits between 1:3 and 3:1. No edge over 3840 px. Total pixels run from 655,360 to 8,294,400. Source: {src('S-OAI-IMG')}.</p>
<p>1080 is not a multiple of 16. Generate 4:5 at 1024x1280 or 1440x1808, then resize to 1440x1800 on export.</p>
<p>GPT-Image-2.6 has a separate complexity setting: low, medium, or high, default high. Higher complexity can help with dense text and complex layouts. Source: {src('S-OAI-IMG')}.</p>
<h3>Other current image models</h3>
<ul>
<li>Ideogram 4.6, released {when('2026-11-19', 'Nov 19, 2026')}. {src('S-IDEO-46')}.</li>
<li>FLUX 3.1 Image, generally available {when('2026-12-03', 'Dec 3, 2026')}. {src('S-BFL-31')}.</li>
<li>Seedream 5.5, the newest Seedream on the BytePlus ModelArk model list. {src('S-BP-MODELS')}.</li>
</ul>
</section>'''

    chain_rows = [
        ('1', catalog_link('the-artoo-swipe-file'), 'DTC static ads sorted by format, awareness level, and emotion', '<a href="/resources/the-artoo-swipe-file/">Catalog listing</a>'),
        ('1', catalog_link('meta-ad-library'), 'Check which competitor static ads are running now and since when', '<a href="/resources/meta-ad-library/">Catalog listing</a>'),
        ('1', catalog_link('sprites-ads-library'), 'Public ad examples with hook, CTA, and creative context', '<a href="/resources/sprites-ads-library/">Catalog listing</a>'),
        ('1', catalog_link('foreplay'), 'Save static references into boards with source, format, and hook', '<a href="/resources/foreplay/">Catalog listing</a>'),
        ('1', catalog_link('provenhits'), 'Facebook, Instagram, and Google image ads ranked by days running and version count', '<a href="/resources/provenhits/">Catalog listing</a>'),
        ('1', catalog_link('adspy'), 'Pull a brand\'s public Meta ads, hooks, and formats through MCP in Claude, Claude Code, or Codex', '<a href="/resources/adspy/">Catalog listing</a>'),
        ('1', catalog_link('motion-creative-strategy-library'), 'Name the visual format and the audience angle behind a reference', '<a href="/resources/motion-creative-strategy-library/">Catalog listing</a>'),
        ('2', 'A multimodal chat model (Claude or ChatGPT)', 'Break references into pattern cards and write concepts and copy', src('X-ADRIANO') + ', ' + src('X-MIKE-MONID')),
        ('3', 'Nano Banana 3', 'Product sheet, base ad image per concept and ratio', src('S-GEMINI-PRICE')),
        ('3', 'GPT-Image-2.6 Sunburst, FLUX 3.1 Image, Ideogram 4.6, Seedream 5.5', 'Alternative image models for layouts and edits', src('S-OAI-SUN') + ', ' + src('S-BFL-31') + ', ' + src('S-IDEO-46') + ', ' + src('S-BP-MODELS')),
        ('4', 'Nano Banana 3 layer decomposition, or Figma, Canva, Photoshop', 'Headline, price, offer, review, CTA as editable layers', src('S-GEMINI-IMG') + ', ' + src('X-OMA')),
        ('5', 'Meta Ads Manager', 'Upload the set, place 4:5, 1:1, and 9:16 per placement, preview', src('S-META-FB-FEED') + ', ' + src('S-META-IG-STORIES')),
        ('5', 'Meta AI info label', 'Meta labels ad images made or edited with third-party AI tools', src('S-META-AI')),
    ]
    chain = f'''<section><h2>Full chain</h2>
<p>Catalog listings stay reference libraries. Generation tools are named as workflow steps.</p>
{figure('00-full-chain.webp')}
{table(('Step', 'Library, tool, or model', 'Role', 'Source'), chain_rows, 'Five-step chain from static references to a finished ad set.')}
</section>'''

    step1 = f'''<section><h2>Step 1: Pull winning static references</h2>
<p>Collect 10 to 15 static ads in your niche. Log each hook, layout, offer, and proof. {src('X-ADRIANO')} starts the same way: pull 15 active image ads in the niche, top-ranked per advertiser, running 30+ days.</p>
<p>{src('X-MIKE-MONID')} fed Claude Code one competitor Meta Ad Library link and a product mockup. The run returned 32 static ads.</p>
{extra_prompt('search_terms')}
<ol>
<li>Open {catalog_link('the-artoo-swipe-file')}. Filter DTC static ads by format and awareness level. Full browsing asks for an email and agreement to receive Artoo messages.</li>
<li>Open {catalog_link('meta-ad-library')} for 3 to 5 competitor brands. Keep image ads only. Note the start date and how many versions share the same creative. Active status does not prove profit.</li>
</ol>
{figure('01-meta-ad-library.webp')}
<ol start="3">
<li>Open {catalog_link('sprites-ads-library')} to compare hooks and CTAs across platforms.</li>
</ol>
{figure('01-sprites-ads-library.webp')}
<ol start="4">
<li>Use {catalog_link('provenhits')} to sort a niche by days running and version count, then read the hook, angle, and offer.</li>
</ol>
{figure('01-provenhits.webp')}
<ol start="5">
<li>Save the set in {catalog_link('foreplay')}, keeping source, format, hook, and reason for saving together. If your agent works in Claude or Codex, {catalog_link('adspy')} reads a brand\'s public Meta ads through MCP.</li>
</ol>
{figure('01-foreplay.webp')}
<ol start="6">
<li>Use {catalog_link('motion-creative-strategy-library')} to name the format and the audience angle.</li>
</ol>
{table(
    ('Field', 'What to write'),
    [
        ('Source link', 'URL of the ad in the library'),
        ('Start date or days running', 'As shown by the library'),
        ('Versions', 'How many ads share the same creative'),
        ('Format', 'See the format list in Step 2'),
        ('Hook', 'The exact text on the image, word for word'),
        ('Layout', 'Where the product, headline, proof, and CTA sit, top to bottom'),
        ('Offer', 'Discount, bundle, trial, guarantee, free shipping'),
        ('Proof', 'Review quote, rating, press, demo of the result, before and after'),
        ('Ratio', '1:1, 4:5, or 9:16 as saved'),
    ],
    'Fields to log for each static reference.',
)}
{extra_prompt('log_references')}
<p>Keep structure only. The reference brand photos, logo, wording, reviews, and claims stay with that brand. {catalog_link('provenhits')} gives the same advice: rebuild the angle with your own logo, colors, and offer.</p>
</section>'''

    step2 = f'''<section><h2>Step 2: Extract the pattern and write concepts</h2>
<h3>Static formats to name</h3>
<p>Use one format name per reference so the set covers different ideas. These names come from {src('X-OLIM')} and {src('X-ADRIANO')}.</p>
{table(
    ('Format', 'What the image does', 'Example from the source'),
    [
        ('Image is the proof', 'The photo shows the product working', 'A tipped mug with coffee beading on a sofa fabric, "Life happens. So does coffee." ' + src('X-OLIM')),
        ('Avatar picker', 'One desire or situation per product, so the buyer finds theirs', 'Three fragrances labeled by mood. ' + src('X-OLIM')),
        ('Pain callout', 'The pain in the customer\'s words, big, plus one review', '"NO MORE CONSTIPATION" over one review. ' + src('X-OLIM')),
        ('Native objection-killer', 'A phone-style unboxing with labels that answer checkout questions', 'Delivery box with labels for bottle, free delivery, discount, rating. ' + src('X-OLIM')),
        ('Pattern interrupt', 'A native-looking screen that stops the scroll', 'A fake "Sensitive Content" screen for blue-light glasses. ' + src('X-OLIM')),
        ('Text-only offer', 'Flat color, the offer or guarantee in a few words', 'Red square, white block letters, 10 words. ' + src('X-ADRIANO')),
        ('Caught-on-camera post', 'A phone photo with a reaction and one caption in Story font', 'Looks like a Story from someone you follow. ' + src('X-ADRIANO')),
    ],
    'Static ad formats to name from a reference set.',
)}
<p>{src('X-OLIM')} ranks a discount slapped on a product photo as the weakest type. The stronger types target a desire, an avatar, or a pain point.</p>
<p>{src('X-STREUR')} asks for native pattern interrupts such as fake weather maps, search bars, receipts, or handwritten notes. Skip generic discount banners.</p>
{figure('02-motion-formats.webp')}
<h3>Extraction prompt</h3>
<p>Template assembled for this playbook from the breakdown fields in {src('X-ADRIANO')} and the signal table above.</p>
{pre('extract')}
{copy_btn('extract')}
{figure('02-reference-extraction.webp')}
{extra_prompt('pattern_summary')}
<h3>Concept prompt</h3>
<p>Template assembled for this playbook. The 12-word cap on image text follows {src('X-ADRIANO')}.</p>
{pre('concept')}
{copy_btn('concept')}
<ul>
<li>One promise per image. The image stops the scroll and states the promise. The primary text does the selling. Source: {src('X-ADRIANO')}.</li>
<li>If someone reads only the biggest text, they should still get the message. Source: {src('X-HIERARCHY')}.</li>
<li>Keep headlines short. {src('X-VIOLET')} aims for 3 to 5 words and says 8+ words asks the reader to work.</li>
</ul>
{figure('02-angle-and-headlines.webp')}
{extra_prompt('angle_headlines')}
</section>'''

    step3 = f'''<section><h2>Step 3: Generate the base ads in Nano Banana 3</h2>
<p>API settings: model {code('gemini-nano-banana-3')}, response_format type image, mime_type image/png, image_size 2K. Set aspect_ratio to 4:5 for the master, then 1:1 and 9:16 for the placement versions. Up to 14 reference images per call. Sources: {src('S-GEMINI-IMG')}, {src('S-NB3-CLOUD')}.</p>
<p>In the Gemini app, Flow, Dreamina, or Arcads, pick the same ratio and size in the UI.</p>
<p>Output at 2K: 4:5 is 1817x2272, 1:1 is 2048x2048, 9:16 is 1530x2720. Source: {src('S-GEMINI-IMG')}.</p>
<p>All three are larger than Meta's 1440 x 1800 and 1440 x 2560. Export down to those sizes in Step 5.</p>
<p>Make the product sheet first. Then make one 4:5 master per concept. Then make the 1:1 and 9:16 versions of the approved master.</p>
<h3>Product sheet</h3>
<p>Attach 2 to 4 real photos of your product: front, three-quarter, and the label straight on. Prompt quoted from {src('X-MAXX')}.</p>
{pre('product')}
{copy_btn('product')}
<p>Start from real product photos.</p>
<p>The example below uses DAILY SERUM, a fictional 30 ml serum. Its starting product image was generated in Nano Banana 3.</p>
{figure('03-product-sheet.webp')}
{extra_prompt('product_check')}
<h3>Base ad, 4:5 master, text rendered by the model</h3>
<p>Attach the product sheet, your logo file, and the reference ad for this concept, for layout only. Template assembled for this playbook.</p>
{pre('master_text')}
{copy_btn('master_text')}
{figure('03-master-rendered-text.webp')}
{figure('03-prompt-anatomy.webp')}
<p>Google guidance: when generating text for an image, first generate the text, then ask for an image with the text. Source: {src('S-GEMINI-IMG')}. Step 2 writes the text before this prompt uses it.</p>
<h3>Base ad, 4:5 master, text added in the editor</h3>
<p>Use this route when the ad carries a price, a discount, a review quote, or small print. Template assembled for this playbook.</p>
{pre('master_editor')}
{copy_btn('master_editor')}
{figure('03-editor-background.webp')}
<p>Then add the logo, headline, price, review, and CTA as text layers in Figma, Canva, or Photoshop. {src('X-OMA')} makes product shots with Nano Banana and Figma.</p>
<h3>Placement versions, 1:1 and 9:16</h3>
<p>Once the 4:5 master passes QA, attach it and ask for the other ratios. Template assembled for this playbook.</p>
{pre('placement')}
{copy_btn('placement')}
<p>The 9:16 margins follow Meta safe zone guidance for Stories and Reels. Leave roughly 14% of the top, 35% of the bottom, and 6% on each side free of text, logos, or key creative.</p>
<p>Sources: {src('S-META-IG-STORIES')}, {src('S-META-IG-REELS')}, {src('S-META-FB-STORIES')}.</p>
{figure('03-placement-safe-zones.webp')}
<h3>Fix one thing</h3>
<p>Nano Banana 3 supports conversational edits and mask edits. Source: {src('S-NB3-CLOUD')}. Change one element per follow-up.</p>
<p>{src('X-MIKE-LAYERS')} describes the old problem. A good ad with one small flaw meant re-prompting the whole image.</p>
{pre('fix')}
{copy_btn('fix')}
{extra_prompt('move_headline')}
{figure('03-fix-first-edit.webp')}
<p>These three edits to the serum ad each changed one thing. Attach the previous image for each edit.</p>
{extra_prompt('fix_overlap')}
{figure('03-fix-before-after.webp')}
{extra_prompt('remove_panel')}
{figure('03-fix-empty-panel.webp')}
{extra_prompt('fix_label')}
</section>'''

    step4 = f'''<section><h2>Step 4: Text, layers, variants, and copy</h2>
<h3>Model text or editor text</h3>
{table(
    ('Element', 'Where to set it', 'Why'),
    [
        ('Headline, 3 to 8 words', 'Model or editor', 'Short display text is the model job. Check spelling letter by letter'),
        ('Price, discount, promo code', 'Editor', 'A wrong digit changes the offer'),
        ('Review quote and rating', 'Editor', 'Use only real, approved reviews, word for word'),
        ('Small print (terms, cancel anytime)', 'Editor', 'Small generated text is the hardest to read at phone size'),
        ('Logo', 'Editor, placed from the real logo file', 'Keeps the exact logo'),
        ('Product label', 'Model, from the real product photo', 'Check the label against the real product'),
    ],
    'Where to set each text element on a static ad.',
)}
{figure('04-editor-text-added.webp')}
{extra_prompt('editor_layout')}
<h3>Layer route in Nano Banana 3</h3>
<p>Nano Banana 3 layer decomposition splits one image into 3 to 6 full-canvas PNG layers in one request. Layer 0 is the inpainted background. Layers 1 to N are each foreground subject, prop, or graphic element on a transparent PNG at its original position. Source: {src('S-GEMINI-IMG')}.</p>
<p>It runs on the v1beta API. Set mime_type to image/png, and leave background unset or auto. Practitioners use this to move, resize, recolor, or rewrite parts of a static ad. Sources: {src('X-MIKE-LAYERS')}, {src('X-MIKE-LAYERS-2')}, {src('X-LORENZO')}.</p>
{pre('layers')}
{copy_btn('layers')}
{figure('04-layer-plan.webp')}
<p>Then stack the layers in Figma or Photoshop. Replace the generated headline layer with a real text layer in your brand font if any letter is off.</p>
<h3>Variant matrix</h3>
{table(
    ('Axis', 'Values', 'Count'),
    [
        ('Concept (format)', '4 concepts from Step 2, each a different format', '4'),
        ('Headline', 'H1 from the concept, plus 2 rewrites of the same promise', 'x3'),
        ('Ratio', '4:5 master, 1:1, 9:16', 'x3 on the chosen headline'),
    ],
    'Variant axes for one static ad launch set.',
)}
<p>Launch set: 4 concepts x 3 headlines = 12 creatives in 4:5. Add 1:1 and 9:16 for the 4 lead headlines, for 8 more files, 20 files in total.</p>
<p>The minimum set is 4 concepts x 3 ratios = 12 files. Change one axis at a time. A headline test keeps the image fixed. A format test keeps the promise fixed.</p>
{extra_prompt('headline_variant')}
{figure('04-headline-variants.webp')}
{extra_prompt('format_variant')}
<h3>Naming</h3>
<p>Template naming scheme for this playbook.</p>
{pre('naming')}
{copy_btn('naming')}
{figure('04-file-naming.webp')}
<p>Use the same name as the ad name in Ads Manager. Results then map back to the concept, headline, and ratio.</p>
<h3>Ad copy</h3>
<p>Write primary text and headline per concept. Facebook Feed recommends primary text of 50 to 150 characters and a headline of 27 characters. Instagram Feed lists primary text of 125 characters and a headline of 40 characters. Sources: {src('S-META-FB-FEED')}, {src('S-META-IG-FEED')}.</p>
<p>Instagram Reels lists primary text of 44 characters. Facebook Reels lists primary text of 40 characters. Sources: {src('S-META-IG-REELS')}, {src('S-META-FB-REELS')}.</p>
{pre('copy')}
{copy_btn('copy')}
<p>Match the landing page headline to the promise on the image. Source: {src('X-ADRIANO')}.</p>
{figure('04-ad-copy.webp')}
{extra_prompt('match_landing')}
</section>'''

    step5 = f'''<section><h2>Step 5: Export, upload, QA, compliance</h2>
<h3>Export sizes</h3>
{table(
    ('Placement', 'Ratio', 'Export size', 'File', 'Notes'),
    [
        ('Facebook Feed', '4:5', '1440 x 1800', 'JPG or PNG, max 30 MB', 'Minimum width 600 px. Ratio tolerance 3%. ' + src('S-META-FB-FEED')),
        ('Instagram Feed', '4:5 (1:1 allowed)', '1440 x 1800', 'JPG or PNG, max 30 MB', 'Minimum width 500 px. Ratio from 4:5 to 1.91:1. Tolerance 1%. ' + src('S-META-IG-FEED')),
        ('Instagram Stories', '9:16', '1440 x 2560', 'JPG or PNG, max 30 MB', 'Safe zone: 14% top, 35% bottom, 6% each side. ' + src('S-META-IG-STORIES')),
        ('Instagram Reels', '9:16', '1440 x 2560', 'JPG or PNG, max 30 MB', 'Same safe zone as Stories. ' + src('S-META-IG-REELS')),
        ('Facebook Stories', '9:16', '1440 x 2560', 'JPG or PNG, max 30 MB', 'Same safe zone. ' + src('S-META-FB-STORIES')),
        ('Facebook Reels', '9:16', '1440 x 2560', 'JPG or PNG, max 30 MB', 'Meta recommends not adding text on images for this placement. ' + src('S-META-FB-REELS')),
    ],
    'Export sizes for Meta static placements.',
)}
<ol>
<li>Resize the 2K masters to the export size: 4:5 from 1817x2272 to 1440x1800, 9:16 from 1530x2720 to 1440x2560. Keep 1:1 at 2048x2048.</li>
<li>Export PNG for flat color and text-heavy ads, JPG for photo-heavy ads.</li>
<li>Name each file with the naming scheme above.</li>
</ol>
{figure('05-export-sizes.webp')}
{extra_prompt('export_list')}
<h3>Upload in Meta Ads Manager</h3>
<ol>
<li>Create the campaign and ad set, then create one ad per concept and headline.</li>
<li>Upload the 4:5 file as the main image.</li>
<li>Assign the 1:1 file to square placements and the 9:16 file to Stories and Reels in the ad placement options.</li>
<li>Paste the primary text and headline. Use the short primary text for Reels placements.</li>
<li>Open the placement previews and check each ratio: text inside the safe zones, nothing covered by the profile icon or CTA.</li>
<li>Use the file name as the ad name.</li>
</ol>
{figure('05-upload-plan.webp')}
{extra_prompt('upload_sheet')}
<h3>QA before launch</h3>
{table(
    ('Check', 'Fail sign', 'Fix'),
    [
        ('Product', 'Shape, cap, or color differs from the real product', 'Re-attach the product sheet. Say exact product again'),
        ('Label', 'Misspelled, warped, or invented label text', 'Use the real product photo. Fix the label in the editor'),
        ('Headline', 'Misspelled word, odd letter, wrong font', 'Regenerate, or replace with an editor text layer'),
        ('Price and offer', 'Wrong digit, wrong code', 'Set price and offer in the editor'),
        ('Proof', 'Invented review, rating, or badge', 'Remove it. Use only real approved reviews'),
        ('Hierarchy', 'Biggest text does not carry the message', 'Enlarge the headline. Cut secondary text. ' + src('X-HIERARCHY')),
        ('Safe zones', 'Text or logo in the top 14%, bottom 35%, or side 6% of 9:16', 'Move elements into the middle band. ' + src('S-META-IG-STORIES')),
        ('Phone size', 'Text unreadable at feed size on a phone', 'Fewer words, larger type'),
        ('Hands and props', 'Extra fingers, melted props', 'Mask edit that area, or simplify the scene'),
        ('Landing page', 'Page headline does not repeat the image promise', 'Rewrite the page headline to match. ' + src('X-ADRIANO')),
    ],
    'QA checks for a generated static ad.',
)}
{figure('05-qa-checklist.webp')}
{extra_prompt('qa_images')}
{extra_prompt('fix_safe_zone')}
<h3>Compliance</h3>
{table(
    ('Rule', 'What it says', 'What to do in the ad'),
    [
        ('Meta AI labeling', 'Meta labels ad images created or edited with third-party AI tools with AI info, on the About this ad screen', 'Expect the AI info label on AI-made statics. ' + src('S-META-AI')),
        ('SynthID', 'All Nano Banana images carry a SynthID watermark', 'Keep provenance signals in the file. ' + src('S-GEMINI-IMG')),
        ('Reviews and claims', 'Proof lines must be real', 'Use only real reviews and approved claims, word for word'),
    ],
    'Disclosure rules for AI-made static ads.',
)}
{figure('05-compliance-check.webp')}
{extra_prompt('compliance_check')}
</section>'''

    limits = f'''<section><h2>Limitations</h2>
{table(
    ('Issue', 'What to do', 'Source'),
    [
        ('One flaw in a generated ad used to mean re-rolling the whole image', 'Use Nano Banana 3 edits, mask edits, or layer decomposition to change one element', src('X-MIKE-LAYERS') + ', ' + src('S-GEMINI-IMG')),
        ('GPT-Image-2.6 custom sizes must be multiples of 16', 'Generate 4:5 at 1024x1280 or 1440x1808 and resize to 1440x1800 on export', src('S-OAI-IMG')),
        ('Nano Banana 3 4:5 at 2K is 1817x2272, not Meta 1440x1800', 'Resize on export', src('S-GEMINI-IMG') + ', ' + src('S-META-FB-FEED')),
        ('Facebook Reels shows images small', 'Meta recommends no text on images for Facebook Reels. Use a version with minimal text there', src('S-META-FB-REELS')),
        ('Long-running or active ads are not proof of profit', 'Treat days running and version count as signals, then test your own set', catalog_link('meta-ad-library')),
        ('Reference libraries differ in access', 'The Artoo Swipe File asks for an email. ProvenHits full library opens a sign-in page. Adspy starts with a 3-day trial', catalog_link('the-artoo-swipe-file') + ', ' + catalog_link('provenhits') + ', ' + catalog_link('adspy')),
    ],
    'Limits that change how you run the chain.',
)}
</section>'''

    source_items = ''.join(
        f'<li>{ext(item["url"], item["label"])}</li>' for item in SOURCES
    )
    catalog_items = ''.join(
        f'<li>{catalog_link(slug)}</li>' for slug in LIBRARY_SLUGS
    )
    sources = f'''<section><h2>Sources</h2>
<p>Primary docs, platform rules, practitioner posts, and catalog listings used on this page.</p>
<ul>{source_items}</ul>
<ul>
<li><a href="/workflows/">AI content workflows</a></li>
<li><a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a></li>
<li><a href="/guides/ad-swipe-file/">Compare ad swipe files</a></li>
<li><a href="/guides/choose-ad-inspiration/">Choose ad inspiration</a></li>
<li><a href="/guides/facebook-ad-examples/">Facebook ad examples</a></li>
<li><a href="/libraries/ads/">Ads library</a></li>
{catalog_items}
</ul>
</section>'''

    fragment = job + models + chain + step1 + step2 + step3 + step4 + step5 + limits + sources
    guard(fragment)
    for cell in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', fragment, flags=re.S):
        text = re.sub(r'<[^>]+>', '', cell).strip()
        if not text or text in {'-', '—', '–', 'n/a', 'N/A', 'NA'}:
            raise SystemExit('static-meta-ad-workflow table has a blank or placeholder cell')
    return fragment


def sources_markdown():
    lines = ['## Sources', '']
    for item in SOURCES:
        lines.append(f'- {item["label"]}: {item["url"]}')
    lines += [
        '',
        '- AI content workflows: /workflows/',
        '- AI UGC ad workflow: /guides/ai-ugc-ad-workflow/',
        '- Compare ad swipe files: /guides/ad-swipe-file/',
        '- Choose ad inspiration: /guides/choose-ad-inspiration/',
        '- Facebook ad examples: /guides/facebook-ad-examples/',
        '- Ads library: /libraries/ads/',
        '',
    ]
    return '\n'.join(lines)


def howto_schema():
    steps = [
        ('Pull winning static references', 'Collect 10 to 15 static ads from catalog libraries and log hook, layout, offer, and proof.'),
        ('Extract the pattern and write concepts', 'Name the format of each reference, then write 4 concepts with image text and post copy.'),
        ('Generate the base ads in Nano Banana 3', 'Make a product sheet, a 4:5 master per concept, then 1:1 and 9:16 versions.'),
        ('Text, layers, variants, and copy', 'Set price, reviews, and logo in the editor. Write headlines, variants, and ad copy.'),
        ('Export, upload, QA, compliance', 'Export Meta sizes, assign placements in Ads Manager, then QA and expect the AI info label.'),
    ]
    step_ids = ('step-1', 'step-2', 'step-3', 'step-4', 'step-5')
    return {
        '@type': 'HowTo',
        'name': 'Static Meta ad workflow',
        'description': PAGE['answer'],
        'step': [
            {
                '@type': 'HowToStep',
                'position': index,
                'name': name,
                'text': text,
                'image': VISUALS['steps'][step_ids[index - 1]]['images'][0]['url'],
            }
            for index, (name, text) in enumerate(steps, 1)
        ],
    }


def figures_markdown(body, site):
    held = []

    def stash(match):
        held.append(match.group(0))
        return f'\n\n@@PLAYBOOKFIG{len(held) - 1}@@\n\n'

    stripped = re.sub(
        r'<figure class="page-figure playbook-figure"[\s\S]*?</figure>',
        stash,
        body,
    )
    markdown = _lp().html_to_markdown(stripped)

    def restore(match):
        block = held[int(match.group(1))]
        alt = re.search(r'\balt="([^"]*)"', block)
        src = re.search(r'<img\b[^>]*\bsrc="([^"]*)"', block)
        cap = re.search(r'<figcaption>([\s\S]*?)</figcaption>', block)
        url = html.unescape(src.group(1))
        if url.startswith('/'):
            url = site + url
        image_alt = html.unescape(alt.group(1)).replace('[', '\\[').replace(']', '\\]')
        parts = [f'![{image_alt}]({url})']
        if cap:
            parts.append(_lp().plain(cap.group(1)))
        return '\n\n'.join(parts)

    return re.sub(r'@@PLAYBOOKFIG(\d+)@@', restore, markdown)


def build(B):
    L = _lp()
    body = body_html()
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in LIBRARY_SLUGS]
    PAGE['json'] = {
        'prompts': PROMPTS,
        'sources': SOURCES,
        'defaultImageModel': 'gemini-nano-banana-3',
        'libraries': LIBRARY_SLUGS,
        'exportSizes': {
            'feed4x5': '1440x1800',
            'feed1x1': '2048x2048',
            'storiesReels9x16': '1440x2560',
        },
        'visuals': [
            {
                'stepId': sid,
                'heading': section['heading'],
                'images': [
                    {
                        **{key: image[key] for key in ('url', 'width', 'height', 'alt', 'caption', 'source')},
                        **({'callouts': image['callouts']} if image.get('callouts') else {}),
                    }
                    for image in section['images']
                ],
            }
            for sid, section in VISUALS['steps'].items()
        ],
        'imageGenerations': VISUALS['generations'],
    }
    md_parts = [
        figures_markdown(body, B.SITE),
        sources_markdown(),
    ]
    markdown = re.sub(r'\n{3,}', '\n\n', '\n\n'.join(md_parts)).strip() + '\n'
    for key, text in PROMPTS.items():
        if text.splitlines()[0] not in markdown:
            raise SystemExit(f'static-meta-ad-workflow markdown is missing prompt {key}')
        if text.splitlines()[0] not in body:
            raise SystemExit(f'static-meta-ad-workflow HTML is missing prompt {key}')
    return body, [
        L.item_list('Static ad libraries that start this playbook', entries),
        howto_schema(),
    ], markdown, ''


PAGE = {
    'path': PATH,
    'nav': 'Static Meta ad workflow',
    'quick_heading': 'Reference libraries',
    'quick_answer': 'Start with these catalog libraries. Open a card for that listing.',
    'related_heading': 'Related guides',
    'title': 'Static Meta ad workflow',
    'h1': 'Static Meta ad workflow: from reference library to finished ads',
    'meta': 'Make a launch-ready Meta static ad set from catalog references and Nano Banana 3, then export 4:5, 1:1, and 9:16 files for feed, Stories, and Reels.',
    'answer': 'This playbook makes a launch-ready Meta static ad set from catalog references and Nano Banana 3. Export 4:5, 1:1, and 9:16 files, then upload them in Ads Manager.',
    'updated': '2026-12-31',
    'related': [
        ('/workflows/', 'AI content workflows'),
        ('/guides/ai-ugc-ad-workflow/', 'AI UGC ad workflow'),
        ('/guides/ai-video-product-ad-workflow/', 'AI video product ad workflow'),
        ('/guides/ai-lifecycle-email-workflow/', 'Lifecycle email workflow'),
        ('/guides/ai-landing-page-workflow/', 'AI landing page workflow'),
        ('/guides/ad-swipe-file/', 'Compare ad swipe files'),
        ('/guides/choose-ad-inspiration/', 'Choose ad inspiration'),
        ('/guides/facebook-ad-examples/', 'Facebook ad examples'),
        ('/libraries/ads/', 'Ads library'),
    ],
    'build': build,
    'deck': 'From catalog static ads to a finished 4:5, 1:1, and 9:16 set, with copy-paste prompts.',
    'json': True,
}
