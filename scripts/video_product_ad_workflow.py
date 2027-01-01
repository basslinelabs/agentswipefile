"""Playbook: AI video product ad workflow from catalog references to a finished export.

Catalog rows come from data/resources.json. Generation, voice, and editing tools
are named as workflow steps, not catalog listings.
"""
from pathlib import Path
import re

PATH = '/guides/ai-video-product-ad-workflow/'
LIBRARY_SLUGS = [
    'tiktok-creative-center-top-ads',
    'tiktok-commercial-content-library',
    'meta-ad-library',
    'adsee-ai',
    'launch-videos-gallery',
    'what-ships',
    'sprites-ads-library',
    'motion-creative-strategy-library',
    'provenhits',
    'trendtrack',
    'gethookd',
    'foreplay',
    'swipekit',
    'adspy',
    '60fps-design',
    'backgrounds-supply-freebies',
]
ROOT = Path(__file__).resolve().parents[1]

SOURCES = [
    {'id': 'S-GEMINI-IMG', 'label': 'Gemini API image generation', 'url': 'https://ai.google.dev/gemini-api/docs/image-generation'},
    {'id': 'S-GEMINI-PRICE', 'label': 'Gemini API pricing', 'url': 'https://ai.google.dev/gemini-api/docs/pricing'},
    {'id': 'S-GEMINI-VIDEO', 'label': 'Gemini API video generation', 'url': 'https://ai.google.dev/gemini-api/docs/video'},
    {'id': 'S-OMNI', 'label': 'Gemini Omni Flash', 'url': 'https://ai.google.dev/gemini-api/docs/omni'},
    {'id': 'S-BP-MODELS', 'label': 'BytePlus ModelArk model list', 'url': 'https://docs.byteplus.com/en/docs/ModelArk/model-list'},
    {'id': 'S-BP-TUT', 'label': 'BytePlus Seedance 2.6 tutorial', 'url': 'https://docs.byteplus.com/en/docs/ModelArk/seedance-2-5-and-2-6'},
    {'id': 'S-BP-PRICE', 'label': 'BytePlus ModelArk pricing', 'url': 'https://docs.byteplus.com/en/docs/ModelArk/pricing'},
    {'id': 'S-RUNWAY-MODELS', 'label': 'Runway Dev available models', 'url': 'https://docs.dev.runwayml.com/guides/models/'},
    {'id': 'S-OAI-SORA', 'label': 'OpenAI video generation shutdown notice', 'url': 'https://developers.openai.com/api/docs/guides/video-generation'},
    {'id': 'S-ELEVEN-MODELS', 'label': 'ElevenLabs models', 'url': 'https://elevenlabs.io/docs/overview/models'},
    {'id': 'S-ELEVEN-LICENSE', 'label': 'ElevenLabs commercial use', 'url': 'https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform'},
    {'id': 'S-CAPCUT-CAPTIONS', 'label': 'CapCut automatic captions', 'url': 'https://www.capcut.com/resource/how-to-generate-automatic-captions-and-correct-recognition-errors'},
    {'id': 'S-META-FB-FEED-V', 'label': 'Meta Ads Guide, Facebook Feed video', 'url': 'https://www.facebook.com/business/ads-guide/update/video/facebook-feed'},
    {'id': 'S-META-IG-FEED-V', 'label': 'Meta Ads Guide, Instagram Feed video', 'url': 'https://www.facebook.com/business/ads-guide/update/video/instagram-feed'},
    {'id': 'S-META-IG-STORIES-V', 'label': 'Meta Ads Guide, Instagram Stories video', 'url': 'https://www.facebook.com/business/ads-guide/update/video/instagram-story'},
    {'id': 'S-META-IG-REELS-V', 'label': 'Meta Ads Guide, Instagram Reels video', 'url': 'https://www.facebook.com/business/ads-guide/update/video/instagram-reels'},
    {'id': 'S-META-FB-STORIES-V', 'label': 'Meta Ads Guide, Facebook Stories video', 'url': 'https://www.facebook.com/business/ads-guide/update/video/facebook-story'},
    {'id': 'S-META-FB-REELS-V', 'label': 'Meta Ads Guide, Facebook Reels video', 'url': 'https://www.facebook.com/business/ads-guide/update/video/facebook-facebook-reels'},
    {'id': 'S-META-AI', 'label': 'Meta AI-generated images in ads', 'url': 'https://www.meta.com/help/artificial-intelligence/355108217670024/'},
    {'id': 'S-TT-SPECS', 'label': 'TikTok Auction In-Feed Ads specs', 'url': 'https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads'},
    {'id': 'S-TT-CML', 'label': 'TikTok Commercial Music Library', 'url': 'https://ads.tiktok.com/help/article/commercial-music-library'},
    {'id': 'S-TT-POLICY', 'label': 'TikTok ads policy, misleading content', 'url': 'https://ads.tiktok.com/help/article/tiktok-ads-policy-misleading-and-false-content'},
    {'id': 'S-YT-SPECS', 'label': 'Google Ads video ad specs', 'url': 'https://support.google.com/google-ads/answer/13547298?hl=en'},
    {'id': 'S-YT-SHORTS', 'label': 'Google Ads YouTube Shorts specs', 'url': 'https://support.google.com/google-ads/answer/16041697?hl=en'},
    {'id': 'S-YT-AUDIO', 'label': 'YouTube Audio Library', 'url': 'https://support.google.com/youtube/answer/3376882?hl=en'},
    {'id': 'S-ANTH-MODELS', 'label': 'Claude models overview', 'url': 'https://docs.anthropic.com/en/docs/about-claude/models/overview'},
    {'id': 'X-EVEREST', 'label': '@everestchris6 on product shot prompts', 'url': 'https://x.com/everestchris6/status/2128663120336089536'},
    {'id': 'X-VIRTUAL', 'label': '@virtualAIads on opening wear-out', 'url': 'https://x.com/virtualAIads/status/2128752890739319016'},
    {'id': 'X-ECOM-AMIN', 'label': '@eCom_Amin on shot breakdowns', 'url': 'https://x.com/eCom_Amin/status/2133240698191204667'},
    {'id': 'X-CHASE', 'label': '@chasebfisher on reverse engineering ads', 'url': 'https://x.com/chasebfisher/status/2133938640292024647'},
    {'id': 'X-ANTONIO', 'label': '@AI_with_Antonio on draft clips', 'url': 'https://x.com/AI_with_Antonio/status/2132433890539405431'},
    {'id': 'X-MAXX', 'label': '@maxxmalist product sheet prompt', 'url': 'https://x.com/maxxmalist/status/2132550506275107145'},
]

