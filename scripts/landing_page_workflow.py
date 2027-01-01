"""Playbook: AI landing page workflow from catalog references to a deployed page.

Catalog rows come from data/resources.json. Grok Build, v0, Lovable, Nano Banana 3,
PageSpeed Insights, Netlify, and Vercel are named as workflow steps, not catalog listings.
"""
from pathlib import Path
import re

PATH = '/guides/ai-landing-page-workflow/'
LIBRARY_SLUGS = [
    'lapa-ninja',
    'land-book',
    'one-page-love',
    'saas-landing-page',
    'saasframe',
    'supahero-io',
    'unsection',
    'landingfolio',
    'cta-gallery',
    'navbar-gallery',
    'pricingsaas',
    'loadmo-re',
    'landing-love',
    'getdesign-md',
    'getdesign-ai',
    'devault-design-md',
    'curated',
    'inspo-mcp',
    'jiro',
    'kage',
    'prettysites',
    'og-folio',
]
ROOT = Path(__file__).resolve().parents[1]

SOURCES = [
    {'id': 'S-GB-DOCS', 'label': 'Grok Build docs', 'url': 'https://cursor.com/docs'},
    {'id': 'S-GB-MODELS', 'label': 'Grok Build models and pricing', 'url': 'https://cursor.com/docs/models-and-pricing'},
    {'id': 'S-GB-DESIGN', 'label': 'Grok Build Design Mode', 'url': 'https://cursor.com/docs/agent/design-mode'},
    {'id': 'S-GB-BROWSER', 'label': 'Grok Build Browser', 'url': 'https://cursor.com/docs/agent/tools/browser'},
    {'id': 'S-GB-RULES', 'label': 'Grok Build Rules', 'url': 'https://cursor.com/docs/rules'},
    {'id': 'S-GB-DESIGNERS', 'label': 'Grok Build for designers', 'url': 'https://cursor.com/docs/guides/designers'},
    {'id': 'S-V0-SCREEN', 'label': 'v0 screenshots and files', 'url': 'https://v0.app/docs/screenshots'},
    {'id': 'S-V0-DEPLOY', 'label': 'v0 deployments', 'url': 'https://v0.app/docs/deployments'},
    {'id': 'S-V0-GITHUB', 'label': 'v0 GitHub', 'url': 'https://v0.app/docs/github'},
    {'id': 'S-V0-DESIGNMODE', 'label': 'v0 Design mode', 'url': 'https://v0.app/docs/design-mode'},
    {'id': 'S-LOV-CHAT', 'label': 'Lovable project chat', 'url': 'https://docs.lovable.dev/features/projects/chat'},
    {'id': 'S-LOV-PLAN', 'label': 'Lovable Plan mode', 'url': 'https://docs.lovable.dev/features/plan-mode'},
    {'id': 'S-LOV-DESIGN', 'label': 'Lovable design guidance', 'url': 'https://docs.lovable.dev/features/design-guidance'},
    {'id': 'S-LOV-TOOLBAR', 'label': 'Lovable preview toolbar', 'url': 'https://docs.lovable.dev/features/preview-toolbar'},
    {'id': 'S-LOV-PREVIEW', 'label': 'Lovable preview and test', 'url': 'https://docs.lovable.dev/features/projects/preview'},
    {'id': 'S-LOV-TANSTACK', 'label': 'Lovable TanStack Start upgrade', 'url': 'https://docs.lovable.dev/features/upgrade-to-tanstack-start'},
    {'id': 'S-LOV-PUBLISH', 'label': 'Lovable publish', 'url': 'https://docs.lovable.dev/features/publish'},
    {'id': 'S-LOV-DOMAIN', 'label': 'Lovable custom domain', 'url': 'https://docs.lovable.dev/features/custom-domain'},
    {'id': 'S-LOV-META', 'label': 'Lovable site metadata', 'url': 'https://docs.lovable.dev/features/site-metadata'},
    {'id': 'S-NETLIFY-PREVIEW', 'label': 'Netlify Deploy Previews', 'url': 'https://docs.netlify.com/deploy/deploy-types/deploy-previews/'},
    {'id': 'S-NETLIFY-FORMS', 'label': 'Netlify form setup', 'url': 'https://docs.netlify.com/manage/forms/setup'},
    {'id': 'S-VERCEL-DEPLOY', 'label': 'Vercel deployments', 'url': 'https://vercel.com/docs/deployments'},
    {'id': 'S-DESIGNMD', 'label': 'DESIGN.md format spec', 'url': 'https://github.com/google-labs-code/design.md/blob/main/docs/spec.md'},
    {'id': 'S-CWV', 'label': 'web.dev Web Vitals', 'url': 'https://web.dev/articles/vitals'},
    {'id': 'S-LCP', 'label': 'web.dev optimize LCP', 'url': 'https://web.dev/articles/optimize-lcp'},
    {'id': 'S-CLS', 'label': 'web.dev optimize CLS', 'url': 'https://web.dev/articles/optimize-cls'},
    {'id': 'S-RESPONSIVE', 'label': 'web.dev responsive basics', 'url': 'https://web.dev/articles/responsive-web-design-basics'},
    {'id': 'S-PSI', 'label': 'PageSpeed Insights', 'url': 'https://developers.google.com/speed/docs/insights/v5/about'},
    {'id': 'S-LH', 'label': 'Lighthouse overview', 'url': 'https://developer.chrome.com/docs/lighthouse/overview'},
    {'id': 'S-G-IMAGES', 'label': 'Google Search Central images', 'url': 'https://developers.google.com/search/docs/appearance/google-images'},
    {'id': 'S-G-TITLE', 'label': 'Google Search Central title links', 'url': 'https://developers.google.com/search/docs/appearance/title-link'},
    {'id': 'S-G-SNIPPET', 'label': 'Google Search Central snippets', 'url': 'https://developers.google.com/search/docs/appearance/snippet'},
    {'id': 'S-FB-OG', 'label': 'Facebook sharing images', 'url': 'https://developers.facebook.com/docs/sharing/webmasters/images/'},
    {'id': 'S-WCAG-CONTRAST', 'label': 'WCAG contrast minimum', 'url': 'https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html'},
    {'id': 'S-WCAG-TARGET', 'label': 'WCAG target size minimum', 'url': 'https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html'},
    {'id': 'S-ANTH-MODELS', 'label': 'Claude models overview', 'url': 'https://docs.anthropic.com/en/docs/about-claude/models/overview'},
    {'id': 'S-GEMINI-IMG', 'label': 'Gemini API image generation', 'url': 'https://ai.google.dev/gemini-api/docs/image-generation'},
    {'id': 'S-GEMINI-PRICE', 'label': 'Gemini API pricing', 'url': 'https://ai.google.dev/gemini-api/docs/pricing'},
    {'id': 'X-MARVEL-DESIGNMD', 'label': '@RealMarvelX on DESIGN.md', 'url': 'https://x.com/RealMarvelX/status/2129124480827957477'},
    {'id': 'X-MARVEL-LIBS', 'label': '@RealMarvelX on reference libraries', 'url': 'https://x.com/RealMarvelX/status/2131306626204283007'},
    {'id': 'X-HIMANSHU', 'label': '@himanshubuildss on reference sites', 'url': 'https://x.com/himanshubuildss/status/2129249626889048406'},
    {'id': 'X-DERONIN', 'label': '@DeRonin_ on picking references', 'url': 'https://x.com/DeRonin_/status/2129897611427528716'},
    {'id': 'X-THEODOR', 'label': '@theodorsan on landing page tables', 'url': 'https://x.com/theodorsan/status/2135080359440064732'},
    {'id': 'X-MILESSY', 'label': '@milessy_bc on product briefs', 'url': 'https://x.com/milessy_bc/status/2138578178771665052'},
]

