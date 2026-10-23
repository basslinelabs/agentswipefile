# Agent Swipe File icon and favicon

Created 2026-10-23 from the existing Agent Swipe File orbital-star vector identity. Cobalt #1646AC, warm ivory #FAF8F2. The orbit is slightly heavier than the original utility mark; favicon variants use a further weight increase for small sizes. Geometry is native vector, with no AI image generation or new paid calls.

## Files

- logo-icon.svg / logo-icon-1024.png: transparent cobalt standalone mark.
- logo-icon-white.svg / logo-icon-white-1024.png: transparent warm-ivory reversed mark.
- app-icon-cobalt.svg / app-icon-cobalt-1024.png: ivory mark on a rounded cobalt tile.
- app-icon-light.svg / app-icon-light-1024.png: cobalt mark on a rounded ivory tile.
- favicon.svg: scalable small-size treatment on cobalt.
- favicon.ico: bundled 16, 32 and 48px sizes.
- favicon-16x16.png, favicon-32x32.png, favicon-48x48.png: explicit small-size exports.
- favicon-1024.png: high-resolution small-size treatment master.
- apple-touch-icon.png: 180px square, opaque cobalt background. The platform supplies corner masking.
- android-chrome-192x192.png / android-chrome-512x512.png: square regular app icons with an opaque background, not advertised as maskable icons.
- site.webmanifest: regular icon declarations and brand colors.
- icon-preview.png: review board with the existing display wordmark for context.

## Website setup

Copy the favicon, touch icon, Android icons and manifest files to the website root. Add or update the following tags in the document head, replacing prior favicon tags to avoid competing declarations:

```html
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#1646AC">
```

Keep the standalone vector proportional. Use cobalt on light backgrounds and ivory on dark backgrounds. Use the tile for avatars and small application surfaces. Use the detailed original wordmark at larger display sizes.

## Sources and verification

Reviewed existing source files in /Users/ramonchanco/Repos/AgentSwipeFile:

- static/brand-assets/logos/orbital-mark-cobalt.svg
- static/brand-assets/logos/primary-color-transparent.png
- static/brand-assets/brand.json
- static/brand-assets/guidelines/brand-guide.md
- docs/paper-brand-assets.md and docs/calm-brand-assets.md
- DESIGN.md

The original display wordmark is included only in the preview board. This package extends the established symbol rather than claiming a new visual identity. All PNG files were decoded and verified; ICO was checked for 16/32/48px entries. The preview board was visually reviewed, including favicon-sized samples. Actual browser installation was not tested. No project or live website assets were replaced or published.
