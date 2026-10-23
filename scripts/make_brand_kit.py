"""Package the approved identity with editable launch layouts and public guidance.

Generated display artwork stays raster. Utility logos contain real vector outlines.
Launch layouts are authored compositions using the unchanged approved logo.
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image
import base64, hashlib, html, json, shutil, zipfile

ROOT=Path(__file__).resolve().parents[1]
KIT=ROOT/'branding/brand-kit'
TAGS={'ads':('Ads','#e8eefb','#284e91'),'ugc':('UGC','#f5e7ec','#864059'),'emails':('Emails','#f6edcc','#6b571f'),'sms':('SMS','#e4eee4','#386044'),'websites':('Websites','#ece9f8','#594879'),'apps':('Apps','#e4eef0','#355e66'),'social':('Social','#eee6f3','#684b7b'),'presentations':('Presentations','#f6eadf','#7c5238'),'context':('Agent context','#e9edf3','#42526e'),'design':('Design assets','#ecefdf','#566236')}
FONT=TTFont(ROOT/'static/fonts/manrope-400.ttf')
BOLD=TTFont(ROOT/'static/fonts/manrope-700.ttf')

def text(font,copy,size,x,y,fill='#1646ac'):
    glyphs=font.getGlyphSet();cmap=font.getBestCmap();scale=size/font['head'].unitsPerEm;paths=[]
    for ch in copy:
        key=cmap[ord(ch)];pen=SVGPathPen(glyphs);glyphs[key].draw(pen)
        paths.append(f'<path d="{pen.getCommands()}" transform="translate({x:.3f} {y}) scale({scale:.6f} {-scale:.6f})"/>')
        x+=glyphs[key].width*scale
    return f'<g fill="{fill}">'+''.join(paths)+'</g>'

def make_launch(name,width,height):
    logo=base64.b64encode((KIT/'logos/primary-color-transparent.png').read_bytes()).decode()
    square=width==height;story=height>width
    x=width*.065;inner=width-2*x
    logo_y=height*(.15 if story else .06)
    logo_h=inner/3
    copy_y=height*(.51 if story else .52 if square else .60)
    size=width*(.050 if square or story else .039)
    if name=='open-graph':
        x=width*.10;inner=width-2*x;logo_y=height*.04;logo_h=inner/3
        copy_y=height*.66;size=width*.033
    chunks=['Creative reference libraries','for you and your agent.']
    body=f'<rect width="{width}" height="{height}" fill="#faf8f2"/><image x="{x}" y="{logo_y}" width="{inner}" height="{logo_h}" href="data:image/png;base64,{logo}"/>'
    for i,line in enumerate(chunks):body+=text(BOLD,line,size,x,copy_y+i*size*1.35)
    chip_y=copy_y+size*2.5;gap=12;chip_w=(inner-gap*5)/6;chip_h=width*.039
    if name=='open-graph':chip_y=copy_y+size*2.2
    if square or story:chip_w=(inner-gap*2)/3
    for i,(_, (label,bg,ink)) in enumerate(list(TAGS.items())[:6]):
        col=i%3 if square or story else i;row=i//3 if square or story else 0
        cx=x+col*(chip_w+gap);cy=chip_y+row*(chip_h+gap)
        body+=f'<rect x="{cx}" y="{cy}" width="{chip_w}" height="{chip_h}" rx="{chip_h*.2}" fill="{bg}"/>'+text(BOLD,label,width*.017,cx+14,cy+chip_h*.67,ink)
    body+=f'<path d="M{x} {height*.89}H{width-x}" stroke="#ddd9ce"/>'+text(FONT,'agentswipefile.com',width*.021,x,height*.94)
    (KIT/'templates'/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>')

for name,w,h in [('launch-landscape',1600,900),('launch-square',1080,1080),('launch-story',1080,1920),('open-graph',1200,630)]:make_launch(name,w,h)

css='''@font-face{font-family:Manrope;src:url('../fonts/manrope-400.ttf')}@font-face{font-family:Manrope;src:url('../fonts/manrope-700.ttf');font-weight:700}*{box-sizing:border-box}body{margin:0;background:#faf8f2;color:#223351;font:16px/1.6 Manrope,system-ui,sans-serif}a{color:#1646ac}main{max-width:1240px;margin:auto;padding:48px 32px}header{border-bottom:1px solid #ddd9ce;padding-bottom:28px;margin-bottom:40px}h1{font-size:clamp(36px,5vw,64px);letter-spacing:-.055em;line-height:1.05;margin:18px 0}h2{font-size:28px;letter-spacing:-.035em;margin:52px 0 16px}p{max-width:70ch}small{color:#576173}.hero{display:block;width:100%;height:auto;margin:24px 0}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}.tile{border:1px solid #ddd9ce;border-radius:16px;overflow:hidden;background:#fffefa}.stage{padding:30px;min-height:240px;display:flex;align-items:center;justify-content:center}.stage img{display:block;max-width:100%;max-height:320px;object-fit:contain}.stage.dark{background:#223351}.tile p{margin:0;padding:18px;border-top:1px solid #ddd9ce;font-size:14px}.avatars{display:flex;gap:20px}.avatars img{width:100px;height:100px;border-radius:24px}.tags{display:flex;gap:8px;flex-wrap:wrap}.tag{font-weight:700;font-size:13px;padding:7px 12px;border-radius:6px}.swatches{display:flex;gap:16px;flex-wrap:wrap}.swatch{padding:16px;border-radius:10px;min-width:160px}.button{display:inline-block;padding:12px 18px;background:#1646ac;color:#fff;border-radius:8px;text-decoration:none}.muted{color:#576173}@media(max-width:650px){main{padding:28px 20px}.grid{grid-template-columns:1fr}.stage{min-height:160px;padding:20px}}'''
(KIT/'templates/tokens.css').write_text(css+'\n'+''.join(f'.tag-{key}{{background:{bg};color:{ink}}}' for key,(_,bg,ink) in TAGS.items()))
tags=''.join(f'<span class="tag tag-{key}">{label}</span>' for key,(label,_,__) in TAGS.items())

(KIT/'index.html').write_text('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Agent Swipe File · Brand kit</title><link rel="stylesheet" href="templates/tokens.css"></head><body><main><header><small>AGENT SWIPE FILE / IDENTITY & LAUNCH KIT / V1</small><h1>Good references.<br>Better starting points.</h1><p>A useful creative shelf with a little personality. Cobalt lettering, orbital stars, quiet ivory surfaces and color that explains what each resource is for.</p><a class="button" href="guidelines/brand-guide.md">Read the brand guide</a></header><img class="hero" src="logos/primary-color-transparent.png" alt="Agent Swipe File primary expressive wordmark"><h2>A logo for each kind of space.</h2><div class="grid"><article class="tile"><div class="stage"><img src="logos/stacked-color-transparent.png" alt="Stacked color wordmark"></div><p>Stacked display · Transparent PNG · Square spaces</p></article><article class="tile"><div class="stage"><img src="logos/one-color-cobalt-transparent.png" alt="Cobalt display wordmark"></div><p>Cobalt display reduction · Transparent PNG · Tonal artwork</p></article><article class="tile"><div class="stage dark"><img src="logos/one-color-white-transparent.png" alt="White display wordmark"></div><p>White display · Transparent PNG · Dark campaign backgrounds</p></article><article class="tile"><div class="stage"><img src="logos/utility-wordmark-cobalt.svg" alt="Native vector utility wordmark"></div><p>Utility wordmark · Outlined SVG + PNG · Small, clear applications</p></article></div><p class="muted">The expressive marks are raster artwork. The simpler utility wordmark and orbital star are genuine native vectors, offered in cobalt, navy and white.</p><h2>Small marks. Same identity.</h2><div class="avatars"><img src="social/avatar-light-1024.png" alt="Ivory avatar"><img src="social/avatar-cobalt-1024.png" alt="Cobalt avatar"><img src="social/avatar-navy-1024.png" alt="Navy avatar"></div><h2>Quiet canvas. Useful color.</h2><div class="swatches"><span class="swatch" style="background:#1646ac;color:white">Cobalt / #1646AC</span><span class="swatch" style="background:#223351;color:white">Navy / #223351</span><span class="swatch" style="background:#faf8f2;border:1px solid #ddd9ce">Ivory / #FAF8F2</span><span class="swatch" style="background:#fffefa;border:1px solid #ddd9ce">Card / #FFFEFA</span></div><p>Color classifies the asset. Cards stay neutral. Always pair a category color with its written label.</p><div class="tags">'''+tags+'''</div><h2>Ready for the first post.</h2><div class="grid"><article class="tile"><img class="hero" src="social/launch-landscape-1600x900.png" alt="Landscape launch graphic"><p>1600 × 900 · Social feed / launch announcement</p></article><article class="tile"><img class="hero" src="social/launch-square-1080.png" alt="Square launch graphic"><p>1080 × 1080 · Square social post</p></article></div><p><a href="templates/social-post.html">Edit the social layout</a> · <a href="templates/newsletter.html">Open the email template</a> · <a href="guidelines/launch-copy.md">Use the launch copy</a> · <a href="brand.json">Read the asset manifest</a></p><p class="muted">Also included: story 1080 × 1920, Open Graph 1200 × 630, transparent header 1500 × 500, licensed font files and native SVG launch compositions.</p></main></body></html>''')

(KIT/'guidelines/brand-guide.md').write_text('''# Agent Swipe File / Brand guide v1

## Positioning
A curated directory of creative reference libraries for people and AI agents. Start with the asset you are making, then compare purpose, pricing, access and documented integrations.

Tagline: **Good references. Better starting points.**
Short description: **Creative reference libraries for you and your agent.**

## Logo system
- `primary-color-transparent.png`: approved expressive horizontal master. Use in broad spaces at least 480px wide. Its small tagline is decorative at smaller sizes; put any important message in live text.
- `stacked-color-transparent.png`: square display companion, recommended at least 240px wide.
- `one-color-cobalt-transparent.png`: tonal cobalt display reduction. It contains multiple cobalt tones, so it is not a spot-ink production master.
- `one-color-white-transparent.png`: textured white display variant for dark surfaces. Preserve its distressed edges.
- `utility-wordmark-{cobalt,navy,white}.svg`: actual outlined vector wordmark for simple applications. Recommended minimum width 180px. PNG exports are also included.
- `orbital-mark-{cobalt,navy,white}.svg`: actual geometric vector icon. Minimum 24px. Use the icon alone where the full name cannot remain legible.

The expressive artwork and utility wordmark are deliberately different applications of the identity. The SVG files are not advertised as exact traces of the generated display lettering.

Leave clear space equal to the height of the main capital A around display marks and one quarter of icon width around icons. Do not stretch, recolor individual letters, add a box to transparent artwork, or place cobalt over busy or dark imagery. Use the white utility mark for small reversed applications.

## Color and material
Canvas #FAF8F2. Cards #FFFEFA. Main ink #223351. Brand cobalt #1646AC. Fine beige grain is subtle and flat, without folds or wrinkles. Pastel colors belong to written asset tags, not alternating card backgrounds. `brand.json` and `templates/tokens.css` contain the exact ten category mappings used by the site. Never use color alone to communicate a category.

## Type
Manrope for body copy, facts and controls. Barlow Condensed ExtraBold Italic for short display headings. Instrument Serif Italic for occasional expressive contrast. Font files and their original open-font licenses are included. Use actual HTML text for accessible headings and descriptions.

## Voice and claims
Curious, practical, clear. Explain the task a resource helps with and the limits of access. Use short sentences and specific nouns. Avoid invented popularity, performance claims, testimonials and unsupported universal agent compatibility. The directory and public skill are free to browse without an account; linked products have their own terms and pricing. A documented integration is not an authenticated test.

## Templates
Edit HTML copies and category labels in `templates/social-post.html`. Native SVG launch compositions preserve the approved PNG logo while outlining supporting type. The newsletter is an editable table layout, not a configured sending system. Replace sender, audience, unsubscribe and preference placeholders in your email platform before sending. None of these assets automatically publish social posts or send email.

## Source formats
Display logos: transparent PNG. Utility logos and icons: outlined SVG plus PNG. Launch graphics: PNG plus editable HTML/native SVG compositions. This kit does not include trademark clearance or claim an exact vector master for expressive raster artwork. Use the included identity assets to refer to Agent Swipe File; do not imply an endorsement or partnership.
''')

(KIT/'guidelines/launch-copy.md').write_text('''# Launch copy / ready to adapt

## Short bio
Creative reference libraries for you and your agent. Ads, UGC, emails, SMS, websites, apps and more. Good references. Better starting points.

## Launch post
Meet Agent Swipe File. A curated shelf of creative reference libraries, organized around what you are making.

Find ad inspiration, email examples, SMS campaigns, website references and app flows. Each listing explains what it is useful for, how access works, and which integrations are documented.

Browse the collection, or give your agent the free /agentswipefile skill.
https://agentswipefile.com/?utm_source=launch&utm_medium=social&utm_campaign=directory_launch

## Short post
Your next brief needs a better starting point. Find creative reference libraries by asset type, access and documented integrations at Agent Swipe File.
https://agentswipefile.com/

## Category spotlight template
Making [asset type]? Start with references that fit the job. Explore [category] libraries, compare their access and integrations, and take a useful brief back to your workflow.
[canonical category URL]

## Agent skill post
Ask your agent for references with the useful details included.
“/agentswipefile Find an email reference library with a Figma plugin and a free tier.”
The free skill checks the public catalog and explains why each option fits. No account or API key is needed to use the skill.
https://agentswipefile.com/skill/

## Email announcement
Subject: A better starting point for your next brief
Preview: Creative reference libraries for you and your agent.

Good creative starts with something worth studying.

Agent Swipe File brings creative reference libraries into one organized collection. Browse by ads, UGC, emails, SMS, websites, apps and more. Compare the practical details before adding another tool to your workflow.

Prefer to ask your agent? The free /agentswipefile skill finds relevant options from the same public catalog.

CTA: Explore the collection
URL: https://agentswipefile.com/?utm_source=launch&utm_medium=email&utm_campaign=directory_launch

## Sponsorship intro
Make your resource easier to discover alongside relevant creative libraries. Send a sponsorship inquiry through agentswipefile.com/sponsor/ with your product, audience and placement idea. We will review the fit and contact you. Sponsorship does not change the skill's resource matching.

## Use notes
These are draft templates, not scheduled or sent messages. Verify any product or access claims again before adding named examples. Do not add unverified performance claims. Outbound vendor links on the directory use utm_source=agentswipefile; the campaign links above label traffic coming into the directory.
''')

(KIT/'templates/social-post.html').write_text('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Editable social post / Agent Swipe File</title><link rel="stylesheet" href="tokens.css"><style>.post{max-width:1080px;aspect-ratio:1;margin:0 auto;padding:7%;display:flex;flex-direction:column;justify-content:center;border:1px solid #ddd9ce}.post img{width:100%;height:auto}.post h1{font-size:clamp(28px,5vw,58px);line-height:1.2}.post .tags{margin:12px 0 36px}.post footer{border-top:1px solid #ddd9ce;padding-top:22px;margin-top:32px}.note{font-size:14px;margin:24px auto;max-width:850px;padding:0 20px}@media print{.note{display:none}.post{border:0}}</style></head><body><p class="note">Edit the headline, description and tags in this file. This is a reusable HTML source. Export at your platform's required size.</p><article class="post"><img src="../logos/primary-color-transparent.png" alt="Agent Swipe File"><h1>Creative reference libraries<br>for you and your agent.</h1><p>Find a useful starting point for your next brief.</p><div class="tags"><span class="tag tag-ads">Ads</span><span class="tag tag-ugc">UGC</span><span class="tag tag-emails">Emails</span><span class="tag tag-sms">SMS</span><span class="tag tag-websites">Websites</span><span class="tag tag-apps">Apps</span></div><footer>agentswipefile.com</footer></article></body></html>''')

(KIT/'templates/newsletter.html').write_text('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>A better starting point for your next brief</title></head><body style="margin:0;background:#faf8f2;font-family:Arial,sans-serif;color:#223351"><div style="display:none;max-height:0;overflow:hidden">Creative reference libraries for you and your agent.</div><table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr><td align="center" style="padding:40px 20px"><table role="presentation" width="600" cellspacing="0" cellpadding="0" style="width:100%;max-width:600px"><tr><td style="padding-bottom:28px"><img src="https://agentswipefile.com/brand-assets/logos/primary-color-transparent.png" width="560" style="width:100%;max-width:560px;height:auto" alt="Agent Swipe File"></td></tr><tr><td style="padding:32px;background:#fffefa;border:1px solid #ddd9ce;border-radius:16px"><h1 style="font-size:32px;line-height:1.2;color:#1646ac;margin:0 0 24px">Good references.<br>Better starting points.</h1><p style="line-height:1.7">Find creative reference libraries for ads, UGC, emails, SMS, websites, apps and more. Compare access, pricing and documented integrations before adding another tool to your workflow.</p><p style="line-height:1.7">Prefer to ask your agent? The free /agentswipefile skill finds relevant options from the same public catalog.</p><p style="margin:28px 0"><a href="https://agentswipefile.com/?utm_source=launch&amp;utm_medium=email&amp;utm_campaign=directory_launch" style="display:inline-block;padding:14px 20px;background:#1646ac;color:#fff;text-decoration:none;border-radius:8px">Explore the collection</a></p><p style="font-size:14px;line-height:1.7">A little more context for your next great idea.</p></td></tr><tr><td style="padding:28px 0;color:#576173;font-size:12px;line-height:1.6">[Replace with your sender identity and required mailing address.]<br>[Insert your email platform's unsubscribe and preference links before sending.]</td></tr></table></td></tr></table></body></html>''')

print('Brand guide, launch copy, editable templates and four authored launch compositions written.')
