---
name: Agent Swipe File
description: A quiet creative-reference archive with expressive branding and clear asset tags.
colors:
  primary: "#1646AC"
  primary-hover: "#103781"
  neutral-bg: "#FAF8F2"
  surface: "#FFFEFA"
  rail: "#F4F1E9"
  ink: "#223351"
  muted: "#49546B"
  line: "#E1DDD4"
  pink: "#F3D7D9"
  butter: "#F5E6A9"
  mint: "#DCE7D3"
  lilac: "#E3DEF1"
  periwinkle: "#DCE3F5"
  tag-ads-bg: "#E8EEFB"
  tag-ads-ink: "#284E91"
  tag-ugc-bg: "#F5E7EC"
  tag-ugc-ink: "#864059"
  tag-emails-bg: "#F6EDCC"
  tag-emails-ink: "#6B571F"
  tag-sms-bg: "#E4EEE4"
  tag-sms-ink: "#386044"
  tag-websites-bg: "#ECE9F8"
  tag-websites-ink: "#594879"
  tag-apps-bg: "#E4EEF0"
  tag-apps-ink: "#355E66"
  tag-social-bg: "#EEE6F3"
  tag-social-ink: "#684B7B"
  tag-presentations-bg: "#F6EADF"
  tag-presentations-ink: "#7C5238"
  tag-context-bg: "#E9EDF3"
  tag-context-ink: "#42526E"
  tag-design-bg: "#ECEFDF"
  tag-design-ink: "#566236"
typography:
  headline:
    fontFamily: "Barlow Condensed, sans-serif"
    fontSize: "45px"
    fontWeight: 800
    lineHeight: 1.04
    letterSpacing: "-0.02em"
  flourish:
    fontFamily: "Instrument Serif, serif"
    fontSize: "37px"
    fontWeight: 400
    lineHeight: 1.15
    letterSpacing: "-0.025em"
  title:
    fontFamily: "Manrope, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 800
    lineHeight: 1.35
  body:
    fontFamily: "Manrope, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.65
  label:
    fontFamily: "Manrope, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1.5
rounded:
  control: "8px"
  button: "8px"
  card: "16px"
  preview: "10px"
  tag: "5px"
spacing:
  small: "8px"
  medium: "16px"
  panel: "24px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "#FFFFFF"
    rounded: "{rounded.button}"
    padding: "13px 20px"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
  button-secondary:
    backgroundColor: "#EDEAE2"
    textColor: "{colors.ink}"
    rounded: "{rounded.button}"
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
---

# Design System: Agent Swipe File

## Overview

**Creative North Star: "Quiet Archive"**

A creative swipe archive with expressive cobalt lettering, a light beige fine-grain field and uniform warm-white source cards. The original graphic keeps the handmade character in a contained region. Color communicates asset type through written tags; practical source assessment stays calm and legible.

This user-approved identity replaces Studio Index's cool visual palette while retaining its browsing structure, source screenshots, brand icons, factual Manrope typography and inspector. The original Agent Swipe File poster is the active brand graphic on the collection and skill page, and supplies the social preview. The user explicitly replaced the wrinkled page field and pastel card bodies with a lighter fine-grain surface and matching neutral cards. A second texture revision makes the grain gently visible at normal scale, without folds or broad creases. The authored orbital star and live text wordmark extend its identity into navigation.

**Key Characteristics:**
- Light beige fine grain, cobalt identity and consistent warm-white source surfaces.
- Condensed italic display type paired with a serif flourish.
- Real source screenshots and icons, with named asset tags and readable workflow facts.
- A persistent desktop inspector and an inline phone preview.

## Colors

Cobalt identity anchors a light beige field. Every source card uses the same warm-white neutral. Muted colored asset tags communicate Ads, UGC, Emails, SMS, Websites, Apps, Social, Presentations, Agent context and Design assets.

### Primary
- **Cobalt Ink:** display lettering, wordmark, primary actions, focus and selected-card outline.

### Secondary
- **Asset Tags:** stable named background/ink token pairs for each reviewed asset category. Multiple categories remain visible rather than reducing a library to one color.

### Neutral
- **Light Beige:** the page field with gently visible fine grain, without folds or wrinkles.
- **Warm White:** every resource card and the inspector's factual surface.
- **Navy Ink:** names and practical text; Muted Navy supports explanatory context.
- **Quiet Rule:** thin dividers and card outlines.

**The Asset Color Rule.** Reserve classification color for named asset tags; keep card bodies, access badges and working panels neutral. Preserve cobalt for identity and actions.

## Typography

**Display Font:** self-hosted Barlow Condensed ExtraBold Italic.
**Flourish Font:** self-hosted Instrument Serif Italic.
**Body Font:** retained self-hosted Manrope 400, 600, 700 and 800.

Collection headings use the headline token, reducing to 39–43px on narrow screens. Resource names scale from 58px on phones to 76px on wide screens. Skill headings reach 85px. Editorial section headings use the flourish token. Card titles stay in Manrope, 15px on desktop and 18px on single-column phones. Compact labels are at least 12px. Counts use tabular numerals. All fonts ship locally with OFL licenses.

