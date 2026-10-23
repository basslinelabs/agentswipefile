# Pricing, banner and skill release

Published October 21, 2026. Live site: https://agentswipefile.com/.
Netlify production: `6ad94e50396a68f46944194a`. GitHub commit: `3c72507ca5b83f7442a6c3539ad7924984542b4d`.

## Corrected pricing

Refero's official pricing page was reviewed in its settled monthly, annual and lifetime states. The reviewed free preview covers about 3% of the library; it does not include MCP or the Figma plugin. Pro is $17 monthly or $120 annually ($10/month equivalent). Team pricing depends on seat count: monthly $20 / $18 / $16 per seat for 1–5 / 6–10 / 11+ seats; annual $140 / $130 / $120 per seat for the same bands. Lifetime is $250 once for one licensed user. Enterprise and customer-facing product integration plans require a quote. The vendor's displayed dollar strings are preserved; no checkout currency code, tax-inclusive amount or all-in team total was invented.

The shared pricing renderer now distinguishes a limited preview, a free-and-paid product, named paid access, unknown pricing and wider-vendor pricing. It no longer treats the first $0 plan as the complete product's price. Refero's inspector shows **Free preview + paid plans**, the preview limit and paid access context, with eight expandable plan options. Its full guide, sidebar, public Markdown, catalog, comparison/export facts and agent entitlement notes agree. Each verified Refero plan has a source URL, review date, billing cycle, inclusion and limitation data. Human review overrides retain the same information for future compilation.

Sources: https://refero.design/pricing and the official monthly/annual/lifetime DOM evidence in `research/pricing-skill-fix-2026-10-21/`.

## GitHub and skill

The public README uses the approved Agent Swipe File banner on its existing neutral background, replacing the glass-card art. This reuses the existing brand asset without a new generation. GitHub rendering and its loaded 1200 × 630 image were checked. Repository: https://github.com/ramon-chanco/agentswipefile-skill.

Skill version 1.1.0 requires reading relevant tiers and billing terms, distinguishes preview from full-library access, and separates free library access from paid connectors and business integration terms. Its helper still uses the Python standard library and public GET requests without authentication. The obsolete temporary DNS fallback is removed. Live matching returns Refero's limited preview with full plan context and excludes Refero from a hard free-MCP request.

The GitHub source, website skill mirror and complete downloadable ZIP agree. The old README image is removed from the package and repository. Publishing used the existing authenticated personal GitHub CLI because the connector exposes read-only access here. The commit is based on the previous tree, preserving unrelated remote files, and uses a non-forced update with a preflight head guard.

## Schema and release verification

- Build/check passes: 92 HTML documents, 90 canonical indexable URLs, 66 complete records, semantic JSON-LD graph checks, seven skill-matching tests, four pricing regressions and clipboard behavior tests.
- Final preview and production each pass 91 served HTML routes, 198 original resource media/Markdown assets and 216 core/optimized asset checks.
- Only Refero's catalog record changed. All other 65 source records are preserved. Mobbin → Bassline → Refero order, official icons, current layout, forms, referral parameters and analytics remain intact.
- Fresh Google Rich Results Test for Refero: **3 valid items** (Article, BreadcrumbList, Organization). Report: https://search.google.com/test/rich-results/result?id=2hoynnR4OJbR2CT7AQPCsA
- Fresh Google homepage test: **1 valid Organization item**. Report: https://search.google.com/test/rich-results/result?id=ncaPozPawUGjnnhYh_3qgg
- Pricing remains editorial data, not a fabricated seller Offer. No Product, review-rating or $0 software-offer markup was introduced to manufacture rich results. Canonicals, page/entity identity and source citations remain accurate.
- The public skill was fetched without authentication and matched against the local source; live helper tests used agentswipefile.com/catalog.json.

One consistency check caught generic patch context applying two Refero plan notes to unrelated records in an early preview. Those changes were corrected before production. The final artifact check verifies that only Refero differs from the original catalog snapshot. That early preview is not the published release.

No new contact test submission was sent. Search indexing, rich-result appearance, inbox delivery and fresh performance measurements are not claimed by these checks. The previous mobile performance result is not presented as a new measurement.

## Incoming 43-listing phase

Both supplied files are available and were validated. approved-43.csv contains 43 rows, 13 scored 5 and 30 scored 4, with 43 distinct hostnames and no exact-hostname overlap with the existing catalog. These are candidate research claims, not a new vendor verification. They have not been added or published in this release.

The locked next phase keeps the ten primary asset categories, adds the approved research groups as subcategories/searchable filters, verifies vendor facts and public preview assets, updates the skill to match the resulting taxonomy, then produces a Netlify preview for approval. No new listing deployment is authorized before that preview approval. Implementation notes: `design-plans/catalog-expansion-43.md`.

Evidence: `research/pricing-skill-fix-2026-10-21/`. Visual proof: `docs/screenshots/pricing-skill-fix-2026-10-21/`.
