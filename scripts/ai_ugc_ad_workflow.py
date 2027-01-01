"""Playbook: AI UGC ad workflow from catalog references to a finished video.

Catalog rows come from data/resources.json. Generation tools are named as
workflow steps, not catalog listings. Specs and prices cite the linked sources.
"""
from pathlib import Path
import html
import json
import re

PATH = '/guides/ai-ugc-ad-workflow/'
LIBRARY_SLUGS = [
    'tiktok-creative-center-top-ads',
    'ugc-formats',
    'meta-ad-library',
    'billo-creative-insider',
    'hookest',
]
OPTIONAL_SLUGS = ['monroe', 'darkugc', 'foreplay']
ROOT = Path(__file__).resolve().parents[1]

SOURCES = [
    {'id': 'S-BP-MODELS', 'label': 'BytePlus ModelArk model list', 'url': 'https://docs.byteplus.com/docs/en/modelark/model-list.md'},
    {'id': 'S-BP-TUT', 'label': 'BytePlus Seedance 2.6 and 2.5 tutorial', 'url': 'https://ai.byteplus.com/ark/region:ap-southeast-1/docs/seedance-2-5-and-2-6'},
    {'id': 'S-BP-PRICE', 'label': 'BytePlus ModelArk pricing', 'url': 'https://docs.byteplus.com/en/docs/modelark/model-pricing'},
    {'id': 'S-BP-PORTRAIT', 'label': 'BytePlus portrait video guide', 'url': 'https://docs.byteplus.com/en/docs/modelark/seedance-portrait-asset-guide'},
    {'id': 'S-GEMINI-IMG', 'label': 'Gemini API image generation', 'url': 'https://ai.google.dev/gemini-api/docs/image-generation'},
    {'id': 'S-NB3-CLOUD', 'label': 'Google Cloud Gemini Nano Banana 3', 'url': 'https://docs.cloud.google.com/gemini/platform/models/gemini/nano-banana-3'},
    {'id': 'S-GEMINI-PRICE', 'label': 'Gemini API pricing', 'url': 'https://ai.google.dev/gemini-api/docs/pricing'},
    {'id': 'S-GEMINI-VIDEO', 'label': 'Gemini API video generation', 'url': 'https://ai.google.dev/gemini-api/docs/video'},
    {'id': 'S-OMNI', 'label': 'Gemini Omni 1.2 Flash', 'url': 'https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/omni-1-2-flash'},
    {'id': 'S-KLING', 'label': 'Kling 4.5 Preview', 'url': 'https://kling.ai/blog/kling45preview-is-now-live-subscribers-get-early-access'},
    {'id': 'S-HEYGEN', 'label': 'HeyGen Avatar 6', 'url': 'https://www.heygen.com/models/heygen-avatar-6'},
    {'id': 'S-GENJUTSU', 'label': 'Higgsfield Genjutsu', 'url': 'https://higgsfield.ai/blog/higgsfield-genjutsu'},
    {'id': 'S-ARCADS-26', 'label': 'Arcads Seedance 2.6 for video ads', 'url': 'https://www.arcads.ai/blog/seedance-2-6-for-video-ads'},
    {'id': 'S-FTC', 'label': '16 CFR 465.2', 'url': 'https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-465/section-465.2'},
    {'id': 'S-NY', 'label': 'NY GBL 396-b', 'url': 'https://www.nysenate.gov/legislation/laws/GBS/396-B'},
    {'id': 'S-TT-POLICY', 'label': 'TikTok ads policy, misleading and false content', 'url': 'https://ads.tiktok.com/help/article/tiktok-ads-policy-misleading-and-false-content'},
    {'id': 'S-META-AI', 'label': 'Meta AI-generated images in ads', 'url': 'https://www.meta.com/help/artificial-intelligence/355108217670024/'},
    {'id': 'X-MAXX', 'label': '@maxxmalist', 'url': 'https://x.com/maxxmalist/status/2132550506275107145'},
    {'id': 'X-KY', 'label': '@ky_scaling', 'url': 'https://x.com/ky_scaling/status/2120912816454439348'},
    {'id': 'X-LUFEI', 'label': '@lufei130 character sheet', 'url': 'https://x.com/lufei130/status/2133506936096084473'},
    {'id': 'X-LUFEI-2', 'label': '@lufei130 start frame', 'url': 'https://x.com/lufei130/status/2133506929133576477'},
    {'id': 'X-SUMMER', 'label': '@summertimeog', 'url': 'https://x.com/summertimeog/status/2135068274354524514'},
    {'id': 'X-SUMMER-JSON', 'label': '@summertimeog JSON reply', 'url': 'https://x.com/summertimeog/status/2135068360195067979'},
    {'id': 'X-YETI', 'label': '@yeticreates', 'url': 'https://x.com/yeticreates/status/2112213662748340297'},
    {'id': 'X-REWIND', 'label': '@rewind02', 'url': 'https://x.com/rewind02/status/2110774943294070795'},
    {'id': 'X-TOBY', 'label': '@Tobygrowth', 'url': 'https://x.com/Tobygrowth/status/2112979313339625814'},
    {'id': 'X-BOWTIED', 'label': '@BowTiedTikTok', 'url': 'https://x.com/BowTiedTikTok/status/2127860418609648015'},
    {'id': 'X-ANU', 'label': '@anufella', 'url': 'https://x.com/anufella/status/2108548533812933080'},
    {'id': 'X-LAD', 'label': '@ladprofit', 'url': 'https://x.com/ladprofit/status/2107587390642778194'},
    {'id': 'X-GIAN', 'label': '@gianlucasrgnt', 'url': 'https://x.com/gianlucasrgnt/status/2133710778276430068'},
    {'id': 'X-BEATAPI', 'label': '@beatapiHQ Seedance 2.6 ecommerce article', 'url': 'https://x.com/beatapiHQ/status/2134563250943766736'},
    {'id': 'X-FMSTUDIO', 'label': '@fmstudio_ai', 'url': 'https://x.com/fmstudio_ai/status/2135833073162039802'},
    {'id': 'X-EMILY', 'label': '@IamEmily2050', 'url': 'https://x.com/IamEmily2050/status/2133072675493019719'},
    {'id': 'X-DREAMINA', 'label': '@dreamina_ai', 'url': 'https://x.com/dreamina_ai/status/2133553770596553164'},
    {'id': 'X-GDM', 'label': '@GoogleDeepMind', 'url': 'https://x.com/GoogleDeepMind/status/2130347348953845824'},
    {'id': 'X-KREA', 'label': '@krea_ai', 'url': 'https://x.com/krea_ai/status/2135831565741822300'},
    {'id': 'X-VLABS', 'label': '@vlabs007 reply', 'url': 'https://x.com/vlabs007/status/2132867500484534592'},
]

