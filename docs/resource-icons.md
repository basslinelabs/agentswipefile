# Resource identity icons

All 66 directory entries now use cached website icons beside their names, with the resource kind directly beneath the name. The inspector, full guide, related cards and public JSON catalog use the same icon.

Official cached favicon metadata supplied the initial source candidates. Direct site discovery filled missing paths. One icon (Inspora) came from Google's favicon cache after the source returned HTTP 429. The rendered contact sheet was checked for missing or generic placeholders. Raster alpha is preserved; SVG sources are rendered to inert WebP pixels. No runtime hotlinking or icon service calls are required.

- Source and hash manifest: `data/resource-icons.json`.
- Local assets: `static/icons/`.
- Download receipt: `research/icon-download-receipts.json`.
- Visual contact sheet: `research/all-resource-icons.png`.
- Desktop/mobile preview captures: `research/resource-icons-desktop.jpg`, `research/resource-icons-mobile.jpg`.

To refresh, run `python3 scripts/pull_resource_icons.py`, then `ICON_SHARP_MODULE=/path/to/sharp node scripts/normalize_resource_icons.mjs`. Pillow prepares raster intermediates during download. Sharp renders and normalizes the source images; it is an asset-preparation dependency, not a deployment dependency. `scripts/enrich_catalog.py` preserves the manifest's reviewed icon paths when rebuilding resource data.

The no-auth skill and existing catalog facts are preserved. The catalog adds an `icon` URL as a backward-compatible field. Build, internal-link, schema, privacy and skill-matching checks passed. All 66 icon files were validated at 80×80 pixels; desktop and mobile showed no document overflow or broken icons.

Published deploy: `6ad90b05b13aae206737236d`. Live asset verification: `research/icons-live-verification.json`. The live directory renders 66 icons; desktop and mobile checks passed.
