# Agent Swipe File: make the next step effortless

Status: historical UX audit. The selected direction and expanded user-approved improvements are now implemented; see ../../docs/ux-improvements-2026-10-21.md. The findings below record the original audit state.

The strongest opportunity is to help someone move from a useful reference to a useful brief. Keep the current identity and compact directory. Make saving, comparing and handing context to an agent feel like one continuous task.

## Design language

- Audited surface: the Agent Swipe File directory application, including discovery, resource assessment, saved resources, agent setup, editorial and contribution routes.
- Design sources: current live rendering; `assets/site.css`; `scripts/build.py`; `assets/site.js`; the Quiet Archive and Readable Facts rules in `DESIGN.md`; `PRODUCT.md`; the user's latest approved compact layout and featured order.
- Documented decisions: warm beige grain, neutral source cards, cobalt identity, written asset tags, real vendor icons, local reversible saves, desktop inspector, inline mobile preview, no directory login, source-qualified pricing/integrations, public Markdown/JSON/skill.
- Governing owners and consumers: `layout()` owns shared editorial/detail headers; `collection()` and `studio_card()` own home/categories; `resource_pages()` owns all 66 resource guides; `agent_pages()` and `skill_page()` own agent setup; `syncSaved()` owns saved state; shared CSS controls responsive presentation.
- Explicit exceptions: user-directed featured order is Mobbin, Bassline, Refero. The latest user-approved compact navigation logo supersedes the older full-width masthead described in the documents. Source screenshots remain source material, rather than performance or access proof.

## Findings

These are verified interface inconsistencies, not speculative feature requests.

| # | Problem | Evidence | Proposed change | Scope | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | A saved resource still asks the visitor to “Save resource.” | On `/resources/mobbin/`, activating the hero save button changes `aria-pressed` to `true`, raises the header count to 1 and announces “Saved in this browser,” while the visible button remains “Save resource.” `resource_pages()` emits a fixed label; `syncSaved()` updates labels only on `.save-button` cards. The current saved-state presentation contradicts its unchanged action label. See `evidence/saved.json` and `evidence/saved.jpg`. | Make the resource hero's save label reflect the existing state: “Save resource” when unsaved and “Saved” when saved. Reuse the existing pressed-state treatment and reversible action. | Shared guide template and saved-state label handling across 66 resource pages. | High |
| 2 | The same skill-acquisition action has inconsistent destinations. | The user's explicit direction was that getting the free agent skill should link directly to GitHub. Home/footer/rail do so. On `/for-agents/`, “Get the free skill” still links to `/skill/`, which adds another page before GitHub. `agent_pages()` owns that CTA; the rendered destination was checked on desktop and mobile. See `evidence/agent.jpg` and `evidence/mobile-routes.json`. | Point the toolkit's acquisition CTA to the existing GitHub repository URL with the same attribution parameters. Keep `/skill/` available through a separately named setup-documentation link. | The agent toolkit acquisition CTA; verify its relationship with home and `/skill/`. | High |

## Improve first

Fix the saved-state label first. It affects every resource guide, is easy to verify, and makes the existing action visibly trustworthy without adding a feature or changing the visual identity.

## Delight opportunities to validate

These are product proposals, not defects or proven conversion improvements. They need selection and an implementation plan before production work.

### 1. Put the agent brief beside the resource action

On the 390 × 844 mobile Mobbin page, “Visit resource” is around y=497 while “Copy research brief” is around y=3,689. The brief already exists and is useful, but reaching it requires several screens of reading.

Propose a compact “Copy agent brief” action beside the existing visit/save actions. Reuse the current prompt, clipboard fallback and factual boundaries. The full brief stays available further down the page for reading and editing. After a copy, show a persistent-enough “Copied” state and the existing reminder to add the visitor's brand and goal.

This is the highest-value experience proposal after the two consistency fixes. Measure whether people can find and copy a useful brief without being shown where it is; no conversion lift is assumed.

### 2. Turn Saved into a usable research shortlist

Saved already filters bookmarked resources and persists locally. There is no compare/export action in the current catalog UI.

Propose a small toolbar that appears when a saved shortlist exists: “Compare” and “Copy shortlist for my agent.” Compare at most three sources using the facts already in the catalog: best fit, asset types, documented connections, supported clients and qualified pricing. Export source links, evidence dates and limitations alongside the brief, rather than just brand names.

Keep browser-local saving and no-login access. A public share link, cross-device sync or cloud storage would be separate scope, not implied by this proposal. Test with a real task such as choosing an email library with Figma support.

### 3. Make quick inspection and mobile wayfinding more explicit

Card titles correctly open full guides, while source images and the small arrow control open quick previews. Their visible distinction is subtle. The mobile preview itself already closes with Escape and returns focus correctly, so preserve that behavior.