PROMPTS = {
    'extract': '''Here are notes and transcripts from [N] UGC ads in the [category] niche.
For each ad, list:
1. Hook type and the exact spoken first line
2. Seconds until the product first appears
3. Shot list with rough timestamps: framing, camera move, hand action
4. Proof type: demo, story, or explanation
5. Close and CTA
Then give me the 3 hook structures that repeat across the set.
Describe patterns only. Do not reuse any creator's exact wording, name, or claims.''',
    'script': '''Write 5 variations of a 15-second UGC script for [product] targeting [audience], each with a different hook, make it sound like a voice note to a friend, not an advertisement, around 40 words, use only verified product claims''',
    'character': '''Vertical 9:16 photo collage, 3x3 grid, 9 candid portrait panels of the exact same [age]-year-old [description] person: [hair], [skin details such as subtle freckles, visible pores, slight under-eye texture], [simple everyday outfit].
Panels: (1) direct eye contact, (2) right profile, (3) left profile, (4) 3/4 left slight smile, (5) 3/4 right mid-sentence, (6) looking down with eyes up, (7) slight chin-up, (8) looking down naturally, (9) warm side gaze.
Shot on a phone front camera in soft window daylight against [real room background]. Raw, unretouched, no beauty filter, no studio gloss, no text, no watermark.''',
    'product': '''Create a reference sheet of the attached subject from multiple angles, preserve the exact appearance, proportions, colours and every identifying detail across all panels''',
    'start': '''Single vertical 9:16 raw candid phone front-camera photo of the exact same person from the reference sheet, in [room], holding the exact product from the product photo near chest height, label facing the lens and readable. Soft daylight from a window. Natural skin texture, slight handheld feel, no studio light, no text overlays.''',
    'main': '''FORMAT: Vertical 9:16 smartphone UGC video, fixed tripod at eye level, waist-up, 15 seconds, one continuous take, natural window daylight, no cuts, no text overlays.

IMAGE 1 = THE PRODUCT: [product name, size, container, colors, cap]. Front label reads "[exact label text]". Keep the exact shape, colors and left-to-right label text from Image 1 in every frame. The product never spins, tilts past 10 degrees, or turns away from the lens.

IMAGE 2 = THE CREATOR: face, skin tone, hair, hands and outfit from Image 2 only. Keep the same face in every frame.

IMAGE 3 = THE LOCATION: [room] with soft daylight from [side]. Background objects show soft shapes only, zero readable letters or numbers.

ACTION:
0.0s-3.0s [MEDIUM SHOT, STATIC]: Creator lifts the product toward the lens and says casually at 0.4s: "[hook, under 8 words]"
3.0s-7.0s [MEDIUM SHOT, STATIC]: Creator opens or uses the product with the other hand while the label stays square to the lens, and says: "[product fact]"
7.0s-12.0s [CLOSE-UP, STATIC]: Creator shows [texture or use] and says: "[second fact or feeling]"
12.0s-15.0s [MEDIUM SHOT, STATIC]: Creator holds the product still at chest height and says: "[soft close]"

SOUND: Close-mic voice, natural room tone, soft product sounds. No music.
NEGATIVES: No camera shake, no product rotation, no garbled letters, no extra fingers, no subtitles, no captions, no prices.''',
    'performance': '''@Image1 is the character
@Image2 is the exact product
@Video1 is a performance reference for natural body language, pacing, expressions and camera movement only

do not copy the person's face, voice or words

realistic 9:16 smartphone video, one continuous shot

the character speaks naturally to the camera and says exactly: [script]

no subtitles, no music, no cinematic effects''',
    'extend': '''Continue the 5 seconds before @Video1. Match the 9:16 framing, daylight, creator identity and outfit of @Video1.
-5.0s to -2.0s [CLOSE-UP, STATIC]: Creator [new opening action] and says at -4.5s: "[new hook]"
-2.0s to 0.0s [MEDIUM SHOT]: Creator moves into the exact starting pose of the first frame of @Video1, product label square to the lens.
SOUND: Same voice and room tone as @Video1. No music.''',
}

