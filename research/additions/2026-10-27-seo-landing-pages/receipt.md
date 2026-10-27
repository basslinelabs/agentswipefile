# Receipt: 2026-10-27 SEO landing pages

Eight editorial pages, one compare index, a Blender MCP title and direct answer, and a Refero skills-field correction. Catalog count stays 136. No new slugs.

## Page outcomes

| Page | Outcome |
| --- | --- |
| /guides/claude-skills-for-marketing/ | Built from catalog records. |
| /guides/ad-swipe-file/ | Built. Save cells are filled only when the record says save or organize. |
| /guides/design-inspiration-mcp/ | Built. Slug kept. Title, H1, and answer lead with Mobbin MCP. Penpot MCP is the current Help Center server. |
| /compare/remotion-vs-hyperframes/ | Built. Remotion Claude skill is the cited skills repository. Remotion MCP stays needs review and deprecated. |
| /compare/impeccable-vs-ui-ux-pro-max/ | Built. Title, H1, and answer lead with the Impeccable skill. |
| /guides/design-md/ | Built. Google's spec repo is an outbound link, not a catalog entry. |
| /guides/frontend-design-skill/ | Built. Anthropic's folder is described with an official link, not a catalog entry. |
| /guides/mobbin-alternatives/ | Built. Mobbin is the baseline row. |
| /resources/mcp-for-blender/ | Title and direct answer added. Catalog description remains. |
| /resources/blender-mcp/ | 301 to /resources/mcp-for-blender/. |

## Refero

The catalog previously had no skills capability while the Pro included list already named Refero Skill. The public pricing JavaScript confirmed the skill on 2026-10-27. `workflow.capabilities.skills` is now documented, free access not included, checked 2026-10-27, with an integration and a limitation. Prices were not re-checked. `test_discovery.py` compares the rest of the Refero record to the baseline.

## Dropped or unnamed

Search volumes, CPC, and star counts are not on the pages. Bassline is not featured, so the required disclosure was not added. Stitch's DESIGN.md workflow was not described. The frontend-design plugin bundle was not named. UI UX Pro Max's disagreeing style counts were not repeated. Uncataloged names stay off the pages: Revideo, Motion Canvas, adswipefile.com, Atria, designtaste.ai, inspoai.io, designmd.co, designmd.sh, md-design.io, and the Google spec repo and Anthropic frontend-design folder as catalog entries.

## Checks

`npm run build`, then check_site, check_schema, test_skill_matching, test_pricing, test_discovery, test_landing_pages, test_search, test_analytics, and test_ui_actions. Desktop and 390px screenshots of the Mobbin MCP guide showed one H1, the comparison table, and a horizontally scrolling table on the narrow viewport. No production deploy.