Propose a visible “Quick look” treatment for the existing preview action, with “Full guide” and “Visit resource” retaining distinct meanings. On mobile category pages, bring the active category chip into view on load. The current Agent context page starts with its active chip at approximately x=1,017 on a 390-pixel viewport; the chip exists but is offscreen.

Use the existing controls, category strip and selected-state colors. Validate whether a first-time visitor can predict what each action does. Avoid adding modal onboarding or decorative motion to solve an action-label problem.

## Whole-site review map

| Surface family | Reviewed evidence | Recommendation |
| --- | --- | --- |
| Home and categories | Shared templates cover home and 10 categories; home, Emails and Agent context rendered. Search shortcut, empty state, clear/reset and inline preview exercised. | Preserve the compact intro and first-card visibility. Clarify Quick look and current mobile category. Task presets can be explored later if research supports them. |
| Resource guides | Shared template covers 66 guides; Mobbin, Bassline and Refero rendered, with mobile Mobbin inspection. | Correct saved feedback; bring the existing brief action forward. Reuse qualified pricing summaries when improving the facts panel, preserving billing periods and free-preview limitations. |
| Saved | Source and reversible save/unsave interaction reviewed; initial local state restored. | Shortlist comparison and agent export are the next product hypothesis, after the state-label fix. |
| Agent toolkit and skill | `/for-agents/` and `/skill/` rendered at desktop/mobile sizes. GitHub/ZIP/catalog destinations read. | One direct acquisition route, with installation instructions presented as documentation. Preserve no-auth access and the working public endpoints. |
| Guides | Guide index and ad-reference guide rendered; shared template covers three guides. | Consider contextual links to the relevant category and reusable brief at the end of a guide. This is a secondary hypothesis, not a demonstrated failure. |
| Suggest, sponsorship and removal | All three desktop forms inspected; sponsorship/removal also on mobile. | Keep private routing. Later copy polish can name the specific action instead of the shared “Send your request.” Existing resource-prefill behavior should remain. No form was submitted and delivery was not re-tested. |
| About, brand and legal | About, brand, privacy and terms rendered; their source is shared through `simple_page()`/`layout()`. | Keep the quiet reading surface and useful downloads. No evidence justifies another visual redesign here. |

## Keep intact

All 66 records; the Mobbin → Bassline → Refero featured order; vendor branding; named category tags; true Waitlist status only for Bassline; reviewed access/pricing limitations; source screenshots; referral parameters; anonymous owner contact routing; public skill, Markdown and JSON; canonical/schema/sitemap coverage; the compact first viewport.

## Verification and limits

- All 90 indexable URLs inventoried through the built site. The inventory contains 91 served `index.html` routes because the noindex thanks page is included; it is not counted as an indexable URL.
- Seventeen distinct desktop routes and eight mobile route examples rendered across the surface families. This is representative template coverage, not 90 individual usability tests.
- At 390 × 844, the first complete home resource card ends around y=813. No horizontal page overflow was observed in the inspected desktop/mobile pages.
- `/` focuses search. A no-match search shows a useful empty state; Clear filters recovers the collection. Mobile preview opens, Escape closes it and focus returns to its trigger. Save/unsave works; its guide-page label is the verified presentation issue above.
- This UX audit made no product-source or design-document edits. Concurrent analytics additions appeared in `scripts/build.py` and `assets/site.js` after the initial snapshot; they were preserved. The two findings were rechecked against those files and still apply. Evidence is bound to tested release `6ad93ff76241125fad707f24`; an executor must re-read current source. Hash receipts: `evidence/source-hashes-before.json`, `evidence/source-hashes-after.json` and `evidence/verification.json`.
- No user research, session recordings or conversion baseline were supplied. The proposed new experiences are hypotheses. No independent creative verdict is claimed, and no prototype or UX release was built.
- Applied Bassline UI Designer in `audit` mode using the installed `ui-skills-root` and `improve-ui` guidance. The optional UI Skills CLI was unavailable; no dependencies were installed in the read-only audit. Brand/product context came from this project's actual source, catalog, approved history and design documents; no new brand facts were invented.

## Review artifacts

- `evidence/home-desktop.jpg`, `evidence/home-mobile.jpg`: current compact directory.
- `evidence/saved.jpg`, `evidence/saved.json`: contradictory saved label after a successful save.
- `evidence/mobile-resources-mobbin.jpg`, `evidence/mobile-routes.json`: mobile brief reach and category context.
- `evidence/route-observations.json`, `evidence/route-inventory.json`: route-family coverage and recorded actions.
- `evidence/mobile-interactions.json`: empty/search/preview/focus checks.

The user selected the agent brief proposal, then authorized the recommended fixes, visual improvements and listing mechanism. Implementation record: ../ux-improvements-2026-10-21/implementation.md. Release evidence: ../../docs/ux-improvements-2026-10-21.md.
