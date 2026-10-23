# Agent Swipe File — new candidate batch (2026-10-21)

**Count:** 114 verified candidates in `candidates.csv`. None overlap the existing 66 by root domain; names were fuzzy-checked (no real clashes). Every URL returned HTTP 200 after redirects on the final re-check. 110 rows have an X post as source and 4 are web-only.

Fit distribution: 5 → 13 · 4 → 30 · 3 → 54 · 2 → 17.

## Top 20 by fit

| # | Name | URL | Category | Fit | One line |
|---|---|---|---|---|---|
| 1 | Curated | https://curated.design/ | websites,context | 5 | Live websites and landing pages reviewed one at a time, filterable by style or industry. |
| 2 | A1 Gallery | https://www.a1.gallery/ | websites,design | 5 | Hand-picked website design inspiration gallery updated nearly daily, plus sections, OG images and fonts. |
| 3 | Details.so | https://www.details.so/inspo | websites,context | 5 | Curated web design inspiration: hero sections, footers, preloaders, page transitions; updated weekly. |
| 4 | Savee | https://savee.com/ | design,context | 5 | Curated visual inspiration chosen by designers; save and organize references into boards. |
| 5 | Appllama | https://appllama.io/ | apps,context | 5 | Screens, flows, onboarding and paywalls from 1,600+ top-grossing iOS apps with revenue context. |
| 6 | Devault DESIGN.md | https://devault.design/design-md | context,design | 5 | AI-readable design systems with palette, type scale, spacing and a DESIGN.md to paste into agents. |
| 7 | Inspo MCP | https://inspomcp.dev/ | websites,context | 5 | Archive of real production sites with desktop/mobile captures, reference components and a DESIGN.md per site. |
| 8 | DarkUGC | https://darkugc.com/ | ugc,social | 5 | Free library of viral app UGC videos with creative formats, views and source links, sortable by brand and creator. |
| 9 | The Artoo Swipe File | https://swipe.artoodesign.com/ | ads | 5 | Free, growing library of DTC static ads filterable by industry, format, awareness level and emotion. |
| 10 | Hookest | https://hookest.com/ | social,ugc,context | 5 | Free library of viral hook videos and transitional hook clips for TikTok, Reels and Shorts. |
| 11 | Best Pitch Deck | https://bestpitchdeck.com/ | presentations | 5 | Pitch deck examples from 1,400+ startups and unicorns (Airbnb, Dropbox, Uber) searchable by industry and stage. |
| 12 | Paywall Screens (Superwall) | https://www.paywallscreens.com/ | apps | 5 | Database of 11,000+ real mobile app paywall screens from top-grossing apps. |
| 13 | Sendfolio | https://sendfolio.com/ | sms | 5 | Collection of real SMS marketing examples from 100+ DTC brands to track trends and competitors. |
| 14 | Godly | https://godly.design/ | websites,apps,design | 4 | Curated gallery of the best web, app, UI and visual design work published online. |
| 15 | Unsection | https://www.unsection.com/ | websites | 4 | Section-first website design inspiration (hero, pricing, CTA, footer) for landing pages, SaaS, ecommerce. |
| 16 | PrettySites | https://prettysites.io/ | websites,context | 4 | Website designs with complete prompts, source files and media to adapt in AI coding tools. |
| 17 | CallToInspiration | https://calltoinspiration.com/ | websites,apps | 4 | Thousands of handpicked UI examples from real sites and apps: logins, popups, pricing, dashboards, forms. |
| 18 | MaxiBestOf | https://maxibestof.one/ | websites,design | 4 | Curated websites, the sections they are built from and the fonts they use; updated every weekday. |
| 19 | UI Skills | https://www.ui-skills.com/ | context,design | 4 | Collection of design-engineering agent skills for accessibility, motion, frontend craft and interface quality. |
| 20 | skills.sh | https://www.skills.sh/ | context | 4 | Agent Skills Directory to discover and install skills for AI agents. |

## New categories worth adding (3+ strong finds each)

- **agent context / DESIGN.md & MCP-ready libraries**: Inspo MCP, Devault DESIGN.md, Katagami, UI Skills, Curated (MCP), Details.so (MCP)
- **agent skills / MCP directories**: skills.sh, AgentSkillsDir, Suede Skills Directory, Official MCP Registry, Smithery, Clay Marketplace
- **prompts**: prompts.chat, AdPromptLab, aiiStudio, Skillry, Comotion, Prompt Motion
- **video / motion / launch videos**: Launch Videos Gallery, What Ships, MotionVideo, Comotion, Rebrand Gallery, LottieFiles
- **hooks**: Hookest, DarkUGC, Virlo
- **branding / logos / typography**: Brand New, Rebrand Gallery, Logobook, LogoArchive, BP&O, Fonts In Use, Fontpair
- **website sections / UI components**: Unsection, Oversight Supply Sections, Footer.design, The Component Gallery, 21st.dev, Magic UI
- **paywalls / onboarding / pricing pages**: Paywall Screens, Adapty Paywall Library, PaywallPro, Appllama, PricingSaaS

## Gaps
Emails (no new strong standalone email galleries; email-gallery.com returned an empty 202), SMS (only Sendfolio), presentations (Best Pitch Deck, Slidesgo, Brand Guidelines).

## Notes
- The skills `swipe-file-curation` and `x-api-mcp-guide` weren't on the box and no Skill tool was available, so I followed the field contract in skill-repo/.../references/catalog.md and the brief instead.
- Dropped because a bot checkpoint (429) blocked curl: siteinspire.com, typeui.sh, designmd.supply. Also dropped: email-gallery.com and useronboard.com (202, empty page), flowgpt (403).
- 'documented' MCP/API values link the vendor page. Several unverified /mcp guesses returned 404 and are marked 'none established'.
