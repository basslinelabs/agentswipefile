# Receipt: Higgsfield MCP guide

Run: 2026-12-26-higgsfield-mcp. Prepared locally. Production was not deployed from this run.

Added `/guides/higgsfield-mcp/`. No catalog records were added or edited. The Higgsfield CLI and skills were not installed or run. No Higgsfield account was created.

Inbound links were added from `/guides/ai-ugc-ad-workflow/` and `/libraries/ads/`.

Source disagreements recorded for the pull request:

- Cursor: the connect article documents the Plugins tab. The MCP overview and CLI article also describe Cursor as a CLI coding agent. The page follows the connect article for Cursor setup.
- CLI install order: the connect article lists `npm i -g @higgsfield/cli`, then `higgsfield auth login`, then `npx skills add higgsfield-ai/skills`. The CLI article lists `npx skills add` first, then login. The page lists the three commands from the connect article and the Claude Code plugin route from the CLI article and the skills repository.
- Team seats: the pricing table says 2 to 9 seats. A business FAQ on the same pricing file says a minimum of 3. The page follows the table.
- Team yearly total on the pricing file is $539.98. The page states $45 per seat/mo billed yearly.
- Unlimited through MCP: one pricing line names Claude and ChatGPT. Later notes and the help articles include Cowork. The page includes Cowork.
- Ad Multiplier FAQ says the skill runs in Claude, then that any MCP-compatible client works.

`INSTALL_FOR_AGENTS.md` in the Higgsfield skills repository contains instructions aimed at AI agents. Those instructions were not followed.

Left out of the page: like and view counts, per-clip credit costs, the 70% off badge on the public MCP page, and any claim that the workflow was run here.
