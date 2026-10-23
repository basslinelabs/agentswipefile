# Agent Swipe File: easier research and product submissions

Published October 21, 2026 to https://agentswipefile.com/.
Production deploy: `6ad9478181041deb9793a8ff`. Tested preview: `6ad946f543c6486e878a85f7`.

## Delivered

- All 66 resource guides now put **Copy agent brief** beside Visit resource or Join the waitlist. Both copy actions use the same original prompt. Success shows Copied briefly; denied clipboard access exposes a selectable fallback without claiming success.
- Hero save buttons show Saved when active and Save resource when inactive. Browser-local persistence and reversible saving remain.
- Saved mode provides a research shortlist, an expandable comparison of up to three sources, and a complete agent export of every saved resource in the current collection. Comparisons retain qualified pricing, documented native integrations, client scope and review dates. A four-resource test confirms the export includes all four while comparison clearly explains its three-source limit.
- Quick look is a visible named action. Full-guide title links remain distinct. Mobile category navigation brings the active category into view; preview closure restores focus.
- The toolkit's Get the free skill CTA goes directly to the existing GitHub repo, with setup instructions separately labeled. Field notes now end with a relevant category and research-brief download.
- **List your product** is visible in the home introduction and shared contribution navigation. The existing `/suggest/` Netlify form now requests product name, one of ten primary asset types, website, usefulness, optional integration documentation and private reply details. A compact disclosure explains review. Requests enter a private queue, never auto-publish. Sponsorship and correction actions have specific submission labels.
- Kept the current cobalt identity, beige grain, neutral cards, colored written tags and compact first viewport. No new dependencies or decorative animation.

## Verified

Build and checks pass: 92 HTML documents, 90 indexable canonical URLs, all 66 complete resource records, all schema graph references and five skill matching tests. Clipboard success, repeat clicks, denied-permission fallback and retry pass the production-handler Node test.

The final preview and custom production domain each pass verification for 91 served HTML routes, 198 resource media/Markdown assets and 216 core/optimized assets. The original data/resources.json and public skill ZIP retain their pre-change hashes. Current analytics changes from concurrent work were preserved and bundled intact.

At a live 390 × 844 layout, the first complete resource card ends at approximately y=825; no horizontal overflow. At the same layout on the tested artifact, Mobbin's copy action begins around y491, and the longer Motion title around y550. Desktop live rendering was checked at 1280px.

[Fresh mobile PageSpeed report](https://pagespeed.web.dev/analysis/https-agentswipefile-com/twkoirssze?form_factor=mobile): Performance **98**, Accessibility **100**, Best Practices **100**, SEO **100**. LCP **2.2s**, FCP 1.4s, TBT 0ms, CLS 0.017. This is one simulated mobile lab run; real-user field data is unavailable.

## Submission verification

After explicit approval, one labeled QA request was submitted through the live form. Netlify stored it once, including product name, category and integration details. Receipt: `6ad947bacb2871838e8d51eb`. The existing submission-created email hook is configured to the requested private recipient for all forms. Inbox delivery was not independently verified. The QA request explicitly says not to create a listing; it made no public catalog change.

Native validation focuses missing required fields. A controlled local POST failure retains values, shows a retry message and re-enables submit. The final handler also guards against duplicate submission while sending. Honeypot, consent, private contact handling and the noindex thanks route remain.

## Preserved and limits

Mobbin → Bassline → Refero featured order; official vendor logos; Bassline's honest Waitlist state; all original catalog facts; source screenshots; UTM attribution; public Markdown/JSON; no-auth skill access; canonical/schema/sitemap coverage; and private owner identity remain intact. No new Rich Results Test is claimed for this UX release; the earlier four Google reports remain the prior schema evidence.

Comparison and brief exports are browser-local conveniences. They do not bypass vendor logins or authenticate integrations. No conversion lift or independent usability verdict is claimed. No new listing was automatically accepted.

## Source and evidence

Changed owners: `scripts/build.py`, `assets/site.js`, `assets/site.css`, `package.json`; added `scripts/test_ui_actions.mjs`. Review artifacts: `research/ux-improvements-2026-10-21/`; visual proof: `docs/screenshots/ux-improvements-2026-10-21/`. Private raw form records remain outside the published dist bundle.
