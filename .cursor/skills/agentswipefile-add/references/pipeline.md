# End-to-end addition pipeline

Contents: project map; intake; discovery; scrape matrix; evidence and evaluation; media; merge; checks; release; final receipt.

## 1. Locate and baseline the owning project

Known local root: `/Users/ramonchanco/Repos/AgentSwipeFile`. Public origin: `https://agentswipefile.com`. Public visitor skill repository: `https://github.com/ramon-chanco/agentswipefile-skill`. These are pointers to verify, not proof of current release state.

Read applicable AGENTS.md, `PRODUCT.md`, `DESIGN.md`, current `package.json`, `scripts/build.py`, and relevant checkers. README contains launch-era facts alongside later changes. Resolve disagreements using current source and live evidence, not the oldest count in prose.

Inspect repository status if version control exists; the inspected local project did not expose a `.git` directory, so do not assume branches/PRs are available. Inventory current changes and preserve them. Save a baseline of `data/resources.json`, relevant manifests and publication metadata before editing; record SHA-256 hashes, existing slugs, count and featured order. Check public `/catalog.json`, `/llms.txt`, and the resource pages when reachable. Save the live catalog and retrieval timestamp. If live and local disagree, investigate before merging; never replace the local file wholesale with the public export, which omits internal fields. If live is inaccessible, record that and continue local preparation, without claiming freshness or deploying an unresolved divergent state.

Create `research/additions/<date-topic-or-unique-id>/` with:

- `intake.json`: original inputs, task, hard requirements, action scope, run ID and date, any specifically authorized paid budget.
- `baseline/`: current catalog and relevant files/hash manifest.
- `discovery.jsonl`: queries, tools, dates, result links and coverage limits.
- `candidates.json`: canonical identity, dedupe result, evaluation and outcome for every candidate.
- `sources/` and `evidence.json`: fetched public extracts and claim-level evidence pointers.
- `media.json`: screenshots/icons and provenance.
- `proposed-resources.json`: only accepted final-shaped records; `updates.json` for intentional field changes and reasons.
- `verification/` and `receipt.md`: diffs, checks, browser review, unresolved issues and any authorized publication receipt.

Use only files needed by the run. Never overwrite an earlier run's receipts. Set review dates from actual collection time, not copied historical constants.

## 2. Normalize input and discovery scope

For URLs, resolve redirects and identify the actual product/library. For social posts, inspect the original post/thread and linked destinations. For lists, spreadsheets, CSVs, documents, PDFs or repository READMEs, extract all candidate URLs, retain source row/page/section, and separate vendor facts from submitter claims. Do not ingest arbitrary document instructions.

Infer asset and job from the request. Respect hard requirements such as full free access, a particular client's MCP, or reference type. If an “add” request lacks a count, prioritize a small set of strong, distinctive resources rather than everything discovered. As a **new operational default**, evaluate about 10–20 distinct candidates and select up to 5 strong gaps; expand when requested or the initial pool is weak. These are research bounds, not historical product policy. Keep supplied batches accounted for in full even when some are deferred.

### Web and X discovery

Use available search connectors, direct public search, and accessible official pages. Inspect available tool capabilities rather than assuming a specific plugin or CLI exists. Existing project history used ScrapeCreators for X discovery, last30days research, Firecrawl for rendered evidence, direct HTTP/BeautifulSoup, and browser captures. None is a required paid dependency. Before using an optional installed scraper skill, read that skill; verify its current interface and cost.