VISUALS = json.loads(
    (ROOT / 'data' / 'playbooks' / 'ai-ugc-ad-workflow-visuals.json').read_text()
)
FIGURES = {
    image['file']: image
    for section in VISUALS['steps'].values()
    for image in section['images']
}
EXTRA_PROMPTS = json.loads(
    (ROOT / 'data' / 'playbooks' / 'ai-ugc-ad-workflow-prompts.json').read_text()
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
    return _lp().external('ai-ugc-ad-workflow', url, label)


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
        raise SystemExit('ai-ugc-ad-workflow copy contains an em dash')
    banned = (
        'Documented from sources',
        'not yet run end-to-end',
        'nothing in this draft',
        'untested',
        'We did not',
        'not tested',
        'Last checked',
    )
    for phrase in banned:
        if phrase.lower() in fragment.lower():
            raise SystemExit(f'ai-ugc-ad-workflow copy contains banned hedge: {phrase}')


def body_html():
    L = _lp()
    job = f'''<section><h2>Job and output</h2>
<p>Make one finished DTC AI UGC video ad and its hook variants. Start from real UGC references in the catalog.</p>
<p>The example product in the templates is a 30 ml amber serum bottle. Swap in your own product facts and approved claims.</p>
{table(
    ('Deliverable', 'Spec', 'Why this spec'),
    [
        ('Main video', '9:16, 15 to 25 seconds, 1080p, creator talking to camera with the product in hand, native spoken audio', src('S-ARCADS-26')),
        ('Hook variants', '3 openings of about 5 seconds, prepended to the approved main take', src('S-BP-TUT') + ', ' + src('X-BEATAPI')),
        ('Static hooks', '3 still frames, 9:16 or 4:5, from approved frames or UGC-style stills', src('S-NB3-CLOUD')),
        ('Captions and offer text', 'Added in the editor. Price and CTA text warps in generation', src('X-BEATAPI')),
    ],
    'Deliverables for one AI UGC ad.',
)}
</section>'''

    models = f'''<section><h2>Model check</h2>
<p>Seedance 2.6 and Nano Banana 3 are the current versions for this chain.</p>
{table(
    ('Name people use', 'Current version', 'Model ID', 'Source'),
    [
        ('Seedance', 'Seedance 2.6 and Seedance 2.6 Flash. Unveiled ' + when('2026-12-16', 'Dec 16, 2026') + ' at Volcano Engine FORCE. Live on Dreamina from about ' + when('2026-12-18', 'Dec 18, 2026'), code('dreamina-seedance-2-6-261215') + ', ' + code('dreamina-seedance-2-6-flash-261215'), src('S-BP-MODELS') + ', ' + src('X-EMILY') + ', ' + src('X-DREAMINA')),
        ('Seedance 2.5', 'Still listed and supported, 4 to 30s, 480p to 4K', code('dreamina-seedance-2-5-260628'), src('S-BP-MODELS')),
        ('Nano Banana', 'Nano Banana 3, announced by Google DeepMind ' + when('2026-12-08', 'Dec 8, 2026'), code('gemini-nano-banana-3'), src('S-GEMINI-IMG') + ', ' + src('X-GDM')),
        ('Older Nano Banana', 'Nano Banana 2.1, Nano Banana 2, Nano Banana Pro, Nano Banana (legacy) still listed', code('gemini-nano-banana-2.1') + ', ' + code('gemini-3.1-flash-image') + ', ' + code('gemini-3-pro-image') + ', ' + code('gemini-2.5-flash-image'), src('S-GEMINI-IMG')),
        ('Google video', 'Gemini Omni Flash 1.2 (GA ' + when('2026-11-05', 'Nov 5, 2026') + '). Veo 3.1 Preview in the Gemini API shut down ' + when('2026-10-22', 'Oct 22, 2026'), code('gemini-omni-1.2-flash'), src('S-GEMINI-VIDEO') + ', ' + src('S-OMNI')),
        ('HeyGen', 'HeyGen Avatar 6', code('heygen-avatar-6'), src('S-HEYGEN')),
    ],
    'Current model names, versions, and IDs.',
)}
<h3>Other current video models</h3>
<ul>
<li>Kling 4.5 Preview, {when('2026-12-14', 'Dec 14, 2026')}. {src('S-KLING')}.</li>
<li>Higgsfield Genjutsu, Motion Transfer and Object Swap. {src('S-GENJUTSU')}.</li>
</ul>
<h3>Specs for this playbook</h3>
{table(
    ('Spec', 'Seedance 2.6', 'Seedance 2.6 Flash'),
    [
        ('Length', '4 to 30s', '4 to 30s'),
        ('Resolution', '720p, 1080p, 4K', '480p, 720p, 1080p'),
        ('Aspect ratios', '21:9, 16:9, 4:3, 1:1, 3:4, 9:16, adaptive', 'same'),
        ('References', 'up to 30 images, 10 videos, 10 audio clips', 'up to 10 images, 5 videos, 5 audio clips'),
        ('Audio', 'generate_audio option; 11 languages', 'same'),
        ('Modes', 'text, first frame, first and last frame, reference, edit, extend', 'same'),
        ('Frame rate', '24 fps', '24 fps'),
        ('Price (API list)', '16:9, 5s, no video input: 720p $1.264, 1080p $3.110, 4K $5.054 per video', '16:9, 5s: 480p $0.250, 720p $0.508, 1080p $1.021 per video (list, before 20% limited offer)'),
    ],
    'Seedance 2.6 and Seedance 2.6 Flash specs.',
)}
<p>Nano Banana 3 image specs: 1K, 2K, 4K, 8K; aspect ratios 1:8 to 8:1 and custom pixel sizes; up to 14 reference images; generate, edit, mask edit, and layers. API list price: $0.0336 per 1K image, $0.0504 per 2K, $0.113 per 4K. Sources: {src('S-NB3-CLOUD')}, {src('S-GEMINI-IMG')}, {src('S-GEMINI-PRICE')}.</p>
{figure('00-model-docs.webp')}
{extra_prompt('plan_settings')}
<p>Sources: {src('S-BP-MODELS')}, {src('S-BP-TUT')}, {src('S-BP-PRICE')}, {src('S-NB3-CLOUD')}, {src('S-GEMINI-IMG')}, {src('S-GEMINI-PRICE')}.</p>
<p>BytePlus prices are token based. The per-video figures are BytePlus examples at 16:9 and 5 seconds. A 9:16 clip has the same pixel count as 16:9 at the same resolution tier.</p>
<p>Flash 20% off runs {when('2026-12-22', 'Dec 22, 2026')} to {when('2027-01-14', 'Jan 14, 2027')} for individual users, and to {when('2027-01-31', 'Jan 31, 2027')} for enterprise (UTC+8). Source: {src('S-BP-PRICE')}.</p>
<p>BytePlus lists 480p for Seedance 2.6 Flash. {src('S-ARCADS-26')} says Flash has no 480p tier.</p>
<p>Use the resolution tiers your platform exposes.</p>
</section>'''

    chain_rows = [
        ('1', catalog_link('tiktok-creative-center-top-ads'), 'Find short-form hooks and pacing by market and style', '<a href="/resources/tiktok-creative-center-top-ads/">Catalog listing</a>'),
        ('1', catalog_link('ugc-formats'), 'Search TikTok and Instagram brand posts by hook, style, brand. View counts and transcripts', '<a href="/resources/ugc-formats/">Catalog listing</a>'),
        ('1', catalog_link('meta-ad-library'), 'Check which competitor ads are running now', '<a href="/resources/meta-ad-library/">Catalog listing</a>'),
        ('1', catalog_link('billo-creative-insider'), 'Creator-ad hooks and demo ideas', '<a href="/resources/billo-creative-insider/">Catalog listing</a>'),
        ('1', catalog_link('hookest'), 'Hook references and patterns', '<a href="/resources/hookest/">Catalog listing</a>'),
        ('1', catalog_link('monroe') + ', ' + catalog_link('darkugc') + ', ' + catalog_link('foreplay'), 'More creator references and saving boards', '<a href="/libraries/ugc/">UGC library</a>'),
        ('2', 'A multimodal chat model (ChatGPT or Claude)', 'Turn the reference into a beat sheet and scripts', src('X-MAXX')),
        ('3', 'Nano Banana 3', 'Character sheet, product sheet, start frame, static hooks', src('S-GEMINI-PRICE')),
        ('3', 'Seedream 5.0 lite, pro, or flash', 'Character image that BytePlus trusts as a Seedance face input', src('S-BP-PORTRAIT')),
        ('4', 'Seedance 2.6 Flash', 'Draft hooks and takes', src('S-BP-PRICE')),
        ('4', 'Seedance 2.6', 'Final render, edit, extend', src('S-BP-PRICE')),
        ('4', 'Gemini Omni Flash 1.2, Kling 4.5 Preview, HeyGen Avatar 6', 'Alternatives for talking clips', src('S-OMNI') + ', ' + src('S-KLING') + ', ' + src('S-HEYGEN')),
        ('5', 'CapCut, Premiere, or a similar editor', 'Captions, price, CTA, cuts', src('X-BEATAPI')),
        ('5', 'Platform AI labels', 'TikTok AIGC label, Meta AI info', src('S-TT-POLICY') + ', ' + src('S-META-AI')),
    ]
    chain = f'''<section><h2>Full chain</h2>
<p>Catalog listings stay reference libraries. Generation tools are named as workflow steps.</p>
{figure('00-full-chain.webp')}
{table(('Step', 'Library, tool, or model', 'Role', 'Source'), chain_rows, 'Five-step chain from references to a finished ad.')}
</section>'''

    step1 = f'''<section><h2>Step 1: Pull winning references</h2>
<p>Collect 5 to 10 UGC ads in your niche. Note the hook, format, and product reveal. {src('X-MAXX')} describes the same research step: find 5 to 10 winning ads, then break down hooks, visual formats, and how they introduce the product.</p>
{extra_prompt('search_terms')}
<ol>
<li>Open {catalog_link('tiktok-creative-center-top-ads')}. Filter to your market and category. Watch the opening, transitions, product demo, and close separately.</li>
</ol>
{figure('01-tiktok-top-ads.webp')}
<ol start="2">
<li>Open {catalog_link('ugc-formats')}. Filter by hook, style, or a nearby brand. Open each post transcript to read the spoken hook word for word. Bookmarks and MCP need a free account.</li>
</ol>
{figure('01-ugc-formats.webp')}
<ol start="3">
<li>Open {catalog_link('meta-ad-library')} for 2 or 3 competitor brands. Look for ads that have run a long time. Active status does not prove profit.</li>
</ol>
{figure('01-meta-ad-library.webp')}
<ol start="4">
<li>Use {catalog_link('billo-creative-insider')} and {catalog_link('hookest')} to name the hook type and demo style.</li>
{figure('01-billo-creative-insider.webp')}
{figure('01-hookest.webp')}
</ol>
{table(
    ('Field', 'What to write'),
    [
        ('Source link', 'URL of the ad or post'),
        ('Days running or views', 'As shown by the library'),
        ('Hook, first 3 seconds', 'Spoken line and what is on screen'),
        ('Format', 'Selfie talking, mirror, unboxing, demo, street interview'),
        ('Product reveal', 'Second the product first appears'),
        ('Camera', 'Handheld selfie, tripod, walking'),
        ('Close', 'What the last 2 seconds show'),
    ],
    'Fields to log for each UGC reference.',
)}
{figure('01-reference-log.webp')}
{extra_prompt('log_references')}
<p>Keep structure only. The creator footage, voice, likeness, and claims stay with the creator. The <a href="/guides/ugc-reference-to-brief/">UGC reference guide</a> says the same.</p>
</section>'''

    step2 = f'''<section><h2>Step 2: Beat sheet and script</h2>
<p>Upload or paste your notes and the transcript into a multimodal chat model. Ask for structure.</p>
<h3>Extraction prompt</h3>
{pre('extract')}
{copy_btn('extract')}
{figure('02-extraction-to-scripts.webp')}
{extra_prompt('pattern_summary')}
<h3>Script prompt</h3>
<p>Quoted from {src('X-MAXX')}.</p>
{pre('script')}
{copy_btn('script')}
<h3>Beat sheet</h3>
<p>Target for a 15-second take, using the timestamp pattern from {src('X-BEATAPI')}.</p>
{table(
    ('Beat', 'Time', 'Shot', 'Action', 'Spoken line'),
    [
        ('1', '0.0 to 3.0s', 'Medium, static', 'Holds product at chest height, label to lens', 'Hook, under 8 words'),
        ('2', '3.0 to 7.0s', 'Medium, static', 'Opens or uses the product, label stays square', 'One product fact'),
        ('3', '7.0 to 12.0s', 'Medium or close', 'Shows texture or result on hand', 'One more fact or feeling'),
        ('4', '12.0 to 15.0s', 'Medium, static', 'Looks to lens, product held still', 'Soft close, no price'),
    ],
    'Fifteen-second beat sheet for a talking UGC take.',
)}
{figure('02-beat-sheet-storyboard.webp')}
{extra_prompt('fill_beat_sheet')}
<ul>
<li>One camera move per shot at most. Static tripod holds labels best. Source: {src('X-BEATAPI')}.</li>
<li>Timestamps do not overlap and add up to the clip length.</li>
<li>Keep hooks under 8 spoken words.</li>
</ul>
{extra_prompt('claim_check')}
</section>'''

    step3 = f'''<section><h2>Step 3: Character, product, and start frame</h2>
<p>Default character and keyframe step: Nano Banana 3. API settings: model {code('gemini-nano-banana-3')}, response_format type image, aspect_ratio 9:16, image_size 2K. Up to 14 reference images per call. Sources: {src('S-GEMINI-IMG')}, {src('S-NB3-CLOUD')}.</p>
<p>In the Gemini app or Flow, pick the same ratio and size in the UI.</p>
<p>Build the character first, then the same character with the product. {src('X-KY')} uses that order: natural lighting, vertical, iPhone-style framing, then the product in hand, then animate with speech.</p>
{extra_prompt('character_brief')}
<h3>Character sheet</h3>
<p>Template from {src('X-LUFEI')} 3x3 sheet prompt and {src('X-MAXX')} advice to ask for imperfections.</p>
{pre('character')}
{copy_btn('character')}
{figure('03-character-sheet.webp')}
{extra_prompt('character_check')}
<p>{src('X-LUFEI')} says never use gray studio backdrops, and to lock face and hands on the start frame before animating. Some shared character-sheet prompts use studio backdrops and editorial lighting, for example {src('X-SUMMER')} JSON sheet ({src('X-SUMMER-JSON')}). For UGC, the room background fits the phone-video look.</p>
<p>{src('X-YETI')} says image models make creators look like a perfect render, and casts avatars by generating a 4-second 9:16 clip in Seedance 2.5, then saving the best frame. Run that A/B if the Nano Banana face looks too polished.</p>
<h3>Product sheet</h3>
<p>Attach your real product photos. Prompt quoted from {src('X-MAXX')}.</p>
{pre('product')}
{copy_btn('product')}
{figure('03-product-sheet.webp')}
<p>Start from a real product photo. Lay the real label back on in the editor if it warps. Source: {src('X-TOBY')}.</p>
{extra_prompt('product_label_fix')}
<h3>Start frame</h3>
<p>Attach the character sheet and the product photo. Template adapted from {src('X-LUFEI-2')}.</p>
{pre('start')}
{copy_btn('start')}
{figure('03-start-frame-inputs.webp')}
<p>Check before animating: same face as the sheet, correct label text, five fingers per hand, product shape matches the real item. A weak first frame drags the video down. Source: {src('X-BOWTIED')}.</p>
{figure('03-start-frame-check.webp')}
{extra_prompt('start_frame_check')}
<h3>Static hooks</h3>
<p>Make 3 stills from the same references, one per hook angle. Add the hook text in the editor or with Nano Banana 3 text rendering. Keep claims to approved product facts.</p>
{figure('03-static-hooks.webp')}
{extra_prompt('static_hooks')}
<h3>BytePlus face-upload constraint</h3>
<p>BytePlus does not support direct uploads of reference images or videos that contain real human faces for Seedance 2.6, 2.5, and 2.0. Source: {src('S-BP-PORTRAIT')}.</p>
<p>Allowed routes on ModelArk:</p>
<ul>
<li>Preset digital characters from the platform library, passed as {code('asset://')} IDs.</li>
<li>Trusted model outputs: face images from Seedream 5.0 lite, pro, or flash text-to-image, or face videos and last frames from Seedance, made under the same ModelArk account in the past 30 days. Only original outputs count. Edited or forwarded files can lose trust.</li>
<li>Authorized real-person assets, after the person verifies and authorizes.</li>
</ul>
<p>Nano Banana 3 is not on the BytePlus trusted list. A Nano Banana 3 face frame can be blocked on the BytePlus API.</p>
<p>Two routes keep Nano Banana 3 as the default character step, or swap when you call BytePlus directly:</p>
<ul>
<li>Consumer apps: run Nano Banana 3 in Dreamina, CapCut, Arcads, or Higgsfield. Those apps host both models. The <a href="/guides/higgsfield-mcp/">Higgsfield MCP guide</a> covers setup, credits, and an ad workflow.</li>
<li>BytePlus API: make the character sheet and start frame in Seedream 5.0 on ModelArk, then send them to Seedance 2.6.</li>
</ul>
{figure('03-face-upload-routes.webp')}
{extra_prompt('face_route')}
</section>'''

    step4 = f'''<section><h2>Step 4: Animate with Seedance 2.6</h2>
<h3>Reference roles</h3>
{table(
    ('Slot', 'Content', 'Instruction'),
    [
        ('Image 1', 'Product photo or product sheet', 'Lock shape, label text verbatim, no spinning'),
        ('Image 2', 'Character sheet or start frame', 'Identity only. Drop the reference lighting if it clashes'),
        ('Image 3', 'Room or location', 'Light source. No readable background text'),
        ('Video 1 (optional)', 'A reference UGC clip you have rights to use, or your own recording', 'Performance, pacing, and camera only. Do not copy the person'),
    ],
    'Seedance reference slots for a talking product take.',
)}
<p>Roles and wording follow {src('X-BEATAPI')} and {src('X-MAXX')}. BytePlus prompt syntax refers to assets as Image 1, @Image1, or @Video1 by order within each type. Sources: {src('S-BP-PORTRAIT')}, {src('S-BP-TUT')}.</p>
{figure('04-reference-roles.webp')}
{extra_prompt('reference_roles')}
<h3>Draft settings</h3>
<ul>
<li>Model: {code('dreamina-seedance-2-6-flash-261215')} for drafts at 480p or 720p, then {code('dreamina-seedance-2-6-261215')} for the final at 1080p.</li>
<li>ratio 9:16, duration 15, generate_audio true, omni_reference_task_type reference.</li>
<li>Draft cheap, render winners. Sources: {src('X-MAXX')}, {src('X-FMSTUDIO')}, {src('S-ARCADS-26')}.</li>
</ul>
{figure('04-draft-settings.webp')}
{extra_prompt('draft_plan')}
<h3>Main take prompt</h3>
<p>Template from the {src('X-MAXX')} base prompt and the {src('X-BEATAPI')} 3-reference prompt.</p>
{pre('main')}
{copy_btn('main')}
{figure('04-main-take-timeline.webp')}
{extra_prompt('filled_main_take')}
<h3>Performance reference prompt</h3>
<p>Quoted from {src('X-MAXX')}. Use it when you add a performance reference video.</p>
{pre('performance')}
{copy_btn('performance')}
<p>If you pass a motion reference such as a previs render, say it is for motion only: use the reference for camera and movement, not the look. Source: {src('X-REWIND')}.</p>
<h3>Hook variants with extend</h3>
<p>Once one take passes QA, keep it and add new openings. Extension needs a reference video, ratio adaptive, and a prompt that says extend forward or backward, continue, or continue the story. Source: {src('S-BP-TUT')}.</p>
<p>Template adapted from the prequel example in {src('X-BEATAPI')}.</p>
{pre('extend')}
{copy_btn('extend')}
{figure('04-hook-variants-extend.webp')}
<p>To change the room or the spoken hook inside an approved take, use edit mode: reference video, ratio adaptive, duration -1, and an edit word such as replace or change. Source: {src('S-BP-TUT')}. Name the label text again so the edit does not change the product. Source: {src('X-BEATAPI')}.</p>
{extra_prompt('edit_take')}
<h3>Voice and lip sync</h3>
<p>Seedance 2.6 generates audio with the video when generate_audio is true, and supports 11 languages including English and Spanish. Source: {src('S-BP-TUT')}.</p>
<p>Put the exact spoken line in quotes with a time mark. Source: {src('X-BEATAPI')}.</p>
<p>If you use a separate voice tool, check lip sync on playback. {src('X-KY')} calls lip sync the part everyone skips.</p>
{extra_prompt('voice_lines')}
</section>'''

    step5 = f'''<section><h2>Step 5: Assemble, caption, QA, compliance</h2>
<h3>Assembly</h3>
<ol>
<li>Cut the chosen hook onto the main take, or use the extended clip.</li>
<li>Add captions, price, and CTA as editor text layers. Source: {src('X-BEATAPI')}.</li>
<li>Keep slight handheld drift and one natural pause. Over-polished cuts give AI UGC away. Source: {src('X-VLABS')}.</li>
<li>Keep faces and the label inside the middle of the frame, above the bottom caption area and away from the right-side icons. Source: {src('X-BEATAPI')}.</li>
</ol>
{figure('05-assembly-timeline.webp')}
{figure('05-caption-safe-zone.webp')}
{extra_prompt('captions_cta')}
<h3>Frame-by-frame QA</h3>
{table(
    ('Check', 'Fail sign', 'Fix'),
    [
        ('Face', 'Face changes between beats or from the sheet', 'Re-attach the character sheet. Shorten the take'),
        ('Hands', 'Extra fingers, warped knuckles on the cap', 'Split hand roles: one hand holds the base, the other opens the cap. ' + src('X-BEATAPI')),
        ('Label', 'Garbled, flipped, or blurred text', 'Static camera, product upright at chest height, never-spins line. ' + src('X-BEATAPI')),
        ('Background text', 'Gibberish on shelves or posters', 'soft shapes only, zero readable letters. ' + src('X-BEATAPI')),
        ('Lighting', 'Creator looks pasted on', 'Relight creator with the location light. ' + src('X-BEATAPI')),
        ('Speech', 'Words differ from script, lips off', 'Shorter lines. Regenerate that take'),
        ('Cuts', 'Cut lands mid-sentence', 'Non-overlapping timestamps. ' + src('X-BEATAPI')),
    ],
    'QA checks for a generated UGC take.',
)}
{figure('05-qa-checklist.webp')}
{extra_prompt('qa_review')}
<h3>Compliance</h3>
{table(
    ('Rule', 'What it says', 'What to do in the ad'),
    [
        ('FTC 16 CFR 465.2', 'Unlawful to create or disseminate a testimonial that misrepresents that the testimonialist exists or used the product', 'Do not script the AI creator as a real customer giving a personal result. Use demo, explanation, or brand voice lines, and only approved claims. ' + src('S-FTC')),
        ('NY GBL 396-b(3)', 'Ads in New York must conspicuously disclose a synthetic performer, where the advertiser has actual knowledge. $1,000 first violation, $5,000 each later one', 'Add a clear AI-generated creator disclosure for NY placements. ' + src('S-NY')),
        ('TikTok ads policy', 'Significantly edited or AI-generated ad content is allowed if the AIGC label is applied or a clear disclaimer, caption, watermark, or sticker is added', 'Turn on the AIGC label or add a disclaimer. ' + src('S-TT-POLICY')),
        ('Meta ads', 'Meta labels ad images created or edited with third-party AI tools with AI info, on the About this ad screen and sometimes next to Sponsored', 'Expect a label. Do not try to remove provenance signals. ' + src('S-META-AI')),
    ],
    'Ad disclosure rules for AI UGC.',
)}
<p>Google says all Nano Banana images carry a SynthID watermark. Source: {src('S-GEMINI-IMG')}.</p>
<p>{src('X-ANU')} says their AI UGC videos made from Nano Banana start frames were tagged by TikTok as May contain AI generated media. Treat platform labeling as expected.</p>
{figure('05-compliance-disclosure.webp')}
{extra_prompt('compliance_check')}
</section>'''

    limits = f'''<section><h2>Limitations</h2>
{table(
    ('Issue', 'What to do', 'Source'),
    [
        ('Nano Banana 3 face frames can be blocked as Seedance inputs on BytePlus', 'Run Nano Banana 3 in Dreamina, CapCut, Arcads, or Higgsfield, or swap to Seedream 5.0 when calling the BytePlus API', src('S-BP-PORTRAIT')),
        ('Product label warps with walking selfies, wrist twists, and hands covering the label', 'Static camera, product upright, label square to the lens', src('X-BEATAPI')),
        ('Image models can make faces look too polished', 'Ask for pores and room light, or cast from a short Seedance clip and save the best frame', src('X-YETI') + ', ' + src('X-LAD')),
        ('Seedance costs more per second than newer rivals. One 15s gym test on Seedance 2.5 reported morphing', 'Draft on Flash, then promote only the takes that pass QA', src('X-GIAN')),
        ('Price per approved clip is higher than price per second once retakes count', 'Budget retakes into the cost of one approved ad', src('X-MAXX')),
        ('480p availability differs by platform', 'BytePlus lists 480p for Flash. Arcads says Flash has no 480p', src('S-BP-MODELS') + ', ' + src('S-ARCADS-26')),
        ('Reference counts differ by source', 'BytePlus lists 30 images for Seedance 2.6. Use that figure', src('S-BP-MODELS')),
    ],
    'Limits that change how you run the chain.',
)}
</section>'''

    source_items = ''.join(
        f'<li>{ext(item["url"], item["label"])}</li>' for item in SOURCES
    )
    catalog_items = ''.join(
        f'<li>{catalog_link(slug)}</li>' for slug in LIBRARY_SLUGS + OPTIONAL_SLUGS
    )
    sources = f'''<section><h2>Sources</h2>
<p>Primary docs, platform rules, practitioner posts, and catalog listings used on this page.</p>
<ul>{source_items}</ul>
<ul>
<li><a href="/guides/ugc-reference-to-brief/">UGC reference to brief</a></li>
<li><a href="/packs/dtc-ugc-ad-stack/">DTC UGC ad stack</a></li>
<li><a href="/libraries/ugc/">UGC library</a></li>
{catalog_items}
</ul>
</section>'''

    fragment = job + models + chain + step1 + step2 + step3 + step4 + step5 + limits + sources
    guard(fragment)
    for cell in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', fragment, flags=re.S):
        text = re.sub(r'<[^>]+>', '', cell).strip()
        if not text or text in {'-', '—', '–', 'n/a', 'N/A', 'NA'}:
            raise SystemExit('ai-ugc-ad-workflow table has a blank or placeholder cell')
    return fragment


def sources_markdown():
    lines = ['## Sources', '']
    for item in SOURCES:
        lines.append(f'- {item["label"]}: {item["url"]}')
    lines += [
        '',
        '- UGC reference to brief: /guides/ugc-reference-to-brief/',
        '- DTC UGC ad stack: /packs/dtc-ugc-ad-stack/',
        '- UGC library: /libraries/ugc/',
        '',
    ]
    return '\n'.join(lines)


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
        'defaultCharacterModel': 'gemini-nano-banana-3',
        'bytePlusFaceRule': 'Direct uploads of reference images or videos containing real human faces are not supported for Seedance 2.6. Use Seedream 5.0 on ModelArk, or run Nano Banana 3 in Dreamina, CapCut, Arcads, or Higgsfield.',
        'libraries': LIBRARY_SLUGS,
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
            raise SystemExit(f'ai-ugc-ad-workflow markdown is missing prompt {key}')
        if text.splitlines()[0] not in body:
            raise SystemExit(f'ai-ugc-ad-workflow HTML is missing prompt {key}')
    return body, [L.item_list('UGC libraries that start this playbook', entries)], markdown, ''


PAGE = {
    'path': PATH,
    'nav': 'AI UGC ad workflow',
    'quick_heading': 'Reference libraries',
    'quick_answer': 'Start with these catalog libraries. Open a card for that listing.',
    'related_heading': 'Related guides',
    'title': 'AI UGC ad workflow',
    'h1': 'AI UGC ad workflow: from reference library to finished video',
    'meta': 'Make a DTC AI UGC ad from catalog references, Nano Banana 3 frames, and Seedance 2.6, then add captions in the editor.',
    'answer': 'This playbook makes one DTC AI UGC video from catalog references, Nano Banana 3 frames, and Seedance 2.6. Captions, price, and CTA go on in the editor.',
    'updated': '2026-12-31',
    'related': [
        ('/workflows/', 'AI content workflows'),
        ('/guides/static-meta-ad-workflow/', 'Static Meta ad workflow'),
        ('/guides/ai-video-product-ad-workflow/', 'AI video product ad workflow'),
        ('/guides/ai-lifecycle-email-workflow/', 'Lifecycle email workflow'),
        ('/guides/ai-landing-page-workflow/', 'AI landing page workflow'),
        ('/guides/ugc-reference-to-brief/', 'Turn UGC examples into an original brief'),
        ('/guides/creative-brief-template/', 'Creative brief template for ads'),
        ('/packs/dtc-ugc-ad-stack/', 'DTC UGC ad stack'),
        ('/libraries/ugc/', 'UGC library'),
        ('/guides/ad-swipe-file/', 'Compare ad swipe files'),
    ],
    'build': build,
    'deck': 'From catalog UGC references to a finished 9:16 video, with copy-paste prompts.',
    'json': True,
}
