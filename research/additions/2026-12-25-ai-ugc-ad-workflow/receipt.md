# AI UGC ad workflow playbook

Date: 2026-12-25
Path: `/guides/ai-ugc-ad-workflow/`
Catalog listings added or removed: none.

## Decisions

- Keep the 10-part playbook structure and tactical depth.
- Full copy-paste prompts sit on the HTML page and in the `.md` and `.json` twins.
- Nano Banana 3 is the default character and keyframe step.
- BytePlus Seedance 2.6 blocks direct uploads of real human faces. Run Nano Banana 3 in Dreamina, CapCut, Arcads, or Higgsfield, or swap to Seedream 5.0 when calling the BytePlus API.
- Public copy states the workflow, specs, prompts, limitations, and cited sources. No hedging labels.

## Specs confirmed on 2026-12-25

- BytePlus model list still lists `dreamina-seedance-2-6-261215` and `dreamina-seedance-2-6-flash-261215`. Flash includes 480p. Seedance 2.6 starts at 720p.
- BytePlus portrait guide: direct face uploads are not supported. Trusted face images include Seedream 5.0 lite/pro/flash text-to-image from the same ModelArk account in the past 30 days.
- Gemini image docs list `gemini-nano-banana-3`, up to 14 reference images, and SynthID on generated images.
- Gemini pricing: $0.0336 per 1K image, $0.0504 per 2K, $0.113 per 4K on the paid Standard tier.
- Google Cloud Nano Banana 3 page: 1K to 8K, aspect ratios 1:8 to 8:1, release date December 8, 2026.

BytePlus pricing page fetch timed out during this run. Per-video list prices on the page are the figures from the approved draft, cited to https://docs.byteplus.com/en/docs/modelark/model-pricing.

## Surfaces

- Guides index, sitemap, and llms.txt pick up the new guide at build time.
- Inbound links: `/packs/dtc-ugc-ad-stack/`, `/libraries/ugc/`, `/guides/ugc-reference-to-brief/`, `/built-with/`.