PROMPTS = {
    'breakdown': '''You are a video ad strategist. Attached are reference video ads with no creator on screen, plus my reference log.

For each reference, break it down shot by shot in a table:
shot number | start-end seconds | framing (wide, medium, close, macro) | camera move | product action | on-screen text | audio | what this shot makes the viewer believe

Then write:
1. The structure all references share, as a sequence of shot jobs (for example: hook shot, texture macro, feature cut, hero shot, end card).
2. What each reference is missing that my product could show.
3. Three hook ideas for the first 2 to 3 seconds that use only the product, text, or motion.

Use only what is visible or audible in the references. Do not invent performance numbers.''',
    'concept': '''Write 3 product-first video ad concepts for [product name], a [product description]. No people, faces, or creators on screen. Hands may appear only if a demo needs them.

Product facts I can claim: [approved claims]
Offer: [offer]
Platforms: Meta Reels and Stories, TikTok, YouTube Shorts. Vertical 9:16, 15 to 25 seconds.

Concept 1: product motion. The product is the hero in a styled scene.
Concept 2: demo and feature cuts. 3 features, one per cut, shown close.
Concept 3: text-led kinetic. Animated type carries the message; the product anchors each line.

For each concept give:
- One-line idea
- 4 hook options for the first shot (visual plus on-screen text, 6 words or fewer)
- Shot list: shot number | seconds | framing | camera move (one per shot) | product action | on-screen text | sound
- End card: product, offer, CTA
- Voiceover lines, if any, timed to shots

On-screen text and voiceover use only the approved claims above.''',
    'sheet': '''Create a reference sheet of the attached subject from multiple angles, preserve the exact appearance, proportions, colours and every identifying detail across all panels''',
    'keyframe': '''Make a 9:16 vertical keyframe for shot [number] of a product video ad. No people, no faces, no hands.
Image 1 is the product sheet: use the exact product, same shape, cap, color, glass, and label text.
Image 2 is a reference frame for composition only: copy its framing and lighting mood, not its brand, product, or words.

Shot: [shot job, e.g. texture macro]
Scene: [surface, background, props, liquid or particles]
Lighting: [direction, softness, color]
Product: [position in frame], upright, label facing camera and readable.
Composition: keep the product and any planned text area inside the middle band of the frame, away from the top 14%, the bottom 35%, and 6% on each side.
Leave clean space [top / middle / bottom] for on-screen text added later.
Do not render any headline, caption, price, logo, or watermark. Product label text stays as in the product photo.
Photoreal product photography, sharp focus on the label.''',
    'endframe': '''Edit the attached keyframe into the end frame of the same shot.
Keep the same product, label, scene, surface, lighting, and colors.
Change only the framing: [e.g. pull back so the bottle sits centered in the lower half, with clean space above for text].
Do not add text, logos, or new objects.''',
    'shot': '''Animate the attached first frame as a [duration]-second vertical product shot. No people, no faces, no hands.

PRODUCT: the [product] from the first frame. Keep its exact shape, cap, color, and label text in every frame. The label stays readable and faces the camera. The product does not morph, melt, or change size.

CAMERA: one move only: [slow push in / slow pull back / slow slide left / slow orbit of about 30 degrees / static with a light sweep]. Smooth, constant speed, no shake.

ACTION: [what the product or scene does, e.g. a single drop falls from above and spreads across the glass surface].

LIGHTING AND MOOD: [lighting], [mood, e.g. clean, premium, calm].

SOUND: [soft product sounds, e.g. a light glass tap and a drop of liquid]. No music, no voice.

END: finish on a steady frame that could cut to the next shot.

NEGATIVES: no text, no captions, no subtitles, no logos other than the product label, no watermark, no extra objects, no cuts.''',
    'transition': '''Create a [duration]-second transition from the first frame to the last frame.
Keep the product identical in both frames: same shape, cap, color, and label text, label facing camera.
Camera: [slow pull back / slow push in] that lands exactly on the composition of the last frame.
Scene, lighting, and colors stay the same throughout. Smooth motion, no cuts.
No text, no captions, no logos other than the product label, no people.
Sound: [soft product sound]. No music.''',
    'demo': '''Animate the attached first frame as a [duration]-second close demo shot.
Action: [one action, e.g. the dropper lifts out of the bottle and one drop forms at the tip].
Show only this one action, from start to finish, clearly visible.
Camera: static or a slow push in. Macro detail, sharp focus on [dropper / texture / cap].
Keep the product's exact shape, color, and label text. No hands unless the first frame shows them.
No text, no captions, no music.''',
    'voice': '''Write a voiceover for a [length]-second product video ad for [product]. No first-person customer story.
Shot 1 (0-3s): [hook line, under 8 words]
Shot 2 (3-7s): [product fact]
Shot 3 (7-11s): [feature]
Shot 4 (11-15s): [feature or benefit, approved claim only]
Shot 5 (15-20s): [offer and CTA]
Tone: [calm / confident / upbeat]. Short sentences that fit each shot length.''',
}


def _lp():
    import landing_pages
    return landing_pages


def ext(url, label):
    return _lp().external('ai-video-product-ad-workflow', url, label)


def code(text):
    return f'<code>{_lp().E(text)}</code>'


def pre(key):
    return f'<pre class="prompt-copy" id="prompt-{key}"><code>{_lp().E(PROMPTS[key])}</code></pre>'


