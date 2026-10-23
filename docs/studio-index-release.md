# Studio Index release

Published October 21, 2026 at https://agentswipefile.com.
Production deploy: `6ad907fad4b5106ac1b9ffc5`, promoted from its ready Netlify preview at 18:45:20 UTC.

## Result

The selected Studio Index direction is implemented across the catalog and editorial site. The desktop catalog has asset navigation, search and access filters, source cards and a persistent facts inspector. Mobile uses a horizontal taxonomy and an inline preview with focus-return on close. Canonical resource titles remain direct links and all catalog items are rendered without a client-side data fetch.

All 66 resource records are preserved losslessly, including their source images, descriptions, workflow fields, pricing plans, billing qualifications, limitations, review dates and complete agent prompts. The curated display order begins with the featured Bassline waitlist listing. All 10 category routes, 66 canonical guides, 66 Markdown exports, three field guides, contact forms, JSON catalog, llms.txt and public skill remain.

## Verification

- `npm run check` against `/private/tmp/agentswipefile-studio-release`: 91 HTML pages, 89 indexable pages, 11 collections, 66 full resource guides, three editorial guides and the skill source schema; all graph references resolve.
- Internal links/assets, unique titles/canonicals, full catalog fidelity, visible/schema list agreement, breadcrumb order, sitemap coverage, source UTM attribution, private-address boundary and skill matching pass.
- Browser checks at 1536×1024, 1440×900 and 390×844 CSS pixels: no horizontal overflow; visible source images loaded; no console errors. Search plus MCP returned Email Love and Panoramata for the email query. Saving, saved-only filtering, unsaving to empty state, complete clipboard copy, mobile inspector close and focus-return were verified.
- Production HTTP checks: 16 routes/data/download endpoints return 200; public data files match the local artifact exactly; no production X-Robots-Tag noindex restriction; www redirects to the apex domain. See `research/studio-live-verification.json`.
- HTTPS certificate covers apex and www and is issued. Mobile footer links keep sponsorship, suggestions, curation and field notes available when the desktop rail collapses. Existing private contact routing was preserved; no new test email was sent for this visual release.
- Google Rich Results Test successfully crawled `https://agentswipefile.com/resources/mobbin/` on October 21 at 11:40 AM Pacific and detected one valid Article plus one valid Breadcrumb item with no warnings. [Test result](https://search.google.com/test/rich-results/result?id=lsD1aDDOqNeiGr7slND-jg). This validates the sampled markup; it does not establish indexing, ranking, citations or results for every page.

## Schema and agent access

A single connected JSON-LD graph ties the Organization, WebSite, canonical WebPage and relevant ItemList, Article, BreadcrumbList or SoftwareSourceCode together. Vendor entries are editorial CreativeWork references without fabricated ratings, reviews or offers. Editorial timestamps are timezone-qualified and grounded in the first production deployment and this revision; vendor source-review dates remain separate.

JSON, Markdown, standard HTML links and the no-auth public skill provide the actual machine-readable interfaces. Existing skill tests preserve distinctions between a free library and a paid connector, between vendor-wide features and resource-native access, and between source screenshots and authenticated integration evidence.

Guidance reviewed: [Google structured-data policies](https://developers.google.com/search/docs/appearance/structured-data/sd-policies), [Google AI search features](https://developers.google.com/search/docs/appearance/ai-features), [CollectionPage](https://schema.org/CollectionPage), [SoftwareSourceCode](https://schema.org/SoftwareSourceCode).

## Design review and provenance

Manual finish review disposition: **ship**. The review and documentation passes ran inline under the user's sequential-agent instruction. See `.impeccable/review/finish-review.md`, `DESIGN.md` and `.impeccable/design.json`.

An initial literal-comp reproduction workflow was superseded by code-led implementation of the selected direction against the real catalog. Its failed plate gate and overall pixel-diff score (0.6733) remain recorded; no automated reproduction pass is claimed. The decision mockup contained illustrative vendor screenshots and incidental data, while the user required the existing resource details and agent skill. The final build keeps those actual screenshots and facts. Source asset paths, official URLs, review dates and hashes are recorded in `.impeccable/build/source-asset-provenance.json`.

Screenshots are browser captures cropped to the measured CSS viewport to remove surplus blank canvas from the in-app browser capture. Their site content was not retouched.


The later user-approved Paper Archive identity supersedes this release’s visual palette and brand treatment. The browsing structure remains. See `docs/paper-archive-release.md` for the current production deployment.