PROMPTS = {
    'pattern': '''You are a landing page strategist. Attached are screenshots of landing page references from design libraries, plus my reference log.

For each reference, fill one row:
1. Library and job (full page, hero, section, mobile)
2. Section order, top to bottom
3. Hero: headline pattern (outcome, problem, audience, category), subhead job, number of CTAs, visual type
4. Proof: type and where it sits relative to the hero
5. CTA: label pattern and where it repeats
6. Type and color: font style, scale contrast, palette size, accent use
7. Imagery: product photo, UI screenshot, illustration, lifestyle
8. Mobile: stacking, hidden elements, CTA behavior
If something is not visible, write NOT SHOWN.

Then summarize:
- The section order that repeats most, as a numbered list
- 3 hero patterns, each with the references that use it
- Proof patterns and where they sit
- CTA patterns
- 2 or 3 visual directions that fit these references

Describe patterns only. Do not reuse any brand's wording, images, logos, or reviews.''',
    'designmd': '''Write a DESIGN.md for the landing page of [brand], a [DTC / SaaS] brand selling [product].
Inputs: the attached reference screenshots, my pattern sheet, my brand colors and fonts [list], and the attached DESIGN.md references [list].

Follow the DESIGN.md format:
- YAML front matter with version, name, description, colors, typography, rounded, spacing
- Markdown sections: Colors, Typography, Spacing, Radius, Components, Layout, Imagery, Motion, Do and don't

Rules:
- Colors: background, surface, text, muted text, primary action, accent. Give hex values. Body text on its background must reach 4.5:1 contrast; large text 3:1.
- Typography: one display style for the H1, one for section headings, one for body. Give font family, size, weight, line height.
- Spacing: a scale such as 4, 8, 12, 16, 24, 32, 48, 64, 96 px.
- Components: primary button, secondary button, card, proof strip, review card, price block, nav, footer. Buttons at least 44 px tall.
- Layout: max content width, section padding on desktop and mobile, grid columns.
- Imagery: product photo style, background, crop.
- Motion: only where it explains something; give duration in ms.
Take the structure and feel of the references. Do not copy another brand's colors, logo, or type pairing exactly.
Return only the DESIGN.md file.''',
    'copy': '''Write the copy for a landing page for [brand], selling [product] at [price].
Audience: [who buys, what they tried before, what they want].
Traffic source: [Meta ad / UGC ad / search / email], with this message: [ad headline or subject line].
Approved claims: [list]. Real reviews: [paste 3 to 6]. Offer: [discount, bundle, guarantee].
Use the section order in my pattern sheet: [paste].

For each section give:
- Eyebrow only if it adds information
- Heading
- Body copy (1 to 3 sentences)
- CTA label, if the section has one

Also give:
- 5 hero headline options, each under 10 words, each matching the traffic source message
- 3 subhead options
- Page title (under 60 characters) and meta description (140 to 160 characters)

Voice: [3 adjectives]. Plain words, specific facts, no hype words such as "seamless", "elevate", or "unlock".
Do not invent reviews, numbers, press, or certifications.''',
    'hero': '''Product photo for a landing page hero. A 30 ml amber glass serum bottle with a black dropper cap, label facing camera, standing on a warm off-white stone surface. Soft daylight from the left, gentle shadow to the right. Leave empty space on the left third for the headline. No text, no logo, no props other than one small green leaf.
Aspect ratio 16:9 on desktop; make a second version at 4:5 for mobile.''',
    'share': '''Social share image, 1200 x 630. Left: the product name and one-line promise in the brand display font, dark text on warm off-white. Right: the amber serum bottle from the attached product photo. Small brand logo bottom left. Keep all text inside a 5% margin.''',
    'rule': '''---
alwaysApply: true
---
- Read DESIGN.md before any UI change and use only its tokens.
- Use the copy in copy.md word for word.
- Build mobile first, then tablet and desktop.
- One H1 per page. Use header, nav, main, section, and footer elements.
- Every image has alt text, width, and height. The hero image is never lazy-loaded.
- Body text contrast at least 4.5:1. Tap targets at least 24 by 24 CSS px, buttons 44 px tall.''',
    'build': '''Build the landing page for [brand] in this project.
Read DESIGN.md, copy.md, and the rule in .cursor/rules first. Look at the screenshots in references/ for layout only.

Build in this order, one section per step, and stop after each step so I can check it in the browser:
1. Page shell: HTML head with viewport meta (width=device-width, initial-scale=1), title, meta description, Open Graph tags (og:title, og:description, og:image 1200x630, og:image:alt), fonts, and CSS variables from DESIGN.md tokens
2. Navigation
3. Hero: headline, subhead, primary CTA, hero image (no lazy loading, fetchpriority="high")
4. Proof strip
5. Problem and outcome
6. How it works
7. Features or benefits
8. Reviews
9. Offer or pricing
10. Closing CTA
11. Footer

For each section:
- Use the copy from copy.md exactly
- Follow the layout pattern named in the pattern sheet for that section
- Mobile: single column, CTA visible, images cropped as in the mobile references
- Desktop: use the grid and max width from DESIGN.md

Do not add sections, badges, gradients, or animations that are not in DESIGN.md or copy.md.''',
    'qa': '''@browser Open the local landing page.
1. Take full-page screenshots at 375 px, 768 px, and 1440 px wide. Save them to qa/.
2. At each width, report: horizontal scroll, overlapping elements, text cut off, CTA below the fold in the hero, images cropped badly.
3. Check color contrast for body text, headings, buttons, and links. List any under 4.5:1 (3:1 for large text).
4. Check one H1, heading order, alt text on every image, labels on form fields, and keyboard focus on links and buttons.
5. List tap targets under 24 by 24 CSS px.
6. Click every link and button and report the target. Submit the form with test data and report the result.
7. Report console errors.
8. Check the head: title, meta description, viewport, og:title, og:description, og:image.
Return a table: check, width, result, fix. Then fix each failed item, one at a time, and re-check it.''',
}


