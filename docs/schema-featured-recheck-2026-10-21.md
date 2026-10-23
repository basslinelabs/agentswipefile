# Homepage and featured-resource schema recheck

Published on October 21, 2026. Production deploy: `6ad93ff76241125fad707f24`.

## Result

All four live Google Rich Results Tests pass with no reported errors or non-critical issues.

| Page | Google result | Report |
| --- | --- | --- |
| Home | 1 valid Organization item | [Google report](https://search.google.com/test/rich-results/result?id=yneJug8GkTmJ0-hi9X899Q) |
| Mobbin | 3 valid items: Article, BreadcrumbList, Organization | [Google report](https://search.google.com/test/rich-results/result?id=RVIMOPdAvzYC2wFLTUTrYw) |
| Bassline | 3 valid items: Article, BreadcrumbList, Organization | [Google report](https://search.google.com/test/rich-results/result?id=q8jESJLO2p0Dnl9JjvDQAA) |
| Refero | 3 valid items: Article, BreadcrumbList, Organization | [Google report](https://search.google.com/test/rich-results/result?id=i8_PZ4nZ8EN3pIN5Da8WEQ) |

The homepage's directory ItemList is useful structured data but does not itself establish eligibility for Google's supported carousel types. Its order and vendor images were checked directly against rendered content. Rich-result eligibility does not guarantee the final search appearance. See [Google's carousel documentation](https://developers.google.com/search/docs/appearance/structured-data/carousel).

## Correction and identity checks

The original list already had the right positions: Mobbin 1, Bassline 2, Refero 3. The visible vendor logos were not carried into resource identity metadata.

- Added captioned ImageObject logo metadata to collection ListItems, using each actual vendor icon and its real dimensions.
- Added the vendor icon as the resource CreativeWork's `thumbnailUrl` on resource guides. This is valid CreativeWork metadata; no unsupported `logo` property was invented for that type. [Schema.org thumbnailUrl](https://schema.org/thumbnailUrl) and [ListItem image](https://schema.org/ListItem) define these properties.
- Featured list entries have the accurate description “Featured resource.” No nonstandard `isFeatured` property or star ratings were added.
- Bassline uses `/icons/bassline-official-mark.webp`, derived from the current official mark on usebassline.com. Mobbin and Refero retain their current source icons.
- Guide Article images, primary page images and social previews remain the actual source screenshots. Vendor icons do not replace editorial screenshots.
- Agent Swipe File remains the directory publisher. Vendor branding does not make a vendor the publisher of this site.

Shared-template checks cover all 11 collection pages and all 66 resource guides, keeping logo metadata consistent across the site. Independent Schema.org validation of home and Bassline reports zero errors and zero warnings; the Bassline test explicitly includes the official logo URL.

## Release verification

- Local build/check: 92 HTML documents, 90 canonical indexable URLs, 66 complete resources, graph/reference/image checks and five skill-matching tests pass.
- Live artifact verification: 91 served HTML routes, 198 original resource media/Markdown assets and 216 core/optimized assets match the tested build.
- All catalog facts, featured order, private form markup and public skill are preserved. No new form submission or notification was sent.
- No visible layout or UX change was part of this schema release. Current performance was not re-benchmarked; the earlier 2.3-second mobile LCP result is not represented as a new measurement.

Raw graphs, Google test records, validator signals and deploy receipts: `research/schema-featured-recheck/`.

UX recommendations are separate and unimplemented: `design-plans/ux-audit-2026-10-21/review.md`.