def copy_btn(key):
    return f'<button class="button button-white" type="button" data-copy-target="prompt-{key}" data-copy-kind="snippet">Copy prompt</button>'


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
        raise SystemExit('video-product-ad-workflow copy contains an em dash')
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
        'still unknown',
        'Not listed',
        'Not checked',
        'Not priced here',
        'Pricing blank',
    )
    for phrase in banned:
        if phrase.lower() in fragment.lower():
            raise SystemExit(f'video-product-ad-workflow copy contains banned phrase: {phrase}')


def body_html():
    job = f'''<section><h2>Job and output</h2>
<p>Make one finished product-first video ad and its placement exports for Meta, TikTok, and YouTube Shorts. Start from real video ads in the catalog. No creator or avatar appears on screen.</p>
<p>The ad uses product motion shots, demo and feature cuts, and text-led kinetic type. Creator-style talking ads belong to the <a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a>.</p>
<p>The example product in the templates is a 30 ml amber serum bottle. Swap in your own product photos, product facts, and approved claims.</p>
{table(
    ('Deliverable', 'Spec', 'Why this spec'),
    [
        ('Reference log', '8 to 12 video ads with no creator on screen, each logged by shot order, timing, and on-screen text', 'TikTok Creative Center Top Ads is the catalog listing for watching opening, transitions, product demonstration, and close. ' + catalog_link('tiktok-creative-center-top-ads')),
        ('Concept and shot list', '3 concepts, 1 chosen; 4 to 6 shots of 3 to 6 seconds each, with hook variants for the first shot', 'Practitioners write at least 5 hooks per product and give each shot one camera move. ' + src('X-EVEREST') + '. The opening wears out faster than the product shot. ' + src('X-VIRTUAL')),
        ('Keyframes', 'One Nano Banana 3 still per shot at 9:16, plus a product sheet and an end frame where a shot needs one', 'Nano Banana 3 takes up to 14 reference images and outputs 9:16 at 1530x2720 at 2K. ' + src('S-GEMINI-IMG')),
        ('Animated shots', 'One approved clip per shot, 9:16, 1080p', 'Seedance 2.6 outputs 720p, 1080p, and 4K at 24 fps. ' + src('S-BP-MODELS')),
        ('Voiceover, music, sound', 'Optional voiceover; music and sound from licensed or platform libraries only', 'Instagram Reels ads should not contain licensed music. Meta recommends original audio or royalty-free music from the Meta Sound Collection. ' + src('S-META-IG-REELS-V')),
        ('Captions and kinetic text', 'Editor text layers for captions, feature lines, price, and CTA', 'CapCut Web generates auto captions and lets you edit text, timing, font, color, effects, and motion. ' + src('S-CAPCUT-CAPTIONS')),
        ('Exports', '9:16 master at 1080 x 1920, 9:16 at 1440 x 2560 for Meta Stories and Reels, 4:5 at 1440 x 1800 for Facebook Feed', 'Meta recommends 1440 x 2560 for Instagram Reels and Stories video and 1440 x 1800 at 4:5 for Facebook Feed video. ' + src('S-META-IG-REELS-V') + ', ' + src('S-META-IG-STORIES-V') + ', ' + src('S-META-FB-FEED-V')),
    ],
    'Deliverables for one product video ad.',
)}
</section>'''

    models = f'''<section><h2>Model check</h2>
<p>Nano Banana 3 is the default image model for product sheets and keyframes. Seedance 2.6 is the default image-to-video model for drafts and finals.</p>
{table(
    ('Job', 'Tool or model', 'Model ID or version', 'Source'),
    [
        ('Product sheet, keyframes, end frames', 'Nano Banana 3', code('gemini-nano-banana-3'), src('S-GEMINI-IMG')),
        ('Main image-to-video model', 'Seedance 2.6 and Seedance 2.6 Flash', code('dreamina-seedance-2-6-261215') + ', ' + code('dreamina-seedance-2-6-flash-261215'), src('S-BP-MODELS')),
        ('Alternate image-to-video, long single takes', 'Kling 4.5 Preview on Runway Dev', code('kling_4_5'), src('S-RUNWAY-MODELS')),
        ('Alternate image-to-video from Google', 'Gemini Omni Flash 1.2', code('gemini-omni-1.2-flash'), src('S-OMNI') + ', ' + src('S-GEMINI-VIDEO')),
        ('Runway video model', 'Gen-4.5, plus Aleph 2.0 for in-context video editing', code('gen4.5') + ', ' + code('aleph2'), src('S-RUNWAY-MODELS')),
        ('Voiceover', 'Eleven v4', code('eleven_v4'), src('S-ELEVEN-MODELS')),
    ],
    'Current models for product video ads.',
)}
{table(
    ('Spec', 'Seedance 2.6', 'Seedance 2.6 Flash', 'Kling 4.5 Preview', 'Gemini Omni Flash 1.2'),
    [
        ('Length', '4 to 30 seconds', '4 to 30 seconds', '3 to 45 seconds', '3 to 15 seconds'),
        ('Resolution', '720p, 1080p, 4K', '480p, 720p, 1080p', '480p draft, 1080p', '360p, 720p, 1080p upscaled, 4K upscaled'),
        ('Aspect ratios', '21:9, 16:9, 4:3, 1:1, 3:4, 9:16, adaptive', '21:9, 16:9, 4:3, 1:1, 3:4, 9:16, adaptive', '21:9, 16:9, 4:3, 1:1, 3:4, 9:16; image-to-video keeps the input frame ratio', '9:16, 16:9'),
        ('Image inputs', 'First frame, first and last frame, or up to 30 reference images', 'First frame, first and last frame, or up to 10 reference images', 'One opening frame, or a first and last frame', 'One image, first and last frame, or up to 6 reference images'),
        ('Audio', 'generate_audio option', 'generate_audio option', 'Native audio, always on', 'Native audio'),
    ],
    'Cited specs for the image-to-video models in this playbook.',
)}
<p>Seedance 2.6 API list price for a 16:9, 5-second clip with no video input: 720p $1.264, 1080p $3.110, 4K $5.054 per video. Seedance 2.6 Flash: 480p $0.250, 720p $0.508, 1080p $1.021 per video, list price before a 20% limited offer. {src('S-BP-PRICE')}.</p>
<p>Gemini Omni Flash 1.2 is token based: $12.00 per 1M video output tokens. {src('S-GEMINI-PRICE')}.</p>
<p>Seedance first-frame and first-and-last-frame tasks need ratio adaptive, and the output keeps the aspect ratio of the first-frame image. Make keyframes at 9:16 so the clip comes out 9:16. {src('S-BP-TUT')}.</p>
<p>Kling 4.5 on Runway: on image-to-video, set ratio to auto_1080p or auto_480p, and the output keeps the input frame aspect ratio. A 480p draft can be enhanced to 1080p with draftTaskId. {src('S-RUNWAY-MODELS')}.</p>
<p>Gemini Omni Flash 1.2 first and last frame interpolation supports 3 to 10 seconds. {src('S-OMNI')}.</p>
<p>Nano Banana 3 is $0.0336 per 1K image, $0.0504 per 2K, and $0.113 per 4K on the paid tier. {src('S-GEMINI-PRICE')}.</p>
<p>Sora 2 and the Videos API shut down on September 24, 2026, so Sora is not part of this chain. {src('S-OAI-SORA')}.</p>
<p>CapCut Web is the editor for assembly, captions, kinetic text, and export. {src('S-CAPCUT-CAPTIONS')}.</p>
</section>'''

    chain = f'''<section><h2>Full chain</h2>
{table(
    ('Step', 'Library, tool, or model', 'Role', 'Source'),
    [
        ('1', catalog_link('tiktok-creative-center-top-ads'), 'Short-form video ad hooks and pacing by market and style', catalog_link('tiktok-creative-center-top-ads')),
        ('1', catalog_link('tiktok-commercial-content-library'), 'Official TikTok ads and advertiser checks', catalog_link('tiktok-commercial-content-library')),
        ('1', catalog_link('meta-ad-library'), 'Competitor video ads running now on Facebook and Instagram, with start dates', catalog_link('meta-ad-library')),
        ('1', catalog_link('adsee-ai'), 'Video ads by message and visual content, including YouTube ads', catalog_link('adsee-ai')),
        ('1', catalog_link('launch-videos-gallery'), 'Product launch videos: reveals, demo pacing, motion', catalog_link('launch-videos-gallery')),
        ('1', catalog_link('what-ships'), 'Startup launch videos linked to original posts', catalog_link('what-ships')),
        ('1', catalog_link('sprites-ads-library'), 'Public ad examples with hook, CTA, and creative context', catalog_link('sprites-ads-library')),
        ('1', catalog_link('motion-creative-strategy-library'), 'Name the visual format and audience angle behind a reference', catalog_link('motion-creative-strategy-library')),
        ('1', catalog_link('provenhits') + ', ' + catalog_link('trendtrack') + ', ' + catalog_link('gethookd'), 'Long-running ads by days running; competitor video ads and hooks', catalog_link('provenhits')),
        ('1', catalog_link('foreplay') + ', ' + catalog_link('swipekit'), 'Save video references into boards with source, format, hook, and reason', catalog_link('foreplay')),
        ('1', catalog_link('adspy'), 'Read a brand public Meta ads and organic TikTok and YouTube posts, with transcripts, through MCP', catalog_link('adspy')),
        ('1', catalog_link('60fps-design'), 'Motion vocabulary: trigger, movement, duration, final state', catalog_link('60fps-design')),
        ('2', 'Claude Opus 5.6', 'Break references into shot logs, write concepts, shot list, and prompts', src('S-ANTH-MODELS')),
        ('3', 'Nano Banana 3', 'Product sheet, one keyframe per shot, end frames', src('S-GEMINI-PRICE')),
        ('3', catalog_link('backgrounds-supply-freebies'), 'Background and surface references for keyframes', catalog_link('backgrounds-supply-freebies')),
        ('4', 'Seedance 2.6 Flash, then Seedance 2.6', 'Draft clips, then final 1080p clips', src('S-BP-PRICE')),
        ('4', 'Kling 4.5 Preview, Gemini Omni Flash 1.2, Runway Gen-4.5', 'Alternate image-to-video models', src('S-RUNWAY-MODELS') + ', ' + src('S-OMNI')),
        ('5', 'Eleven v4', 'Voiceover', src('S-ELEVEN-MODELS') + ', ' + src('S-ELEVEN-LICENSE')),
        ('5', 'Meta Sound Collection, TikTok Commercial Music Library, YouTube Audio Library', 'Licensed or royalty-free music and sound', src('S-META-IG-REELS-V') + ', ' + src('S-TT-CML') + ', ' + src('S-YT-AUDIO')),
        ('5', 'CapCut', 'Assembly, captions, kinetic text, music, export', src('S-CAPCUT-CAPTIONS')),
        ('6', 'Meta Ads Manager, TikTok Ads Manager, Google Ads', 'Upload exports per placement and check previews', src('S-META-IG-REELS-V') + ', ' + src('S-TT-SPECS') + ', ' + src('S-YT-SHORTS')),
    ],
    'The six steps from catalog video ads to placement exports.',
)}
<p>Related playbooks: <a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a> and <a href="/guides/static-meta-ad-workflow/">Static Meta ad workflow</a>. The hub is <a href="/workflows/">AI content workflows</a>.</p>
</section>'''

    step1 = f'''<section><h2>Step 1. Pull video ad references</h2>
<p>Collect 8 to 12 video ads in your niche with no creator on screen. Log each one shot by shot.</p>
<ol>
<li>Open {catalog_link('tiktok-creative-center-top-ads')}. Filter by your market and industry. Watch the opening, transitions, product demonstration, and close separately.</li>
<li>Open {catalog_link('meta-ad-library')} for 3 to 5 competitor brands. Keep video ads only, and note the start date and how many versions share the creative. Active status does not prove profit.</li>
<li>Open {catalog_link('adsee-ai')} for video ads on YouTube, searched by message and visual content.</li>
<li>For product reveals and demo pacing, open {catalog_link('launch-videos-gallery')} and {catalog_link('what-ships')}.</li>
<li>Use {catalog_link('tiktok-commercial-content-library')} to check a competitor official TikTok ads. Viewing an ad does not grant permission to reuse its footage.</li>
<li>Use {catalog_link('sprites-ads-library')} to compare hooks and CTAs, and {catalog_link('motion-creative-strategy-library')} to name the format and angle.</li>
<li>To sort by longevity, use {catalog_link('provenhits')}, {catalog_link('trendtrack')}, or {catalog_link('gethookd')}. {catalog_link('adspy')} reads a brand public ads and organic TikTok and YouTube posts, with transcripts, through MCP.</li>
<li>Save the set in {catalog_link('foreplay')} or {catalog_link('swipekit')}, keeping source, format, hook, and reason together.</li>
<li>For motion language, open {catalog_link('60fps-design')} and describe each move by its trigger, movement, duration, and final state.</li>
</ol>
{table(
    ('Type', 'What the ad does', 'What to log'),
    [
        ('Product motion', 'The product moves, turns, floats, or sits in a styled scene while the camera moves', 'Camera move, product move, lighting, surface, pace'),
        ('Demo and feature cuts', 'Close shots show the product in use or one feature at a time, cut to the beat', 'Order of features, shot length, what each cut proves'),
        ('Text-led kinetic', 'Animated type carries the message, with the product as the visual anchor', 'Text sequence, type style, timing per line, where the product appears'),
    ],
    'Product-first video ad types to cover in the reference set.',
)}
{table(
    ('Field', 'What to write'),
    [
        ('Source link', 'URL of the ad in the library'),
        ('Start date or days running', 'As shown by the library'),
        ('Versions', 'How many ads share the same creative'),
        ('Type', 'Product motion, demo and feature cuts, or text-led kinetic'),
        ('Length and ratio', 'Seconds, and 9:16, 4:5, 1:1, or 16:9'),
        ('First 3 seconds', 'What is on screen and any on-screen text, watched once muted and once with sound. ' + src('X-CHASE')),
        ('Shot list', 'Each shot: start second, length, framing, camera move, product action'),
        ('Product reveal', 'The second the product first appears. ' + src('X-CHASE')),
        ('On-screen text', 'Each line, word for word, and when it appears'),
        ('Audio', 'Music, sound effects, voiceover, or none'),
        ('Close', 'Last shot and CTA, word for word'),
    ],
    'Fields to log for each video ad reference.',
)}
<p>Keep structure and timing only. The reference brand footage, product, logo, wording, music, and claims stay with that brand.</p>
</section>'''

    step2 = f'''<section><h2>Step 2. Concept, script, and shot list</h2>
<p>Attach 2 or 3 reference videos, or a frame grab every second from each, plus the reference log. {src('X-ECOM-AMIN')}.</p>
{pre('breakdown')}
{copy_btn('breakdown')}
{pre('concept')}
{copy_btn('concept')}
{table(
    ('Rule', 'Why', 'Source'),
    [
        ('One camera move per shot', 'Keeps each generated clip simple and the product stable', src('X-EVEREST')),
        ('Spell out subject, action, camera, lighting, and mood in every video prompt', 'Leaves nothing to guess', src('X-EVEREST')),
        ('Make 3 takes per shot and reject takes where the product looks different or text is garbled', 'A critic pass keeps weak takes out of the edit', src('X-EVEREST')),
        ('Write at least 5 hooks per product, each its own opening', 'Openings wear out faster than product shots', src('X-EVEREST') + ', ' + src('X-VIRTUAL')),
        ('Keep each shot 3 to 6 seconds', 'Short clips cut cleanly and fit model lengths of 3 or 4 seconds and up', src('S-BP-MODELS') + ', ' + src('S-OMNI') + ', ' + src('S-RUNWAY-MODELS')),
    ],
    'Shot list rules for product video ads.',
)}
<p>Example shot list for the serum bottle, product motion concept, 20 seconds:</p>
{table(
    ('Shot', 'Seconds', 'Framing', 'Camera move', 'Product action', 'On-screen text'),
    [
        ('1 Hook', '0-3', 'Close', 'Slow push in', 'Bottle rises out of a shallow pool of serum', 'Glow, in 3 drops'),
        ('2 Texture', '3-7', 'Macro', 'Slow slide left', 'A drop falls onto glass and spreads', 'Lightweight serum'),
        ('3 Detail', '7-11', 'Close', 'Slow orbit, quarter turn', 'Label stays readable as light moves across the glass', '30 ml'),
        ('4 Feature', '11-15', 'Medium', 'Static, light sweep', 'Bottle on stone with soft shadow', '[approved claim]'),
        ('5 End card', '15-20', 'Medium', 'Slow pull back', 'Bottle centered, clean space beside it', 'Brand, offer, CTA'),
    ],
    'Example 20-second product motion shot list.',
)}
</section>'''

    step3 = f'''<section><h2>Step 3. Product stills and keyframes in Nano Banana 3</h2>
<p>Settings: model {code('gemini-nano-banana-3')}, image_size 2K, aspect_ratio 9:16. Up to 14 reference images per call. At 2K, 9:16 is 1530x2720 and 4:5 is 1817x2272. {src('S-GEMINI-IMG')}.</p>
<p>Make the product sheet first, then one keyframe per shot, then end frames for shots that use first-and-last-frame animation.</p>
<p>Attach 2 to 4 real photos of your product. This product sheet prompt is quoted from {src('X-MAXX')}.</p>
{pre('sheet')}
{copy_btn('sheet')}
{pre('keyframe')}
{copy_btn('keyframe')}
<p>Use an end frame when the shot must finish on a specific composition, such as a pull back to the end card.</p>
{pre('endframe')}
{copy_btn('endframe')}
{table(
    ('Check', 'Fail sign', 'Fix'),
    [
        ('Product', 'Shape, cap, or glass color differs from the real product', 'Re-attach the product sheet and say exact product again'),
        ('Label', 'Misspelled, warped, or invented label text', 'Use the real product photo as the reference; fix the label with a mask edit'),
        ('Text', 'Unplanned letters or logos in the scene', 'Regenerate with no text and simplify the background'),
        ('Safe area', 'Product or planned text area sits in the top 14%, bottom 35%, or side 6%', 'Reframe with more space around the product. ' + src('S-META-IG-REELS-V')),
        ('Ratio', 'Frame is not 9:16', 'Regenerate at aspect_ratio 9:16. Seedance and Kling keep the input frame ratio. ' + src('S-BP-TUT') + ', ' + src('S-RUNWAY-MODELS')),
    ],
    'Keyframe QA checks for product stills.',
)}
<p>Use {catalog_link('backgrounds-supply-freebies')} for background and surface references.</p>
</section>'''

    step4 = f'''<section><h2>Step 4. Animate keyframes with image-to-video</h2>
{table(
    ('Pass', 'Model', 'Settings'),
    [
        ('Drafts', 'Seedance 2.6 Flash', 'ratio adaptive with the 9:16 keyframe as first_frame, 480p or 720p, duration 4 to 6, generate_audio true for sound effects'),
        ('Finals', 'Seedance 2.6', 'ratio adaptive, 1080p, duration 4 to 6, first_frame or first_frame plus last_frame'),
        ('Alternate', 'Kling 4.5 Preview on Runway', 'image-to-video, ratio auto_480p for drafts and auto_1080p for finals, duration 3 to 6'),
        ('Alternate', 'Gemini Omni Flash 1.2', 'aspect_ratio 9:16, resolution 720p or 1080p, duration 3s to 6s'),
    ],
    'Image-to-video settings for drafts, finals, and alternate models.',
)}
<p>Sources: {src('S-BP-TUT')}, {src('S-BP-MODELS')}, {src('S-RUNWAY-MODELS')}, {src('S-OMNI')}.</p>
<p>Draft first, then render only the approved takes at 1080p. Kling 4.5 also offers a 480p draft that can be enhanced to 1080p. {src('S-RUNWAY-MODELS')}, {src('X-ANTONIO')}.</p>
{pre('shot')}
{copy_btn('shot')}
<p>Google image-to-video guidance says to describe the camera movement, subject motion, and environmental effects. {src('S-OMNI')}.</p>
{pre('transition')}
{copy_btn('transition')}
{pre('demo')}
{copy_btn('demo')}
<p>Make new versions of shot 1 only, and keep shots 2 to 5. Change one thing per variant: the opening action, the camera move, or the on-screen text added in the edit. {src('X-VIRTUAL')}.</p>
{table(
    ('Check', 'Fail sign', 'Fix'),
    [
        ('Product', 'Shape, cap, or color drifts during the move', 'Shorter clip, slower camera, exact shape line again; try first and last frame'),
        ('Label', 'Label warps, flips, or turns away', 'Keep the label facing camera; avoid full orbits; use a quarter turn'),
        ('Motion', 'Extra camera moves, shake, or sudden jumps', 'one move only, slower speed'),
        ('Physics', 'Liquid, drops, or particles behave oddly', 'Simplify the action to one event'),
        ('Text', 'Invented letters appear', 'Add no text and remove background objects with writing'),
        ('End frame', 'Clip ends mid-motion', 'Ask for a steady final frame, or trim in the edit'),
    ],
    'Clip QA checks after image-to-video.',
)}
</section>'''

    step5 = f'''<section><h2>Step 5. Voiceover, music, captions, kinetic text, and edit</h2>
<p>Product-first ads can run on music, sound, and on-screen text alone. If you add a voiceover, generate it with Eleven v4 on a paid ElevenLabs plan, which includes a commercial license. {src('S-ELEVEN-MODELS')}, {src('S-ELEVEN-LICENSE')}.</p>
{pre('voice')}
{copy_btn('voice')}
{table(
    ('Platform', 'Music source to use', 'Rule', 'Source'),
    [
        ('Meta, Instagram Reels', 'Original audio or royalty-free music from the Meta Sound Collection', 'Reels ads should not contain licensed music', src('S-META-IG-REELS-V')),
        ('TikTok', 'TikTok Commercial Music Library', 'Businesses cannot use the general music library commercially; use the Commercial Music Library for video ads', src('S-TT-CML')),
        ('YouTube Shorts', 'YouTube Audio Library in YouTube Studio', 'Audio Library music and sound effects are copyright-safe; credit tracks marked Creative Commons', src('S-YT-AUDIO')),
    ],
    'Music sources and rules by platform.',
)}
<p>Seedance, Kling, and Gemini Omni can generate sound with the clip. Keep generated product sounds, and replace generated music with a licensed track when you need the same music across placements. {src('S-BP-MODELS')}, {src('S-RUNWAY-MODELS')}, {src('S-OMNI')}.</p>
<ol>
<li>Create a 9:16 project and place the approved clips in shot order.</li>
<li>Trim each clip to its shot length in the shot list. Cut on the beat of the music.</li>
<li>Add the voiceover, music, and sound effects on separate tracks. Lower the music under the voiceover.</li>
<li>Add on-screen text for the hook, feature lines, offer, and CTA as text layers.</li>
<li>For text-led kinetic ads, animate each text layer and time each line to its shot. {src('S-CAPCUT-CAPTIONS')}.</li>
<li>Add captions in CapCut: Captions, Auto captions, spoken language, Generate. Fix misheard words, split long lines, and correct brand names. {src('S-CAPCUT-CAPTIONS')}.</li>
<li>Place text, captions, logos, and the product inside the safe area: outside the top 14%, bottom 35%, and 6% on each side for Meta Stories and Reels. {src('S-META-IG-REELS-V')}, {src('S-META-IG-STORIES-V')}.</li>
<li>Watch the full ad once muted and once with sound.</li>
</ol>
{table(
    ('Check', 'Fail sign', 'Fix'),
    [
        ('Hook', 'First shot has no clear product or text in the first 2 to 3 seconds', 'Swap in a hook variant'),
        ('Product match', 'Product looks different between shots', 'Regenerate the shot from the product sheet keyframe'),
        ('Text', 'Misspelled word, text outside the safe area, text too small on a phone', 'Fix the text layer; move it into the safe area'),
        ('Captions', 'Caption lags or covers the product', 'Retime the caption block; move captions higher in the safe area'),
        ('Audio', 'Music from an unlicensed source', 'Replace with a track from the platform library'),
        ('Claims', 'Claim not on the approved list', 'Replace with an approved claim'),
        ('Landing page', 'Page does not show the same product or offer', 'Match the page to the ad. ' + src('S-TT-POLICY')),
    ],
    'Final edit QA checks before export.',
)}
</section>'''

    step6 = f'''<section><h2>Step 6. Export specs per placement</h2>
{table(
    ('Placement', 'Ratio', 'Export size', 'Length', 'Safe area', 'Source'),
    [
        ('Facebook Feed', '4:5', '1440 x 1800', '1 second to 241 minutes', 'Keep text clear of edges', src('S-META-FB-FEED-V')),
        ('Instagram Feed', '9:16', '1080 x 1920', '1 second to 60 minutes', 'Keep text clear of edges', src('S-META-IG-FEED-V')),
        ('Instagram Stories', '9:16', '1440 x 2560', '1 second to 60 minutes', 'Top 14%, bottom 35%, 6% each side', src('S-META-IG-STORIES-V')),
        ('Instagram Reels', '9:16', '1440 x 2560', 'Up to 15 minutes', 'Top 14%, bottom 35%, 6% each side', src('S-META-IG-REELS-V')),
        ('Facebook Stories', '9:16', '1440 x 2560', '1 second to 3 minutes', 'Top 14%, bottom 35%, 6% each side', src('S-META-FB-STORIES-V')),
        ('Facebook Reels', '9:16', '1440 x 2560', 'No maximum limit', 'Check Meta safe zone guide for Stories and Reels', src('S-META-FB-REELS-V')),
        ('TikTok in-feed', '9:16 recommended', 'At least 540 x 960; export 1080 x 1920', 'Up to 10 minutes for non-Spark ads', 'Use TikTok downloadable safe zone files', src('S-TT-SPECS')),
        ('YouTube Shorts', '9:16', '1080 x 1920 recommended', 'Under 60 seconds recommended; 10 to 30 seconds for action-oriented ads', 'Keep logos, product, and text inside YouTube vertical safe zone template', src('S-YT-SPECS') + ', ' + src('S-YT-SHORTS')),
    ],
    'Export sizes and safe areas for video ad placements.',
)}
<ul>
<li>Meta: MP4 or MOV, H.264, square pixels, fixed frame rate, progressive scan, stereo AAC audio at 128 kbps or higher, maximum file size 4 GB. {src('S-META-IG-REELS-V')}, {src('S-META-FB-FEED-V')}.</li>
<li>TikTok non-Spark ads: .mp4, .mov, .mpeg, .3gp, or .avi, file size up to 500 MB, bitrate at least 516 kbps. {src('S-TT-SPECS')}.</li>
<li>YouTube: 1080p recommended; MP4 is accepted. {src('S-YT-SPECS')}.</li>
<li>Captions are optional but recommended on Meta placements. Sound is optional but strongly recommended on Instagram Reels and Facebook Reels. {src('S-META-IG-REELS-V')}, {src('S-META-FB-REELS-V')}.</li>
</ul>
<ol>
<li>Export the 9:16 master from CapCut at 1080 x 1920.</li>
<li>For Meta Stories and Reels, export or upscale the 9:16 master to 1440 x 2560.</li>
<li>For Facebook Feed, make a 4:5 version: generate 4:5 keyframes at 1817x2272 in Nano Banana 3 and animate them, or reframe the 9:16 edit on a 4:5 timeline.</li>
<li>Name files by concept, hook, ratio, and placement, for example serum_motion_hook2_9x16_reels.mp4.</li>
<li>Upload each file to its placement and check that text and the product stay clear of the profile icon, caption area, and CTA.</li>
</ol>
{table(
    ('Rule', 'What it says', 'What to do in the ad'),
    [
        ('TikTok AIGC', 'Significantly edited or AI-generated ad content is allowed if the AIGC label is applied or a clear disclaimer, caption, watermark, or sticker is added', 'Turn on the AIGC label or add a disclaimer. ' + src('S-TT-POLICY')),
        ('TikTok claims', 'Ads must not promise or exaggerate results, and before-and-after product effect comparisons are not allowed', 'Use approved claims and skip before-and-after shots. ' + src('S-TT-POLICY')),
        ('Meta AI info', 'Meta labels ad images created or edited with third-party AI tools with AI info', 'Expect AI labeling on AI-made creative. ' + src('S-META-AI')),
        ('Google AI labels', 'Google Ads has an AI label setting, and some regions require labels on ads with certain AI-generated or edited assets', 'Use the AI label setting where required. ' + src('S-YT-SPECS')),
        ('SynthID', 'All Nano Banana images carry a SynthID watermark', 'Keep provenance signals in the files. ' + src('S-GEMINI-IMG')),
        ('Music', 'Platform libraries are cleared for commercial use on their own platforms', 'Use each platform library for that platform. ' + src('S-TT-CML') + ', ' + src('S-YT-AUDIO')),
    ],
    'Disclosure and music rules for AI product video ads.',
)}
</section>'''

    constraints = f'''<section><h2>Constraints</h2>
{table(
    ('Constraint', 'What to do', 'Source'),
    [
        ('Sora 2 and the Videos API shut down September 24, 2026', 'Use Seedance 2.6, Kling 4.5, Gemini Omni Flash 1.2, or Runway Gen-4.5', src('S-OAI-SORA')),
        ('Veo 3.1 Preview in the Gemini API shut down October 22, 2026', 'Use Gemini Omni Flash 1.2 for Google video generation', src('S-GEMINI-VIDEO')),
        ('Seedance first-frame tasks keep the input image ratio', 'Make keyframes at the target ratio before animating', src('S-BP-TUT')),
        ('Gemini Omni Flash 1.2 outputs 1080p and 4K as upscaled video', 'Use 1080p and check sharpness on the label', src('S-OMNI')),
        ('Meta recommends 1440 x 2560 for Stories and Reels, larger than a 1080 x 1920 export', 'Upscale the 9:16 master for Meta Stories and Reels', src('S-META-IG-REELS-V')),
        ('TikTok publishes safe zones as downloadable files, not percentages', 'Download the safe zone file for the ad format', src('S-TT-SPECS')),
        ('Long-running or active ads are not proof of profit', 'Treat days running and version count as signals, then test your own ads', catalog_link('meta-ad-library')),
        ('Reference libraries differ in access', 'TrendTrack and GetHookd are paid. Foreplay and Adspy start with a free trial', catalog_link('trendtrack') + ', ' + catalog_link('gethookd') + ', ' + catalog_link('foreplay') + ', ' + catalog_link('adspy')),
    ],
    'Model and platform constraints for this video ad chain.',
)}
</section>'''

    source_items = ''.join(f'<li>{ext(item["url"], item["label"])}</li>' for item in SOURCES)
    catalog_items = ''.join(f'<li>{catalog_link(slug)}</li>' for slug in LIBRARY_SLUGS)
    sources = f'''<section><h2>Sources</h2>
<p>Docs, platform rules, practitioner posts, and catalog listings cited on this video ad guide.</p>
<ul>{source_items}</ul>
<ul>
<li><a href="/workflows/">AI content workflows</a></li>
<li><a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a></li>
<li><a href="/guides/static-meta-ad-workflow/">Static Meta ad workflow</a></li>
<li><a href="/guides/tiktok-ad-examples/">TikTok ad examples</a></li>
<li><a href="/libraries/ads/">Ads library</a></li>
{catalog_items}
</ul>
</section>'''

    fragment = job + models + chain + step1 + step2 + step3 + step4 + step5 + step6 + constraints + sources
    guard(fragment)
    for cell in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', fragment, flags=re.S):
        text = re.sub(r'<[^>]+>', '', cell).strip()
        if not text or text in {'-', '—', '–', 'n/a', 'N/A', 'NA'}:
            raise SystemExit('video-product-ad-workflow table has a blank or placeholder cell')
    return fragment


