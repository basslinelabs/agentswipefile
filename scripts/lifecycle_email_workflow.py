"""Playbook: lifecycle email workflow from catalog references to sendable emails.

Catalog rows come from data/resources.json. Generation tools, MJML, and Klaviyo
are named as workflow steps, not catalog listings. Specs cite the linked sources.
"""
from pathlib import Path
import html
import json
import re

PATH = '/guides/ai-lifecycle-email-workflow/'
LIBRARY_SLUGS = [
    'klaviyo-flow-library',
    'really-good-emails',
    'email-love',
    'milled',
    'email-inspire',
    'panoramata',
    'swipe-worthy',
    'inboox-ai',
    'saasframe-email-flows',
]
ROOT = Path(__file__).resolve().parents[1]

SOURCES = [
    {'id': 'S-KL-CLAUDE', 'label': 'Klaviyo, scale email production with Claude', 'url': 'https://www.klaviyo.com/blog/scale-email-production-claude-klaviyo'},
    {'id': 'S-KL-FLOWS', 'label': 'Klaviyo, getting started with flows', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115002774932'},
    {'id': 'S-KL-WELCOME', 'label': 'Klaviyo, email welcome series', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115002775172'},
    {'id': 'S-KL-CART', 'label': 'Klaviyo, abandoned cart flow', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115002779411'},
    {'id': 'S-KL-BROWSE', 'label': 'Klaviyo, browse abandonment flow', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115002775252'},
    {'id': 'S-KL-POST', 'label': 'Klaviyo, post-purchase flow', 'url': 'https://help.klaviyo.com/hc/en-us/articles/360028872611'},
    {'id': 'S-KL-WINBACK', 'label': 'Klaviyo, winback flow', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115002775192'},
    {'id': 'S-KL-SMART', 'label': 'Klaviyo, Smart Sending', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115002779311'},
    {'id': 'S-KL-HTML', 'label': 'Klaviyo, import a custom HTML template', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115005254068'},
    {'id': 'S-KL-PREVIEW', 'label': 'Klaviyo, preview and send test emails', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115005081907'},
    {'id': 'S-KL-FLOWTEST', 'label': 'Klaviyo, test and preview flow messages', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115002774972'},
    {'id': 'S-KL-UNSUB', 'label': 'Klaviyo, add an unsubscribe link', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115006054267'},
    {'id': 'S-KL-DOMAIN', 'label': 'Klaviyo, branded sending domain', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115000357752'},
    {'id': 'S-KL-CLIP', 'label': 'Klaviyo, email clipping', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115000591251'},
    {'id': 'S-KL-WIDTH', 'label': 'Klaviyo, optimal email template width', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115001435352'},
    {'id': 'S-KL-IMAGES', 'label': 'Klaviyo, email images best practices', 'url': 'https://help.klaviyo.com/hc/en-us/articles/115005253688'},
    {'id': 'S-KL-MCP', 'label': 'Klaviyo app for Claude', 'url': 'https://help.klaviyo.com/hc/en-us/articles/51798102561435'},
    {'id': 'S-GMAIL', 'label': 'Gmail email sender guidelines', 'url': 'https://support.google.com/a/answer/81126'},
    {'id': 'S-YAHOO', 'label': 'Yahoo sender best practices', 'url': 'https://senders.yahooinc.com/best-practices/'},
    {'id': 'S-MJML', 'label': 'MJML documentation', 'url': 'https://documentation.mjml.io/'},
    {'id': 'S-MJML-NPM', 'label': 'MJML on npm', 'url': 'https://www.npmjs.com/package/mjml'},
    {'id': 'S-ANTH-MODELS', 'label': 'Claude models overview', 'url': 'https://docs.anthropic.com/en/docs/about-claude/models/overview'},
    {'id': 'S-OAI-MODELS', 'label': 'OpenAI models', 'url': 'https://developers.openai.com/api/docs/models'},
    {'id': 'S-GEMINI-MODELS', 'label': 'Gemini API models', 'url': 'https://ai.google.dev/gemini-api/docs/models'},
    {'id': 'S-GEMINI-IMG', 'label': 'Gemini API image generation', 'url': 'https://ai.google.dev/gemini-api/docs/image-generation'},
    {'id': 'S-GEMINI-PRICE', 'label': 'Gemini API pricing', 'url': 'https://ai.google.dev/gemini-api/docs/pricing'},
    {'id': 'X-KOSTN', 'label': '@EcomKostnchko_ on past sends', 'url': 'https://x.com/EcomKostnchko_/status/2114348004778074233'},
    {'id': 'X-AGENTIC', 'label': '@TheAgenticOp on flow QA', 'url': 'https://x.com/TheAgenticOp/status/2112533039553417711'},
    {'id': 'X-PAUL', 'label': '@paulelli8 on Figma and Klaviyo', 'url': 'https://x.com/paulelli8/status/2122449755376865649'},
    {'id': 'X-NICOLAS-FIGMA', 'label': '@ecom_nicolas on Figma base templates', 'url': 'https://x.com/ecom_nicolas/status/2128850510510014640'},
    {'id': 'X-OHIMAI', 'label': '@_Ohimai_12 on browse emails', 'url': 'https://x.com/_Ohimai_12/status/2133889553656410194'},
    {'id': 'X-DIEGO', 'label': '@diegogarzam on email section recipes', 'url': 'https://x.com/diegogarzam/status/2115745205701824806'},
    {'id': 'X-MARK', 'label': '@immarkwilliam on identified visitors', 'url': 'https://x.com/immarkwilliam/status/2112196654975820162'},
]

PROMPTS = {
    'flow': '''You are planning lifecycle email flows for [brand], a [DTC / SaaS] brand selling [product] at [price].
Attached are reference emails from email libraries, grouped by flow and position, plus my log table.

For each reference, fill one row:
1. Flow and position
2. Subject line and preview text, word for word
3. Section order, top to bottom
4. Offer, proof, and CTA text
5. Design: image-led or text-led, product photo style
Then, for each flow, list the patterns that repeat across its references.

Now write my flow map for these 5 flows: welcome (3 emails), browse abandonment (1), abandoned cart (3), post-purchase (3), win-back (3).
For each email give: job, trigger or delay before it, audience split if any, one-line message, offer, proof, CTA.
Use these timings unless my data says otherwise:
- Welcome: immediately, +3 days, +4 days
- Browse: at least 1 hour after the view
- Cart: 4 hours, then 20 to 48 hours later, then a third reminder if planned
- Post-purchase: thank you right away, review request after delivery, cross-sell after that
- Win-back: start [average days between orders + a few days] after the last order
Describe patterns only. Do not reuse any brand's wording, images, reviews, or offers.''',
    'copy': '''Brand: [brand]. Voice: [3 adjectives]. Paste 3 past emails we sent that sound like us: [paste].
Product: [product], [price]. Buyer: [who], main pain: [their words], desired result: [their words].
Offer: [welcome offer], [cart offer or "none"], [win-back offer].
Approved claims: [list]. Approved reviews: [quote, name or initial, or "none"].
Flow map: [paste the flow map from Step 2].

For every email in the flow map, write:
- Subject line A, and subject line B for an A/B test, each short enough to read on a phone
- Preview text that adds to the subject line instead of repeating it
- Headline
- Body copy: one idea, short paragraphs
- CTA button text (2 to 4 words)
- Which dynamic block goes in the email: cart items, viewed product, product recommendations, or none
Rules:
- One CTA goal per email.
- Use the customer's words from the reviews and the pain line.
- Use only the approved claims and reviews, word for word.
- No "Re:" or "Fwd:" in subject lines. No fake urgency: only use an end date that is real.
- Cart and browse emails name the product with a placeholder: {{ product_name }}.''',
    'hero': '''Create a 16:9 email hero image for [brand].
Image 1 to 3 are real photos of our product: keep the exact bottle shape, cap, color, and label text.
Scene: [surface, background, props, lighting], in our brand colors [hex codes].
Product placement: [center / right third], label facing camera.
Leave the [left third / top third] as a calm, low-detail area.
Do not render any headline, price, button, logo, or watermark. The headline and button are live text in the email.''',
    'mjml': '''Build a responsive marketing email in MJML 5 for [brand].
Brand: colors [hex], font stack [fonts, with web-safe fallbacks], logo URL [url].
Email: [flow] [position], job: [job].
Copy: [paste subject, preview text, headline, body, CTA from Step 3].
Hero image URL: [url], alt text: [alt].
Section order: [paste the section plan].

Requirements:
- <mj-body> at the default 600px width.
- <mj-preview>[preview text]</mj-preview> inside <mj-head>.
- All headlines, prices, and buttons as live text, not images.
- Every mj-image has alt text.
- Buttons large enough to tap on a phone, with clear color contrast.
- Footer with our postal address [address] and this unsubscribe link: <a href="{% unsubscribe_link %}">Unsubscribe</a>
- [Cart emails only] cart items block: [paste the saved dynamic block from the Klaviyo pre-built abandoned cart email]
- [Browse email only] viewed product: image {{ event.ImageURL }}, name {{ event.Name }}, price {{ event.Price }}, link {{ event.URL }}
- [Cart emails only] Return to Cart button link: {{ event.extra.checkout_url }} (Shopify)
- No hidden text other than the preview text. No JavaScript.
Return only the MJML.''',
    'skeleton': '''<mjml>
  <mj-head>
    <mj-preview>Here is how to use your code</mj-preview>
    <mj-attributes>
      <mj-all font-family="Helvetica, Arial, sans-serif" />
      <mj-text font-size="16px" line-height="24px" color="#222222" />
      <mj-button background-color="#1F3A2E" color="#FFFFFF" font-size="16px" inner-padding="14px 28px" border-radius="4px" />
    </mj-attributes>
  </mj-head>
  <mj-body background-color="#F6F4EF">
    <mj-section background-color="#FFFFFF" padding="24px 0">
      <mj-column>
        <mj-image src="https://cdn.example.com/logo.png" alt="Brand logo" width="140px" href="https://example.com" />
      </mj-column>
    </mj-section>
    <mj-section background-color="#FFFFFF" padding="0">
      <mj-column>
        <mj-image src="https://cdn.example.com/welcome-hero.jpg" alt="Amber serum bottle on a stone surface" />
      </mj-column>
    </mj-section>
    <mj-section background-color="#FFFFFF" padding="24px 32px">
      <mj-column>
        <mj-text font-size="28px" line-height="34px" font-weight="bold">Welcome to [brand]</mj-text>
        <mj-text>Thanks for joining. Here is [offer] on your first order of [product].</mj-text>
        <mj-text>Use code [CODE] at checkout.</mj-text>
        <mj-button href="https://example.com/products/serum">Shop the serum</mj-button>
      </mj-column>
    </mj-section>
    <mj-section padding="16px 32px">
      <mj-column>
        <mj-text font-size="12px" color="#666666" align="center">
          [Brand], [street address, city, state, ZIP]<br />
          <a href="{% unsubscribe_link %}">Unsubscribe</a>
        </mj-text>
      </mj-column>
    </mj-section>
  </mj-body>
</mjml>''',
    'compile': '''npm install mjml
npx mjml welcome-1.mjml -o welcome-1.html''',
    'fix': '''In [file].mjml, change only [the CTA button color to #hex / the hero image / the headline text].
Keep every other section, style, link, and Klaviyo tag exactly as it is.
Return the full MJML.''',
    'preview': '''<div style="display:none; font-size:1px; line-height:1px; max-height:0px; max-width:0px; opacity:0; overflow:hidden;">
Insert preview text here.
</div>''',
    'naming': '''[flow]-[position]_[email-name]_[yyyymmdd]
welcome-1_intro_20270105
welcome-2_story_20270105
cart-1_reminder_20270105
winback-3_last-call_20270105''',
}

VISUALS = json.loads(
    (ROOT / 'data' / 'playbooks' / 'ai-lifecycle-email-workflow-visuals.json').read_text()
)
FIGURES = {
    image['file']: image
    for section in VISUALS['steps'].values()
    for image in section['images']
}
EXTRA_PROMPTS = json.loads(
    (ROOT / 'data' / 'playbooks' / 'ai-lifecycle-email-workflow-prompts.json').read_text()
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
    return _lp().external('ai-lifecycle-email-workflow', url, label)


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
        raise SystemExit('lifecycle-email-workflow copy contains an em dash')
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
        'mailcharts',
    )
    for phrase in banned:
        if phrase.lower() in fragment.lower():
            raise SystemExit(f'lifecycle-email-workflow copy contains banned phrase: {phrase}')


def body_html():
    job = f'''<section><h2>Job and output</h2>
<p>Make a finished set of lifecycle emails for a DTC store. Start from real lifecycle emails in the catalog, then set the emails up as Klaviyo flows.</p>
<p>The example brand in the templates is a DTC skincare brand selling a 30 ml amber serum bottle, the same example as the other two playbooks.</p>
<p>Swap in your own brand facts, product photos, offer, and approved claims.</p>
{table(
    ('Deliverable', 'Spec', 'Why this spec'),
    [
        ('Flow map', '5 flows, 13 emails: welcome (3), browse abandonment (1), abandoned cart (3), post-purchase (3), win-back (3), each with trigger, filters, and delays', 'Klaviyo lists welcome series, abandoned cart, post-purchase, and winback as the flows to set live first. Browse abandonment covers shoppers who viewed a product without adding it to the cart. ' + src('S-KL-FLOWS') + ', ' + src('S-KL-BROWSE')),
        ('Copy deck', 'Subject line, preview text, body copy, and CTA per email, plus 2 subject line variants for the first email of each flow', 'Subject lines and preview text are set per message in Klaviyo. ' + src('S-KL-WINBACK')),
        ('Hero images', '1200 px wide JPG or PNG, under 1 MB, with alt text', 'Klaviyo recommends images 600 to 1000 px wide and 1 MB or smaller, and alt text on every image. A 1200 px file covers a 600 px email shown at 2x. ' + src('S-KL-IMAGES') + ', ' + src('S-KL-WIDTH')),
        ('Email files', 'One MJML source and one compiled HTML file per email, 600 px wide, HTML under 102 KB', 'MJML body width defaults to 600 px. Klaviyo recommends 600 px. Gmail desktop clips messages over about 102 KB. ' + src('S-MJML') + ', ' + src('S-KL-WIDTH') + ', ' + src('S-KL-CLIP')),
        ('Klaviyo flows', '5 flows built from the flow library or from scratch, messages left in draft or manual until a person checks them', 'Draft messages are not scheduled. Manual messages wait for review. ' + src('S-KL-FLOWS')),
    ],
    'Deliverables for one lifecycle email set.',
)}
</section>'''

    models = f'''<section><h2>Model check</h2>
<p>Claude Opus 5.6 is the default chat model for reading references, planning flows, writing copy, and writing MJML. Nano Banana 3 is the default image model.</p>
{table(
    ('Job', 'Tool or model', 'Model ID or version', 'Source'),
    [
        ('Read references, plan flows, write copy and MJML', 'Claude Opus 5.6', code('claude-opus-5-6'), src('S-ANTH-MODELS')),
        ('Same jobs, faster and cheaper', 'Claude Sonnet 5.6', code('claude-sonnet-5-6'), src('S-ANTH-MODELS')),
        ('Alternative chat model', 'GPT-6.3 Astra or GPT-6.2 Sol', code('gpt-6.3-astra') + ', ' + code('gpt-6.2-sol'), src('S-OAI-MODELS')),
        ('Alternative multimodal model', 'Gemini Carbon', code('gemini-4-carbon'), src('S-GEMINI-MODELS')),
        ('Hero and product images', 'Nano Banana 3', code('gemini-nano-banana-3'), src('S-GEMINI-IMG') + ', ' + src('S-GEMINI-MODELS')),
        ('Build responsive email HTML', 'MJML, compiled with the MJML CLI', 'mjml 5.4.1', src('S-MJML') + ', ' + src('S-MJML-NPM')),
    ],
    'Current models and tools for this playbook.',
)}
<p>API list prices per 1M tokens: Claude Opus 5.6 $4 input / $20 output, Claude Sonnet 5.6 $2 / $10, GPT-6.3 Astra $8 / $40, GPT-6.2 Sol $2 / $10. {src('S-ANTH-MODELS')}, {src('S-OAI-MODELS')}.</p>
<p>Nano Banana 3 is $0.0504 per 2K image on the API. {src('S-GEMINI-PRICE')}.</p>
{figure('00-model-docs.webp')}
{extra_prompt('plan_email_images')}
<ul>
<li>Claude Design, then Figma with the HTML to Design plug-in, then the Klaviyo plug-in in Figma. {src('S-KL-CLAUDE')}.</li>
<li>Klaviyo flows, templates, preview, and test sends. {src('S-KL-FLOWS')}, {src('S-KL-HTML')}, {src('S-KL-PREVIEW')}.</li>
<li>Klaviyo app for Claude builds templates and reads flow reports. {src('S-KL-MCP')}.</li>
</ul>
</section>'''

    chain = f'''<section><h2>Full chain</h2>
{figure('00-full-chain.webp')}
{table(
    ('Step', 'Library, tool, or model', 'Role', 'Source'),
    [
        ('1', catalog_link('klaviyo-flow-library'), 'Pick the flow structure: trigger, delays, filters, message count', catalog_link('klaviyo-flow-library')),
        ('1', catalog_link('really-good-emails'), 'Pull emails by lifecycle job: Welcome, Abandoned Cart, Post Purchase, Retention / Re-engagement', catalog_link('really-good-emails')),
        ('1', catalog_link('email-love'), 'Compare lifecycle emails and journeys: welcome, cart abandonment, browse abandonment, re-engagement', catalog_link('email-love')),
        ('1', catalog_link('milled'), "Follow one competitor brand's emails over time, with send dates", catalog_link('milled')),
        ('1', catalog_link('email-inspire'), 'Compare layouts and CTA placement for the same job', catalog_link('email-inspire')),
        ('1', catalog_link('panoramata'), "See a competitor's email and SMS cadence together", catalog_link('panoramata')),
        ('1', catalog_link('swipe-worthy'), 'Study annotated copy structure and persuasion in email copy', catalog_link('swipe-worthy')),
        ('1', catalog_link('inboox-ai'), 'Build a shortlist of email templates', catalog_link('inboox-ai')),
        ('1', catalog_link('saasframe-email-flows'), 'SaaS welcome and onboarding emails, for SaaS brands', catalog_link('saasframe-email-flows')),
        ('2', 'Claude Opus 5.6 or Sonnet 5.6', 'Turn references into pattern cards and a flow map', src('S-ANTH-MODELS')),
        ('3', 'Claude Opus 5.6 or Sonnet 5.6', 'Write subject lines, preview text, body copy, CTA', src('S-ANTH-MODELS')),
        ('4', 'Nano Banana 3', 'Hero images and product scenes', src('S-GEMINI-PRICE')),
        ('4', 'MJML 5.4.1', 'Build each email as MJML, compile to HTML', src('S-MJML-NPM')),
        ('5', 'Klaviyo', 'Import HTML, set triggers, filters, delays, preview, test, turn on', src('S-KL-HTML') + ', ' + src('S-KL-PREVIEW')),
    ],
    'The five steps from catalog references to live Klaviyo flows.',
)}
<p>Related playbooks: <a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a> and <a href="/guides/static-meta-ad-workflow/">Static Meta ad workflow</a>. The hub is <a href="/workflows/">AI content workflows</a>.</p>
</section>'''

    step1 = f'''<section><h2>Step 1. Pull lifecycle references</h2>
<p>For each of the 5 flows, collect 3 to 5 reference emails per email position. Log subject line, section order, offer, proof, and CTA.</p>
{extra_prompt('reference_search')}
<p>Klaviyo's Claude workflow suggests attaching a screenshot of an email style you like, from your own sends or from a site like Really Good Emails. {src('S-KL-CLAUDE')}.</p>
<ol>
<li>Open {catalog_link('klaviyo-flow-library')}. In Klaviyo, go to Flows, click Create flow, and search the library for welcome series, abandoned cart, browse abandonment, post-purchase, and winback. Open each tile and record the trigger, the delays, and the number of messages. {src('S-KL-FLOWS')}.</li>
<li>Open {catalog_link('really-good-emails')} by category: {ext('https://reallygoodemails.com/categories/welcome', 'Welcome')}, {ext('https://reallygoodemails.com/categories/abandoned-cart', 'Abandoned Cart')}, {ext('https://reallygoodemails.com/categories/recent-purchase', 'Post Purchase')}, {ext('https://reallygoodemails.com/categories/thank-you', 'Thank You')}, and {ext('https://reallygoodemails.com/categories/retention-reactivation', 'Retention / Re-engagement')}.</li>
</ol>
{figure('01-really-good-emails-welcome.webp')}
{figure('01-really-good-emails-cart.webp')}
{figure('01-reference-email.webp')}
<ol start="3">
<li>Open {catalog_link('email-love')} at {ext('https://emaillove.com/inspiration/welcome', 'Welcome')}, {ext('https://emaillove.com/inspiration/cart-abandonment', 'Cart Abandonment')}, {ext('https://emaillove.com/inspiration/browse-abandonment', 'Browse Abandonment')}, and {ext('https://emaillove.com/inspiration/re-engagement', 'Win-Back and Re-Engagement')}. The Email Love MCP is free with an account.</li>
<li>Open {catalog_link('milled')} and search 3 to 5 competitor brands. Read each brand's emails in date order. Being in the archive does not show an email's revenue.</li>
<li>Open {catalog_link('email-inspire')} to shortlist by the job the email does, then note hierarchy, imagery, and CTA logic.</li>
</ol>
{figure('01-email-inspire.webp')}
<ol start="6">
<li>Use {catalog_link('panoramata')} to see how a competitor spaces email and SMS in the same sequence.</li>
<li>Use {catalog_link('swipe-worthy')} for annotated copy. Read the commentary, then write your own line.</li>
<li>If you have an account, use {catalog_link('inboox-ai')} to keep a shortlist of templates. For a SaaS product, use {catalog_link('saasframe-email-flows')} for welcome and onboarding emails.</li>
</ol>
{table(
    ('Field', 'What to write'),
    [
        ('Source link', 'URL of the email in the library'),
        ('Flow and position', 'Welcome 1, 2, 3; cart 1, 2, 3; and so on'),
        ('Subject line', 'Word for word, as shown'),
        ('Preview text', 'Word for word, if shown'),
        ('Section order', 'Top to bottom: logo, hero, headline, body, product block, proof, CTA, footer'),
        ('Offer', 'Discount, free shipping, gift, or none'),
        ('Proof', 'Reviews, ratings, press, guarantees, ingredient or results facts'),
        ('CTA', 'Button text and where it sits'),
        ('Design', 'Image-led or text-led, colors, product photo style'),
        ('Send date', 'As shown by Milled or the library, for cadence'),
    ],
    'Fields to log for each lifecycle reference.',
)}
{figure('01-reference-log.webp')}
{extra_prompt('log_email_references')}
{extra_prompt('competitor_cadence')}
<p>Keep structure only. The reference brand's copy, photos, logo, reviews, and offers stay with that brand.</p>
</section>'''

    step2 = f'''<section><h2>Step 2. Map the flows</h2>
{table(
    ('Flow', 'Trigger', 'Filters', 'Emails and delays', 'Source'),
    [
        ('Welcome', 'Added to list, your main subscriber list', 'None by default', 'Email 1 immediately; email 2 after 3 days; email 3 after 4 more days', src('S-KL-WELCOME')),
        ('Browse abandonment', 'Viewed Product', 'Placed Order zero times since starting this flow; Started Checkout zero times since starting this flow; not in this flow in the last 30 days; Added to Cart zero times since starting this flow if you run an Added to Cart flow', '1 email, at least 1 hour after the view', src('S-KL-BROWSE')),
        ('Abandoned cart', 'Started Checkout', 'Placed Order zero times since starting this flow; optionally not in the flow in the last X days', 'Email 1 after 2 to 4 hours, pre-built flows use 4 hours; email 2 after 20 to 48 hours; email 3 optional, after another delay', src('S-KL-CART')),
        ('Post-purchase', 'Placed Order', 'Split on new vs returning: Placed Order equals 1 over all time', 'Thank you with no delay recommended; review request; cross-sell, timed around delivery', src('S-KL-POST')),
        ('Win-back', 'Placed Order', 'Placed Order zero times since starting this flow', 'First delay a little longer than your average time between orders; 3 emails, spaced by time delays', src('S-KL-WINBACK')),
    ],
    'Klaviyo triggers, filters, and delays for the five flows.',
)}
<ul>
<li>Welcome: keep email and SMS welcome flows separate. {src('S-KL-WELCOME')}.</li>
<li>Abandoned cart: for big-ticket items, a longer delay can work better. Some integrations sync once an hour, so keep the first delay at 1 hour 15 minutes or more if you need a short delay. Turn off the store platform's default abandoned cart emails. {src('S-KL-CART')}.</li>
<li>Added to Cart and Started Checkout: Klaviyo recommends both as separate flows. Add Started Checkout zero times since starting this flow to the Added to Cart flow. {src('S-KL-CART')}.</li>
<li>Browse abandonment is a lighter touchpoint than abandoned cart. Leave Smart Sending on for browse emails. {src('S-KL-BROWSE')}.</li>
<li>Post-purchase: keep order and shipping confirmations in separate transactional flows. Time review and cross-sell emails around your shipping window. {src('S-KL-POST')}.</li>
<li>Win-back: segment customers with at least 2 orders in the last 2 years, export, and average the Average Time Between Orders column. Keep win-back to three emails per person. {src('S-KL-WINBACK')}.</li>
<li>Smart Sending skips a marketing email if the person got another marketing email inside the window, 16 hours by default. Skipped messages are not rescheduled. {src('S-KL-SMART')}.</li>
</ul>
{figure('02-flow-filters.webp')}
<h3>Job of each email</h3>
{table(
    ('Email', 'Job', 'Content to include', 'Source'),
    [
        ('Welcome 1', 'Introduce the brand, deliver the signup offer', 'Brand promise, offer or code, one CTA', src('S-KL-WELCOME')),
        ('Welcome 2', 'Build trust', 'Story, how the product works, reviews', src('S-KL-WELCOME')),
        ('Welcome 3', 'Drive the first order', 'Best sellers, offer reminder', src('S-KL-WELCOME')),
        ('Browse 1', 'Bring the shopper back to the product viewed', 'The viewed product and one button', src('S-KL-BROWSE') + ', ' + src('X-OHIMAI')),
        ('Cart 1', 'Remind', 'Cart items with image, title, quantity, and price, plus a Return to Cart button', src('S-KL-CART')),
        ('Cart 2', 'Answer objections', 'Shipping, returns, guarantee, reviews', src('S-KL-CART')),
        ('Cart 3', 'Last reminder, offer only if planned', 'Offer with end date, or proof', src('S-KL-CART')),
        ('Post-purchase 1', 'Thank the customer', 'Thanks, what happens next, split new vs returning', src('S-KL-POST')),
        ('Post-purchase 2', 'Ask for a review', 'Review link, no incentive for a positive review', src('S-KL-POST')),
        ('Post-purchase 3', 'Cross-sell', 'Related or best-selling products', src('S-KL-POST')),
        ('Win-back 1', 'Light touch', '3 to 6 best sellers or new releases, incentive', src('S-KL-WINBACK')),
        ('Win-back 2', 'Reminder with urgency', 'Incentive reminder, end date, different products', src('S-KL-WINBACK')),
        ('Win-back 3', 'Last call', 'Final CTA, preference link, prominent unsubscribe', src('S-KL-WINBACK')),
    ],
    'Job and content for each email in the five flows.',
)}
{extra_prompt('winback_timing')}
<p>Klaviyo suggests holding back a welcome discount until the first few emails have had a chance to convert: split on Has Placed Order at least once since starting this flow and put the coupon email on the NO path. {src('S-KL-WELCOME')}.</p>
<h3>Flow map prompt</h3>
<p>Attach screenshots of the references from Step 1, grouped by flow.</p>
{pre('flow')}
{copy_btn('flow')}
{figure('02-flow-map.webp')}
{figure('02-reference-patterns.webp')}
{extra_prompt('reference_patterns')}
{extra_prompt('customer_scenarios')}
</section>'''

    step3 = f'''<section><h2>Step 3. Write subject lines and body copy</h2>
{table(
    ('Element', 'Rule', 'Source'),
    [
        ('Subject line', 'Say what the email is. Do not start with Re: or Fwd: unless it is a real reply or forward', src('S-GMAIL')),
        ('Sender name', 'A real name or brand name, with no emoji or symbols added to imply verification', src('S-GMAIL')),
        ('Preview text', 'Write it for every email; it shows next to the subject in the inbox', src('S-MJML') + ', ' + src('S-KL-WINBACK')),
        ('Voice', 'Give the model past sends so it follows your design choices and segments', src('X-KOSTN')),
        ('Browse email', 'Show the product viewed and one button', src('X-OHIMAI')),
        ('Win-back 3', 'Include a prominent unsubscribe link', src('S-KL-WINBACK')),
    ],
    'Copy rules for lifecycle emails.',
)}
<h3>Copy prompt</h3>
{pre('copy')}
{copy_btn('copy')}
{figure('03-copy-deck.webp')}
{figure('03-inbox-subjects.webp')}
{extra_prompt('subject_variants')}
{extra_prompt('copy_claim_check')}
<h3>Subject line starters by flow</h3>
<p>Fill the brackets with your own product, offer, and brand facts.</p>
{table(
    ('Flow', 'Subject line pattern', 'Preview text pattern'),
    [
        ('Welcome 1', 'Welcome to [brand]: your [offer] is inside', 'Here is how to use your code'),
        ('Welcome 2', 'Why we made [product]', 'The problem we kept running into'),
        ('Welcome 3', 'Our best sellers, picked for you', 'Start with the one most customers reorder'),
        ('Browse 1', 'Still thinking about [product]?', 'Take another look'),
        ('Cart 1', 'You left [product] in your cart', 'Your cart is saved'),
        ('Cart 2', 'Questions about [product]?', 'Shipping, returns, and what customers say'),
        ('Cart 3', 'Your cart expires soon', 'Last reminder for [product]'),
        ('Post-purchase 1', 'Thank you for your order', 'What happens next'),
        ('Post-purchase 2', 'How is [product] working for you?', 'Tell us in one minute'),
        ('Post-purchase 3', 'Pairs well with [product]', 'What customers buy next'),
        ('Win-back 1', 'We saved something for you', '[offer] on your next order'),
        ('Win-back 2', 'Your [offer] ends [date]', 'Plus what is new since your last order'),
        ('Win-back 3', 'Should we keep sending these?', 'Last call, or update your preferences'),
    ],
    'Subject line and preview text starters for each email.',
)}
{extra_prompt('welcome_voice')}
{extra_prompt('plain_text_version')}
</section>'''

    step4 = f'''<section><h2>Step 4. Design and build the emails</h2>
<h3>Hero images in Nano Banana 3</h3>
<p>Settings: model {code('gemini-nano-banana-3')}, aspect_ratio 16:9, image_size 2K. 16:9 at 2K is 2720 x 1530 px. {src('S-GEMINI-IMG')}.</p>
<p>Resize to 1200 px wide for a 600 px email shown at 2x. Keep each image at 1 MB or smaller. {src('S-KL-IMAGES')}. Attach 2 to 4 real product photos.</p>
{pre('hero')}
{copy_btn('hero')}
{figure('04-hero-inputs.webp')}
<p>Keep headlines, prices, and buttons as live text in the HTML. Outlook and Apple Mail can block images, which is why alt text matters. {src('S-KL-IMAGES')}.</p>
{extra_prompt('cross_sell_image')}
{figure('04-hero-set.webp')}
{extra_prompt('hero_alt_check')}
<h3>Section plan</h3>
<p>Plan each email as an ordered list of sections before writing MJML. {src('X-DIEGO')}.</p>
{table(
    ('Section', 'MJML components', 'Notes'),
    [
        ('Preview text', 'mj-preview in mj-head', 'Sets the inbox preview text. ' + src('S-MJML')),
        ('Logo', 'mj-section, mj-image', 'Real logo file, linked to the homepage'),
        ('Hero', 'mj-hero or mj-image', 'Hero image from the prompt above, with alt text'),
        ('Headline and body', 'mj-text', 'Live text'),
        ('Product block', 'mj-section with mj-column', 'Cart items, viewed product, or recommendations'),
        ('Proof', 'mj-text', 'Approved review, word for word'),
        ('CTA', 'mj-button', 'One primary button'),
        ('Footer', 'mj-text', 'Postal address, unsubscribe, preferences'),
    ],
    'Section order and MJML components for one email.',
)}
{figure('04-section-plan.webp')}
{extra_prompt('section_plan')}
<h3>MJML prompt</h3>
{pre('mjml')}
{copy_btn('mjml')}
<p>Klaviyo's pre-built abandoned cart emails include a dynamic block with each item's image, title, quantity, and price, and a Return to Cart button. Save those blocks before editing or swapping the template. Browse abandonment emails use a Static block with event.ImageURL, event.Name, event.Price, and event.URL. {src('S-KL-CART')}, {src('S-KL-BROWSE')}.</p>
<p>The unsubscribe URL tag {{% unsubscribe_link %}} goes in the href. {{% unsubscribe %}} prints a full link. {src('S-KL-UNSUB')}.</p>
{figure('04-browse-cart.webp')}
<h3>MJML skeleton</h3>
<p>Starting file for a welcome email, from MJML components. {src('S-MJML')}.</p>
{pre('skeleton')}
{copy_btn('skeleton')}
{figure('04-welcome-desktop-mobile.webp')}
<p>MJML 5 turns off mj-include by default. {src('S-MJML')}.</p>
{pre('compile')}
{copy_btn('compile')}
{extra_prompt('remaining_mjml')}
{figure('04-post-purchase.webp')}
{figure('04-winback-mobile.webp')}
{figure('04-remaining-mobile.webp')}
<h3>Design route through Figma</h3>
<p>Klaviyo's Claude workflow offers an alternate route: build the email in Claude Design, convert it to HTML, import it into Figma with the HTML to Design plug-in, edit in Figma, then export layers with the Klaviyo plug-in into a new email or flow. Leave Klaviyo's unsubscribe and manage-preferences blocks in place. {src('S-KL-CLAUDE')}.</p>
<p>Practitioners also connect Figma and Klaviyo to Claude Code through MCP and build new emails from approved base templates. {src('X-PAUL')}, {src('X-NICOLAS-FIGMA')}.</p>
<h3>Fix one thing</h3>
<p>Change one element per follow-up so the rest of the email stays as approved.</p>
{pre('fix')}
{copy_btn('fix')}
{figure('04-fix-one-change.webp')}
{extra_prompt('mobile_email_review')}
</section>'''

    step5 = f'''<section><h2>Step 5. Set up Klaviyo, test, and turn on</h2>
<h3>Before building flows</h3>
<ol>
<li>Set up a branded sending domain. Klaviyo accounts start on a shared domain that shows via klaviyomail.com next to the sender. A branded domain lets inbox providers verify the sender and pass DMARC. DNS changes can take up to 48 hours. {src('S-KL-DOMAIN')}.</li>
<li>Gmail and Yahoo require SPF or DKIM for all senders. Bulk senders, more than 5,000 messages a day to personal Gmail accounts, need SPF and DKIM, DMARC, and one-click unsubscribe. {src('S-GMAIL')}, {src('S-YAHOO')}.</li>
<li>Keep double opt-in on for the main list. Klaviyo turns it on by default for every list. {src('S-KL-WELCOME')}.</li>
<li>If you connect Claude to Klaviyo, keep write and delete actions on Needs approval. {src('S-KL-CLAUDE')}.</li>
</ol>
<h3>Import each email</h3>
<ol>
<li>Go to Content, Templates, open the Email: saved tab, and click Create, Import email template. {src('S-KL-HTML')}.</li>
<li>Name the template, then upload the compiled HTML file or paste the HTML. {src('S-KL-HTML')}.</li>
<li>Marketing templates must include an unsubscribe link: {{% unsubscribe %}}, or {{% unsubscribe_link %}} in the href of your own link. {src('S-KL-HTML')}.</li>
<li>Upload local images as a zip whose file names match the HTML, each 10 MB or smaller, or host them and use full URLs. {src('S-KL-HTML')}.</li>
<li>For hidden preview text in custom HTML, Klaviyo gives this block to place right after the opening body tag. {src('S-KL-HTML')}.</li>
</ol>
{pre('preview')}
{copy_btn('preview')}
<p>MJML writes the preview text from mj-preview, so use this block only if the compiled HTML lacks it.</p>
{figure('05-import-package.webp')}
{extra_prompt('import_package')}
<h3>Build each flow</h3>
<ol>
<li>Welcome: Flows, Create flow, pick a welcome series from the library or build your own with the Added to list trigger and your main list. Set email 1 right after the trigger, email 2 after a 3-day delay, email 3 after a 4-day delay. {src('S-KL-WELCOME')}.</li>
<li>Browse abandonment: trigger Viewed Product, add the filters in the flow map, add a time delay of at least 1 hour, then the email. {src('S-KL-BROWSE')}.</li>
<li>Abandoned cart: pick a pre-built abandoned cart flow so the dynamic cart block works. Trigger Started Checkout, add Placed Order zero times since starting this flow, set the first delay to 4 hours, then email 1, a delay of 20 to 48 hours, email 2, and optionally email 3. {src('S-KL-CART')}.</li>
<li>Post-purchase: Build your own, trigger Placed Order. Add a thank-you email with no delay, then delays and the review request and cross-sell emails. Split new vs returning customers with Placed Order equals 1 over all time. {src('S-KL-POST')}.</li>
<li>Win-back: trigger Placed Order, filter Placed Order zero times since starting this flow, set the first delay a little longer than your average buying cycle, then 3 emails with delays between them. {src('S-KL-WINBACK')}.</li>
<li>For each email, set the subject line, preview text, and sender, then pick the imported template. {src('S-KL-WINBACK')}.</li>
<li>Pause the welcome series, set it to manual, before importing an old list, or imported contacts get scheduled for the first email. {src('S-KL-WELCOME')}.</li>
</ol>
{figure('05-dynamic-preview.webp')}
{extra_prompt('klaviyo_flow_setup')}
<h3>Preview and test</h3>
<ol>
<li>In each flow email, click Preview. Check Desktop and Mobile. {src('S-KL-PREVIEW')}.</li>
<li>For event-triggered flows, step through recent events so cart items and viewed products fill in. {src('S-KL-PREVIEW')}, {src('S-KL-FLOWTEST')}.</li>
<li>Send a test to your own inbox and teammates. Unsubscribe and preferences links are placeholders in test sends, so check them with a live send to a test profile you control. {src('S-KL-PREVIEW')}, {src('S-KL-UNSUB')}.</li>
<li>Use the flow trigger preview to check who enters each flow. To see who reaches a message without sending it, set the message to Manual and watch Needs Review. {src('S-KL-FLOWTEST')}.</li>
<li>When ready, click Review and turn on, or Update status, choose Live, and Save. Messages left in draft do not send. {src('S-KL-FLOWS')}.</li>
</ol>
{figure('05-post-desktop-mobile.webp')}
<h3>Naming</h3>
{pre('naming')}
{copy_btn('naming')}
<p>Use the same name for the MJML file, the HTML file, and the Klaviyo template.</p>
{figure('05-file-naming.webp')}
<h3>QA before turning on</h3>
{table(
    ('Check', 'Pass condition', 'Source'),
    [
        ('Subject line', 'Matches the email content; no Re: or Fwd:', src('S-GMAIL')),
        ('Preview text', 'Shows in the inbox preview, not body text', src('S-MJML')),
        ('Dynamic blocks', 'Cart items, viewed product, and links fill in with a real event', src('S-KL-PREVIEW')),
        ('Links', 'Every button and link opens the right page', src('S-KL-PREVIEW')),
        ('Unsubscribe', 'Visible link in the footer; live test opens the unsubscribe page', src('S-KL-UNSUB')),
        ('Images', '1200 px wide for full-width hero, 1 MB or smaller, alt text on each', src('S-KL-IMAGES')),
        ('HTML size', 'Under 102 KB', src('S-KL-CLIP')),
        ('Mobile', 'Layout holds in the Mobile preview', src('S-KL-PREVIEW')),
        ('Filters', 'Buyers are skipped in cart and browse flows', src('S-KL-CART') + ', ' + src('S-KL-BROWSE')),
        ('Status', 'Every message is Live, not left in draft', src('S-KL-FLOWS') + ', ' + src('X-AGENTIC')),
        ('Offers', 'Flow discounts do not clash with a sitewide sale', src('X-AGENTIC')),
    ],
    'QA checks before turning lifecycle flows on.',
)}
{figure('05-qa-checklist.webp')}
{extra_prompt('email_qa')}
<h3>Deliverability and compliance</h3>
{table(
    ('Rule', 'What it says', 'What to do', 'Source'),
    [
        ('Authentication, all senders', 'SPF or DKIM', 'Authenticate the sending domain', src('S-GMAIL') + ', ' + src('S-YAHOO')),
        ('Authentication, bulk senders', 'SPF and DKIM, DMARC p=none or stronger, From domain aligned with SPF or DKIM', 'Set up a branded sending domain and DMARC', src('S-GMAIL') + ', ' + src('S-YAHOO') + ', ' + src('S-KL-DOMAIN')),
        ('Spam rate', 'Gmail: keep below 0.10% and never reach 0.30%. Yahoo: below 0.3%', 'Watch Postmaster Tools; make unsubscribing easy', src('S-GMAIL') + ', ' + src('S-YAHOO')),
        ('One-click unsubscribe', 'Bulk senders: one-click unsubscribe plus a visible unsubscribe link in the body', 'Klaviyo adds one-click unsubscribe headers to every email; keep the footer link', src('S-GMAIL') + ', ' + src('S-YAHOO') + ', ' + src('S-KL-UNSUB')),
        ('Opt-out timing', 'Yahoo: honor unsubscribes within 2 days. CAN-SPAM: within 10 business days', 'Keep the unsubscribe link working in every marketing email', src('S-YAHOO') + ', ' + src('S-KL-UNSUB')),
        ('Consent', 'Send only to people who asked for the email', 'Use signup forms and double opt-in', src('S-YAHOO') + ', ' + src('S-KL-WELCOME')),
    ],
    'Deliverability and compliance rules for lifecycle email.',
)}
{figure('05-compliance.webp')}
{extra_prompt('delivery_setup')}
</section>'''

    limits = f'''<section><h2>Limitations</h2>
{table(
    ('Issue', 'What to do', 'Source'),
    [
        ('Gmail clips emails over about 102 KB on desktop, and less on some mobile apps', 'Keep HTML lean; reuse styles; keep images hosted', src('S-KL-CLIP')),
        ('Some store integrations sync checkout events once an hour', 'Keep the first cart delay at 1 hour 15 minutes or more', src('S-KL-CART')),
        ('Smart Sending can skip a flow email sent within 16 hours of another marketing email', 'Space flows, or turn Smart Sending off for a message on purpose', src('S-KL-SMART')),
        ('Browse abandonment only reaches identified visitors', 'Grow the share of visitors Klaviyo can identify before tuning browse copy', src('S-KL-BROWSE') + ', ' + src('X-MARK')),
        ('Reference libraries differ in access', 'Inboox.ai needs an account. SaaSFrame Email Flows is a paid SaaS email library', catalog_link('inboox-ai') + ', ' + catalog_link('saasframe-email-flows')),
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
<li><a href="/guides/static-meta-ad-workflow/">Static Meta ad workflow</a></li>
<li><a href="/guides/email-marketing-examples/">Email marketing examples</a></li>
<li><a href="/guides/email-inspiration-by-campaign/">Email inspiration by campaign</a></li>
<li><a href="/libraries/emails/">Emails library</a></li>
{catalog_items}
</ul>
</section>'''

    fragment = job + models + chain + step1 + step2 + step3 + step4 + step5 + limits + sources
    guard(fragment)
    for cell in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', fragment, flags=re.S):
        text = re.sub(r'<[^>]+>', '', cell).strip()
        if not text or text in {'-', '—', '–', 'n/a', 'N/A', 'NA'}:
            raise SystemExit('lifecycle-email-workflow table has a blank or placeholder cell')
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
        '- Email marketing examples: /guides/email-marketing-examples/',
        '- Email inspiration by campaign: /guides/email-inspiration-by-campaign/',
        '- Emails library: /libraries/emails/',
        '',
    ]
    return '\n'.join(lines)


def howto_schema():
    steps = [
        ('Pull lifecycle references', 'Collect 3 to 5 reference emails per position from catalog libraries and log subject line, section order, offer, proof, and CTA.'),
        ('Map the flows', 'Write a flow map for welcome, browse abandonment, abandoned cart, post-purchase, and win-back, with triggers, filters, and delays.'),
        ('Write subject lines and body copy', 'Write subject line, preview text, body copy, and CTA for every email in the flow map.'),
        ('Design and build the emails', 'Make hero images in Nano Banana 3, then build each email in MJML and compile it to HTML.'),
        ('Set up Klaviyo, test, and turn on', 'Import the HTML, build the five flows, preview and test, then set messages live.'),
    ]
    step_ids = ('step-1', 'step-2', 'step-3', 'step-4', 'step-5')
    return {
        '@type': 'HowTo',
        'name': 'Lifecycle email workflow',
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
        'defaultChatModel': 'claude-opus-5-6',
        'defaultImageModel': 'gemini-nano-banana-3',
        'libraries': LIBRARY_SLUGS,
        'flows': {
            'welcome': 3,
            'browseAbandonment': 1,
            'abandonedCart': 3,
            'postPurchase': 3,
            'winBack': 3,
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
        first = text.splitlines()[0]
        if first not in markdown and L.E(first) not in markdown:
            raise SystemExit(f'lifecycle-email-workflow markdown is missing prompt {key}')
        if L.E(first) not in body:
            raise SystemExit(f'lifecycle-email-workflow HTML is missing prompt {key}')
    return body, [
        L.item_list('Email libraries that start this playbook', entries),
        howto_schema(),
    ], markdown, ''


PAGE = {
    'path': PATH,
    'nav': 'Lifecycle email workflow',
    'quick_heading': 'Reference libraries',
    'quick_answer': 'Start with these email libraries. Each card opens that catalog listing.',
    'related_heading': 'Related guides',
    'title': 'Lifecycle email workflow',
    'h1': 'Lifecycle email workflow: from reference library to sendable emails',
    'meta': 'Make finished lifecycle emails from Really Good Emails, Milled, and Email Love references: flow timing, copy prompts, MJML builds, and Klaviyo setup.',
    'answer': 'This playbook makes a finished set of lifecycle emails from catalog references, then sets them up as Klaviyo flows.',
    'updated': '2026-12-31',
    'related': [
        ('/workflows/', 'AI content workflows'),
        ('/guides/ai-ugc-ad-workflow/', 'AI UGC ad workflow'),
        ('/guides/static-meta-ad-workflow/', 'Static Meta ad workflow'),
        ('/guides/ai-landing-page-workflow/', 'AI landing page workflow'),
        ('/guides/email-marketing-examples/', 'Email marketing examples'),
        ('/guides/email-inspiration-by-campaign/', 'Email inspiration by campaign'),
        ('/libraries/emails/', 'Emails library'),
    ],
    'build': build,
    'deck': 'From catalog lifecycle emails to sendable Klaviyo flows, with copy-paste prompts.',
    'json': True,
}
