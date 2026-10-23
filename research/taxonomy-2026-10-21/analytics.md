# Engagement reporting

Property: Agent Swipe File | agentswipefile.com, `560087471`.
Measurement: `G-BB0R42K5CP`.

## Events

| Action | Event | Useful fields |
| --- | --- | --- |
| Open quick look | resource_preview | resource_id, resource_name, category, collection_id |
| Open a complete resource guide | resource_view | resource_id, resource_name, category |
| Bookmark / remove bookmark | resource_save / resource_unsave | resource_id, resource_name, category, collection_id |
| Successfully copy an agent brief | agent_brief_copy | resource_id, resource_name, category |
| Visit the vendor | resource_outbound_click | resource_id, resource_name, destination_host, link_type=vendor |
| Open pricing, integration or supporting documentation | resource_documentation_click | resource_id, destination_host, link_type |
| Browse an asset type or collection | collection_select | collection_id, placement, link_type |
| Apply access or section filters | filter_apply | access_filter or section_type, result_count |
| View search results | search_results_view | result_count only; never the query |
| Get the free skill | agent_skill_click | placement, destination_host or download type |

Automated checks cover opt-in, opt-out, GPC, resource metadata, safe URLs and parameters, failed-copy handling, and documentation/vendor separation. Live Realtime receipt was verified for preview, guide view, save, unsave, brief copy, documentation click and vendor visit. These intentional QA events should not be interpreted as audience demand.

## Compare brands

In GA4 Explore, create a Free form exploration. Import **Resource name**, **Resource**, **Event name**, **Event count** and **Total users**. Put Resource name in Rows, Event name in Columns and Event count in Values. Filter Event name to the resource events above. This separates interest, saving, agent usage and outbound visits instead of combining them into a misleading single popularity score.

Use **Destination host** and **Link type** to distinguish vendor visits from documentation traffic. Use **Collection** and **Asset category** to compare discovery paths. For traffic arriving at Agent Swipe File, use the standard Traffic acquisition and Landing page reports with Session source/medium. Vendor-bound links retain `utm_source=agentswipefile`, so destination brands can also identify referrals in their own analytics.

Seven event-scoped dimensions are registered: Resource (`resource_id`, existing), Resource name (`resource_name`), Asset category (`category`), Collection (`collection_id`), Link type (`link_type`), Destination host (`destination_host`) and Section type (`section_type`).

Google's new-dimension reporting delay is typically 24–48 hours: https://support.google.com/analytics/answer/14239696?hl=en. Realtime confirms receipt sooner. Saved lists remain browser-local; analytics measures consented save/unsave actions, not a server-side count of everyone's current bookmarks.
