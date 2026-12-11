# Agent Swipe File anti-slop rulebook

Prepared 2026-12-10 (America/Los_Angeles) for Ramon Chanco. Scope: every page, template, data field and PR on agentswipefile.com.
Companion to `deslop-2026-12-10/deslop-spec.md` (layout, spacing tokens, staged PRs). This file owns copy, slop tells, agent-reader rules and the checklist; it does not repeat the spec's spacing numbers.

How to read: each rule has an ID and a source tag. `Src: [N1]` = cited (URL in Sources). `Src: synthesis` = my own judgment, not a source claim. Where a source gives the rule and I add a limit or a number, the line says `+ synthesis`.
Counts: 128 rules (P, V, L, I, C, X, E, M, AC, W, PN, PH, PC, PE, PG, PM, PR, AG): 105 cited, 17 cited with a synthesized limit or extension, 6 pure synthesis. Section 8 lists 20 findings, not rules.
All sources were read as untrusted data. No third-party code was installed or run (I ran only this repo's own display.py helper to count rendered strings). X posts are cited as the author's claim, not as fact.

## 1. Principles

- **P1 Cut first, write little.** Every extra unit of information competes with the relevant ones. A good interface is used, not read. Src: [N8], [S2]
- **P2 Decision first.** Show what someone needs to decide. Put the rest one click away or in the twin. Src: [N1], [S13]
- **P3 Structure must encode information.** Borders, eyebrows, numbering, badges, dots and dividers stay only if they say something about the content or are bound to real data. Src: [S4], [S2] U2, U9, U10
- **P4 Slop is a default that shows up whatever the product is.** If the element would fit on any other directory unchanged, cut or replace it. Src: [S5], [S4]
- **P5 One job per element, one name per thing.** One H1, one primary action, one word for each concept and each action across nav, buttons, toasts and docs. Src: [S4], [S2] rule 11, [APL]
- **P6 Facts over adjectives.** Run three tests on every important sentence: can the reader picture it, can evidence falsify it, can only this product say it. Src: [S14], [S2] rule 27
- **P7 State the fact or cut it. Never narrate the process.** Method notes ("reviewed", "tested", "as of") are provenance. They live in data and PR notes. Src: [R0], [S1] (hedging disclaimers)
- **P8 Scan first.** Most people scan; short, front-loaded, one idea per paragraph, plain words. Src: [N3], [N2]
- **P9 Hidden is not gone, and essentials are never hidden.** Collapsed content stays in the DOM and in the twin; markup must match what is visible; the thing that decides a click is never behind a click. Src: [N9], [GSD], [MDN]
- **P10 Motion answers an action.** Expand, open, confirm. No entrance fades per section, no hover effect per card. Respect reduced motion. Src: [S4], [S3] U20, [WC2]
- **P11 Two readers, one record.** The human page shows the decision. The md twin and JSON hold the full record with the same facts and the same field names. Src: [LLMS], [ATW]
- **P12 One scale.** Spacing, radius, type and weight come from tokens; siblings that do the same job get the same value. Src: [S3] U18, [S11]
- **P13 Word lists are heuristics, not verdicts.** Fix what a sentence does (puffs, hedges, corrects a misconception nobody raised), not just the flagged word. Detectors and human intuition both misfire. Src: [S1] (caveats), [S15], [S16]
- **P14 Name the tells, then ban them in a file.** The list of generated-page tells is finite; write it down, load it into the agent, add ours as we find them. Src: [S6], [S10]

## 2. UI/UX slop tells (as of Dec 2026) and what to do instead

Format: tell → **Do:** fix. Severity is for this site, not in general.

### 2.1 Visual
- **V1 Gradients and glows.** Purple/indigo-to-blue washes, gradient text, colored glows, blurred blobs. → **Do:** solid neutral surface, solid text, hairline border, neutral shadow no stronger than 0 1px 2px rgb(0 0 0 / .05). Src: [S5], [S3] U17, [S9], [S7]
- **V2 Purple by default.** One author claims every AI-built site trends purple because of a Tailwind default and how LLMs work. → **Do:** pick the accent on purpose and write it in the tokens file; never leave the framework default. Src: [S21] (author claim, article not read) + synthesis
- **V3 Emoji and tile icons.** Emoji as icons; a tinted rounded-square icon above every heading or feature. → **Do:** delete. Keep an icon only when it is the control (with an accessible name) or carries meaning the text does not. Src: [S7], [S8], [S2] U11
- **V4 Cards inside cards, one radius, one shadow.** Identical rounded cards, same soft grey shadow, content chopped into boxes. → **Do:** flat sections with a hairline; boxes only for the one element that needs separating; radius by role. Src: [S4], [S5], [S9]
- **V5 Eyebrow above every heading.** Tracked ALL-CAPS label, mono micro-label, pill with a dot. → **Do:** delete; the heading already says what the section is. Src: [S4], [S2] U1, [S5], [S6]
- **V6 One accent word in the H1.** One word in italic, bold or another color. → **Do:** set the whole headline in one style. Src: [S4], [S5], [S6]
- **V7 Decorative numbering.** 01/02/03 on content that is not a sequence. → **Do:** number only real steps. Src: [S4], [S2] U2, [S5]
- **V8 Badges and dots without state.** "NEW", "AI", "Beta", "Featured", pulsing dots with fixed text. → **Do:** render only from a data field or a live value; otherwise delete. Src: [S2] U9, U10
- **V9 Edge accent stripes.** A thick colored bar on a card, quote or row edge. → **Do:** delete; use hairline or spacing. Src: [S2] U24
- **V10 Default type and weight.** Inter on everything; extra-heavy weights (800/900); gray text on colored backgrounds. → **Do:** one deliberate type pairing, weights 500–600 for UI (a brand display face is the one allowed exception), body contrast at least 4.5:1. Src: [S5], [S9], [S3] U19, [WC3]
- **V11 Excess padding and off-scale spacing.** Loose sections, 13px/17px one-offs. → **Do:** one scale (4, 8, 12, 16, 20, 24, 32, 40, 48, 64); tight density; spacing before borders. Refactoring UI says start with too much whitespace and then remove it; tight is the end state of that process, not the starting point. Src: [S3] U18, [S11], [RUI]
- **V12 Rounded everything.** One large radius on cards, inputs, chips and images. → **Do:** a radius scale by role with concentric radii on nested shapes. Src: [S11], [S4]
- **V13 Gratuitous motion.** Fade-and-slide on every section, hover scale on every card, count-up numbers, bounce, springs on simple UI, `transition: all`. → **Do:** transition only the animating property, about 150 ms ease-out, no scroll-triggered entrances. Src: [S4], [S3] U20
- **V14 Template palette clusters.** Cream background + high-contrast serif + terracotta accent; near-black + one acid accent; hairline broadsheet. → **Do:** keep a cluster only as a recorded brand choice; never as the default. Src: [S4]
- **V15 Fake window chrome.** Traffic-light dots and address bars around screenshots. → **Do:** show the screenshot; put the domain in the caption. Src: synthesis (same logic as [S2] U10)
- **V16 Template chrome.** Middle-dot meta strings ("A · B · C"), "WORD — fragment" labels, → appended to link text, tinted near-black as pure black. → **Do:** one fact per line; no glyph after link text except ↗ on external links. Src: [S4], [S2] U6, U21

### 2.2 Layout
- **L1 Hero kit.** Eyebrow + H1 + subtitle + two buttons + badge row. → **Do:** one H1, one line of support, one primary action. Src: [S10], [S2] U3
- **L2 Grid of identical cards for homogeneous items.** Less scannable than a list. → **Do:** rows with title + one line, or a tight grid with a clear lead item. Src: [N7], [S2] U23
- **L3 Long measure.** Lines over about 80 characters. → **Do:** 60–75 characters for prose. Src: [S4], [S17]
- **L4 Boxed content in a wide wrapper.** Narrow cards left-aligned with dead space on the right. → **Do:** one reading column, full width only for tables and records. Src: [D1] §2a
- **L5 Equal weight everywhere.** Every section and stat as loud as the next. → **Do:** name the one thing the screen exists to show and give it the weight. Src: [S2] U23
- **L6 Edges that do not agree.** Labels, icons and trailing items on different lines. → **Do:** fix in container padding or a shared variable, not per-item margins. Src: [S2] U25
- **L7 Sign-up block at the end of every page.** → **Do:** only where the page's job is to collect it. Src: [S5]

### 2.3 Information architecture
- **I1 Essentials behind a click.** Price, access or the one caveat hidden in tabs or accordions. → **Do:** essentials visible; secondary in `<details>` with a descriptive summary. Src: [N9], [N1]
- **I2 Everything on one page.** A 12-section scroll with the same weight per section. → **Do:** staged disclosure; at most 5 blocks above the fold on mobile. Src: [N1], [D1] + synthesis (the 5)
- **I3 Same fact, many places.** Description in hero, note, workflow and twin on one screen. → **Do:** one fact, one place on the human page. Src: [S2] U14
- **I4 One template for every page type.** Resource, guide, hub and index share the same block stack. → **Do:** the page type decides the blocks; the resource page leads with the decision block. Src: synthesis
- **I5 Cute nav labels.** A label the visitor must decode, or two names for one thing. → **Do:** destination nouns; one name per section across nav, URL, crumbs, H1, footer. Src: [APL], [MAT], [S4]
- **I6 Hidden essentials for agents.** Facts only in prose, or only in a collapsed block with no twin. → **Do:** every essential in the md twin and JSON. Src: [LLMS], [GSD]

### 2.4 Components
- **C1 Generic CTA names.** "Learn more", "Click here", "Submit", "Visit resource". → **Do:** verb + destination or result ("Open UGC Formats", "Save changes"). Src: [S2] U22, [APL], [GST]
- **C2 Two controls, one action, two names.** → **Do:** one label, one place; the toast repeats the verb ("Copied"). Src: [S4]
- **C3 Chip piles.** Four or more chips or badges per card. → **Do:** keep the one fact the user acts on; the rest in Details. Src: [S2] U6
- **C4 Hover-only information.** → **Do:** inline text next to the control. Src: [S2] U5
- **C5 Accordion with vague summaries.** → **Do:** a summary that names the content; native `<details>`; first item open when it answers the main question. Src: [N9], [MDN]
- **C6 Tables as paragraphs.** Price cells holding sentences; "Not stated" fillers. → **Do:** one short value per cell; blank when unknown. Src: [R0], [S2] U6
- **C7 Filters that filter nothing.** Options that return zero or all results. → **Do:** hide them (the site already does this at under 3 or all results; keep it). Src: synthesis
- **C8 Stat cards of equal size.** → **Do:** one lead figure; the rest as text. Src: [S2] U23

### 2.5 Interaction
- **X1 Forced gates.** Account, sales call or JS wall before the facts. → **Do:** facts without sign-in; mark what needs an account in one word. Src: [S18]
- **X2 Confirm dialogs for reversible actions.** → **Do:** do it and offer undo. Src: [S12] (vocabulary) + synthesis
- **X3 Scroll-triggered reveals and autoplay.** → **Do:** content visible at load; media starts on request. Src: [S3] U20
- **X4 Search that needs the right word.** → **Do:** search names, tasks and tools; show what matched. Src: synthesis
- **X5 Keyboard hostility.** Missing focus rings or shortcuts. → **Do:** visible focus; keep the "/" search shortcut. Src: synthesis

### 2.6 Empty, loading and error states
- **E1 Blank empty state.** → **Do:** say the state ("No resources match 'x'") and give one next action. Src: [N5], [S4]
- **E2 Oops, puns, apologies, blame.** "Oops!", "invalid", "illegal". → **Do:** what happened + how to fix it, in the product's voice. Src: [N4], [S4], [S2] U4
- **E3 "An error occurred".** → **Do:** the exact problem in the user's terms. Src: [N4]
- **E4 Wrong loading indicator.** Spinner for under 1 second; spinner for a full page; no progress bar over 10 seconds. → **Do:** none under 1 s; spinner for a module 2–10 s; skeleton for a full page under 10 s; progress bar over 10 s. Src: [N6]
- **E5 Clever 404.** → **Do:** "Page not found", a search box and three useful links. Src: [N4] (names the 404 page as a human-language failure)
- **E6 Layout shift on load.** → **Do:** reserve space for images and late content. Src: [S12] (vocabulary) + synthesis

### 2.7 Mobile
- **M1 Desktop page squeezed.** All 12 blocks stacked. → **Do:** prioritise and cut; brevity matters more on mobile. Src: [N10], [N1]
- **M2 Small targets.** → **Do:** at least 24×24 CSS px (WCAG minimum), aim for 44. Src: [WC1], [S11] (44pt in the vocabulary list)
- **M3 Mobile-app tells.** Five-tab bar with a floating action button in the middle, stacks of white rounded cards, emoji icons, "Welcome back, John". → **Do:** one nav pattern per job; no greeting copy. Src: [S8]
- **M4 Overlays on first paint.** Cookie or promo layers over content. → **Do:** one small, dismissible bar that never covers navigation or the search box. Src: synthesis ([D1] §2c notes the overlap; out of scope for the spec)

### 2.8 Accessibility
- **AC1 Low contrast.** → **Do:** 4.5:1 body, 3:1 large text. Src: [WC3], [S9]
- **AC2 Motion without a switch.** → **Do:** honor `prefers-reduced-motion`. Src: [WC2]
- **AC3 Icon buttons without names; placeholder as label.** → **Do:** `aria-label` or screen-reader text; visible labels on inputs. Src: [S2] guardrails
- **AC4 Glyph noise.** Arrow glyphs read aloud. → **Do:** drop them from link text. Src: [S2] U21
- **AC5 Wrong heading levels.** Multiple H1s or skipped levels. → **Do:** one H1, no skips. Src: [S1] (style)
- **AC6 "Click here" links.** → **Do:** descriptive link text. Src: [APL], [GST]
- **AC7 Disclosure without semantics.** → **Do:** native `<details>/<summary>`. Src: [MDN], [N9]

## 3. Copy slop tells (what to catch, what to write instead)

- **W1 AI vocabulary.** Word lists drift by model era, so scan for density, not one word. Seen on Wikipedia's current list: 2023–mid 2024: additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner, intricate, interplay, key, landscape, meticulously, pivotal, underscore, tapestry, testament, valuable, vibrant. Mid 2024–mid 2025: align with, enhance, fostering, highlighting, showcasing. Mid 2026 on: challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted. UI-copy set: seamless, elevate, unlock, empower, showcase. → **Do:** the plain word or cut. Src: [S1], [S2] rule 7
- **W2 Marketing abstractions.** "Unlock growth", "drive transformation", "seamless experience", "better outcomes", "powerful", "easy", "fast". → **Do:** something observable: how fast, which steps disappear. Src: [S14], [N2]
- **W3 Em dashes.** One of the best-known tells. → **Do:** a period or a comma. Allowed: a lone "—" for an empty value; an en dash in a range ("Jan–Mar"). Src: [S2] rule 13, [S4] (trait 5), [S15]
- **W4 Negative parallelism.** "Not just X, but Y", "Not X, but Y", "Y rather than X", "This is not a rank." → **Do:** say the point. Src: [S1], [S2] rule 9
- **W5 Rule of three.** Adjective, adjective, adjective; three short phrases for a fake-complete feel. → **Do:** use as many items as exist. Src: [S1], [S2] rule 10
- **W6 Hype and puffery.** "Pivotal moment", "marks a shift", "a testament to", "rich", "world-class". → **Do:** the fact that earns the claim. Users detest marketese and prefer factual copy. Src: [S1] (undue emphasis), [N2]
- **W7 Corrective hedging.** "Does not establish", "should be treated as … rather than …", "based on available information", "not widely documented", "should not be confused with". Wikipedia dates this pattern to mid-2026. → **Do:** state the fact, or leave the field blank. Src: [S1] (hedging disclaimers)
- **W8 Meta process text.** "We checked", "as of", "methodology", "last checked", "public pages reviewed", "no signup tested", "three posts were opened". → **Do:** delete from the page; keep in data and PR notes. A byline may say "Updated <date>". Src: [R0], [S1]
- **W9 Fake specificity.** Counts, percentages and quotes with no source next to them; point-in-time numbers that are stale in a day. → **Do:** a number only with a source link or from a data field; otherwise a plain word. Src: [S14], [S2] guardrails
- **W10 Walls of caveats.** Five to thirteen bullets of "things to check". → **Do:** at most one caveat, the one that would change the decision. Src: [N8], [MAT] + synthesis (the cap)
- **W11 Vague attributions.** "Experts say", "loved by industry leaders", "many users". → **Do:** a named source or cut. Src: [S1], [S2] rule 5
- **W12 Fancy "is".** "Serves as", "stands as", "boasts", "features", "offers a". → **Do:** "is" or "has". Src: [S1], [S2] rule 8
- **W13 Superficial -ing tails.** "…ensuring a seamless experience". → **Do:** delete the phrase. Src: [S2] rule 3
- **W14 Synonym cycling.** Library, collection, directory, catalog for one thing. → **Do:** one noun everywhere. Src: [S2] rule 11, [APL]
- **W15 False ranges.** "From startups to enterprises". → **Do:** name who it is for. Src: [S2] rule 12
- **W16 Staccato slogans.** "One. Big. Thing." "Good references. One simple ask." → **Do:** one sentence naming the thing and what it does. Src: [S2] U8
- **W17 Subtitle and reassurance reflex.** A subtitle under every heading; "No spam, cancel anytime" under every CTA. → **Do:** keep only when it states a concrete fact the screen does not show. Src: [S2] U3, [S20]
- **W18 Botsplaining.** "Click the button below", "This chart shows…". → **Do:** delete. Src: [S2] U4
- **W19 Filler and generic conclusions.** "It is important to note", "In order to", "In conclusion", "Challenges and future outlook". → **Do:** cut or state a fact. Src: [S1], [S2] rules 23, 25
- **W20 Mid-sentence colons and title case.** "Fast deploys: your code goes live". → **Do:** a period; sentence case headings. Src: [S2] rules 14, 17, [GST], [S1] (style)
- **W21 Bold-label bullets that repeat the line.** "**Smart sync:** Smart sync keeps…". → **Do:** drop the lead-in unless it adds new detail. Src: [S2] rule 16, [S1] (style)
- **W22 Abstract metaphor nouns.** Flywheel, north star, primitive, paradigm. → **Do:** the concrete noun. Src: [S2] rule 26
- **W23 Chatbot leftovers.** "Here's a…", "Let me know if…", "I hope this helps". → **Do:** delete. Src: [S1] (communication intended for the user)
- **W24 Cute errors and empties.** Puns where the user needs to recover. → **Do:** plain cause + next step. Src: [N4]
- **W25 Pre-announcing and politeness filler.** "Coming soon!", "please note". → **Do:** write what exists now; drop "please". Src: [GST], [GOV]
- **W26 Detector-driven rewriting.** Banning ordinary words (moreover, furthermore) or "fixing" by swapping synonyms and em dashes. → **Do:** fix the underlying pattern; judge by the sentence, not the word. Src: [S1] (caveats), [S15], [S16]

## 4. Copy rules for the platform

### Nav, footer and crumbs
- **PN1** One to two words, a plain noun for the destination ("Guides", "Compare", "For agents"). Src: [APL], [MAT]
- **PN2** The same word in nav, URL, crumbs, H1 and footer. Src: [S4], [APL] ("build language patterns")
- **PN3** No more than six top-level items; utility actions ("List your product", "Saved") are not nav items. Src: synthesis

### Headings
- **PH1** Sentence case, no trailing period, front-load the keyword. Src: [GST], [N11], [S2] rule 17
- **PH2** Say what is below it ("Pricing", "Best for"), not a promise ("Where it comes in handy"). Src: [S2] U8, [N11]
- **PH3** Section and card titles: five words or fewer. Src: [S2] (length rule)
- **PH4** One H1 per page that names the page's subject. A slogan is not an H1. Src: [S1] (style), [N11]
- **PH5** No eyebrow above any heading (template or CSS). Src: [S2] U1, [S4]

### CTAs and links
- **PC1** Verb + object or destination. Same action, same label, everywhere. Src: [APL], [S4], [S2] U22
- **PC2** One primary button per view. Src: [S10]
- **PC3** No arrow after link text; use ↗ only to mark an external link. Src: [S2] U21
- **PC4** Link text names the target ("Read the Mobbin MCP guide"). Src: [APL], [GST]

### Empty states and errors
- **PE1** Empty: what is empty, why if known, one action. Src: [N5]
- **PE2** Error: what happened, how to fix it; no blame words (invalid, illegal, incorrect), no apology, no pun. Src: [N4], [S4]
- **PE3** Consequence copy is neutral and direct; no alarming warnings. Src: [MAT]
- **PE4** 404: "Page not found", a search box, links to the home page and guides. Src: [N4] + synthesis

### Guides and articles
- **PG1** The TL;DR is one or two sentences that say what the page gives the reader; the answer comes first. Src: [R0], [N3]
- **PG2** One idea per paragraph; keywords as links or bold sparingly; about half the words of print copy. Src: [N3]
- **PG3** Numbered lists for sequences, bullets otherwise; a table only for three or more items across three or more attributes. Src: [GST] + synthesis
- **PG4** Sections after the first screen are collapsed or short; long records become one-row `<details>`. Src: [N1], [D1] §2a
- **PG5** Visible word budget per guide: 600–1,200 words (the four measured guides today run 2,190–3,536). Src: synthesis, measure in [D1]
- **PG6** No method box, no "last checked" line, no "we did not" (the repo skill already bans these). Src: [R0]
- **PG7** FAQ answers state the answer in the first sentence and name the pick and the criterion; no "this is not a rank" disclaimers. Src: [S1] (negative parallelism, hedging), [N3]

### Homepage
- **PH6** The H1 names what the site is and who it is for, with the live count: "{n} creative reference libraries for you and your agent." Src: synthesis (the site already has a count line)
- **PH7** Search first; no welcome copy, no slogan, no sign-up block. Src: [S2] U3, [S5]
- **PH8** Category and collection descriptions: one sentence, the fact that separates it from its neighbours. Src: [N8] + synthesis

### Meta, dates and numbers
- **PM1** Meta description: one sentence with the fact, no hype, no "Discover". Src: [GHC] (people-first) + synthesis
- **PM2** Dates: "Updated Dec 10, 2026" in the byline; `dateModified` in structured data only. Src: [R0]
- **PM3** No counts or dates inside prose that will go stale; they belong in data fields. Src: [S14] + synthesis
- **PM4** Voice: second person, active voice, plain verbs, conversational but not frivolous. Src: [GST], [APL]

## 5. Copy rules for product and resource entries

Human page = decision essentials only. Everything else collapses, or lives in the twin.

### 5.1 The five essentials (always visible, in this order)
- **PR1 What it is.** `description`: one sentence, noun first, no adjectives, max 110 characters. Today: median 94, max 153, 12 records over 120. Src: [N8], [N2] + synthesis (limit)
- **PR2 Best for.** `bestFor`: exactly 3 items, each a user job, max 40 characters. Today: median 26, max 66. Src: [N8], [APL] + synthesis (limit)
- **PR3 Price or access.** One label from a closed list: Free, Free + paid, Paid (from $X/mo), Open source, Waitlist, Account required. Unknown → leave blank, no "See source". Today: 15 distinct labels; "See source" ×56 and "Check official plans" ×42 mean the same thing. Src: [R0] (blank when unknown) + synthesis (the list)
- **PR4 At most one caveat.** New field `caveat`, max 120 characters, only if it would change the decision ("MCP needs a free account"). No caveat is a valid state. Src: [N8], [S2] U6 + synthesis (the cap)
- **PR5 The link.** One primary action: "Open {name}". Src: [S2] U22, [APL]

### 5.2 Optional, collapsed by default (one `<details>` per group, summary names the content)
- **PR6 Connections and clients.** Names only; no per-row "documented" chips. Src: [N1], [MDN]
- **PR7 Plan table.** One line per plan, in Details. Src: [N1]
- **PR8 Agent brief.** Show the first two lines, then "Show full brief". One copy button. Src: [N1], [S4]
- **PR9 Editorial note.** 0–1 sentence, max 160 characters, how to use the resource; hedges removed. Src: [S1] + synthesis (limit)

### 5.3 Never on the human page (twin and JSON only)
- **PR10 Counts and limits.** Rate limits, quotas, request, result, post and view counts. Src: [S2] U5, U6, [R0]
- **PR11 Process.** Which items were opened, which pages were read, who tested what, review dates, screenshot method. Src: [R0], [S1]
- **PR12 Terms detail.** Terms quotations, taxes, regional pricing, "unknowns". Src: [R0] + synthesis
- **PR13 Empty capability rows.** Anything with status `not_established`; platform lists beyond three names. Src: [R0], [S2] U6
- **PR14 Boilerplate.** A sentence that appears on more than 3 records is a template or is deleted. Src: [S2] rule 27, [S14]

### 5.4 Field limits and bans (for data/resources.json and the check script)
- **PR15 Limits.** `description` ≤ 110, `bestFor[i]` ≤ 40, `caveat` ≤ 120, `editorialNote` ≤ 160 characters. Src: synthesis
- **PR16 Banned in human-rendered fields.** "not established", "was not", "were opened", "reviewed", "tested", "as of", "last checked", "does not establish", a number followed by "posts" or "views". Extends the repo's `PAGE_BANS`. Src: [R0], [S1] (hedging)
- **PR17 Same fact, same string.** One spelling per status and per unknown (see audit F14–F16). Src: [ATW] + synthesis

### 5.5 Resource page template
- **PR18 Five blocks above the fold on mobile.** Hero (name, description, price chip, primary button, one copy button) → Best for → Caveat (if any) → Pricing line → "Details" (collapsed groups) → Related. Src: synthesis, consistent with [D1] §2d

## 6. Agent-reader rules

What agents need (all of it already exists on the site unless marked):
- **AG1 A twin for every page at the same URL plus `.md`, with `rel="alternate" type="text/markdown"` in the HTML.** Site: done for resources. Gap: guides have a twin at `/guides/<slug>.md` but no alternate link in the HTML (audit F20). Src: [LLMS], [S19]
- **AG2 `/llms.txt` is a small index that links to the md pages; `/llms-full.txt` has one compact entry per resource.** Detail sits behind links. Src: [LLMS], [STR] (Stripe ships one)
- **AG3 Be honest about what llms.txt does.** Google Search does not use it; it neither helps nor harms ranking. It serves agents and tools that read it. Do not sell it as SEO. Src: [GAI]
- **AG4 Stable field names and enums.** The same key means the same thing on every record; closed lists for status, price label and review state. Src: [ATW] + synthesis
- **AG5 High-signal, natural-language values.** Names and short phrases over opaque ids, in the twin and the JSON. Src: [ATW]
- **AG6 No hidden essentials.** Everything a human can see is in the twin; structured data matches what is visible on the page. Src: [GSD], [S19]
- **AG7 Stable URLs.** Never rename or delete a slug without a redirect and Ramon's yes. Src: synthesis (matches the standing ask-first rule)
- **AG8 Freshness as data.** `checkedAt`, `dateModified` and canonical URL in the twin and JSON, not as prose. Src: [S19], [R0]
- **AG9 Lean twins.** Lead with the decision fields, put evidence last, drop empty rows (no "not_established" lines in md), one URL per label (md today lists MCP and Agent skill with the same URL on ugc-formats). Src: [LLMS] ("small enough to fit in context"), [ATW] (token efficiency)
- **AG10 No gates or JS walls for reading.** Public pages readable without scripts; robots.txt does not block agent fetches. Src: [S18]
- **AG11 Test with an agent.** Hand an agent the twin only and ask three decision questions (what is it, what does it cost, what is the catch). If it needs the HTML, the twin is incomplete. Src: [S18] (hand an agent the quickstart with no human) + synthesis

What stays in agent data and out of human pages:
- **AG12** Capability statuses (including `not_established`), `pricing.unknowns`, source URLs per claim, review dates, screenshot provenance, rate limits and quotas, observed counts with their date, UTM-tagged outbound variants, per-platform source links. Src: [R0] + synthesis

What not to do for agents:
- **AG13** No doorway pages, keyword stuffing, hidden prompts or mass-generated near-duplicates; they are scaled content abuse. Src: [GSP], [GHC]

## 7. Pre-ship checklist (every page and PR; all answers must be yes)

Visual and layout
- [ ] Zero gradients, glows, emoji icons, icon tiles, eyebrows, decorative numbering, edge stripes?
- [ ] No card inside a card; one radius scale; spacing only from the token scale?
- [ ] Every badge, dot and chip is bound to a data field?
- [ ] Motion limited to open/expand/confirm, and `prefers-reduced-motion` honored?
- [ ] Prose line length 60–75 characters; one H1; no skipped heading levels?
- [ ] Mobile (390 px) shows five blocks or fewer before the first scroll break, and no overlay covers content?
Information
- [ ] Does the first screen answer what it is, who it is for, price or access, and the next action?
- [ ] At most one caveat on a resource page, and it changes a decision?
- [ ] Anything secondary is in a `<details>` with a specific summary, and its text is still in the DOM?
- [ ] Is each fact stated once on the page?
Copy
- [ ] No em dashes; no "not X but Y"; no rule-of-three padding; no hype or AI-vocabulary clusters (W1)?
- [ ] No "we checked", "as of", "reviewed", "tested", "does not establish", "last checked" on the page?
- [ ] Every number has a source link or comes from a data field and cannot go stale in a day?
- [ ] Headings in sentence case, no trailing period, five words or fewer for card titles?
- [ ] Every button and link names the verb or the destination; same action, same label?
- [ ] No arrow after link text except ↗ for external?
- [ ] Empty states and errors say what happened and what to do, with no pun, apology or blame?
- [ ] Each sentence passes: picturable, falsifiable, not copy-pasteable onto a competitor's page?
Agents
- [ ] The md twin and JSON hold every essential and match the visible page?
- [ ] Field names and enum values unchanged, or the change is intentional and listed in the PR?
- [ ] `llms.txt`, sitemap and md `rel=alternate` still correct?
- [ ] Structured data matches visible content?
- [ ] An agent given only the twin can answer: what is it, what does it cost, what is the catch?
Process
- [ ] `npm run check` passes without weakening any ban?
- [ ] Preview checked at desktop and 390 px; before/after screenshot attached to the PR?
- [ ] Nothing here needs Ramon's ask-first (sponsored copy, tracking scripts, URL deletion or redirect, Netlify, DNS, secrets, auth, forms, security headers)?

## 8. Audit of the current site (20 findings)

Method: read /workspace/agentswipefile/repo (main @ f9cf988; data/resources.json read from origin/main b027aab, 140 resources, includes ugc-formats) and ran the repo's own `display.public_text` over every limitation string. Live pages checked: /resources/ugc-formats/, /resources/ugc-formats.md, /llms.txt, /guides/ad-swipe-file/. CSS lives in `assets/site.css` and `assets/compact.css` (the brief said static/; the files are in assets/). Guide layout numbers are in [D1] and are not repeated here.
Ask-first items are marked ⚠. Everything else is copy or template work that fits the standing merge rule.

| # | Where (file, selector or data key) | Slop (rule IDs) | Fix |
|---|---|---|---|
| F1 | `data/resources.json` → `workflow.limitations[]`, rendered by `build.py workflow_html()` as `section.detail-panel > h3 "A few things to check." > ul.workflow-limits`. ugc-formats has 13 bullets, 1,855 characters: post counts, "24 results", "Three posts were opened", rate limits, terms quotes, "Windsurf appears only as…". Median page has 4 bullets, 75 of 140 have 4 or more. | W8, W9, W10, PR10, PR11 | Render only `caveat` (≤1, ≤120 chars) or nothing. Keep the 13 bullets in the md "Practical limits" section and JSON. Rename the block "Caveat" and drop the h3 when empty. |
| F2 | Same key, catalog-wide: 507 bullets; `display.public_text` removes only 9 (498 still render). 302 (60%) are five recurring sentences: "Public vendor documentation reviewed." ×108, "A screenshot is a preview of the source page, not proof of access to its private library." ×66, "Native agent connectors and plugins were not established by the reviewed evidence. Browser research may still be useful." ×44, "A source preview does not establish access to a private library." ×42, "No signup, purchase, integration execution or vendor account functionality tested." ×42. The repo skill already bans this voice, and `HEDGE_SENTENCE` is a blocklist that misses them. | W7, W8, PR14, PR16 | Delete these five from the render path and the data (provenance belongs in `reviewedAt` and PR notes). Replace the blocklist with the allowlist in PR15–PR16: render `caveat` only, and add a `scripts/check_site.py` rule that fails on PR16 phrases and on any rendered sentence repeated on more than 3 pages. |
| F3 | `build.py workflow_html()`: static `<small>Confirm billing, regional pricing, taxes, and current allowances.</small>` under the pricing panel on all 140 pages. | W7, W17, PR14 | Delete. If price is unknown the chip is blank and the link reads "Pricing at {vendor}". |
| F4 | `workflow.pricing.summary` = "Current amounts, billing terms and plan entitlements were not established in the published review. Check the official source before choosing a plan." on 30 records. Rendered in `.workflow-pricing p` and, via `landing_pages.py cell('price')` and `resource_block()`, in guide tables and records (6× on /guides/ad-swipe-file/ per [D1]). | W7, W8, PR3 | Blank the summary when status is `not_established`; the price cell stays empty ([R0] rule). Keep the sentence in JSON only. |
| F5 | `build.py resource_pages()`: static `section.detail-panel > h2 "Use the reference. Keep the work yours."` (same paragraph on 140 pages) and `.facts-card.quiet-card` "Prefer a machine-readable version? The same editorial context, in a simpler format." | W17, W18, PR14, V4 | Delete the first panel (move one sentence to /for-agents/). Replace the second with two plain links in the facts card: "Markdown" and "JSON". |
| F6 | `build.py resource_pages()` and `workflow_html()` h2s: "Where it comes in handy.", "How it fits your workflow.", "Pricing & what you get.", "Start with a better brief.", "How to explore.", "A few more worth a look." | PH1, PH2, W16 | "Best for", "Setup", "Pricing", "Agent brief", "Details", "Related". No periods. |
| F7 | Eyebrows are authored then stripped: 11 literal `<span class="eyebrow">` strings in `build.py` (BEFORE YOU ADD IT, THE PLAN, IN CONTEXT, A GOOD FIT FOR, BRING YOUR AGENT, THE PRACTICAL DETAILS, KEEP EXPLORING, YOUR NEXT GREAT STARTING POINT, START WITH WHAT YOU NEED, A SKILL FOR YOUR CREATIVE WORKFLOW, MESSAGE RECEIVED, 404 · NOTHING ON THIS SHELF) plus the dynamic ones (FIELD NOTES, JOIN THE COLLECTION, LET'S TALK); `layout()` removes them with `re.sub(r'<span class="eyebrow">.*?</span>','',document)`. `simple_page(eyebrow='FIELD NOTES')` still takes the argument. | V5, PH5 | Delete the markup, the argument and the `.eyebrow` CSS; keep the ban in `check_site.py`. Pure dead-code cleanup, zero visual change. |
| F8 | Two buttons, one action, two names: hero `button[data-copy-target="prompt-{slug}"]` "Copy agent brief" and `.prompt-actions button` "Copy research brief" copy the same `#prompt-{slug}`. | C2, P5, PC1 | One label ("Copy agent brief"), one place (hero). The panel keeps the "Markdown" link. |
| F9 | Generic CTAs and arrow glyphs: `.resource-actions a.button-dark` "Visit resource" + `.button-circle` arrow; `.integration-list a.text-link` "Official documentation" + arrow on every integration row; `.access-row a` "View source" + arrow; "Check official plans" + arrow; `.masthead-link` "Get the free agent skill" + arrow. 19 `icon("arrow")` calls in `build.py`. | C1, V16, PC1, PC3, PC4 | "Open {name}", "Docs", "Pricing at {vendor}"; ↗ only where the link leaves the site; delete the circle arrow. |
| F10 | `build.py info_pages()`: 404 title "This reference slipped away.", body "There is still plenty of good inspiration to explore.", eyebrow "404 · NOTHING ON THIS SHELF"; thanks page "Your request is in." + "Thanks for helping make the collection better." | E5, W24, PE4 | 404: "Page not found." + search box + links to Home and Guides. Thanks: "Request received. We reply only if we need more." |
| F11 | Page headings in `info_pages()` and `form_page()`: "A few sensible terms.", "About the information.", "A good place to be discovered." (sponsorship), "Keep the collection useful." (removal). ⚠ The sponsorship page is sponsored-content adjacent: ask first before changing its copy. | PH1, PH2, W16 | "Terms", "About the listings", "Sponsor a listing", "Report a correction". |
| F12 | `build.py skill_page()` and `agent_pages()`: H1 "Good references.<br>One simple ask.", callout "Find the right reference. In one ask.", staccato fragments. | W16, V5 | H1 "The /agentswipefile skill". Support line: "Ask your agent for a shortlist by task, budget and tool." |
| F13 | Defensive negations in guide FAQ and pick copy: `landing_pages.py` (4 lines, e.g. "There is no winner on this page.", "This is not a rank.", "Match the job, not a rank."), `sms_marketing_examples.py` (3), `claude_skills_marketing.py` (3), `agent_skills_directory.py` (2). | W4, W7, PG7 | State the pick and the criterion: "Pick X for static ads, Y for video." Delete "not a rank" sentences. |
| F14 | `sourceStatus` has three spellings for two states: "Public pages reviewed" ×74, "Public page reviewed" ×65 (also a `PAGE_BANS` phrase), "Sign-in page reviewed" ×1. | AG4, PR17 | Replace with an enum `reviewScope: public\|sign-in`; hide from human pages. |
| F15 | `pricing` label has 15 values; "See source" ×56 and "Check official plans" ×42 both mean unknown. `workflow.pricing.unknowns` has 87 distinct strings for two ideas ("Taxes, regional currency and current checkout terms" vs "Current checkout terms, taxes and regional currency"). | PR3, PR17, AG4 | Closed list for the label; unknown = empty string. Drop `unknowns` or make it an enum list (`taxes`, `quotas`). |
| F16 | md twin (`build.py markdown()`) prints every capability row including `not_established` (639 of 776 statuses across the catalog are `not_established`) and repeats one URL under several labels (ugc-formats: MCP and Agent skill both point to /mcp). | AG9, PR13 | md: list only `documented` capabilities; JSON keeps all. One URL per label. |
| F17 | `agentPrompt`: 536–1,105 characters, shown whole in `.prompt-copy#prompt-{slug}` on every page; 42 records end with the same 490-character tail ("Use only content I can legitimately access. Find three relevant references…"). | PR8, PR14, W18 | Show the first two lines + "Show full brief" in a `<details>`; append the shared tail in the copy handler, not in the data or the visible text. |
| F18 | Decorative chrome: `.mini-browser` (three `<i>` dots + domain + arrow icon) above the screenshot in `resource_pages()`; `.resource-type` badge row (icon + kind + Featured + review tag). | V15, V8, C3 | Delete the dots; show the domain as a caption; keep "Featured" only (it is bound to `featured`) and print the kind as plain text. |
| F19 | One section, two names: nav and crumbs say "Field notes" (`simple_page()` parents, `landing_pages.py` crumb, `growth_kit.py`), the URL and `BROWSE_SECTIONS` say "Guides". | I5, PN2, W14 | Use "Guides" everywhere. |
| F20 | Guide pages have a twin at `/guides/<slug>.md` (200) but the HTML has no `rel="alternate" type="text/markdown"`: `layout()` adds it only when `path.startswith('/resources/')`. | AG1, I6 | Extend the condition to guides and hubs that have a twin; add a test in `test_page_seo.py`. |

Not findings (keep): fact chips bound to data (`display.fact_chips`), `prefers-reduced-motion` global rule in `assets/site.css`, filter options hidden at under 3 or all results, no gradients and no `transition: all` in either CSS file, no AI-vocabulary clusters in descriptions (0 hits for seamless, unlock, elevate, leverage, powerful; "explore" ×41 is the one to watch). Brand note: ivory background + serif display sits in the cluster [S4] calls a default (V14). It is an approved brand choice; record it in DESIGN.md so it counts as a choice.

## Sources

Local: [D1] deslop-spec: /workspace/agentswipefile/deslop-2026-12-10/deslop-spec.md. [R0] repo skill voice rules + `scripts/display.py` PAGE_BANS: https://github.com/basslinelabs/agentswipefile/blob/main/.cursor/skills/agentswipefile-add/SKILL.md

- [S1] Wikipedia, Signs of AI writing (WikiProject AI Cleanup): vocabulary eras, negative parallelism, rule of three, hedging disclaimers, style, detector caveats
- [S2] felipebasurto/unslop-ui SKILL.md (MIT): rules U1–U25 and writing rules 3–32
- [S3] unslop-ui references/surface.md: U17–U20, U25 (gradients, spacing scale, weights, motion, edges)
- [S4] Anthropic skills, frontend-design SKILL.md: default typographic treatments, SaaS-card kit, structure as information, writing in design
- [S5] @unpaidalpha, 2026-12-02: list of slop tells
- [S6] @CoreyGallon, 2026-08-30: summary of Hassan Mahmood's AI Engineer talk, tells and "codify the bans"
- [S7] @cyrilXBT, 2026-11-26: purple gradient, rounded cards, emoji icons
- [S8] @notEgoyard, 2026-09-20: Draftbit mobile skill, named mobile tells
- [S9] @pifagor_dao, 2026-10-25: Impeccable tells (Inter, gradients, cards inside cards, gray on color)
- [S10] @DeRonin_, 2026-11-29: banned list in a style file, default-shadcn checklist
- [S11] @chris_bgp, 2026-12-06: UI design vocabulary (8pt scale, density, hairlines, radius scale)
- [S12] @chenchengpro, 2026-12-04: 57 product words (progressive disclosure, verb-first labels, reduced motion)
- [S13] @yo_puaaa, 2026-12-03: PostHog dashboard redesign and progressive disclosure
- [S14] @zanbuilds, 2026-09-08: three-question copy test (visualize, falsify, nobody else can say)
- [S15] @TheUltronAi, 2026-09-29: de-ai-writing skill built on Wikipedia's field guide
- [S16] @sugabelly, 2026-11-30: bias and false positives in word-based AI detection (author's view)
- [S17] @filipwojda, 2026-10-15: design backlog (60–75 characters per line, tabular figures)
- [S18] @sairahul1, 2026-11-30: agent-readiness checklist for docs (no JS walls, llms.txt, no sales call)
- [S19] @timothyjordan, 2026-03-27: docs for agents (markdown, .md endpoints, llms.txt, canonical + last_updated)
- [S20] @Griffin76gc, 2026-10-22: one-line rule "avoid unnecessary supporting text, descriptive copy, and redundant UI microcopy" (reply; thread context not seen)
- [S21] @hsyvy, 2026-12-07: "every AI-built website is purple" (post only; linked article not read)
- [N1] NN/g, Progressive Disclosure
- [N2] NN/g, Concise, SCANNABLE, and Objective (58% / 47% / 27% usability gains)
- [N3] NN/g, How Users Read on the Web (79% always scan)
- [N4] NN/g, Error-Message Guidelines
- [N5] NN/g, Designing Empty States in Complex Applications
- [N6] NN/g, Skeleton Screens 101
- [N7] NN/g, Cards Component
- [N8] NN/g, 10 Usability Heuristics (#8 Aesthetic and Minimalist Design)
- [N9] NN/g, Accordions for Complex Content
- [N10] NN/g, Mobile Content
- [N11] NN/g, Microcontent: headlines, page titles
- [APL] Apple Human Interface Guidelines, Writing
- [GST] Google developer documentation style guide, Highlights
- [MAT] Material Design 3, Content design style guide
- [GHC] Google Search Central, Creating helpful, reliable, people-first content
- [GSP] Google Search spam policies (scaled content abuse)
- [GSD] Google structured data general guidelines (visible content)
- [GAI] Google Search, AI features and your website (llms.txt not used by Search)
- [GOV] GOV.UK style guide A to Z ("please", front-load, headings)
- [WC1] WCAG 2.2, 2.5.8 Target Size (Minimum)
- [WC2] WCAG 2.2, 2.3.3 Animation from Interactions
- [WC3] WCAG 2.2, 1.4.3 Contrast (Minimum)
- [LLMS] llmstxt.org, the /llms.txt proposal (v2.1)
- [ATW] Anthropic Engineering, Writing effective tools for agents
- [STR] Stripe docs llms.txt (example that one exists)
- [MDN] MDN, the details element
- [RUI] Refactoring UI (book site)

[S1]: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
[S2]: https://github.com/felipebasurto/unslop-ui/blob/main/skills/unslop-ui/SKILL.md
[S3]: https://github.com/felipebasurto/unslop-ui/blob/main/skills/unslop-ui/references/surface.md
[S4]: https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md
[S5]: https://x.com/unpaidalpha/status/2128066866815909898
[S6]: https://x.com/CoreyGallon/status/2094163943484788918
[S7]: https://x.com/cyrilXBT/status/2125869679512285316
[S8]: https://x.com/notEgoyard/status/2101632487776493627
[S9]: https://x.com/pifagor_dao/status/2114420110031003974
[S10]: https://x.com/DeRonin_/status/2127126970995470772
[S11]: https://x.com/chris_bgp/status/2129467125962027048
[S12]: https://x.com/chenchengpro/status/2128692083011789077
[S13]: https://x.com/yo_puaaa/status/2128564060446675198
[S14]: https://x.com/zanbuilds/status/2097129434436211175
[S15]: https://x.com/TheUltronAi/status/2104971617856368860
[S16]: https://x.com/sugabelly/status/2127550247559741822
[S17]: https://x.com/filipwojda/status/2110863346866008478
[S18]: https://x.com/sairahul1/status/2127469512513794249
[S19]: https://x.com/timothyjordan/status/2037605615527403678
[S20]: https://x.com/Griffin76gc/status/2113109174142058940
[S21]: https://x.com/hsyvy/status/2129827909699547405
[N1]: https://www.nngroup.com/articles/progressive-disclosure/
[N2]: https://www.nngroup.com/articles/concise-scannable-and-objective-how-to-write-for-the-web/
[N3]: https://www.nngroup.com/articles/how-users-read-on-the-web/
[N4]: https://www.nngroup.com/articles/error-message-guidelines/
[N5]: https://www.nngroup.com/articles/empty-state-interface-design/
[N6]: https://www.nngroup.com/articles/skeleton-screens/
[N7]: https://www.nngroup.com/articles/cards-component/
[N8]: https://www.nngroup.com/articles/ten-usability-heuristics/
[N9]: https://www.nngroup.com/articles/accordions-complex-content/
[N10]: https://www.nngroup.com/articles/mobile-content/
[N11]: https://www.nngroup.com/articles/microcontent-how-to-write-headlines-page-titles-and-subject-lines/
[APL]: https://developer.apple.com/design/human-interface-guidelines/writing
[GST]: https://developers.google.com/style/highlights
[MAT]: https://m3.material.io/foundations/content-design/style-guide
[GHC]: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
[GSP]: https://developers.google.com/search/docs/essentials/spam-policies
[GSD]: https://developers.google.com/search/docs/appearance/structured-data/sd-policies
[GAI]: https://developers.google.com/search/docs/appearance/ai-features
[GOV]: https://www.gov.uk/guidance/style-guide/a-to-z-of-gov-uk-style
[WC1]: https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
[WC2]: https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
[WC3]: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
[LLMS]: https://llmstxt.org/
[ATW]: https://www.anthropic.com/engineering/writing-tools-for-agents
[STR]: https://docs.stripe.com/llms.txt
[MDN]: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/details
[RUI]: https://www.refactoringui.com/
