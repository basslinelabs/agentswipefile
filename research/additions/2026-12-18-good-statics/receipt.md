# Receipt: Good Statics

Run: 2026-12-18-good-statics. Prepared on a branch. Production was not deployed.

## Outcome

Added Good Statics (https://goodstatics.com/). Owner Ramon approved it on 2026-12-18. It was not already in the catalog. No URL was removed, renamed, or redirected.

Catalog count: 141 to 142.

Also added to the comparison, quick picks, and records on `/guides/ad-swipe-file/`. The ads library lists it from the catalog.

## Left unknown

- MCP, API, Figma plugin, browser extension, and agent skill.
- Named clients.
- Whether free email access expires.
- Taxes and regional checkout terms for the separate ad-making service.
- A single inventory count. Homepage, about, FAQ, and the landing-page index disagree, so human copy has no count.

`connectionTested` is false. No MCP or API was called.

## Counts observed, not published

- Homepage title and meta: 110,000+ ads from 1,440+ brands.
- About and FAQ: 140,599 ads from 1,437 brands. About says the homepage counts unique browsable versions.
- Landing-page index: 111,000+ unique ads.

## Screenshot

Headless Chrome capture of https://goodstatics.com/ at 1280x800 on 2026-12-18. Official apple-touch icon from https://goodstatics.com/apple-touch-icon.png, rasterized to 80x80 WebP.

## Checks

`npm run build` passed. `npm run check` passed. Copy check STRICT counts were all 0.
