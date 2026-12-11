# Measurement

Agent Swipe File records two kinds of use. Consented browser actions go to the existing Google Analytics 4 tag. Machine-readable reads and MCP tool calls are counted in Netlify Blobs and published as daily totals.

The browser tag is the script already in `static/site-analytics.js` (`G-BB0R42K5CP` on agentswipefile.com). No second analytics script and no new cookie were added. Events fire only after the visitor allows analytics. Deploy previews on `*.--agentswipefile.netlify.app` and `agentswipefile.netlify.app` use that same tag so a preview can show the events. Localhost does not.

## Browser events

`assets/measure.js` is the shared helper (`window.agentSwipeMeasure`). It calls `basslineAnalytics.track`, which calls the existing `gtag` function. The helper chooses the event. The gtag layer drops anything that is not in the list below.

| Event | When it fires | Parameters |
| --- | --- | --- |
| `search` | A catalog search settles with at least one visible resource. Also fires for a search already in the URL. | `search_term` |
| `zero_result_search` | That search settles with no visible resources. | `search_term` |
| `filter_used` | Access, section, sort, saved, or collection controls change. | `filter_name`, `value` |
| `goal_selected` | A `[data-goal-chooser]` control changes, or `goalSelected(goal)` is called. No goal chooser is on the site today. | `goal` |
| `resource_open` | A same-site link to `/resources/{id}/` is clicked, including a card that opens the preview. | `resource_id`, `page` |
| `outbound_click` | A click leaves the site over http or https. | `resource_id`, `link_domain`, `position`, `page_type` |
| `snippet_copy` | A copy succeeds for a starter prompt, agent brief, badge snippet, MCP config, or other `data-copy-kind="snippet"` control. | `resource_id` |
| `submit_resource` | The list-your-product form (`suggest-resource`) is accepted. | none |
| `sponsor_inquiry` | The sponsorship form (`sponsorship`) is accepted. | none |

`page` and `page_type` are one of `home`, `collection`, `library`, `resource`, `guide`, `compare`, `prompts`, `sponsor`, `suggest`, `other`.

`position` is one of `card`, `inspector`, `hero`, `nav`, `footer`, `content`.

`filter_name` is `access`, `section`, `sort`, `saved`, or `collection`. `value` is the control's token (`mcp`, `on`, a collection id), with spaces turned into underscores and the length capped at 80.

`goal` is that same token shape, for when a chooser exists.

`search_term` is the only free text. It is trimmed, email addresses are removed, and it is cut at 100 characters. A term that is only an email is not sent. Names, contact emails, form messages, referral answers, and copied brief text are not parameters of any event. Page URLs sent with the hit have the query string removed, so the search box is not copied into `page_location`.

Older events (`resource_preview`, `search_results_view`, `filter_apply`, `agent_brief_copy`, `generate_lead`, and the rest of the existing allowlist) still fire beside these.

## Agent read log

An edge function on the machine-readable paths counts a read after the file or MCP response is ready. The write uses `waitUntil`, so the blob call is not on the way to the browser. If the counter throws, the response is still returned. `onError` is `bypass`, so a broken function does not replace the file. HTML pages are not in the path list.

Paths:

- `/llms.txt`
- `/llms-full.txt`
- `/catalog.json`
- `/api/resources.json`
- `/api/categories.json`
- `/server.json`
- `/resources/{slug}.md`

`/mcp` is counted by the MCP function after it builds the response, using the same counter and the same `waitUntil` handoff. The rewrite to that function is the request the edge would otherwise sit in front of. HTML pages are not in the path list.

Each counter stores:

| Field | Values |
| --- | --- |
| `date` | UTC day, `YYYY-MM-DD`. This is the timestamp. |
| `path` | One of the paths above. Query strings are dropped. |
| `family` | `GPTBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`, `Bingbot`, `other`, or `human`. Parsed from the user agent and then discarded. |
| `status` | HTTP status code from the origin response. |
| `context` | Netlify deploy context: `production`, `deploy-preview`, `branch-deploy`, `dev`, or `other`. |
| `count` | Requests in that bucket for that day. |

`Google-Extended` wins when it is present next to Googlebot. Other crawlers, including Googlebot without that token and `curl`, are `other`. A normal browser is `human`. An empty user agent is `other`.

IP addresses and the raw user agent are not written.

## MCP tool log

Each tool call on the MCP server adds a counter after the result is built. The log runs with `waitUntil` when the function context provides it, and a blob failure does not change the tool response. The query text is not passed into the logger.

| Field | Values |
| --- | --- |
| `date` | UTC day. |
| `tool` | `search_resources`, `get_resource`, `list_categories`, `list_recent`, or `other`. |
| `library` | A catalog library id (`ads`, `ugc`, `emails`, `sms`, `websites`, `apps`, `social`, `presentations`, `context`, `design`) when the call was filtered to one or every returned resource shares one. `mixed` when the results span libraries. `unspecified` otherwise. A category string that is not a library id is not stored. |
| `kind` | A `kind` string from the catalog when every returned resource shares it. `mixed` or `unspecified` otherwise. |
| `context` | Same deploy contexts as the read log. |
| `count` | For search, the match total before the 25-row cap. For the other tools, the number of returned rows, or `0` when the resource id is missing. |

## Daily totals

`GET /api/stats/agents?days=28` returns those counters and nothing else. `days` defaults to 28, and values above 90 are capped at 90. There is no access secret. The response is `Cache-Control: public, max-age=120`.

```json
{
  "days": 28,
  "from": "2026-11-14",
  "to": "2026-12-11",
  "timezone": "UTC",
  "reads": [
    {"date": "2026-12-11", "path": "/llms.txt", "family": "GPTBot", "status": 200, "context": "production", "count": 4}
  ],
  "tools": [
    {"date": "2026-12-11", "tool": "search_resources", "library": "ads", "kind": "mixed", "context": "production", "count": 2}
  ],
  "totals": {
    "reads": 4,
    "tools": 2,
    "readsByFamily": {"GPTBot": 4},
    "toolsByName": {"search_resources": 2}
  }
}
```

The store is site-wide Netlify Blobs (`agent-measure`), using the credentials Netlify injects into functions and edge functions. No new environment variable is required. Preview and production share the store; `context` separates them for the scorecard.

The edge function does not run on HTML routes, so a page load does not wait on a log write.
