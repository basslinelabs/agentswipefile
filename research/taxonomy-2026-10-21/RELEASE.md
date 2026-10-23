# Agent Swipe File: discovery and density release

Published to https://agentswipefile.com on October 21, 2026 (Pacific time).

Production deployment: `6ad95fe6e02a4bf99cf20218`.
Public skill: version 1.3.0, commit `282ec92a91e32939a24695cfb30bde074880bb8a` at https://github.com/ramon-chanco/agentswipefile-skill.
Previous 109-resource release, if a rollback is needed: `6ad9557dd7f8b4aad597d2e8`.

## What changed

- Kept all 109 resource records, source facts, pricing plans, integrations, previews, icons and legacy asset categories. Featured order remains Mobbin, Bassline, Refero.
- Added nine focused collections. Resources may appear in multiple collections when the source supports it; 28 currently do.
- Replaced the overlapping Focus menu with grouped collection navigation and a native collection picker on smaller screens. Legacy topic URLs and skill filters remain supported.
- Section filters appear only in Website sections. Access and section options need at least three matching resources and must narrow the current collection. Removed the overlapping client-platform filter options; client names remain searchable and documented in the resource guides.
- Search now handles domains, accents, common task phrases, singular/plural aliases, collection labels, native integration names and relevance ordering. Clear search and Clear all are distinct. Free access never implies a free connector.
- Smaller neutral cards, 24px asset tags, compact Featured badges and text-style Quick look actions. Desktop Quick look is 32px tall; mobile Save and Quick look retain 44px tap targets. Tightened headings, toolbar and inspector spacing without replacing the brand identity.
- Smaller public metadata projections; non-catalog pages no longer ship the complete search index.
- Updated the public catalog, Markdown, agent index, installable skill, helper, README, schema and sitemap.

## Collections

| Collection | Resources |
| --- | ---: |
| Landing pages & websites | 18 |
| Website sections | 23 |
| Product UI & user flows | 16 |
| Design systems & tokens | 8 |
| Brand identity & typography | 7 |
| Motion & interactions | 9 |
| Design context / DESIGN.md | 6 |
| Agent skills | 6 |
| Prompt libraries | 6 |

Section coverage: hero 9, navigation 7, pricing 4, testimonials 5, forms 3, CTA 9 and footer 8. These counts represent documented reference offerings, not the vendor's own website elements.

## Classification evidence and spend

Jev model `typesafe/jev-1.14` evaluated each collection independently using existing editorial facts and reviewed vendor-source extracts. Eight inputs were rerun with actual HTML source fallbacks. All 109 resources received a source-based review; model uncertainty and literal false positives were resolved in `data/collection-review.json`.

117 accounted calls cost **$0.022183728**, within the newly approved **$2** limit. The separate ledger and receipts are in `jev/`; `budget-summary.json`, `judgments.json` and `membership-review.json` preserve the evidence. No additional paid classification is needed for this release.

Examples of conservative review: a vendor pricing page does not establish a pricing-inspiration library; a logo on a generic website does not establish a brand library; a promotional video does not establish interface-motion coverage; MCP access alone does not establish DESIGN.md or an installable skill.

## Verification

- Local site and schema checks: 144 HTML files, 142 indexable canonical URLs, 109 complete records and Markdown guides; internal links, graph references, source logos, featured order, attribution and private-data checks passed.
- All 142 indexable routes are in the sitemap. Nine collection pages have matching CollectionPage, DefinedTerm, ItemList and BreadcrumbList data. No fabricated reviews, ratings, product offers or FAQ rich-result claims.
- Live verification: 143 index HTML routes fetched successfully, 327 resource media/Markdown files and 304 core assets matched the final build hashes; canonical, indexing headers and www redirect passed. See `live-verification.json`.
- Public skill: all eight published GitHub files match local source hashes. Website skill and ZIP match the build. See `github-verification.json`.
- Behavioral checks: original facts unchanged, multi-label boundaries, non-redundant facet coverage, skill-filter intersections, search aliases/ranking/free entitlements, clipboard fallback, GA4 consent/GPC, safe parameters and outbound classification passed. Original expansion tests also passed.
- Browser checks: desktop 1440×900 and phone 390×844; no horizontal phone overflow; domain search, task search, useful access filters, pricing-section results (4), no-results recovery, bookmarks, brief copying, preview closing and focus restoration verified. The clipboard and saved-resource state were restored after QA.
- Google Rich Results Test for `/collections/website-sections/`: **2 valid items**, Breadcrumbs and Organization, successful smartphone crawl. https://search.google.com/test/rich-results/result?id=XsW7FG6DtlFMTKg5btHQHw
- Screenshot proof: `screenshots/asf-compact-desktop.png` and `screenshots/asf-compact-mobile.png`. The final later changes only refined search matching and redundant options; the verified visual styles are unchanged.
- Contact forms retained; no new submission, email or notification was sent during this release.

## Google Analytics

Verified the existing Agent Swipe File property **560087471**, web stream **16177677097**, measurement **G-BB0R42K5CP**. The existing `resource_id` dimension was retained. Added event-scoped dimensions for `resource_name`, `category`, `collection_id`, `link_type`, `destination_host` and `section_type` without duplicates.

The production GA4 Realtime report received the QA `resource_preview`, `resource_view`, `resource_save`, `resource_unsave`, `agent_brief_copy`, `resource_documentation_click` and `resource_outbound_click` events. Drilling into the save event confirmed `resource_id=refero`. QA events are test activity, not customer traction. See `analytics.md` for the event map and reporting instructions.

Analytics remains opt-in, respects Global Privacy Control and does not transmit search text, emails, form contents, full query strings or copied briefs. Enhanced measurement was already off and remains off, avoiding automatic site-search/form collection. Acquisition parameters are retained on page views; event URLs drop query strings.

Google can take 24–48 hours to expose new custom dimensions in standard reports and explorations: https://support.google.com/analytics/answer/14239696?hl=en. Realtime receipt is verified; historical ranking or traffic outcomes are not claimed.