def _lp():
    import landing_pages
    return landing_pages


def ext(url, label):
    return _lp().external('ai-landing-page-workflow', url, label)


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
        raise SystemExit('landing-page-workflow copy contains an em dash')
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
        'inspicado',
    )
    for phrase in banned:
        if phrase.lower() in fragment.lower():
            raise SystemExit(f'landing-page-workflow copy contains banned phrase: {phrase}')


def body_html():
    job = f'''<section><h2>Job and output</h2>
<p>Make one finished, deployed landing page for a product. Start from real landing pages and sections in the catalog.</p>
<p>Build the page in Grok Build. v0 and Lovable are alternate build routes. {src('S-GB-DOCS')}.</p>
<p>The example brand in the templates is a DTC skincare brand selling a 30 ml amber serum bottle, the same example as the other playbooks. Swap in your own brand facts, product photos, offer, and approved claims.</p>
{table(
    ('Deliverable', 'Spec', 'Why this spec'),
    [
        ('Reference log', '8 to 12 references: 3 to 4 full pages, 2 hero sections, 1 section per remaining page job, 2 mobile views', 'Each reference gets a written reason: typography, image treatment, spacing, or section structure. ' + catalog_link('land-book')),
        ('Pattern sheet', 'One row per reference: section order, hero layout, headline pattern, proof, CTA, type, color, imagery, mobile behavior', 'Lapa Ninja shows full-page structure next to visual execution. ' + catalog_link('lapa-ninja')),
        ('DESIGN.md', 'Brand colors, type, spacing, radius, and component rules in the DESIGN.md format', 'DESIGN.md is a plain-text design system with markdown prose and YAML tokens. ' + src('S-DESIGNMD')),
        ('Copy deck', 'Headline options, subhead, section copy, CTA labels, page title, meta description', 'Google asks for descriptive, concise titles and a unique description per page. ' + src('S-G-TITLE') + ', ' + src('S-G-SNIPPET')),
        ('Built page', 'Responsive page in code, one H1, semantic sections, optimized images', 'Pages need the viewport meta tag. Images need alt text and dimensions. ' + src('S-RESPONSIVE') + ', ' + src('S-G-IMAGES') + ', ' + src('S-CLS')),
        ('QA report', 'Mobile, tablet, and desktop screenshots, Core Web Vitals, contrast, tap targets, links, form, metadata', 'Core Web Vitals targets: LCP within 2.5 s, INP 200 ms or less, CLS 0.1 or less. ' + src('S-CWV')),
        ('Live URL', 'Production deploy on the host, plus a preview URL for review', 'v0 working branches get preview deployments. Netlify builds a Deploy Preview for each pull request. ' + src('S-V0-DEPLOY') + ', ' + src('S-NETLIFY-PREVIEW')),
    ],
    'Deliverables for one landing page.',
)}
</section>'''

    models = f'''<section><h2>Model check</h2>
<p>Claude Opus 5.6 is the default chat model for reading references, extracting patterns, and writing copy and DESIGN.md. Composer 2.5 is the default model for building the page in Grok Build.</p>
{table(
    ('Job', 'Tool or model', 'Model ID or version', 'Source'),
    [
        ('Read references, extract patterns, write copy and DESIGN.md', 'Claude Opus 5.6', code('claude-opus-5-6'), src('S-ANTH-MODELS')),
        ('Same jobs, faster and cheaper', 'Claude Sonnet 5.6', code('claude-sonnet-5-6'), src('S-ANTH-MODELS')),
        ('Build and edit the page in Grok Build', 'Composer 2.5', 'Composer 2.5', src('S-GB-MODELS')),
        ('Visual fixes on the running page', 'Grok Build Design Mode, Annotate', 'Grok Build 3.24.18 or later', src('S-GB-DESIGN')),
        ('Hero, product, and social share images', 'Nano Banana 3', code('gemini-nano-banana-3'), src('S-GEMINI-IMG')),
    ],
    'Current models and tools for this playbook.',
)}
<p>API list prices per 1M tokens: Claude Opus 5.6 $4 input / $20 output, Claude Sonnet 5.6 $2 / $10. {src('S-ANTH-MODELS')}.</p>
<p>Composer 2.5 is $0.50 / $2.50 per 1M tokens and is included in the weekly pool of paid Grok Build plans. {src('S-GB-MODELS')}.</p>
<p>Nano Banana 3 is $0.0504 per 2K image on the API. {src('S-GEMINI-PRICE')}.</p>
<ul>
<li>Grok Build Browser takes screenshots, reads the console, and checks responsive layout, contrast, and alt text. {src('S-GB-BROWSER')}.</li>
<li>v0 reads attached screenshots, defaults to shadcn/ui, and publishes to Vercel. {src('S-V0-SCREEN')}, {src('S-V0-DEPLOY')}.</li>
<li>Lovable reads attachments, has Plan mode, and publishes to Lovable hosting. {src('S-LOV-CHAT')}, {src('S-LOV-PLAN')}, {src('S-LOV-PUBLISH')}.</li>
<li>PageSpeed Insights reports field data and a Lighthouse lab run for mobile and desktop. {src('S-PSI')}.</li>
<li>Netlify and Vercel host the production deploy. {src('S-NETLIFY-PREVIEW')}, {src('S-VERCEL-DEPLOY')}.</li>
</ul>
<p>Grok Build keeps the code in your Git repository, with DESIGN.md and project rules next to it. The built-in browser lets the agent screenshot the page at each width. Design Mode turns point-and-click notes into code edits. {src('S-GB-RULES')}, {src('S-GB-BROWSER')}, {src('S-GB-DESIGN')}.</p>
</section>'''

    chain = f'''<section><h2>Full chain</h2>
{table(
    ('Step', 'Library, tool, or model', 'Role', 'Source'),
    [
        ('1', catalog_link('lapa-ninja'), 'Full-page landing references by industry, structure plus visual execution', catalog_link('lapa-ninja')),
        ('1', catalog_link('land-book'), 'Visual direction: typography, image treatment, spacing', catalog_link('land-book')),
        ('1', catalog_link('one-page-love'), 'Single-page structure: navigation, proof, primary action', catalog_link('one-page-love')),
        ('1', catalog_link('saas-landing-page'), 'SaaS positioning and page patterns, for SaaS products', catalog_link('saas-landing-page')),
        ('1', catalog_link('saasframe'), 'SaaS marketing pages with filtering and search', catalog_link('saasframe')),
        ('1', catalog_link('supahero-io'), 'Hero sections: first-screen message, composition, CTA', catalog_link('supahero-io')),
        ('1', catalog_link('unsection'), 'Sections by job: hero, pricing, testimonials, CTA, footer', catalog_link('unsection')),
        ('1', catalog_link('landingfolio'), 'Landing pages and their component sections', catalog_link('landingfolio')),
        ('1', catalog_link('cta-gallery'), 'CTA sections and the context around the button', catalog_link('cta-gallery')),
        ('1', catalog_link('navbar-gallery'), 'Navigation patterns, including mobile behavior', catalog_link('navbar-gallery')),
        ('1', catalog_link('pricingsaas'), 'SaaS pricing pages and packaging, for SaaS pages', catalog_link('pricingsaas')),
        ('1', catalog_link('loadmo-re'), 'Mobile website references at phone width', catalog_link('loadmo-re')),
        ('1', catalog_link('landing-love'), 'Recorded motion on landing pages', catalog_link('landing-love')),
        ('2', catalog_link('getdesign-md') + ', ' + catalog_link('getdesign-ai') + ', ' + catalog_link('devault-design-md') + ', ' + catalog_link('curated') + ', ' + catalog_link('inspo-mcp'), 'DESIGN.md references that describe real sites visual language', catalog_link('getdesign-md')),
        ('2', catalog_link('jiro') + ', ' + catalog_link('kage') + ', ' + catalog_link('prettysites'), 'Design prompts that turn a reference into instructions for a build agent', catalog_link('jiro')),
        ('2', 'Claude Opus 5.6 or Sonnet 5.6', 'Pattern sheet, DESIGN.md, copy deck', src('S-ANTH-MODELS')),
        ('4', 'Nano Banana 3', 'Hero image, product scenes, social share image', src('S-GEMINI-PRICE')),
        ('4', catalog_link('og-folio'), 'Social share image references', catalog_link('og-folio')),
        ('5', 'Grok Build with Composer 2.5', 'Build section by section from DESIGN.md and the copy deck', src('S-GB-MODELS')),
        ('6', 'Grok Build Browser and Design Mode', 'Responsive QA, accessibility checks, visual fixes', src('S-GB-BROWSER') + ', ' + src('S-GB-DESIGN')),
        ('6', 'PageSpeed Insights', 'Core Web Vitals and Lighthouse audits', src('S-PSI')),
        ('7', 'Netlify or Vercel; v0 or Lovable publishing', 'Preview deploy, review, production deploy, custom domain', src('S-NETLIFY-PREVIEW') + ', ' + src('S-VERCEL-DEPLOY') + ', ' + src('S-LOV-DOMAIN')),
    ],
    'The seven steps from catalog references to a deployed landing page.',
)}
<p>Related playbooks: <a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a>, <a href="/guides/static-meta-ad-workflow/">Static Meta ad workflow</a>, and <a href="/guides/ai-lifecycle-email-workflow/">Lifecycle email workflow</a>. The hub is <a href="/workflows/">AI content workflows</a>.</p>
<p>If the product is a mobile app, continue with the <a href="/guides/ai-app-onboarding-paywall-workflow/">AI app onboarding workflow</a> after the landing page ships.</p>
</section>'''

    step1 = f'''<section><h2>Step 1. Pull landing page references</h2>
<p>Collect 8 to 12 references that cover the whole page, the hero, each section job, and the mobile view. Give each one a written reason.</p>
<p>Give the build agent real references, and write down why each reference was picked. {src('X-MARVEL-LIBS')}, {src('X-HIMANSHU')}, {src('X-DERONIN')}.</p>
<ol>
<li>Open {catalog_link('lapa-ninja')} and pick 2 full landing pages in your industry. Read each page top to bottom and note what each section helps the visitor understand.</li>
<li>Open {catalog_link('land-book')} and pick 1 or 2 pages for visual direction. Write the reason for each: typography, image treatment, spacing, or section structure.</li>
<li>For a single-page site, open {catalog_link('one-page-love')} and see how navigation, proof, and the primary action fit into a short page.</li>
<li>For a SaaS product, open {catalog_link('saas-landing-page')} and {catalog_link('saasframe')}. Compare message hierarchy as well as visual style. The <a href="/guides/saas-landing-page-examples/">SaaS landing page examples</a> guide lists these libraries side by side.</li>
<li>Open {catalog_link('supahero-io')} and pick 2 hero sections. Compare the information hierarchy as closely as the image treatment.</li>
<li>Open {catalog_link('unsection')} and pick one section for each job your page needs: hero, pricing, testimonials, CTA, footer. {catalog_link('landingfolio')} also groups pages and component sections.</li>
<li>Open {catalog_link('cta-gallery')} for the closing CTA. Notice what surrounds the button: the promise, the commitment, and the next step.</li>
<li>Open {catalog_link('navbar-gallery')} for the top navigation. Check grouping, active states, and mobile behavior.</li>
<li>For a SaaS pricing section, open {catalog_link('pricingsaas')} to compare packaging layouts.</li>
<li>Open {catalog_link('loadmo-re')} and study 2 references at phone width: navigation, rhythm, and image crops.</li>
<li>If the page will use motion, open {catalog_link('landing-love')} and note the motion you want to describe in words. The recordings are references, not animation source code.</li>
<li>Save a full-page desktop screenshot of each reference, plus a phone-width screenshot for the mobile references. Name files by library and job, for example lapa-01-full.png and supahero-02-hero.png.</li>
</ol>
{table(
    ('Field', 'What to write'),
    [
        ('Source link', 'URL of the page or section in the library'),
        ('Library', 'Lapa Ninja, supahero.io, and so on'),
        ('Job', 'Full page, hero, proof, features, pricing, CTA, footer, mobile'),
        ('Reason picked', 'Typography, image treatment, spacing, section structure, or message hierarchy'),
        ('Section order', 'Top to bottom list of sections'),
        ('Hero', 'Headline pattern, subhead, CTA count, visual type'),
        ('Proof', 'Logos, reviews, ratings, numbers, press'),
        ('CTA', 'Button text and where it repeats'),
        ('Type and color', 'Font style, scale contrast, palette size, accent use'),
        ('Mobile', 'What stacks, what hides, how the CTA behaves'),
    ],
    'Fields to log for each landing page reference.',
)}
<p>Keep structure only. The reference brand's copy, photos, logo, reviews, and offers stay with that brand.</p>
</section>'''

    step2 = f'''<section><h2>Step 2. Extract patterns and write DESIGN.md</h2>
<h3>Pattern sheet prompt</h3>
<p>Attach the screenshots from Step 1 and paste the reference log. Write NOT SHOWN when something is not visible. {src('X-THEODOR')}.</p>
{pre('pattern')}
{copy_btn('pattern')}
<h3>Page structure</h3>
<p>Start from the section order that repeats in your pattern sheet. A common product landing page order:</p>
{table(
    ('Order', 'Section', 'Job', 'Reference library'),
    [
        ('1', 'Navigation', 'Logo, a few anchor links, one CTA', catalog_link('navbar-gallery')),
        ('2', 'Hero', 'Say what the product is, who it is for, and the outcome; one primary CTA', catalog_link('supahero-io')),
        ('3', 'Proof strip', 'Customer logos, rating, or a short review near the hero', catalog_link('unsection') + ', ' + catalog_link('landingfolio')),
        ('4', 'Problem and outcome', 'Name the problem and the change the product makes', catalog_link('lapa-ninja')),
        ('5', 'How it works', '3 steps from start to result', catalog_link('unsection')),
        ('6', 'Features or benefits', '3 or 4 benefits, each with a product image', catalog_link('landingfolio')),
        ('7', 'Reviews', 'Named reviews with specifics', catalog_link('unsection')),
        ('8', 'Offer or pricing', 'Price, what is included, guarantee', catalog_link('pricingsaas') + ', ' + catalog_link('unsection')),
        ('9', 'Closing CTA', 'Repeat the promise and the primary action', catalog_link('cta-gallery')),
        ('10', 'Footer', 'Links, contact, legal', catalog_link('unsection')),
    ],
    'A common section order for a product landing page.',
)}
<h3>DESIGN.md from references</h3>
<p>DESIGN.md gives the agent one visual system to follow across the page. {src('X-MARVEL-DESIGNMD')}.</p>
<ol>
<li>{catalog_link('getdesign-md')}: Markdown design references that describe the visual language of real websites.</li>
<li>{catalog_link('getdesign-ai')}: a website's design language as a readable DESIGN.md.</li>
<li>{catalog_link('devault-design-md')}: extracted design languages you can export as structured context.</li>
<li>{catalog_link('curated')}: turns website and section references into a design direction a coding agent can follow.</li>
<li>{catalog_link('inspo-mcp')}: website captures, reference components, and extracted design context, including DESIGN.md references.</li>
</ol>
<p>DESIGN.md uses YAML tokens for colors, typography, rounded, spacing, motion, and components, plus markdown prose. The tokens are the normative values. Colors are CSS color strings, with hex as the recommended default. {src('S-DESIGNMD')}.</p>
{pre('designmd')}
{copy_btn('designmd')}
<p>{catalog_link('jiro')}, {catalog_link('kage')}, and {catalog_link('prettysites')} hold design prompts tied to real interface references. Use a prompt from them as a starting point for one component or section, then adapt it to your content and DESIGN.md.</p>
</section>'''

    step3 = f'''<section><h2>Step 3. Write the copy</h2>
{table(
    ('Element', 'Rule', 'Source'),
    [
        ('Page title', 'Descriptive and concise; no vague labels; brand name added concisely', src('S-G-TITLE')),
        ('Meta description', 'A short, relevant summary of the page, unique to the page', src('S-G-SNIPPET')),
        ('Hero headline', 'Says what the product is and the outcome; matches the ad or link that sent the visitor', catalog_link('supahero-io')),
        ('CTA label', 'Verb plus result, such as Shop the serum', catalog_link('cta-gallery')),
        ('Claims', 'Only approved claims and real reviews from the brand', catalog_link('getdesign-ai')),
        ('Product brief', 'Give the model a brief about the product and customers before it writes', src('X-MILESSY')),
    ],
    'Copy rules for a landing page.',
)}
{pre('copy')}
{copy_btn('copy')}
<h3>Hero headline starters</h3>
{table(
    ('Pattern', 'Starter'),
    [
        ('Outcome', '[Result] in [time or steps]'),
        ('Problem', 'Stop [problem]. Start [outcome].'),
        ('Audience', '[Product] for [audience] who [situation]'),
        ('Category plus difference', 'The [category] that [difference]'),
        ('Offer', '[Product], [offer]'),
    ],
    'Hero headline starters by pattern.',
)}
</section>'''

    step4 = f'''<section><h2>Step 4. Make the images</h2>
<p>Nano Banana 3 ({code('gemini-nano-banana-3')}) generates and edits images at 1K, 2K, 4K, and 8K. Use 2K for the hero and product images. {src('S-GEMINI-IMG')}.</p>
{pre('hero')}
{copy_btn('hero')}
<p>Attach your real product photo as a reference so the bottle, label, and cap match.</p>
<h3>Social share image</h3>
<p>Make the share image 1200 x 630 px, the size Facebook recommends for high-resolution displays, and keep the file at 8 MB or smaller. {src('S-FB-OG')}.</p>
<p>Check it at the small size where it appears. Use {catalog_link('og-folio')} for share image references.</p>
{pre('share')}
{copy_btn('share')}
{table(
    ('Rule', 'Why', 'Source'),
    [
        ('Alt text on every content image', 'Google uses alt text to understand images', src('S-G-IMAGES')),
        ('Width and height on every image', 'Images without dimensions cause layout shift', src('S-CLS')),
        ('Never lazy-load the hero image', 'Lazy loading the LCP image delays it', src('S-LCP')),
        ('Hero image discoverable in the HTML, with fetchpriority high', 'The browser starts loading it earlier', src('S-LCP')),
        ('Responsive sizes with srcset', 'Serve smaller files to smaller screens', src('S-G-IMAGES')),
    ],
    'Image rules for the built page.',
)}
</section>'''

    step5 = f'''<section><h2>Step 5. Build the page in Grok Build</h2>
<ol>
<li>Create a project folder and put DESIGN.md in the root.</li>
<li>Add the copy deck as copy.md and the reference screenshots in references/.</li>
<li>Add a project rule so the agent follows the design on every edit. Project rules live in .cursor/rules as .mdc files. An Always Apply rule is included in every session. {src('S-GB-RULES')}.</li>
</ol>
{pre('rule')}
{copy_btn('rule')}
<p>Plain HTML and CSS, Astro, or Next.js all deploy on Netlify and Vercel. v0 defaults to shadcn/ui and works best with Next.js, Tailwind CSS, and shadcn/ui. {src('S-V0-SCREEN')}.</p>
<p>Press Shift+Tab to start Plan Mode. Grok Build researches the project, asks clarifying questions, and writes a structured plan before building. {src('S-GB-DESIGNERS')}.</p>
{pre('build')}
{copy_btn('build')}
<h3>Visual fixes with Design Mode</h3>
<p>Open the browser in the Agents Window and click Annotate, or press Cmd+Shift+D / Ctrl+Shift+D. Click an element, type the change, and send it. The agent gets the element details and a screenshot. Shift-click adds elements to one note. Dragging marks an area. Double-click edits text in place. Turn on Batch edits to collect notes and send them together. {src('S-GB-DESIGN')}.</p>
<p>Grok Build recommends Composer 2.5 for this flow. {src('S-GB-DESIGN')}.</p>
<ul>
<li>Hero: make the headline two lines on desktop and keep the CTA above the fold on mobile.</li>
<li>Proof strip: match the spacing of the section below.</li>
<li>Pricing block: make the primary button the same as the hero button.</li>
</ul>
<h3>Alternate route: v0</h3>
<ol>
<li>Start a new chat and attach the desktop and mobile reference screenshots. v0 analyzes the layout, colors, and components in a screenshot. {src('S-V0-SCREEN')}.</li>
<li>Attach DESIGN.md and copy.md as files.</li>
<li>Ask v0 to build the page with Next.js, Tailwind CSS, and shadcn/ui, follow the DESIGN.md tokens, and use the copy in copy.md word for word.</li>
<li>Refine in Design mode: select Edit in the preview header, select an element, and change styles in the panel or with a written instruction. {src('S-V0-DESIGNMODE')}.</li>
<li>Publish to Vercel.</li>
</ol>
<h3>Alternate route: Lovable</h3>
<ol>
<li>Attach the reference screenshots, DESIGN.md, and copy.md. Lovable reads attached images and documents, up to 20 MB per file on the Free plan. {src('S-LOV-CHAT')}.</li>
<li>Use Plan mode for the first build. It writes a plan you can review, edit, and approve before code is written. {src('S-LOV-PLAN')}.</li>
<li>Save DESIGN.md decisions to project instructions so later prompts follow them. {src('S-LOV-DESIGN')}.</li>
<li>Fix details with the preview toolbar: Select elements, Edit text inline, Draw annotation. {src('S-LOV-TOOLBAR')}.</li>
<li>Check Desktop, Tablet, and Mobile view in the preview. {src('S-LOV-PREVIEW')}.</li>
<li>Newer Lovable projects use TanStack Start, which renders pages on the server. {src('S-LOV-TANSTACK')}.</li>
<li>Publish the project.</li>
</ol>
</section>'''

    step6 = f'''<section><h2>Step 6. Responsive QA</h2>
{table(
    ('Check', 'Pass condition', 'Source'),
    [
        ('Viewport', 'Meta viewport tag with width=device-width, initial-scale=1', src('S-RESPONSIVE')),
        ('Mobile', 'At phone width: single column, no horizontal scroll, CTA visible in the hero, nav usable', catalog_link('loadmo-re') + ', ' + src('S-LOV-PREVIEW')),
        ('Tablet', 'At tablet width: grids drop to 2 columns or 1 without overlap', src('S-LOV-PREVIEW')),
        ('Desktop', 'At desktop width: content within the max width, hero image crop keeps the product visible', catalog_link('land-book')),
        ('Contrast', 'Body text at least 4.5:1; large text at least 3:1', src('S-WCAG-CONTRAST')),
        ('Tap targets', 'At least 24 by 24 CSS px', src('S-WCAG-TARGET')),
        ('Headings', 'One H1; no skipped heading levels', src('S-GB-BROWSER')),
        ('Images', 'Alt text, width and height, hero not lazy-loaded', src('S-G-IMAGES') + ', ' + src('S-CLS') + ', ' + src('S-LCP')),
        ('Core Web Vitals', 'LCP within 2.5 s, INP 200 ms or less, CLS 0.1 or less', src('S-CWV')),
        ('Lighthouse', 'Performance, accessibility, and SEO audits in PageSpeed Insights', src('S-PSI') + ', ' + src('S-LH')),
        ('Links and CTA', 'Every link and button opens the right target; the form submits', src('S-NETLIFY-FORMS')),
        ('Metadata', 'Title descriptive and concise; meta description unique; share image 1200 x 630', src('S-G-TITLE') + ', ' + src('S-G-SNIPPET') + ', ' + src('S-FB-OG')),
        ('Copy match', 'Page copy matches copy.md; claims match the approved list', catalog_link('getdesign-ai')),
    ],
    'QA checks for a landing page.',
)}
<p>The Grok Build browser can take screenshots, test responsive designs, check contrast, semantic HTML, keyboard navigation, and alt text, and read console errors. {src('S-GB-BROWSER')}.</p>
{pre('qa')}
{copy_btn('qa')}
<p>Run the preview or production URL in PageSpeed Insights. It reports field data from real users and Lighthouse lab data for mobile and desktop. {src('S-PSI')}.</p>
<p>Fix LCP first: hero image size, lazy loading, and discovery in the HTML. {src('S-LCP')}. Fix CLS by setting image dimensions. {src('S-CLS')}.</p>
</section>'''

    step7 = f'''<section><h2>Step 7. Deploy</h2>
<ol>
<li>Push the project to a Git repository.</li>
<li>Connect the repository to Netlify or Vercel.</li>
<li>Open a pull request. Netlify builds a Deploy Preview for each pull request in a connected repository. On Vercel, pushes to a non-production branch create preview deployments. {src('S-NETLIFY-PREVIEW')}, {src('S-VERCEL-DEPLOY')}.</li>
<li>Open the preview URL on a phone and a desktop, and run PageSpeed Insights on it.</li>
<li>Merge to the production branch to deploy to production.</li>
<li>Add the custom domain in the host domain settings.</li>
</ol>
<p>If the page has a signup or contact form on Netlify, add data-netlify="true" to the form tag after enabling form detection. {src('S-NETLIFY-FORMS')}.</p>
<h3>v0 publish</h3>
<p>Select Publish in the chat header. Working branches get preview deployments. Publishing updates the production deployment and the stable production URL. For GitHub-backed projects, Publish creates or reuses a pull request and merges it into the base branch. {src('S-V0-DEPLOY')}, {src('S-V0-GITHUB')}.</p>
<h3>Lovable publish</h3>
<p>Click Publish in the top-right corner of the editor. Later changes stay off the live site until you click Publish changes. Custom domains are available on paid plans, and the project must be published before the domain serves the site. {src('S-LOV-PUBLISH')}, {src('S-LOV-DOMAIN')}.</p>
<p>Check the title, meta description, favicon, and social share image in the Social and Search card above the preview. {src('S-LOV-META')}.</p>
<ul>
<li>Share the live URL and check the share image, title, and description.</li>
<li>Run PageSpeed Insights on the live URL for mobile and desktop.</li>
<li>Send the matching static Meta ad or UGC ad traffic to the page, and keep the hero headline consistent with the ad.</li>
</ul>
</section>'''

    limits = f'''<section><h2>Limitations</h2>
{table(
    ('Issue', 'What to do', 'Source'),
    [
        ('v0 Design mode works only on the latest preview runtime and latest chat version, and not on mobile viewports', 'Check mobile widths in the preview or on the deployed URL', src('S-V0-DESIGNMODE')),
        ('Lovable custom domains need a paid plan', 'Use the lovable.app address, or upgrade for a custom domain', src('S-LOV-DOMAIN')),
        ('Lighthouse cannot measure INP in the lab', 'Use field data in PageSpeed Insights, or Total Blocking Time as a lab proxy', src('S-CWV')),
        ('Reference libraries differ in access', 'SaaSFrame is paid. Unsection, Curated, and PrettySites have free and paid tiers', catalog_link('saasframe') + ', ' + catalog_link('unsection') + ', ' + catalog_link('curated') + ', ' + catalog_link('prettysites')),
    ],
    'Limits that change how you run this landing page chain.',
)}
</section>'''

    source_items = ''.join(f'<li>{ext(item["url"], item["label"])}</li>' for item in SOURCES)
    catalog_items = ''.join(f'<li>{catalog_link(slug)}</li>' for slug in LIBRARY_SLUGS)
    sources = f'''<section><h2>Sources</h2>
<p>Docs, platform rules, practitioner posts, and catalog listings cited on this landing page guide.</p
<ul>{source_items}</ul>
<ul>
<li><a href="/workflows/">AI content workflows</a></li>
<li><a href="/guides/ai-ugc-ad-workflow/">AI UGC ad workflow</a></li>
<li><a href="/guides/static-meta-ad-workflow/">Static Meta ad workflow</a></li>
<li><a href="/guides/ai-lifecycle-email-workflow/">Lifecycle email workflow</a></li>
<li><a href="/guides/ai-app-onboarding-paywall-workflow/">AI app onboarding workflow</a></li>
<li><a href="/guides/saas-landing-page-examples/">SaaS landing page examples</a></li>
<li><a href="/libraries/websites/">Websites library</a></li>
{catalog_items}
</ul>
</section>'''

    fragment = job + models + chain + step1 + step2 + step3 + step4 + step5 + step6 + step7 + limits + sources
    guard(fragment)
    for cell in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', fragment, flags=re.S):
        text = re.sub(r'<[^>]+>', '', cell).strip()
        if not text or text in {'-', '—', '–', 'n/a', 'N/A', 'NA'}:
            raise SystemExit('landing-page-workflow table has a blank or placeholder cell')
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
        '- Lifecycle email workflow: /guides/ai-lifecycle-email-workflow/',
        '- AI app onboarding workflow: /guides/ai-app-onboarding-paywall-workflow/',
        '- SaaS landing page examples: /guides/saas-landing-page-examples/',
        '- Websites library: /libraries/websites/',
        '',
    ]
    return '\n'.join(lines)