def sources_markdown():
    lines = ['## Sources', '']
    for item in SOURCES:
        lines.append(f'- {item["label"]}: {item["url"]}')
    lines += [
        '',
        '- AI content workflows: /workflows/',
        '- AI UGC ad workflow: /guides/ai-ugc-ad-workflow/',
        '- Static Meta ad workflow: /guides/static-meta-ad-workflow/',
        '- TikTok ad examples: /guides/tiktok-ad-examples/',
        '- Ads library: /libraries/ads/',
        '',
    ]
    return '\n'.join(lines)


def howto_schema():
    steps = [
        ('Pull video ad references', 'Collect 8 to 12 product-first video ads from catalog libraries and log each shot.'),
        ('Write the concept and shot list', 'Break references into shots, then write 3 concepts and a shot list with hook variants.'),
        ('Make keyframes in Nano Banana 3', 'Make a product sheet, one 9:16 keyframe per shot, and end frames where needed.'),
        ('Animate keyframes', 'Draft clips in Seedance 2.6 Flash, then render approved takes at 1080p.'),
        ('Edit voice, music, captions, and text', 'Add optional voiceover, platform music, captions, and kinetic text, then QA the edit.'),
        ('Export per placement', 'Export Meta, TikTok, and YouTube Shorts sizes and check placement previews.'),
    ]
    return {
        '@type': 'HowTo',
        'name': 'AI video product ad workflow',
        'description': PAGE['answer'],
        'step': [
            {'@type': 'HowToStep', 'position': index, 'name': name, 'text': text}
            for index, (name, text) in enumerate(steps, 1)
        ],
    }


