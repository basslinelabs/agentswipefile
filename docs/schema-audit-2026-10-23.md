# Agent Swipe File structured-data audit

Audited October 23, 2026 using the local schema skill and current official Google and Schema.org documentation. Source branch: codex/schema-audit, based on the merged branding PR.

## Coverage and findings

- Crawled every one of the 142 production sitemap URLs: 142 HTTP 200 responses; no invalid JSON-LD, canonical conflicts, duplicate titles/descriptions or orphaned pages found by the live audit.
- Checked all 144 generated HTML files, including intentionally non-indexable thank-you and 404 pages. Current Schema.org vocabulary recognized every emitted type and property name. This vocabulary-name audit does not replace type-range or semantic checks.
- Existing markup was valid; two completeness improvements were identified and implemented: a CollectionPage/ItemList for the three visible field notes, and explicit AboutPage relationships to the publisher Organization. Neither is a mandatory Google property or a new rich-result type.
- Added regression checks for guide-list names, order, URLs and count; About-page entity linkage; author resolution; timezone-aware publication/modification chronology; visible descriptions; image existence; exact breadcrumb link parity; site-name consistency; publisher-logo URL and actual dimensions.
- Strengthened deployment verification to compare the full JSON-LD graph of every fetched HTML route with the reviewed artifact, rather than only checking that a graph exists.
- Full build/check suite passed. Preview verification matched schema across 143 HTML index routes, 327 resource/media/Markdown assets and 314 core assets. The 404 file is checked locally, not an index.html route in that verifier.
- All 109 resource records, source-review dates, publication dates, logo/favicon assets and approved share card are unchanged. No ratings, offers, invented company profiles, FAQ eligibility or performance claims were added.

## Google Rich Results Test

10 representative production URL tests and two code-mode tests for the changed templates passed. These cover the homepage, resource guide, category, collection, editorial guide, skill, branding, agent-toolkit, contact, policy, guide-index and About templates. This is template-level Google coverage; the other URLs were checked by the complete local and live crawls, not individually submitted to Google.

| Page | Mode | Valid items | Google result |
| --- | --- | --- | --- |
| https://agentswipefile.com/collections/website-sections/ | url | 2 | [Result](https://search.google.com/test/rich-results/result?id=oueHJbUS6iQUiMLRsL8Vmg) |
| https://agentswipefile.com/guides/choose-ad-inspiration/ | url | 3 | [Result](https://search.google.com/test/rich-results/result?id=WHhfv339cb2Eo2bXI8pfBA) |
| https://agentswipefile.com/libraries/ads/ | url | 2 | [Result](https://search.google.com/test/rich-results/result?id=ejDzJ0GbElczxIQxUVEapQ) |
| https://agentswipefile.com/skill/ | url | 2 | [Result](https://search.google.com/test/rich-results/result?id=OM8kgQucnBpDVX-P3TEgeg) |
| https://agentswipefile.com/brand/ | url | 2 | [Result](https://search.google.com/test/rich-results/result?id=zROOv8BPCEc1Bd92QzAqiQ) |
| https://agentswipefile.com/for-agents/ | url | 2 | [Result](https://search.google.com/test/rich-results/result?id=I-rC4DI8ihqaxRnTlkQXgw) |
| https://agentswipefile.com/suggest/ | url | 2 | [Result](https://search.google.com/test/rich-results/result?id=NxCrVHkXrCR7W9GYc4HTJw) |
| https://agentswipefile.com/privacy/ | url | 2 | [Result](https://search.google.com/test/rich-results/result?id=_vQWWq6_CsUjW_e1gPY7pw) |
| https://agentswipefile.com/ | url | 1 | [Result](https://search.google.com/test/rich-results/result?id=6MJFewj3p8zTuhnnwYNxvA) |
| https://agentswipefile.com/guides/ | code | 2 | [Result](https://search.google.com/test/rich-results/result?id=5SbL32h8r-ulNqKByd9RRQ) |
| https://agentswipefile.com/about/ | code | 2 | [Result](https://search.google.com/test/rich-results/result?id=zbA-lOuHk8NcmSuxy4UKZA) |
| https://agentswipefile.com/resources/mobbin/ | url | 3 | [Result](https://search.google.com/test/rich-results/result?id=p_6q1dh8RrXP-s78-STk3g) |

The two preview URL-mode tests were not eligible for a live crawl because the deploy preview is intentionally noindexed. They are recorded as restricted, not passed. The complete reviewed markup for those pages was then tested successfully using Google's code-input mode. Generic ItemList and SoftwareSourceCode data help describe the site but are not independently reported as Google rich-result features. Google counted Organization, Breadcrumbs and, on editorial pages, Article items. Validation does not guarantee indexing, ranking, favicon refresh or a particular search appearance.

## Release state

The fixes are prepared on a review branch with a verified preview at https://6adbb2430f9d75490064aece--agentswipefile.netlify.app/. Production remains the approved branding deploy 6adbacc247fd2461e4d75831. This audit has not promoted a new production deploy. Repository AGENTS.md requires a branch and PR and defines Ramon's merge as release approval. After approval, promote the exact verified schema deploy 6adbb2430f9d75490064aece and rerun production verification plus live Google URL tests on /guides/ and /about/.

## Reproduce

From the project root, run `npm run build` and `npm run check`. For a complete live crawl, use `python3 scripts/audit_seo.py --label <unique-label>`. For deployment/schema parity, use `python3 scripts/verify_publication.py --base <deployment-url> --artifact dist --receipt <receipt-path>`; add `--production` for the primary domain.

Evidence is under research/schema-audit-2026-10-23/ in the branch. Full per-page live graphs and user-facing evidence are included in the handoff outputs.

## Primary references

- https://developers.google.com/search/docs/appearance/structured-data/article
- https://developers.google.com/search/docs/appearance/structured-data/breadcrumb
- https://developers.google.com/search/docs/appearance/structured-data/organization
- https://developers.google.com/search/docs/appearance/site-names
- https://schema.org/CollectionPage
- https://schema.org/ItemList
- https://schema.org/SoftwareSourceCode
- https://schema.org/version/latest/schemaorg-current-https.jsonld
