⚠️ DEGRADED: single-context (user AGENTS.md requires sequential work in the main thread)

# Live design critique and technical audit

Target: scripts/build.py / https://agentswipefile.com/. October 21, 2026. Mode: Operate in collections, Read in resource guides. Assessment A was recorded before the detector was run, at `.impeccable/critique/scripts-build-py/2026-10-21-calm-assessment-a.md`.

## Before-change design critique

Design health: 26/40. The useful three-part browsing structure, actual source media and honest workflow details are worth retaining. The full-field folded-paper raster, six card-stock colors and tinted capability labels create competing signals. The source cards need explicit asset-type labels instead of relying on inference from screenshot or kind. A lighter neutral canvas and uniform source cards let the references lead.

Priority findings: P2, distracting folds; P2, whole-card colors with no named legend; P2, missing asset tags; P2, preview/save targets smaller than 44px. These are a narrow refinement, not a new identity or content rewrite. The condensed/serif branding and original graphic remain.

## Technical audit

| Dimension | Before | Evidence |
|---|---:|---|
| Accessibility | 3/4 | Semantic links, named controls, focus, real alt text and readable factual copy; small secondary targets need improvement. |
| Performance | 3/4 | Static HTML, self-hosted fonts, optimized source previews and lazy images; the repeated texture is unnecessary visual/asset weight. |
| Responsive | 3/4 | Desktop, inline inspector and horizontal phone taxonomy work; improve hit areas. No physical touch-device claim. |
| Theming | 2/4 | Many literal colors and broad pastel surfaces; reduce classification to named tag tokens. |
| Implementation integrity | 2/4 | Source facts preserved, but color semantics and category recognition need clearer implementation. |
| Total | 13/20 | Existing functionality is strong; address the visible classification and surface problems. |

## Detector evidence

Receipt: `research/calm-schema-design-detector.json`, scanned the built homepage, Emails category and Mobbin resource guide. Eight findings: three cream-palette, three dark-glow, one cramped-padding, one overused-font. The cream is explicitly chosen by the user; it is not an unsolicited palette. The dark-glow result misclassifies an offset toast shadow on a light page; use a neutral shadow color anyway. The footer already has 23px block padding, verified in source, so its cramped-padding result is a false positive. Instrument Serif is retained intentionally for the approved identity and is not the primary factual font. No live overlay is available: CUA evaluates DOM read-only, so no script mutation/injection was attempted or claimed.

## Improvements authorized and implemented

Replace visible folds with generated almost-solid light beige fine grain; use the same warm-white background on every source card; show each reviewed asset category as a named colored tag in collection cards, related cards, inspector and full resource guide. Keep access/connection/status labels in a separate neutral row. Reduce nonessential panel/button/rail tints. Increase save, preview and close controls to 44px. Preserve the original branding, sources, UTM links, complete facts, no-auth skill and all agent-readable endpoints.

## Run notes

Target slug: scripts-build-py. Ignore list: none. Independence: sequential single-context by user instruction. CLI detector: completed once. Browser inspection: live page observed before edits; responsive post-change verification follows. Browser visibility: background. Overlay: unavailable due to read-only evaluate. Temporary validation server: port62161, PTY session95569 (the first fixed-port attempt found the port occupied), stop via Ctrl-C before final. Questions skipped: the user supplied the requested changes and authorized implementation and publication.


## Verification after improvements
The checked1440x900 collection and390x844 phone have no horizontal overflow. Every card has the same computed warm-white background. All66 cards have complete reviewed asset tags. All ten tag palettes pass4.5:1 text contrast, with the lowest at5.63:1. Save/preview controls measure44x44px. The phone first-card tags start at810px in the844px viewport. Email search returns13 resources, MCP filtering returns17, and the Mobbin mobile preview shows Apps and Websites and closes correctly. The original catalog and skill ZIP hashes remain identical. Local checks cover91 HTML documents,66 Markdown exports,11 collection graphs,66 resource Article graphs and89 canonical indexable pages.

Temporary validation server62161 (PTY session95569) was stopped with Ctrl-C after responsive verification. No critique overlay server was started. No physical touch testing or Search Console indexing claim is made.