**The Readable Facts Rule.** Expressive type belongs to identity and headings; descriptions, integrations, pricing, forms and agent briefs use factual, readable type.

## Layout

Retain the Studio Index desktop rail, fluid gallery and inspector. At wide sizes the columns are 236px / fluid / 354px; below 1450px they narrow, and below 1250px the gallery becomes two columns. Home adds the approved graphic and a short introduction above search. Category routes begin with their search, breadcrumb and specific title.

At 980px, categories become a horizontal strip and the inspector moves inline. It starts closed on a fresh mobile load. At 700px the controls compact; below 420px the gallery becomes one column. Guides, skill installation and forms stack on phones. Editorial pages retain their 1296px maximum. A 390px phone shows the first source in its first viewport.

## Elevation & Depth

A low-contrast fine-grain raster supplies quiet texture; the original wrinkled raster is no longer the page field. Source cards use a thin outline and uniform warm-white stock, without a default shadow. The selected card has an additional cobalt outline. The resource guide preview has a small physical tilt and a soft offset shadow. The single brand-poster settle animation lasts 700ms; controls transition for 180–250ms. Reduced-motion preferences suppress animation.

## Shapes

Cards and panels use 16px curves, preview frames 10px, controls and buttons 8px, small tags 5px. Asset tabs have a flatter leading edge and rounded trailing corners. Bookmark states use a neutral tint; circular preview actions contrast with the rectangular index cards. Authored SVG geometry supplies utility icons and the orbital star, not pretend paper texture.

## Components

### Buttons
Primary actions are cobalt with white type; secondary actions use neutral stock and dark ink. Hover deepens the ink or stock. Press moves the control by 1px; keyboard focus has a 2px cobalt outline and an offset.

### Chips
Written asset types use stable muted color pairs. All categories from the reviewed catalog appear in cards, inspectors and resource guides. MCP, API, Figma, Extension, Markdown, Skills and Waitlist use neutral styling in a separate access row. Their wording, source and scope remain explicit.

### Cards / Containers
Save, preview and inline-close controls have 44px hit areas. The phone masthead graphic is capped at 165px so the first card's asset tags fit in the first 390x844 viewport.
Real source previews sit inside a 7px paper frame. The actual vendor icon aligns with the name and purpose. The full-guide name link remains separate from the quick-preview action. Featured is explicit; saved state is reversible and local to the browser.

### Inputs / Fields
Warm-white search and form fields have visible paper-colored borders. Search focus draws a cobalt outline. Form inputs use 16px text on phones; labels, validation, progress and retry messaging remain available.

### Navigation
The live text wordmark pairs condensed italic Agent Swipe with serif File and the orbital star. The current asset tab is a neutral tint and has aria-current. The rail carries the skill link and practical footer links; phone navigation scrolls horizontally.

### Resource inspector
Actual source preview, description, documented native integrations, supported clients, source-linked pricing and billing context, verification boundary, copied brief, vendor link and complete guide stay together. Phone close returns focus to its trigger.

## Do's and Don'ts

### Do:
- **Do** keep the approved graphic contained and the page grain gentle, with no folds or wrinkles.
- **Do** use one card color and explicit colored asset tags, with neutral access labels.
- **Do** preserve source screenshots, icons and honest access/pricing qualifiers.
- **Do** keep machine-readable formats and full guide links easy to find.
- **Do** use clear focus states and respect reduced motion.

### Don't:
- **Don't** replace actual references with invented product demonstrations.
- **Don't** apply display type to dense workflow facts or small form text.
- **Don't** communicate access or selection through color alone.
- **Don't** add fabricated proof, review scores or unsupported capabilities.


October 21 banner and identity update: the user approved the new expressive logo and requested a complete identity suite and launch templates. The masthead now uses a genuinely transparent full-width WebP, with all ten asset types retained as written chips. On phones the chips scroll horizontally to preserve browsing space. The old opaque poster is retained only as a historical working asset. The public /brand/ page and downloadable brand kit use the same palette and category mapping. Native vector utility marks are labeled separately from expressive raster display art. Canonical working root: /Users/ramonchanco/Repos/AgentSwipeFile.


SEO publication refinement, October 21: the homepage heading now names the creative-reference category; resource and guide introductions have a quiet editorial byline and a real revision date. Category selection guidance follows the gallery. The approved transparent full-width brand art, light fine grain, neutral cards and named colored tags remain intact. Responsive images and WOFF2 font delivery preserve the same visual identity.

Discovery and density refinement, October 21: preserve the identity and screenshots while shrinking visible tags, Featured badges and card padding. Quick look is a compact text action. Keep 44px save and preview hit areas on phones without large filled surfaces. Group purpose-specific collections in native disclosures, use a native collection picker on smaller screens and offer section facets only with useful coverage. Color remains limited to named asset tags and the existing cobalt brand accents.