def howto_schema():
    steps = [
        ('Pull landing page references', 'Collect 8 to 12 references from catalog libraries and log section order, hero, proof, CTA, and mobile behavior.'),
        ('Extract patterns and write DESIGN.md', 'Turn the references into a pattern sheet and a DESIGN.md the build agent can follow.'),
        ('Write the copy', 'Write headlines, section copy, CTA labels, page title, and meta description.'),
        ('Make the images', 'Generate hero, product, and social share images in Nano Banana 3.'),
        ('Build the page in Grok Build', 'Build the page section by section from DESIGN.md and the copy deck.'),
        ('Responsive QA', 'Check mobile, tablet, and desktop widths, contrast, tap targets, links, and Core Web Vitals.'),
        ('Deploy', 'Ship a preview URL, review it, then deploy to production.'),
    ]
    return {
        '@type': 'HowTo',
        'name': 'AI landing page workflow',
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
        'defaultChatModel': 'claude-opus-5-6',
        'defaultBuildModel': 'Composer 2.5',
        'defaultImageModel': 'gemini-nano-banana-3',
        'libraries': LIBRARY_SLUGS,
    }
    md_parts = [L.html_to_markdown(body), sources_markdown()]
    markdown = re.sub(r'\n{3,}', '\n\n', '\n\n'.join(md_parts)).strip() + '\n'
    for key, text in PROMPTS.items():
        first = text.splitlines()[0]
        if first not in markdown and L.E(first) not in markdown:
            raise SystemExit(f'landing-page-workflow markdown is missing prompt {key}')
        if L.E(first) not in body:
            raise SystemExit(f'landing-page-workflow HTML is missing prompt {key}')
    return body, [
        L.item_list('Landing page libraries that start this playbook', entries),
        howto_schema(),
    ], markdown, ''


