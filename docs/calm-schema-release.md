# Quiet Archive release and live schema audit

Published to https://agentswipefile.com on October21,2026 at19:52:56 UTC.

Netlify site `dda58790-b835-43e6-acff-dab89a38211a`; deploy `6ad9179064c881c1dcf43735`. Prior production deploy `6ad90ff6ef8ebd758d522abb` remains available for rollback. Clean build: `/private/tmp/agentswipefile-calm-release`. The preview was confirmed ready and verified before the exact artifact was promoted.

## Visual changes

- Lighter beige fine grain replaces the folded full-page paper. The user requested a second texture revision with slightly more visible grain, keeping folds and wrinkles absent.
- Every resource card has the same warm-white background. Category color appears in written asset tags drawn from the reviewed catalog. Access/capability badges have a separate neutral row.
- The same category tags appear in related cards, inspector and full resource guides. All ten tag colors pass4.5:1 text contrast; the minimum measured ratio is5.63:1.
- Save, quick-preview and inline-close controls have44px hit areas. The phone masthead is smaller so the first resource's tags fit in a390x844 first viewport.
- Original brand graphic, source previews/icons, identity, source facts, agent skill, bookmarks, search, filters and copied briefs are preserved.

Design critique/audit: `docs/calm-design-audit.md`. Active system: `DESIGN.md` and `.impeccable/design.json`. Asset provenance: `docs/calm-brand-assets.md`. Inline finish review: `disposition: ship`; no independent subagent or automated pixel-score claim.

## Schema findings and fixes

The initial Google URL tests crawled the homepage, two categories and two resource guides successfully. Category Breadcrumb and resource Article/Breadcrumb items were valid. The homepage's CollectionPage/WebSite/Organization graph did not produce a supported rich-result item; this is recorded as “No items detected,” not as a validation pass for every schema type or a crawl error.

Email Love initially produced an extra Paywalled Content item. Its details showed the externally referenced CreativeWork and `isAccessibleForFree: true`. This field was unnecessary for a directory guide and conflated the vendor's access context with Google's content-paywall detection. It was removed from referenced resource entities; qualified pricing facts and `freeAccess` in the public catalog remain unchanged. The public free skill retains its accurate free-access property.

Every resource Article now uses its actual visible source screenshot as its image, instead of the publication-wide branded share image. The branded Open Graph card remains the site's share image. All author/publisher graph links, actual publication dates, review dates, breadcrumbs, canonical URLs, lists and machine-readable alternates remain connected and source-faithful.

Regression checks now assert that every card's asset-tag links exactly match its reviewed categories, each resource Article image equals its source screenshot, and referenced vendor entities do not emit the unnecessary free-access field.

Official grounding:
- https://developers.google.com/search/docs/appearance/structured-data/sd-policies
- https://developers.google.com/search/docs/appearance/structured-data/article
- https://developers.google.com/search/docs/appearance/structured-data/breadcrumb
- https://developers.google.com/search/docs/appearance/structured-data/paywalled-content

## Verification

`BUILD_DIR=/private/tmp/agentswipefile-calm-release npm run check` passes:91 HTML documents,66 Markdown resource exports,11 collection graphs,66 source-guide Articles,3 editorial guides, public skill source-code entity,89 canonical indexable pages, complete sitemap coverage, internal links, source attribution, private-data boundary and five skill-matching checks.

The original66 resource records and public skill ZIP have identical pre/post SHA256 hashes. The ready preview and the custom production domain each passed90 HTTP route checks,198 source preview/icon/Markdown asset checks and13 core asset/skill/data checks against the exact artifact. WWW redirects to the apex and production headers have no noindex restriction. No new form submission or notification was sent; private routing is unchanged.

Responsive browser evidence:1440x900 and390x844 layouts, source guide, search, MCP filtering and mobile inspector. No horizontal overflow. The in-app browser's localhost75percent zoom was compensated for using verified CSS dimensions; local screenshots crop only unused capture canvas. Final production screenshot: `docs/screenshots/calm-live-desktop.jpg`.

Receipts: `research/netlify-calm-preview.json`, `netlify-calm-status.json`, `netlify-calm-production.json`, `calm-preview-verification.json`, `calm-live-verification.json`, `calm-preservation-before.sha256`, `calm-tag-contrast.json`, `calm-rich-results-before.json`, `calm-rich-results-after.json`.

The temporary local validation server62161, PTY session95569, was stopped. Search Console indexing/ranking and physical-device touch testing are not claimed. Google Rich Results tests below are representative sample URLs; they do not imply that all77 collection/resource routes were individually submitted to Google.

## Google Rich Results Test after publication

| Sample page | Google result | Report |
|---|---|---|
| / | Crawled; no supported rich-result items detected | [Google report](https://search.google.com/test/rich-results/result?id=YfiwLr07MBQHkgr2uQqNuA) |
| /libraries/ads/ | 1 valid items: BreadcrumbList | [Google report](https://search.google.com/test/rich-results/result?id=Hy2nhk0Mqn5D_DS1VTc3Vw) |
| /libraries/emails/ | 1 valid items: BreadcrumbList | [Google report](https://search.google.com/test/rich-results/result?id=NCvdcsgxfC9x21HEQ7Ctkg) |
| /resources/email-love/ | 2 valid items: Article, BreadcrumbList | [Google report](https://search.google.com/test/rich-results/result?id=oL_FOyrm9eZ1Nr7z-4OVXw) |
| /resources/mobbin/ | 2 valid items: Article, BreadcrumbList | [Google report](https://search.google.com/test/rich-results/result?id=ajL5Q3PM0ZF_R-bQzWX00Q) |

Both category samples and both resource samples show no errors or warnings in their final reports. The homepage reports no supported rich-result items, rather than a schema error. Email Love now has only Article and Breadcrumb items; the extra Paywalled Content item is gone. These are live URL tests after the new deploy was published, not pasted-code tests.
