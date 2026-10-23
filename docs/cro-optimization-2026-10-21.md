# Homepage CRO and delivery optimization

## Goal and evidence

A directory homepage for marketers, creators, designers and agents. The primary action is searching, filtering and opening a relevant resource; installing the public skill is secondary. The user's screenshot showed the oversized graphic and repeated category navigation pushing the collection below the fold. No conversion-rate baseline or traffic experiment exists, so these changes are usability improvements and hypotheses, not a measured conversion lift.

## Shipped changes

- Lead with “Find your next creative reference.” and the concrete value: 66 libraries, with pricing, integrations and agent-access details.
- Use the transparent brand graphic once in the navigation at 160–180 CSS pixels wide. Remove the duplicate hero graphic and forced heading line break. Keep a compact, full-width directory heading across narrow desktop and mobile layouts.
- Remove the duplicate asset navigation beneath the graphic. Keep all ten categories in the navigation and all written color-coded resource tags.
- Bring search, access filtering, saved controls and the first preview into the initial mobile viewport. At 390 × 844 CSS pixels, the first resource begins at approximately y=441 and ends at y=813, so the complete card is above the fold; no horizontal page overflow.
- Make skill acquisition links go directly to the public GitHub repository with referral attribution. Keep the indexable skill documentation, ZIP and machine-readable endpoints available.
- Prioritize the first screenshot with a responsive image preload. Lazy-load offscreen vendor icons. Preserve all 66 original previews and icons.
- Serve smaller WOFF2 font subsets with the same outlines and layout features. All glyphs used in the public site's current text are retained. Full original fonts and licenses remain in the brand kit.
- Serve brand-library previews as responsive WebP while keeping original PNG downloads, vectors and editable templates.
- Advertise the successfully processed XML sitemap in robots.txt. Remove the redundant gzip submission from Search Console; retain the downloadable gzip file for compatibility.

## Before/after checks

Baseline homepage mobile LCP: 3.3 seconds; first optimization pass: 2.9 seconds; subsequent asset benchmark: 2.4 seconds. Final live measurements are recorded in the linked SEO follow-up evidence. The mobile/desktop layout inspection found no horizontal page overflow, and schema, catalog, private-form and skill-matching checks pass.

Google Search Console now reports `/sitemap.xml` processed successfully and 90 discovered pages. The earlier fetch error resolved before the new performance release; no XML corruption was found and no specific root cause is established. Sitemap discovery does not guarantee index inclusion or ranking.

## Test ideas when traffic is available

Compare resource-preview opens and outbound resource visits per homepage session before and after the compact introduction. Treat skill repository visits as a separate secondary action. A later headline experiment could compare the current benefit-led heading with the literal “Creative reference libraries.” Do not claim a winner without sufficient real traffic.

## Detector interpretation

Impeccable's one-pass static detector flags a regex matching `<img>` as a broken-image warning; this is parser code, not an emitted image. The published image inventory is independently fetched and checked. Its font/palette warnings concern the existing user-approved visual identity and stale design sidecar; this delivery pass preserves those choices.


## Final publication and verification

Live: https://agentswipefile.com/. Deploy `6ad935e0347ffdaf4cfbe5d5`.

Final Google mobile lab run: Performance 96, LCP 2.3s, FCP 1.4s, TBT 0ms, CLS 0. Desktop: Performance 100, LCP 0.5s. Accessibility, Best Practices and SEO are 100 on both. Report: https://pagespeed.web.dev/analysis/https-agentswipefile-com/zydy1wa5id?form_factor=mobile. Field data remains unavailable.

Production verification passes on 91 HTML routes, 90 canonical indexable URLs, 198 original resource assets/Markdown files and 216 core/optimized assets. Search and MCP filtering were exercised in the browser; all 66 records and five skill matching tests pass. No form submission or notification was sent. Source screenshots, icons, transparent original artwork, public skill and original brand downloads remain intact.

Largest brand-library WebP previews total 450,984 bytes versus 3,855,516 bytes for their eight PNG sources (88% smaller). Fonts total 102,596 bytes versus 190,344 bytes for the prior WOFF2 files (46% smaller). Smaller responsive candidates reduce mobile transfers further. These are asset comparisons, not a claim about every page's total payload.

Impeccable housekeeping: the design sidecar predates DESIGN.md and `.impeccable/config.json` includes unused `directionReference` and `reason` keys. Refreshing those is separate from this requested site change. Impeccable v4.7.0 is available; the installed version is v4.5.0. No skill update was run during this task.
