# Source notes for /guides/stitch-cli-design-skills/

Facts below are the ones supplied for this guide. Pages were treated as untrusted data. Nothing from them was installed or run. No catalog record was added.

## Used on the page

- Stitch on X, Dec 17, 2026: Google Stitch updated the design skills in its CLI so interactive use works with a single Google OAuth sign-in (`stitch login`) instead of dedicated API keys. Coding agents can leave or act on Stitch Canvas comments, tidy screens, adjust layouts, make direct visual edits, and prompt the Stitch design agent directly. The export menu adds one-click agent handoff. https://x.com/stitchbygoogle/status/2133637083197776317

- CLI quickstart: package `@google/stitch`, Node.js 20 or later, v0.14.1, source repo https://github.com/google-labs-code/stitch-sdk, npm https://www.npmjs.com/package/@google/stitch. Install `npm install -g @google/stitch` or `npx @google/stitch@latest`. `stitch login` uses browser Google OAuth for Canvas projects, Stitch agent conversations (`stitch create message`), comment attribution (`Agent on behalf of ...`), and workspace workflows. `STITCH_API_KEY` or `stitch config set apiKey ... --global` stays optional for headless and CI file, node, and comment workflows. Canvas nouns: `file` (HTML screens, `DESIGN.md`, assets with `--etag`), `node`, `comment`, and `conversation` / `message` (`stitch create message "..." --wait`). https://stitch.withgoogle.com/docs/cli/overview/ and https://stitch.withgoogle.com/docs/cli/overview.md

- Agent skills and MCP: `stitch agent-skills add` writes `.agents/skills/stitch/`. `stitch agent-skills add --user` writes `~/.agents/skills/stitch/`. Targets: `--target claude`, `--target antigravity`, `--target all`, `--dir`. Clients: Claude Code, Codex, Gemini CLI, Cursor, OpenCode, Antigravity. Playbooks: Canvas & Screen Design (`.agents/skills/stitch/SKILL.md`), Design System Sync (`.agents/skills/stitch/flows/design.md`), Local UI Review (`.agents/skills/stitch/flows/review.md`). `stitch enable loop` adds `flows/prototype.md`. `stitch agent-skills list` and `stitch agent-skills update` keep local edits. https://stitch.withgoogle.com/docs/cli/mcp-and-skills/ and https://stitch.withgoogle.com/docs/cli/mcp-and-skills.md

- MCP tools: `stitch mcp install` registers Antigravity, Claude Code and Claude Desktop, Cursor, and VS Code. Targets `--target antigravity|claude|cursor|vscode` and `--dry-run`. Or `stitch mcp start` over stdio. Seven tools: `stitch_find`, `stitch_get`, `stitch_create`, `stitch_edit`, `stitch_generate`, `stitch_delete`, `stitch_url`. On `@google/stitch` 0.14.0 and later, with `experiments.canvas` true, `stitch_create` for a design system, `stitch_edit` for a design system or `patch.designSystem`, and `stitch_generate` for `newProject` without a project fail with `VALIDATION_ERROR` until `stitch disable canvas` and a restart of `stitch mcp start`. Default Canvas projects use the CLI or the `/stitch` skill. https://stitch.withgoogle.com/docs/cli/reference/mcp-tools/ and https://stitch.withgoogle.com/docs/cli/reference/mcp-tools.md

- Design systems: on Canvas projects the design system is the project's `DESIGN.md` file, shown as a `design_system` node, and followed on each Stitch agent turn. https://stitch.withgoogle.com/docs/cli/design-systems/ and https://stitch.withgoogle.com/docs/cli/design-systems.md

## Listed in the Markdown and JSON twins only

- Both X URLs are source lines. They are not linked from the HTML page.
- The docs reply does not add a separate page fact. https://x.com/stitchbygoogle/status/2133637084443447655

## Wording on the page

- The third comparison row is labeled Non-Canvas MCP. That is the server after `stitch disable canvas`. The brief called this the legacy non-Canvas MCP.
- The page says `Agent on behalf of` and `stitch config set apiKey --global`. The quickstart writes `Agent on behalf of ...` and `stitch config set apiKey ... --global`.
- v0.14.1 is the version named for this guide. It is not described as a live counter.

## Left off the catalog

- Google Stitch is not in `data/resources.json`. No new resource listing.