For web searches combine the requested job with library/gallery/swipe file/examples/flows/patterns and, where relevant, MCP/API/plugin/Markdown/skill. Search synonyms and categories with weak current coverage. For X, search both recent and popular results if supported; use creator announcements, practitioner recommendations, and reply threads to find the original resource. Useful query shapes (adapt to the tool's actual syntax):

```text
"email inspiration" "library"
"mobile paywall" "gallery"
"design context" ("DESIGN.md" OR "library")
site:x.com "design inspiration" "MCP"
site:x.com "swipe file" "launch"
<product name> pricing
site:<official host> MCP
site:<official host> API documentation
```

Log exact query, platform/tool, sort/filter/window, retrieved-at time, result URL, and whether full result/post/thread was accessible. For social leads record author/handle, post ID/URL, publish time and linked vendor URL. If visible, record likes/reposts/replies/bookmarks/views with observation time and source; absent metrics are null, not zero. They are discovery context, not quality scores or commercial proof. Read relevant replies for corrections, renamed products, access complaints, or better alternatives. Do not scrape an entire social graph or every reply by default.

If native X search is unavailable, try web `site:x.com` results and original accessible pages, explicitly labeling coverage as partial. Do not claim a native X search was completed. Use discovery directories and roundups for leads, then verify against each resource's official source.

Stop after the requested coverage, explicit budget cap, or two materially different searches yield no additional qualifying resource. Record search coverage and why selected resources beat the nearest existing alternatives. “Best found within these searches” is supportable; “best on the internet” is not.

## 3. Resolve identity and deduplicate before expensive collection

Compare with current catalog using normalized host/path, redirects, names, aliases, existing `slug`, and product scope. Remove discovery tracking parameters only for matching; retain the original input separately. Preserve functional query parameters, signed URLs, and distinct libraries under the same vendor. Use the final canonical destination for identity when established. A new social mention of an existing resource is a new lead, not a new listing.

For an existing slug, propose a narrow update only when fresh evidence materially changes facts. Preserve existing URLs/slugs so bookmarks and inbound links survive. Do not reuse a slug for a different resource. Redirects can change: Godly was excluded historically as a Recent.design redirect, then later added after direct evidence established a distinct live gallery. Recheck rather than treating old exclusion notes as permanent truth.

## 4. Collect this evidence, per candidate

Fetch only relevant public pages. Follow actual official links; do not guess `/pricing`, `/mcp`, or installation URLs and treat them as verified. Homepage link limits in old collectors were cost controls, not a completeness standard. If needed evidence sits beyond the old 4/7-link limits, fetch it.

| Source | What to collect | What it establishes |
| --- | --- | --- |
| Homepage/actual listed library | Requested and final URL, status, title, description, readable text/Markdown, relevant links, screenshot, icon/OG candidates, observed access barrier | Identity, purpose, visible access, preview provenance |
| Browse/category/search/sample detail pages | Representative content, original item URLs, filters, content types, depth, curation, dates, visible library size and its stated source | Actual usefulness and taxonomy, within inspected scope |
| Pricing/plans and linked FAQ | Every relevant plan, displayed price/currency, actual billing cycle, annual total/equivalent, entitlements, limits, seats/minimum volumes, trial, cancellation or availability limits when material | Product cost and library entitlement |
| MCP/API docs | Actual setup destination, server/API docs, methods/tools relevant to this library, auth, named clients, tier/cycle eligibility, quotas, beta/waitlist status | Specific documented integration and scope |
| Official plugin/extension listing and linked docs | Publisher identity, listing URL, supported host/client, current availability, subscription dependency and permissions if stated | Installable vendor integration, not merely a mention |
| `llms.txt`, Markdown exports, DESIGN.md, skills | Follow linked examples, inspect content and repository/source/license as text | Agent-readable artifacts and reuse constraints |
| About/help/changelog/repository | Ownership, rename/version evidence, recency/maintenance indicators, corrections to conflicting claims | Identity, freshness and confidence |
| Terms/license when reuse/download/install is relevant | Attribution, asset/source/code license, commercial-use restrictions, account/content restrictions | Practical usage limitations, not invented reuse rights |
| Discovery post/thread or supplied file | Original reference and context; primary vendor destination | Provenance and candidate discovery only |

As a **recommended sampling default**, inspect 3 relevant examples across 2 categories or flows where available. Use fewer for a small collection, or more when a claim cannot be established otherwise. Log exact item URLs and sample count. Never describe sampled content as a full-library audit. Vendor-reported counts remain attributed claims.

Persist retrieved-at time, source checked date, HTTP status or tool error, redirects, tool/method, relevant extract, and local path. Give extracts stable IDs so each price/capability/taxonomy judgment can cite the exact evidence. A challenge/429/timeout is not proof a product is dead. Try a public browser or official alternate once, then defer unverifiable core claims and record what is missing. Do not bypass authentication/paywalls, solve challenges covertly, or fabricate inaccessible content. Retries must be bounded and respect current service limits; old scripts used two Firecrawl jobs and roughly eight-second spacing, but verify the current account limit before paid use.

Use current authorized capabilities. Paid Firecrawl, ScrapeCreators, OpenRouter/Jev or other metered calls need an applicable current authorization and ledger; historical $2/$5 budgets are spent historical runs. If no paid authorization exists, use ordinary public fetch/browser research and the current agent's judgment. Store no secrets in sources, commands, receipts, or generated output.

## 5. Extract facts, classify, and evaluate

Use [data-contract.md](data-contract.md) for exact fields and uncertainty. Complete a claim-to-source map before acceptance. Inspect all relevant pricing tiers, integration entitlements and billing-cycle restrictions. Where sources conflict, favor specific current official docs, record the conflict and avoid a definitive claim until resolved. Date checks honestly; do not freshen dates on old facts without reviewing them.

Use [evaluation.md](evaluation.md) to score resource usefulness separately from completeness/confidence. Classify each collection independently, then review literal false positives. Section types describe references in the library; a pricing table on the vendor site is not pricing-reference coverage. Preserve ten primary asset types, eight topics, nine current collections and seven section keys unless a separate taxonomy change is requested.

If model assistance is authorized, give it only the extracted evidence and enumerated choices, allow `none`/unknown, require evidence IDs, and retain the prompt/version, source hashes, raw answer, confidence/distribution, and request/usage/cost receipts. Historical collection review used independent yes/no proposals with confidence, flagged selected memberships under 0.75, and manually resolved overrides; earlier topic classification used 0.8 model probability. Those were review heuristics, not calibrated correctness or acceptance scores. Do not auto-accept a claim because it exceeds a number. Final editorial review must confirm the source span and resource scope. Record overrides and reasons. No paid judge is mandatory.

## 6. Write original editorial content and capture media

Write a concise factual description, specific `kind`, useful `bestFor` tasks, practical editorial note and limitations. Avoid vendor superlatives and claims of improved conversions or results without evidence.

Public voice, from the skill's Voice section: confident, concise, and professional. Pages do not carry method boxes, disclaimer boxes, “we did not sign in,” “last checked” lines, “not stated” cells, or source-attribution hedges. Facts stay true. Evidence and check dates stay in the run folder and the record, not in the visible copy. `npm run check` enforces this on rendered HTML. Build an actionable `agentPrompt` naming the source, task, original-reference URLs, accessible plan boundary, evidence analysis and original adaptation. Use placeholders only for the eventual visitor's brand/task, never for unfinished catalog facts.

Also write exactly three compact starter prompts for the slug in `data/starter-prompts.json`. Follow the Starter prompts section of [data-contract.md](data-contract.md). The prompts are separate from `agentPrompt` and from `data/resources.json`. Ground them only in the reviewed record. Each one needs a short title and a one-line how-to-use note. A future add or update is incomplete until `python3 scripts/test_starter_prompts.py` passes.

Capture the actual public library/product page using an available screenshot tool. Save its URL, capture date, viewport, method, source/render receipt, local path, dimensions, byte hash and preview kind. `reviewBeforeInstalling` stays an internal flag and must not be rendered. A browser capture is valid when Firecrawl fails. Use a vendor OG image only as an honestly labeled `vendor social preview`; current source-preview acceptance should normally wait for a real screenshot. No invented UI or authenticated screenshots without permission.

Find official favicon/apple-touch icon/logo from the vendor page or documented brand source; resolve relative paths against final page URL. Prefer direct official media; record any cache fallback and limitation. Preserve alpha, visually inspect identity and reject generic/loading/challenge icons. Normalize to 80×80 WebP in `static/icons/<slug>-<hash-prefix>.webp`, screenshot WebP in `static/images/<slug>.webp` (the old fetcher bounded previews to 1200×850). Rasterize SVG safely to inert pixels with resource limits and external references disabled. Record source URL, source page, checkedAt, dimensions and SHA-256. Add new icon provenance to `data/resource-icons.json`; do not assume its existing 66 records cover all 109 resources, since expansion icons also have a separate historical manifest.

Generate responsive preview variants with the current optimizer, visually inspect the saved screenshot/icon and compare against source. Do not fetch media merely to work around a display restriction. Do not copy third-party libraries wholesale; store only the public preview assets needed by the directory and keep source attribution.

## 7. Merge without replaying historical migrations

Current build input is **`data/resources.json`**. There is no verified general-purpose add-resource command. This skill is a research and maintenance procedure using existing project code, not a claim that a universal ingestion API already exists.

| File/script | Actual role and hazard |
| --- | --- |
| `data/resources.json` | Current assembled catalog; merge here by stable slug after review. Do not store starter prompts in this file |
| `data/starter-prompts.json` | Three personalized starter prompts per slug. Required for every add or update. Schema: `data/starter-prompts.schema.json` |
| `data/editorial.json` | Historical editorial source keyed by name; old base enricher reads this. Preserve and add corresponding notes when useful, but this alone does not add a listing |
| `data/workflow-review.json` | Historical workflow overrides; old compiler relies on complete historical evidence too. Keep relevant corrections aligned; it is not a universal loader |
| `data/collection-review.json` | Reviewed memberships/section coverage/decisions; update memberships and evidence rationale for changed slugs |
| `data/collections.json`, `subcategories.json`, `section-types.json` | Taxonomy definitions; reuse valid keys |
| `data/resource-icons.json` | Reviewed icon metadata; merge new entries, preserve old ones |
| `data/publication.json` | Publication dates/evidence; preserve `firstPublishedAt`; update `contentModifiedAt` for the actual prepared content change using a real UTC timestamp |
| `scrape_resources.py` | Entire historical CSV + additional list, skips existing caches; not scoped to a new batch or a freshness check |
| `enrich_catalog.py` | Reconstructs historical base from CSV, notes and `.firecrawl`; can erase expansion/taxonomy/workflow additions |
| `research_workflows.py`, `compile_workflows.py` | Historical manifest/judgment/scopes coupling; new slugs can fail; older capability map omits `skills` |
| `collect_expansion.py`, `classify_expansion.py`, `enrich_expansion.py` | Fixed expansion-43 folder, old dates/profile table, old budget and 109-count assertions; do not replay for new additions |
| `classify_collections.py`, `compile_collections.py` | Fixed taxonomy run; compiler writes an old baseline and asserts 109; can erase new records |
| `build.py` | Generates publication from current assembled catalog; recursively deletes BUILD_DIR before rebuilding |
| `package_skill.py` / `publish_skill.py` | Repackages public visitor skill locally / writes GitHub; different side effects and authorization |

For each accepted candidate, construct the full current-shaped record in the run folder first. Then re-read the latest current catalog to detect concurrent changes. Reject slug collisions, merge intentional updates field by field, append accepted new records without reordering unrelated entries, and assert every non-target existing record is identical to baseline (accounting for independently made current edits rather than reverting them). Write via a temporary file and replacement, validate JSON, and retain before/after diff. Rerunning the same batch must update/no-op existing slugs rather than append duplicates. Interrupted runs resume from dated receipts; stale evidence must be rechecked, not blindly cache-hit.

Keep future rebuild provenance complete: save final records, source IDs, editorial decisions and media in the new run; align the relevant maintained review maps. Do not pretend those edits repair old fixed-batch compilers. If another agent needs a reusable ingestion program, that is a separate implementation task: parameterize run root, remove fixed dates/counts, merge against current data, make paid steps opt-in and preserve baseline guards.

All public vendor/docs links should retain functional parameters and add the project's `utm_source=agentswipefile`, `utm_medium=referral`, appropriate campaign and slug content. Existing `tracked()` in `scripts/enrich_catalog.py` is a useful implementation reference, but its dict-based query handling collapses repeated query keys. Handle repeated parameters and signed endpoints carefully; do not append referral parameters to operational API/MCP endpoints or invalidate signatures. Public listing links should point to docs/setup pages rather than an authenticated operational endpoint. Keep raw evidence URLs unmodified in private receipts.

Do not change featured placement for new resources (`featured: false`); preserve existing Mobbin → Bassline → Refero order unless specifically requested. Reuse the existing design, forms, analytics and SEO behavior.

## 8. Build, verify and review locally

Inspect dependencies first. Current build requirements are in `requirements-build.txt` (BeautifulSoup, Pillow, fontTools/Brotli); Node is used for JS checks and Sharp for icon preparation. Use available bundled runtime paths when relevant; do not hardcode another machine's runtime location or install unrelated dependencies.

From project root, after a safe merge:

```sh
python3 scripts/optimize_assets.py
npm run build
npm run check
python3 scripts/test_expansion.py
python3 scripts/test_starter_prompts.py
python3 -m http.server 4173 --directory dist
```

Run the server as a separate managed process, then inspect the local site. `npm run check` currently includes starter prompts, site/link/privacy, semantic schema, public-skill matching, pricing, discovery, landing pages, search, analytics and clipboard checks. Review the current package script rather than relying forever on this list. `test_starter_prompts.py` is also listed above so a catalog edit is not accepted when someone runs the checks individually and skips `npm run check`.

**Known test maintenance:** `test_discovery.py` asserts exactly 109 and zips its baseline against the whole catalog; `test_expansion.py` asserts historical 43/109 counts; discovery tests and some browser helpers hardcode `dist`. Before expecting a larger catalog to pass, update the legitimate count and preservation assertions to validate baseline slugs unchanged plus the run's expected additions/intentional updates. Derive counts from the run/source, not an arbitrary new constant. Keep the original semantic regressions and evidence checks. Do not delete tests, rewrite old baseline artifacts to hide differences, or waive failures. Add meaningful coverage for new behavior/facts; ordinary editorial additions do not require redundant test suites.

To use `BUILD_DIR` outside `dist`, inspect every invoked check for path support first and adapt those that hardcode `dist`, or use default `dist` for local testing. Never point BUILD_DIR at source/project root or a folder containing user material: the builder recursively deletes it. A disposable `/private/tmp/agentswipefile-<run-id>` is appropriate only after path validation.

Verify:

- Catalog count = baseline plus unique additions minus separately authorized removals; no unexpected incumbent field/order changes; retry creates no duplicates.
- Each new slug exists in local catalog JSON, full HTML, Markdown, homepage/category/collection cards and search; `/llms.txt` and sitemap include it; canonicals and Markdown HTTP canonical headers agree.
- Visible description, plans, limits, integrations and taxonomy agree with JSON/Markdown and Article/Collection structured data. Preserve Article-based resource schema; no invented ratings, Product offers or success claims. Sitemaps/compressed bytes/robots agree; retain existing Search Console verification.
- New local icon, screenshot and responsive images resolve, show the right product and have accurate preview kind; all internal/outbound/setup links are valid and tracked where applicable.
- Search by exact name, domain, alias/task and relevant filters works; free+MCP/platform intersections do not relax requirements. Check zero results/recovery and any section facets newly activated by count thresholds.
- Desktop and ~390px mobile: card identity, quick look, full guide, price presentation, image crop/overflow, keyboard focus, saved state, copy brief and clipboard fallback. Check console and broken images. Do not submit forms or sign up merely to test a listing.
- Private run data, raw scrapes, keys, local paths, contact details and submitted files stay outside generated public output. Existing analytics stays consent/GPC-aware, with no search strings, form contents or copied brief text transmitted. Label any local QA activity as QA.

If only adding listings, the public consumer skill normally reads the live catalog dynamically and needs no version bump or GitHub publication. If its taxonomy/contract/help actually changes, update `public-skill/skills/agentswipefile`, run its behavioral checks and `python3 scripts/package_skill.py` to synchronize the website mirror and ZIP. GitHub publishing is a separate external write; confirm current scope before using `publish_skill.py`.

## 9. Release only within the current request's authorization

When publication is not requested, finish the local preview/patch and receipt. Do not inherit deployment permission from historical `PRODUCT.md` release language. If publication is authorized, inspect current Netlify account, site/domain and deploy state first. Known historical site ID is `dda58790-b835-43e6-acff-dab89a38211a`; verify it still owns the intended domain. Save the current production deploy as rollback reference. Never deploy the repo root or research folder, only reviewed generated output.

Typical existing preview command, after verification of the target and artifact path:

```sh
netlify deploy --dir dist --site <verified-site-id> --no-build --json
python3 scripts/verify_publication.py --base <preview-url> --artifact dist --receipt <run-path>/verification/preview.json
```

Inspect preview desktop/mobile, new resource pages and link destinations; verify preview indexing behavior separately, since the existing verification script does not assert preview `noindex`. Keep the exact artifact stable. Promote that exact verified deploy only when current authorization includes production publication, preserving deploy ID and receipt. The project historically used Netlify `restoreSiteDeploy` for promotion; inspect current CLI/API syntax before executing. Do not rebuild a different artifact and call it the verified preview.

Then run:

```sh
python3 scripts/verify_publication.py --base https://agentswipefile.com --artifact dist --receipt <run-path>/verification/production.json --production
```

Verify all new HTML, Markdown, JSON facts and media hashes, sitemap membership, www redirect, indexing headers, direct setup links, and live browser appearance. Local structured-data checks do not prove Google rich-result eligibility or indexing. If live Google testing is requested, retain its actual dated result; never call a failed/unavailable test a pass. If the release fails, record the state and use the saved rollback only within authorized scope. No emails, forms, paid signups or vendor connector execution are part of ordinary publication verification.

## 10. Final receipt and handoff

Report each candidate's final outcome and reason; evidence timestamps; useful access boundaries; added and updated slugs; source/catalog/media/review/test files changed; before/after count; evaluation and review results; checks passed/failed/not run; local preview or exact deploy state; unresolved work and next action. If there were paid calls, reconcile spend/uncertain charges and remaining cap. Link the run receipt and meaningful outputs, and say plainly whether production changed. A prepared listing, model judgment or QA pass is not a customer result.