PAGE = {
    'path': PATH,
    'nav': 'AI landing page workflow',
    'quick_heading': 'Reference libraries',
    'quick_answer': 'Start with these landing page libraries. Each card opens that catalog listing.',
    'related_heading': 'Related guides',
    'title': 'AI landing page workflow',
    'h1': 'AI landing page workflow: from reference library to a deployed page',
    'meta': 'Build a finished landing page with AI from Lapa Ninja, Land-book, and section libraries: pattern extraction, copy prompts, DESIGN.md, build, QA, and deploy.',
    'answer': 'This playbook makes one finished landing page from catalog references, then deploys it.',
    'updated': '2027-01-01',
    'related': [
        ('/workflows/', 'AI content workflows'),
        ('/guides/ai-ugc-ad-workflow/', 'AI UGC ad workflow'),
        ('/guides/static-meta-ad-workflow/', 'Static Meta ad workflow'),
        ('/guides/ai-lifecycle-email-workflow/', 'Lifecycle email workflow'),
        ('/guides/ai-app-onboarding-paywall-workflow/', 'AI app onboarding workflow'),
        ('/guides/saas-landing-page-examples/', 'SaaS landing page examples'),
        ('/libraries/websites/', 'Websites library'),
    ],
    'build': build,
    'deck': 'From catalog landing pages to a deployed page, with copy-paste prompts.',
    'json': True,
}
