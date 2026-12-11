> ## Documentation Index
> Fetch the complete documentation index at: https://docs.mobbin.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Features

The Mobbin MCP server exposes Mobbin's expansive catalog of design references from the best apps and
websites to your AI agent.

## Tools

### Search

| Tool | What it does |
| - | - |
| `search_screens` | Searches UI screens. |
| `search_flows` | Searches multi-step user flows such as onboarding and checkout. |
| `search_sections` | Searches website sections such as pricing pages and footers. |

### Saved

| Tool | What it does |
| - | - |
| `list_collections` | Lists All saved and your collections. |
| `get_collection_contents` | Reads saved content in All saved or a collection. |
| `create_collection` | Creates a collection. |
| `save_content` | Saves screens, flows or sections. |
| `add_comment` | Comments on a screen, flow or section. |

## Images

Each screen, flow or section a tool returns includes a low-res preview image sized for the agent to
read, plus a high-resolution `image_url`. A flow inlines previews of a few of its screens. When you
ask your agent to save, export or paste a screen into a file, Figma, Notion or a document, it
downloads from `image_url`, so the exported image is crisp. Image URLs expire after 30 days.

## Interactive gallery

The Mobbin MCP server renders an interactive gallery of search results inline in the conversation in
the following MCP clients:

* [ChatGPT](https://docs.mobbin.com/mcp/clients/chatgpt.md)
* [Claude Desktop and Web](https://docs.mobbin.com/mcp/clients/claude-desktop-web.md)
* [Codex app](https://docs.mobbin.com/mcp/clients/codex-app.md)

The interactive gallery also works in any other MCP client that supports the
[MCP Apps specification](https://modelcontextprotocol.io/docs/extensions/apps).


This documentation is built and hosted on [Mintlify](https://mintlify.com), a developer documentation platform.