def build(B):
    L = _lp()
    body = body_html()
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in LIBRARY_SLUGS]
    PAGE['json'] = {
        'prompts': PROMPTS,
        'sources': SOURCES,
        'defaultImageModel': 'gemini-nano-banana-3',
        'defaultVideoModel': 'dreamina-seedance-2-6-261215',
        'libraries': LIBRARY_SLUGS,
    }
    md_parts = [L.html_to_markdown(body), sources_markdown()]
    markdown = re.sub(r'\n{3,}', '\n\n', '\n\n'.join(md_parts)).strip() + '\n'
    for key, text in PROMPTS.items():
        first = text.splitlines()[0]
        if first not in markdown and L.E(first) not in markdown:
            raise SystemExit(f'video-product-ad-workflow markdown is missing prompt {key}')
        if L.E(first) not in body:
            raise SystemExit(f'video-product-ad-workflow HTML is missing prompt {key}')
    return body, [
        L.item_list('Video ad libraries that start this playbook', entries),
        howto_schema(),
    ], markdown, ''


PAGE = {
    'path': PATH,
    'nav': 'AI video product ad workflow',
    'quick_heading': 'Reference libraries',
    'quick_answer': 'Start with these video ad libraries. Each card opens that catalog listing.',
    'related_heading': 'Related guides',
    'title': 'AI video product ad workflow',
    'h1': 'AI video product ad workflow: from reference ads to a finished export',
    'meta': 'Build AI video product ads from catalog ad references: concept and shot list, Nano Banana 3 keyframes, image-to-video, voiceover, captions, and export specs.',
    'answer': 'This playbook makes one finished product video ad from catalog references, then exports it for Meta, TikTok, and YouTube Shorts.',
    'updated': '2027-01-01',
    'related': [
        ('/workflows/', 'AI content workflows'),
        ('/guides/ai-ugc-ad-workflow/', 'AI UGC ad workflow'),
        ('/guides/static-meta-ad-workflow/', 'Static Meta ad workflow'),
        ('/guides/tiktok-ad-examples/', 'TikTok ad examples'),
        ('/libraries/ads/', 'Ads library'),
    ],
    'build': build,
    'deck': 'From catalog video ads to a finished product ad export, with copy-paste prompts.',
    'json': True,
}
