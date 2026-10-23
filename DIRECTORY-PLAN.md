# ContentRefs: directory research and build plan

Research date: October 20, 2026, Pacific Time. Working name only. Domain records checked October 21 at 06:29 UTC, equivalent to October 20 at 11:29 p.m. PT.

## Recommendation

Build **ContentRefs**, a curated directory of **content reference libraries for people working with AI agents**.

**Homepage promise:** Find the right references for your next piece of content.

**Supporting line:** Explore ad libraries, social examples, email inspiration, creative formats, and context tools. See what each source offers and how to use it with your agent.

Start with creators, creative strategists, and small marketing teams making ads, social content, and email. Add landing pages, decks, and design context as the second release. Keep coding frameworks, sales agents, generic productivity tools, and unrelated SaaS out of the initial catalog.

The useful product is the selection and handoff: **what to make → which source to use → what to bring back to your agent**. Native MCP access is one access method, not the admission requirement.

This is a separate publication with its own name and domain. Feature Bassline prominently, while providing genuinely useful coverage of other resources. If both share a maker or owner, disclose that relationship in the featured card and editorial policy rather than claiming independent ownership.

**Build decision:** use `contentrefs.com` if a registrar confirms availability and acceptable pricing. Make “content resources for AI agents” the positioning, and build pages around specific existing tasks such as ad inspiration and email examples. The domain itself is not the SEO strategy.

## What the research established

1. Your [Notion inspiration library](https://app.notion.com/p/3ddac707cd45819aafdcdef0324edbad) contains **52 distinct linked resource URLs** after normalizing `www` and trailing slashes. Some tools have separate libraries, such as SaaSFrame pages and email flows. This is a seed backlog, not 52 verified public listings.
2. Broad agent-skill directories already cover marketing. [MarketingSkills.sh](https://www.marketingskills.sh/), [NanoSkill](https://nanoskill.ai/), and [SkillsByRole](https://www.skillsbyrole.com/) are direct category neighbors. A plain “marketing skills directory” has weak differentiation.
3. Agent-readable creative references already exist. [getdesign.ai](https://getdesign.ai/) and the separate [getdesign.md](https://getdesign.md/) both package design references as Markdown. [posts.design](https://posts.design/llms.txt) documents Markdown, search, and member MCP access. This supports the concept, but also means agent access alone is not a unique selling point.
4. Reference providers span several access models. [Mobbin documents MCP](https://mobbin.com/mcp), [Foreplay documents an API](https://www.foreplay.co/api), and [Monroe advertises API/MCP on Pro](https://monroe.app/). These capabilities were checked against public documentation, not authenticated end-to-end tests.
5. There is a plausible opportunity to aggregate sources across content formats and make them usable in a workflow. This is an inference from the reviewed market sample, not proof that no competitor does it.

## Current directories and inspiration

| Reference | What is visible today | What to borrow |
| --- | --- | --- |
| [SaaSHub](https://www.saashub.com/) | Categories, alternatives, software comparisons, promoted listings | Multiple paths into one canonical resource page; clear promotion labels |
| [MarketingSkills.sh](https://www.marketingskills.sh/) | Marketing task categories and installable skills | Simple, task-specific navigation; avoid competing on catalog count |
| [NanoSkill](https://nanoskill.ai/) | Workflow categories, source links, install paths, supported agent environments | Show access and source information on cards; distinguish vendor signals from tested quality |
| [SkillsByRole](https://www.skillsbyrole.com/) | Job-based shelves and explicit notes that entries have not been run | Plain-language summaries and honest evidence labels |
| [contexts.md](https://contexts.md/) | Context/rules file directory focused on coding | A narrow promise visitors can understand quickly; content is our niche |
| [getdesign.ai](https://getdesign.ai/) | Searchable design references with DESIGN.md files | Pair a visual reference with an agent-readable handoff |
| [getdesign.md](https://getdesign.md/) | Design catalog, usage explanations, creative assets, sponsor placements | Explain what to do with a reference; keep sponsorship distinct from editorial coverage |
| [posts.design](https://posts.design/) | Image-led social gallery, topical collections, original sources, agent guide | Visual cards, useful content taxonomy, and a human/agent version of the same entry |
| [Really Good Emails](https://reallygoodemails.com/) | Email inspiration organized by lifecycle/campaign type | Use concrete jobs such as welcome email or product launch |
| [Motion Library](https://motionapp.com/library/) | Brand strategy, visual formats, personas, expert material | Link resources by format and job rather than a flat logo list |
| [SaaSFrame](https://www.saasframe.io/) | SaaS website/interface examples searchable by patterns | Later add SaaS-specific landing page, onboarding, and email collections |

I visually inspected getdesign.md and posts.design in-browser. The remaining comparisons use current public page text and documentation. Directory-provided install totals, traffic claims, stars, and catalog sizes were not independently audited.

**Visual direction:** a compact light editorial catalog with useful screenshots, concise descriptions, and visible access badges. Put search and the first listings near the top. Use one featured Bassline card, then the standard catalog grid. Include enough text on cards to explain the resource; avoid an image-only wall. A filter sidebar can appear on desktop and collapse on mobile.

## Keyword strategy

### What is and is not verified

No connected keyword-volume provider was available. Search results and primary vendor pages establish language and commercial categories, **not monthly searches, keyword difficulty, CPC, or likely traffic**. Those numeric fields are deliberately blank in `research/keyword-map.csv`.

The labels below describe intent and editorial priority. “Established” means the reviewed market visibly uses this language. It does not mean measured high volume. Demand ordering is a working hypothesis until validated.

| Priority | Keyword cluster | Why it fits | First page |
| --- | --- | --- | --- |
| 1 | ad inspiration tools; ad creative libraries; swipe file tools | Close to the initial audience and Bassline; visitors want sources and tools | `/libraries/ad-inspiration` |
| 1 | email inspiration; email swipe file; email examples | Clear library intent and concrete campaign subcategories | `/libraries/email-inspiration` |
| 1 | social media design inspiration; social media swipe file | Fits creator research and posts.design-style resources | `/libraries/social-content` |
| 1 | UGC ad examples; UGC inspiration | Useful creative-research intent; distinguish examples from hiring creators | `/guides/where-to-find-ugc-ad-examples` |
| 2 | landing page inspiration; SaaS website examples | A natural adjacent resource category, with established specialist competitors | `/libraries/landing-page-inspiration` |
| 2 | Foreplay alternatives; Really Good Emails alternatives | Specific comparison intent; requires firsthand editorial comparison before publication | `/alternatives/foreplay`; `/alternatives/really-good-emails` |
| 2 | creative brief template; brand voice template for AI | Useful original downloadable context, adjacent to discovery | `/packs/ad-creative-brief`; `/packs/brand-voice` |
| 2 | content resources for AI agents; AI content reference library | The brand's specific promise, with unmeasured emerging demand | Homepage |
| 3 | marketing MCP servers; design MCP servers; Claude content skills | Relevant access-focused collections, but broader skill directories already compete | `/collections/agent-accessible-content-libraries` |
| 3 | presentation design inspiration; pitch deck examples | Add after the content categories prove useful | `/libraries/presentation-inspiration` |

Avoid making “AI tools,” “SaaS directory,” “content marketing,” or “context engineering” the initial ranking objective. They are broader or differently intended than the product. Treat bare “Meta Ad Library” as largely a navigation query to the official product; an independent directory should answer a selection question such as free ad inspiration sources instead.

### Validate before locking the editorial order

Use Google Keyword Planner or an existing Ahrefs/Semrush account. Default market: United States, English, trailing 12 months; compare global demand separately if useful. Import the keyword CSV and record the provider, measurement date, geography, volume/range, trend, and SEO difficulty when supplied. Paid-search competition is not organic SEO difficulty.

Review the actual top results for the first ten clusters. Check whether they answer a directory/comparison question or require a gallery of actual examples. Do not title a link list “UGC ad examples” unless it includes original, appropriately usable examples and commentary. Where the site only recommends sources, say “where to find UGC examples.”

Reprioritize by search intent fit, our ability to add original value, competitor strength, demand, and the next useful action. Never turn an unmeasured long-tail into a claimed traffic opportunity.

## Domain shortlist

Public Verisign RDAP checks are saved in `domain-checks.json`. A 404 means no registry record was returned at check time. It is an availability candidate, not a registrar purchase quote or guarantee. Prices, premium status, trademark clearance, and final availability remain unverified.

| Domain | Registry result | Recommendation |
| --- | --- | --- |
| **contentrefs.com** | No record returned | **First choice.** Short, memorable, covers references beyond skills or one agent vendor |
| **agentcontentlibrary.com** | No record returned | Most descriptive; longer and less flexible as a brand |
| **contentcontexts.com** | No record returned | Relevant, but awkward to say and spell |
| creativecontextlibrary.com | No record returned | Clear concept; too long for the primary recommendation |
| contentreferencehub.com | No record returned | Descriptive fallback; generic and long |
| agentcontentshelf.com | No record returned | Usable fallback; less natural language |
| contentswipekit.com | No record returned | Narrower swipe-file implication; close to existing Swipekit naming, so deprioritize |
| contentforagents.com | Registered | Exclude unless separately investigating acquisition; no price or owner contact researched |

Google's [exact-match domain guidance](https://developers.google.com/search/docs/appearance/ranking-systems-guide) explicitly limits undue credit from keyword-matching domains. Choose clarity and recall, then earn relevance through useful pages.

## Catalog and taxonomy

**Primary navigation:** Libraries · Agent context · Guides · Suggest a resource.

| Category | Initial coverage | Example candidates |
| --- | --- | --- |
| Ads and creative research | Launch | Foreplay, Motion Library, Meta Ad Library, TikTok Creative Center, Bassline |
| Social and UGC references | Launch | posts.design, Monroe, TikTok Commercial Content Library, Billo |
| Email and SMS inspiration | Launch | Really Good Emails, Email Love, Inboox, Milled, Recart, Attentive |
| Landing pages and websites | Release 2 | SaaSFrame, Refero, Mobbin, Land-book, Lapa Ninja |
| Decks and presentations | Release 2 | Deck.gallery and additional verified sources |
| Agent context and reusable formats | Launch, small selection | getdesign.ai, getdesign.md, Marketing MCP, original brief packs |

Keep **resource kind** separate from category: reference library, template/format collection, context tool, skill, connector, production platform. A tool can have multiple content categories but one canonical listing. A production marketplace only qualifies if it has a useful discoverable reference collection; “helps make content” alone is too broad.

Filters: content format, task, resource kind, access method, account required, free/paid access, and verification status. Provider compatibility should only be listed where documented or tested. Plain Markdown can be useful across agents without implying a native integration.

### Required listing fields

Name, canonical URL, one-sentence description, resource kind, content categories, best-for tasks, what you can retrieve, access methods, account/plan requirements, official setup/docs URL, last checked date, evidence status, limitation, related resources, and an original “use with your agent” note.

Store capability evidence separately: documented access is not tested access. Use `documented`, `tested`, `unverified`, or `unavailable` for each API/MCP/export field. Do not infer “no API” from missing documentation.

The internal CSV includes source provenance, source URLs, and publication status. Public JSON/Markdown should use an allowlist of editorial fields. Never expose private Notion URLs, internal notes, client examples, or unpublished source material in a download.

### Example handoff on a listing

**Resource:** posts.design. **Job:** research a SaaS launch announcement. **Access:** public preview plus documented member access; Markdown and MCP are documented, not tested in this research.

**Copy to agent:** “Use posts.design to find three relevant SaaS launch references. Return the original source links, the opening message, visual hierarchy, and CTA pattern for each. Compare what makes each useful for our goal. Then propose three original directions using our brand and product facts. Identify any reference you could not access.”

Only describe or retrieve what the user's access permits. A resource summary and original handoff do not require republishing its entire content collection.

## Bassline placement

Put Bassline in the first **Featured** placement on the homepage and in the ads/creative-context category. Suggested label: **Featured · From the same maker**. Keep relevance filters functional, and keep alphabetical or freshness sorting honest.

Suggested listing copy: “Bassline brings saved ad inspiration, creative formats, and brand context into reusable briefs for AI workflows.” CTA: **Join the waitlist**.

The [current public homepage](https://usebassline.com/) is a waitlist and describes creative templates for AI agents. The ad-library URL saved in Notion could not be verified as publicly accessible with the research tool. Do not claim a public library, working MCP integration, immediate product access, or a tested export until confirmed. Recheck the destination before launch.

Use the resource detail page to explain who Bassline is for and link to it with campaign attribution. Do not make every unrelated email, deck, or UI listing funnel through Bassline.

## What to build

### First release

- Searchable, responsive directory with **30 reviewed listings**, prioritizing the first three content categories. Use the 52 saved URLs as a backlog, then add relevant agent-context sources.
- Three substantive category pages. Publish only categories with enough relevant material to help someone choose.
- A canonical, indexable resource page for each listing, with original explanation and a clear source link.
- Two original context packs: an ad-reference research brief and a brand-voice handoff. Include visible previews and downloadable Markdown.
- Three useful selection guides: free ad inspiration sources; where to find UGC examples; email inspiration sources by campaign type.
- “Copy for agent” on resource pages, plus a public JSON catalog and per-resource Markdown generated from the same approved data.
- Editorial policy, corrections/contact, privacy, terms, and a simple resource suggestion mechanism with manual review.
- Bassline featured placement and outbound analytics.

**Core user journey:** choose “Make an ad” → compare suitable libraries → open a resource → copy a research brief or open the source → return with useful reference context.

An empty search should explain what was searched and offer categories or suggestions. Cards should show account requirements before the user clicks. A missing export should be stated plainly. Downloads should work without creating an account.

### Second release

Add landing-page and deck categories, two carefully researched alternatives/comparison pages, curated task collections, and two more original context packs. Add a read-only MCP server only if usage shows agents need structured search beyond JSON and Markdown. Do not build accounts, payments, reviews, credential storage, a general scraping service, or live integrations for the MVP.

### Implementation proposal

Use a standalone Astro site with a typed local content collection and static generation. No database is needed initially. Generate HTML, JSON, and Markdown from one approved dataset. Lightweight browser search can filter the public index. Keep the underlying stack replaceable until the actual project is created.

Suggested routes:

```text
/
/libraries/ad-inspiration
/libraries/social-content
/libraries/email-inspiration
/resources/foreplay
/resources/posts-design
/resources/bassline
/resources/{slug}.md
/packs/ad-reference-brief
/packs/brand-voice
/guides/free-ad-inspiration-sources
/guides/where-to-find-ugc-ad-examples
/guides/email-inspiration-by-campaign
/catalog.json
/editorial-policy
/suggest
```

Public API/MCP integrations are not needed to recommend a resource with a documented API. Store official setup links; let users connect their own account directly to the vendor when relevant.

## SEO and content operations

Publish server-rendered text and crawlable internal links. Use sensible titles, one clear main heading, canonical URLs, sitemap, robots rules, image alt text, and fast images. Use `BreadcrumbList`, `CollectionPage`, and truthful listing markup where appropriate; do not turn every library into a fictional software product or fabricate reviews.

Index substantial editorial pages. Keep empty filter combinations and duplicate search URLs out of the index. Category guides should explain selection criteria, access differences, limitations, and when each source is useful. Publish original task comparisons only after checking them. Avoid generating every possible “best [format] for [agent] for [industry]” combination.

Markdown and JSON are product features for agents. They are not a special Google ranking requirement. Google's [AI-feature guidance](https://developers.google.com/search/docs/appearance/ai-features) says ordinary SEO fundamentals apply; its [AI optimization guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) says llms.txt does not improve Google visibility. The directory-submissions skill's numerical citation multipliers, DR forecasts, and blanket FAQ-schema advice are not used as evidence here.

Original commentary, selection help, and useful handoffs matter more than catalog size. Google's [spam policies](https://developers.google.com/search/docs/essentials/spam-policies) cover low-value scaled pages and low-quality directory links. Do not build the site primarily as a hidden backlink device. Paid placements should use appropriate link qualification; ordinary editorial resource links can remain normal links.

## Delivery sequence

Estimates assume one builder, ready access to the source material, and no complex custom design. These are planning estimates, not completion guarantees.

| Phase | Work I can do | Reviewable output |
| --- | --- | --- |
| 1: evidence and naming, 1–2 working days | Validate keyword demand with a provider export; recheck name; review first 30 candidates; finalize taxonomy | Approved catalog, page map, homepage copy, domain choice |
| 2: local site, 3–5 working days | Build responsive directory, resource pages, filters, downloads, public JSON/Markdown, disclosure and policies | Locally reviewable working site with real editorial content |
| 3: content and QA, 2–3 working days | Finish guides/packs; check source links, keyboard/mobile use, metadata, filter behavior, and downloads | Launch candidate and verification receipt |
| 4: approved launch and week-one distribution | Deploy to chosen hosting/domain after the launch instruction; verify actual public pages; prepare and submit approved listings | Live verified site and submission tracker |
| 5: days 15–30 | Use impressions, queries, outbound clicks, copied briefs, and reader feedback to prioritize additions | Release 2 and a short learning report |

No domain purchase, vendor subscription, publication, account creation, or external outreach has been performed in this research task.

## Directory-submission plan, adapted to this product

This skill is mainly for submitting a product to directories. Here, discovery and building come first. Its nine-question launch checklist is not a blocker on research, and several SaaS-specific requirements are not appropriate for a free editorial directory.

**Readiness:** new standalone site not built; public URL, logo, screenshots, editorial policy, legal pages, analytics, and indexability checks are pending. Free browsing and sponsorship terms can explain the business model; a SaaS pricing page, twenty beta users, three alternatives pages, or G2 reviews are not prerequisites for a useful free catalog. Bassline's existing public site is a separate product and does not satisfy this site's readiness.

**Tiers:** prioritize suitable launch communities/directories, niche creator/marketing resource lists, and useful public content. Investigate SaaSHub/AlternativeTo only if they accept the actual directory product. AI-tool directories are conditional because a catalog is not automatically an AI application. MCP registries apply only after shipping a real server. Skip irrelevant local listings, mass bookmarking, press-release packages, no-code directories, integration marketplaces without an integration, and enterprise review sites at launch.

**Distribution order:**

| Relative week | Concrete batch | Target |
| --- | --- | --- |
| Prelaunch | Finish the site, collect feedback from 5–10 intended users, prepare screenshots and a demo | A usable directory and three real examples of a source-to-agent handoff |
| Week 1 after launch | Submit to 2–3 suitable launch/resource directories; share one original content-reference workflow with relevant communities where allowed | Qualified visits and feedback; log submitted versus live separately |
| Week 2 | Assess SaaSHub/AlternativeTo and 3–5 specialist newsletters/resource lists; prepare individualized pitches | Up to five good-fit submissions or pitches, subject to current rules |
| Week 3 | Publish a useful comparison or documented workflow; offer corrections and additions to listed resource owners when outreach is authorized | Useful mentions, returning readers, and catalog improvements |

See `research/submission-tracker.csv`. Inclusion rules, fees, acceptance, and link attributes remain unverified unless noted. No DR values or guaranteed dofollow claims were copied from the skill template. Verify a live backlink in the actual rendered anchor HTML; HTTP response headers cannot establish `rel` attributes.

### Prepared positioning variants

Working-name copy, written for future use after the described features exist:

| Surface | Tagline / lead |
| --- | --- |
| Launch | **Better references for your next piece of content.** ContentRefs helps creators and marketers find useful content libraries and turn the research task into a clear handoff for their AI agent. |
| SaaS/resource catalog | **Compare content libraries by task and access.** Find sources for ad research, social inspiration, and email examples, with clear notes on accounts, exports, and agent access. |
| Agent audience | **Content references your agent can work with.** Browse documented browser, Markdown, API, and MCP access, then copy a task-specific research brief. |
| Creator audience | **Find examples worth bringing into your next brief.** Browse sources by what you are making, from ads and launches to welcome emails. |

Common tags: content research, creative inspiration, swipe files, AI workflows, marketing resources, reference libraries. Do not claim MCP-native, integrated, AI-powered, or tested unless implemented and verified.

### Optional Product Hunt preparation

No launch day is selected. Relative timeline: L–21 select the audience and test the concept; L–14 get early feedback and assemble the gallery; L–7 finish listing copy, screenshots, and demo; L–3 test the public site and schedule only approved announcements; L–1 recheck access and links; L respond to feedback; L+2 publish what was learned. Current platform requirements should be rechecked when booking a launch. No algorithm or timing multipliers are assumed.

### Reviews and measurement

Skip a G2/Capterra “10-in-30” drive for the editorial MVP. Instead, invite ten target users to find a source for a real content task, observe whether they can choose one, and record what they copy/open. Ask permission before quoting anyone publicly. Review platforms can be evaluated later if the product becomes software with eligible real users.

Weekly leading targets: review five new candidates, recheck five existing listings, improve one guide/pack, and record suggestion outcomes. Track Search Console impressions/clicks, useful query coverage, resource outbound clicks, agent-brief copies/downloads, return visits, and Bassline referral clicks/signups where attribution is available. Separate observed signups from estimated influence. Record third-party DR only if you have a real provider; do not set DR as the product's success metric.

## Acceptance criteria for the build

1. Thirty listings have original summaries, at least one official source, current access notes, and an explicit evidence status.
2. No draft/private Notion material appears in public output. The internal seed file remains outside the deployed collection.
3. Search, combined filters, reset, empty state, mobile layouts, and keyboard navigation work.
4. Each resource has one canonical page; alternate views do not create duplicate indexable pages.
5. Copy/download returns the same approved content shown on the page, with valid source URLs.
6. Bassline appears first in a labeled featured placement; relevance and other sort labels remain accurate.
7. Public Bassline copy matches the actual available destination and waitlist status.
8. Analytics record resource opens, copies/downloads, and Bassline outbound referrals without collecting private prompt text.
9. Public launch is checked on the exact deployed domain before it is reported live.

## Files

- `research/resource-catalog.csv`: 52 Notion seed URLs plus additional researched candidates; includes evidence and publication status.
- `research/keyword-map.csv`: prioritized keyword hypotheses, page intent, source anchors, and blank measurement fields.
- `research/competitor-map.csv`: current directory patterns and implications.
- `research/submission-tracker.csv`: a selective launch backlog, no submissions made.
- `domain-checks.json`: timestamped registry outcomes.
- `research/notion-source-snapshot.md`: private working snapshot; do not deploy.

**Next concrete build:** ContentRefs on `contentrefs.com`, subject to registrar confirmation, with 30 resources, three initial content categories, two original agent briefs, and a clearly labeled Bassline feature.
