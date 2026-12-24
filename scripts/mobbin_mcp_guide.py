"""Setup guide for the Mobbin MCP.

Facts are taken from Mobbin's public docs and pricing pages, read on 2026-11-24.
Catalog rows in the other-libraries section come from data/resources.json.
The server was not connected. connectionTested stays false on the Mobbin record.
"""
from pathlib import Path

PATH = '/guides/mobbin-mcp/'
# Product-UI libraries whose catalog record documents an MCP. Mobbin is the subject, not a second card.
LIBRARY_SLUGS = ['inspicado', 'refero', 'ui-sources', 'nicelydone', 'appllama']
ROOT = Path(__file__).resolve().parents[1]


def _lp():
    import landing_pages
    return landing_pages


def link(url, label):
    L = _lp()
    return f'<a href="{L.E(L.tracked(url, "mobbin-mcp"))}" target="_blank" rel="noopener">{L.E(label)}</a>'


def code(text):
    return f'<code>{_lp().E(text)}</code>'


def pre(text):
    return f'<pre class="prompt-copy"><code>{_lp().E(text)}</code></pre>'


def steps(items):
    return '<ol>' + ''.join(f'<li>{item}</li>' for item in items) + '</ol>'


def client(title, body):
    return f'<h3>{_lp().E(title)}</h3>{body}'


def prompt_card(title, how, text):
    L = _lp()
    return (
        f'<h3>{L.E(title)}</h3>'
        f'<p>{L.E(how)}</p>'
        f'{pre(text)}'
    )


def library_picks(B):
    L = _lp()
    cards = []
    for slug in LIBRARY_SLUGS:
        record = L.resource(slug)
        icon = f'<img class="vendor-icon" src="{L.E(record["icon"])}" width="27" height="27" alt="">' if record.get('icon') else ''
        cards.append(
            f'<a class="quick-pick" href="/resources/{slug}/">{B.image(record, "quick-pick-shot", thumb=True)}'
            f'<span class="quick-pick-meta">{icon}<strong>{L.E(record["name"])}</strong>'
            f'<em>{L.E(L.clean(record["description"]))}</em></span></a>'
        )
    return '<div class="quick-pick-row">' + ''.join(cards) + '</div>'


def setup_html():
    docs = 'https://docs.mobbin.com'
    claude = link(docs + '/mcp/clients/claude-desktop-web', 'Claude Desktop and Web')
    intro = (
        '<section><h2>What is the Mobbin MCP?</h2>'
        '<p>The Mobbin MCP lets an AI tool search real screens, multi-step flows, and website sections. It can also manage collections on the signed-in Mobbin account.</p>'
        '<p>Results can include a preview image, a high-resolution image URL, the product name, and a link back to Mobbin.</p>'
        '<p>It uses Streamable HTTP and OAuth. The first connection opens a browser window so you can sign in. No API key is required.</p>'
        '<p>The server URL is ' + code('https://api.mobbin.com/mcp') + '.</p>'
        '<p>The <a href="/resources/mobbin/">Mobbin library page</a> covers the product and the plan prices.</p>'
        '<p>Pro, Team, and Enterprise include the MCP. The Free plan does not. Documented clients include Claude, Cursor, and ChatGPT.</p>'
        '<p>The '
        + link(docs + '/mcp/introduction', 'introduction') + ' and the '
        + link(docs + '/mcp/clients/overview', 'client list') + ' are the source for the steps.</p></section>'
    )
    plans = (
        '<section><h2>How much does the Mobbin MCP cost?</h2>'
        '<p>The Mobbin MCP is included on Pro, Team, and Enterprise. The Free plan does not include it, and the REST API is on Team and Enterprise only.</p>'
        '<div class="compare-wrap"><table class="compare-table icon-table"><caption class="sr-only">Mobbin plans and whether MCP and the REST API are included.</caption>'
        '<thead><tr><th scope="col">Plan</th><th scope="col">Price</th><th scope="col">MCP</th><th scope="col">REST API</th></tr></thead><tbody>'
        '<tr><th scope="row">Free</th><td>$0</td><td>Not included</td><td>Not included</td></tr>'
        '<tr><th scope="row">Pro</th><td>$10 per month, billed yearly ($120 every 12 months). Or $15 per month, billed quarterly ($45 every 3 months). One member.</td><td>Included</td><td>Not included</td></tr>'
        '<tr><th scope="row">Team</th><td>$16 per member per month, billed yearly ($192 per member every 12 months). Or $24 per member per month, billed quarterly ($72 per member every 3 months).</td><td>Included</td><td>Included</td></tr>'
        '<tr><th scope="row">Enterprise</th><td>Custom</td><td>Included</td><td>Included</td></tr>'
        '</tbody></table></div>'
        '<p>The ' + link('https://mobbin.com/pricing', 'pricing page') + ' offers yearly and quarterly billing. There is no monthly billing interval. Yearly billing is the price shown first, and it is about 33% less than quarterly at those rates.</p>'
        '<p>Eligible students and educators can get 50% off an individual Pro plan. The ' + link('https://mobbin.com/education', 'education page') + ' shows Student Pro from $5 per month. The discount lasts 2 years, applies at checkout when the school is recognized, and does not apply to Team.</p></section>'
        '<section><h2>Should I use the MCP, the API, or another library?</h2>'
        '<p>Use the Mobbin MCP when an agent should search Mobbin screens, flows, and website sections. It needs Pro, Team, or Enterprise.</p>'
        '<p>The REST API is a separate path. Team and Enterprise include it. Free and Pro do not. MCP uses OAuth and needs no API key.</p>'
        '<p>Inspicado documents a free MCP that needs a free Inspicado account. Other UI libraries are on the <a href="/guides/mobbin-alternatives/">Mobbin alternatives</a> guide.</p>'
        '<p>Other design servers, including Penpot, are on the <a href="/guides/design-inspiration-mcp/">design inspiration MCP comparison</a>.</p></section>'
    )
    claude_html = (
        '<section><h2>How do I connect the Mobbin MCP in Claude?</h2>'
        '<p>Claude Desktop, Claude on the web, Claude Design, and Claude Code can connect after you sign in with a Mobbin account. Mobbin is a verified connector, and the first connection opens a browser window.</p>'
        + client('Claude Desktop and Web',
            '<p>Mobbin is a verified connector. The same steps work in Claude Desktop and on the web. On desktop, the connector is also available in Claude Cowork and Claude Code.</p>'
            + steps([
                'Open the ' + link(docs + '/mcp/clients/claude-desktop-web', 'Mobbin connector') + ' on Claude, or go to Customize, then Connectors, then Add, then Browse connectors, and select Mobbin.',
                'Click Connect.',
                'Sign in with your Mobbin account to authorize access.',
            ])
            + '<p>On a Claude Team or Enterprise plan, a non-admin may need to request access first. An admin or owner adds Mobbin under Organization settings, then Connectors, then Add, then All available, and clicks Add to your team. Members then use the steps above.</p>')
        + client('Claude Design', '<p>Claude Design shares connectors with Claude Desktop and the web app. Set up ' + claude + ' first, and Claude Design has access.</p>')
        + client('Claude Code',
            '<p>The recommended path uses the connector from a Claude subscription: Pro, Max, Team, or Enterprise.</p>'
            + steps([
                'Set up ' + claude + '.',
                'Sign in to Claude Code with the same account: ' + code('claude /login') + '.',
                'Start a new session and confirm Mobbin is listed: ' + code('claude /mcp') + '.',
            ])
            + '<p>Connectors do not load when Claude Code uses an API key, ' + code('claude setup-token') + ', or a third-party provider such as Amazon Bedrock or Google Vertex AI. Run ' + code('claude /status') + ' to see how you are signed in.</p>'
            + '<p>The CLI-only path is the one Mobbin marks as not recommended.</p>'
            + steps([
                'Install the plugin: ' + code('claude plugin marketplace add mobbin/skills') + ' and ' + code('claude plugin install mobbin@mobbin') + '.',
                'In a new session, run ' + code('claude /mcp') + ', select ' + code('plugin:mobbin:mobbin') + ', then Authenticate.',
                'Sign in with your Mobbin account in the browser window.',
            ]))
        + '</section>'
    )
    cursor_html = (
        '<section><h2>How do I connect the Mobbin MCP in Cursor?</h2>'
        '<p>Mobbin is a plugin in the Cursor Marketplace. Add the plugin, then authenticate with your Mobbin account.</p>'
        + steps([
            'Open the ' + link('https://cursor.com/marketplace/mobbin', 'Mobbin plugin') + ' and click Add to Cursor.',
            'Click Add Plugin.',
            'In the Cursor desktop app, go to Customize, then Installed, and select Mobbin.',
            'Click Authenticate and sign in with your Mobbin account.',
            'The mobbin server shows a status badge next to the Mobbin MCP logo when it is connected.',
        ])
        + '</section>'
    )
    chatgpt_html = (
        '<section><h2>How do I connect the Mobbin MCP in ChatGPT?</h2>'
        '<p>Mobbin is a ChatGPT plugin, and the Codex app shares those credentials. Install the plugin, then sign in with your Mobbin account.</p>'
        + client('ChatGPT',
            '<p>Mobbin is a ChatGPT plugin.</p>'
            + steps([
                'Open the ' + link('https://chatgpt.com/plugins/plugin_asdk_app_69fdb9081018819193707354f21b366e?s', 'Mobbin plugin page') + '.',
                'Click Install plugin.',
                'Sign in with your Mobbin account to authorize access.',
            ]))
        + client('Codex app', '<p>The Codex desktop app shares credentials with ChatGPT. Set up the ChatGPT plugin first, and the Codex app has access.</p>')
        + client('Codex CLI',
            '<p>The recommended path is the ChatGPT plugin, then ' + code('codex login') + ' with the same ChatGPT account.</p>'
            '<p>The CLI-only path is the one Mobbin marks as not recommended.</p>'
            + steps([
                'Install the plugin: ' + code('codex plugin marketplace add mobbin/skills') + ' and ' + code('codex plugin add mobbin@mobbin') + '.',
                'Run ' + code('codex mcp login mobbin') + '.',
                'Sign in with your Mobbin account in the browser window.',
            ]))
        + '</section>'
    )
    zed_json = '{\n  "context_servers": {\n    "mobbin": {\n      "url": "https://api.mobbin.com/mcp"\n    }\n  }\n}'
    more = (
        '<section><h2>Which other clients can connect to the Mobbin MCP?</h2>'
        '<p>Mobbin publishes a setup page for each client below. The server URL, when a client asks you to paste one, is ' + code('https://api.mobbin.com/mcp') + '.</p>'
        + client('Figma agent and Figma Make', steps([
            'In a Figma agent or Figma Make chat, click the plus icon.',
            'Select Connectors. If you already have a connector, select Manage.',
            'Click Connect next to Mobbin, then sign in.',
            'Click the plus icon again and confirm Mobbin is in the list.',
        ]))
        + client('VS Code',
            '<p>Mobbin is in the GitHub MCP Registry and installs into VS Code for GitHub Copilot. The tools work in a Local chat session in Agent mode. The Copilot CLI session type cannot use them.</p>'
            + steps([
                'Open ' + link('https://github.com/mcp/com.mobbin/mobbin', 'Mobbin in the GitHub MCP Registry') + '.',
                'Click Install MCP server, then Install in VS Code. Click Install, sign in to GitHub if asked, then Install again.',
                'Click Start, then Trust. In the authentication dialog, click Allow, then Open.',
                'Sign in with your Mobbin account, choose the workspace, and click Continue.',
            ]))
        + client('Zed',
            steps(['Open Zed settings and add this context server, keeping any existing settings.'])
            + pre(zed_json)
            + steps([
                'Open Settings, then AI, and click Configure next to MCP Servers.',
                'Authenticate the mobbin server and sign in. It should show Server is active.',
                'Set up a ' + link('https://zed.dev/docs/ai/llm-providers', 'model provider') + ' for the Zed agent if you have not already.',
            ]))
        + client('GitHub Copilot CLI', steps([
            'Register the server: ' + code('copilot mcp add --transport http mobbin https://api.mobbin.com/mcp') + '.',
            'Start Copilot CLI and run ' + code('/mcp auth mobbin') + '.',
            'Sign in with your Mobbin account in the browser window.',
        ]))
        + client('Gemini CLI', steps([
            'Install the extension: ' + code('gemini extensions install https://github.com/mobbin/skills') + '.',
            'Start Gemini CLI with ' + code('gemini') + ', then run ' + code('/mcp auth mobbin') + ' and sign in.',
            'Run ' + code('/mcp list') + '. The output should show mobbin as Ready.',
        ]))
        + client('Antigravity App', steps([
            'Click Customizations, then on the Marketplace tab search for Mobbin and open the plugin.',
            'Click Add. Sign in and click Continue.',
            'Copy the code from the Google Antigravity page, paste it into Paste code, and click Submit.',
            'Open the plugin MCP tab. The tools should show as enabled.',
        ]))
        + client('Antigravity IDE', steps([
            'Open the agent side panel sidebar and click Customizations.',
            'On the Marketplace tab, search for Mobbin, open the plugin, and click Add.',
            'On the Accounts tab, click Sign in. If asked to open an external website, click Open.',
            'Sign in and click Continue. Paste the code from the Google Antigravity page and click Submit.',
            'Open the MCP tab and confirm the tools are enabled.',
        ]))
        + client('Antigravity CLI',
            steps([
                'Install the plugin: ' + code('agy plugin install https://github.com/mobbin/skills') + '.',
                'Start it with ' + code('agy') + '. Type ' + code('/mcp') + ', select mobbin.mobbin, then Authenticate.',
                'Sign in, then copy the auth code from the callback page and paste it into the CLI.',
                'Run ' + code('agy plugin list') + '. The output should list mobbin with skills and an MCP server.',
            ])
            + '<p>After you sign in, the server can show initializing for about a minute. If it stays there, restart Antigravity CLI.</p>')
        + client('Devin', steps([
            'Open the ' + link('https://app.devin.ai/settings/mcp-marketplace/setup/mobbin', 'Mobbin setup page in Devin') + ', or go to Settings, then Connections, then MCP servers, and select Mobbin.',
            'Under Access, select Personal.',
            'Click Install and enable. In the dialog, check I understand and want to proceed, then click Install and enable.',
            'Sign in with your Mobbin account.',
        ]))
        + client('Langdock',
            '<p>You need the Create integrations permission. If you cannot create one, ask a workspace admin.</p>'
            + steps([
                'Open ' + link('https://app.langdock.com/plugins', 'Plugins in Langdock') + ', or select Plugins, then Create.',
                'If a menu opens, select Integration, then Connect remote MCP.',
                'Enter ' + code('https://api.mobbin.com/mcp') + ' as the server URL and select OAuth 2.0 (Dynamic Client Registration).',
                'Click Create and connect. Sign in, select the workspace, and click Continue.',
                'Click List Server Features, select the tools, and click Save. Add it to a chat with @, or attach its actions to an agent.',
            ]))
        + client('Lovable', steps([
            'Open Connectors, select Add custom, and choose MCP server.',
            'Enter Mobbin as the server name.',
            'Paste ' + code('https://api.mobbin.com/mcp') + ' as the server URL.',
            'Keep OAuth (default) and click Add and authorize, then sign in.',
        ]))
        + client('Magic Patterns', steps([
            'Open ' + link('https://www.magicpatterns.com/settings/connectors', 'Connectors settings') + ', or go to Settings, then Connectors.',
            'Find Mobbin and click Connect, then Connect with OAuth.',
            'Sign in. The confirmation says Connected successfully. Click Close.',
        ]))
        + client('Manus', steps([
            'Open the ' + link('https://manus.im/app/plugins#connector_73ebc40f-2395-4c22-b28d-2421dcbdc9de', 'Mobbin connector on Manus') + '.',
            'Click Connect and sign in with your Mobbin account.',
        ]))
        + client('pen.dev', steps([
            'Open a file in the pen.dev desktop app and click the settings icon.',
            'Select the MCP tab. Next to Popular, click + Mobbin. The change saves automatically.',
            'In chat, ask the agent to use Mobbin, then sign in and authorize.',
        ]))
        + client('Perplexity',
            steps([
                'Open the ' + link('https://www.perplexity.ai/computer/plugins/connectors/mobbin', 'Mobbin plugin in Perplexity') + ', or go to Plugins, search for Mobbin, and select it.',
                'Sign in to Perplexity if needed, then click Connect.',
                'Sign in with your Mobbin account, select the workspace, and click Continue.',
                'The plugin should show Connected.',
            ])
            + '<p>Run the prompt in Computer mode.</p>')
        + client('Replit', steps([
            'Open ' + link('https://replit.com/~?settings.tab=integrations&settings.show=true', 'Integrations settings') + ', or go to Settings, then Integrations.',
            'Search for Mobbin and click Sign in under the connector.',
            'Click Test and save, then Authorize server, and sign in.',
            'You return to Replit and the connector is active.',
        ]))
        + client('Rork', steps([
            'Open the ' + link('https://rork.com/dashboard', 'Rork dashboard') + '.',
            'Click + in the prompt box, then Add references, then Search Mobbin for references.',
            'Sign in, select the workspace, and click Continue.',
            'Rork shows Mobbin connected, and Mobbin appears in the prompt box.',
        ]))
        + client('Silt',
            steps([
                'In the Silt desktop app, go to Settings, then Connections.',
                'Turn on the switch next to Mobbin and sign in.',
            ])
            + '<p>In a canvas chat, type ' + code('/mobbin') + ' and the screens you want. Click a match to place it on the canvas.</p>')
        + client('v0', steps([
            'Open ' + link('https://v0.app/settings/integrations', 'Integrations settings') + ', or go to Settings, then Integrations.',
            'Under MCP Connections, click Add MCP. Search for Mobbin and click +.',
            'Click Authorize and sign in. Mobbin is listed under MCP Connections.',
        ]))
        + client('Kiro IDE', steps([
            'Open the Powers panel and click Add Custom Power, then Import power from GitHub.',
            'Enter ' + code('https://github.com/mobbin/skills') + ' and press Enter.',
            'The first time Kiro uses Mobbin, sign in and click Continue.',
        ]))
        + client('Kiro CLI', steps([
            'Clone the power and install it: ' + code('git clone https://github.com/mobbin/skills mobbin-skills') + ' and ' + code('kiro-cli powers install ./mobbin-skills') + '.',
            'Start ' + code('kiro-cli') + '. When it says the server requires OAuth, press Ctrl+Y.',
            'Sign in and click Continue.',
        ]))
        + client('Kimi Code CLI', steps([
            'Run ' + code('/plugins install https://github.com/mobbin/skills') + '. If Kimi shows a third-party plugin warning, choose Trust and install.',
            'Run ' + code('/reload') + ', then ' + code('/mcp-config login plugin-mobbin:mobbin') + '.',
            'Approve the Mobbin consent page. The server name is plugin-mobbin:mobbin.',
        ]))
        + client('Grok Bot',
            '<p>Mobbin is a Grok Bot plugin, listed in the ' + link('https://cursor.com/marketplace/mobbin', 'Cursor Marketplace') + '.</p>'
            + steps([
                'Open Plugins. On desktop it is in the sidebar. On mobile, tap your avatar, then Plugins.',
                'Select Mobbin and click Add.',
                'Under Accounts, click Authenticate next to the default account. If no account is listed, click Add Another Account first.',
                'Sign in. The account shows Connected.',
            ]))
        + '</section>'
    )
    other = (
        '<section><h2>How do I connect any other MCP client?</h2>'
        '<p>Any MCP client that supports Streamable HTTP and OAuth can connect. Add the server URL, then sign in with your Mobbin account on first use.</p>'
        + steps([
            "Find the MCP or integrations section in the tool's settings.",
            'Add a new HTTP MCP server.',
            'Paste ' + code('https://api.mobbin.com/mcp') + '.',
            'On first use, sign in with your Mobbin account in the browser window.',
        ])
        + '<p>Someone building their own client uses the OAuth metadata at ' + code('https://api.mobbin.com/.well-known/oauth-protected-resource/mcp')
        + ', dynamic client registration, and PKCE. Users of that integration still need Pro, Team, or Enterprise. There is no separate integrator fee. The '
        + link(docs + '/mcp/build-an-integration', 'integration guide') + ' has the sequence.</p></section>'
    )
    revoke = (
        '<section><h2>How do I revoke Mobbin MCP access?</h2>'
        '<p>Revoke a client from Account Settings, then MCP, on the signed-in Mobbin account. The client loses access immediately, and you can authorize it again later.</p>'
        + steps([
            'Go to ' + link('https://mobbin.com/settings/mcp', 'Account Settings, then MCP') + '.',
            'Under Connected, open the menu next to the client.',
            'Select Revoke access. The client loses access immediately. You can authorize it again from the client.',
        ])
        + '</section>'
    )
    return intro + plans + claude_html + cursor_html + chatgpt_html + more + other + revoke


def ask_html():
    listing = 'https://agentswipefile.com/resources/mobbin/'
    official = 'https://mobbin.com/'
    prompts = [
        (
            'Search screens',
            'Paste this when you want a first set of UI references.',
            f'I am researching a [pattern] for [product] and [audience]. Use the Mobbin MCP from {official}. Search screens and return the product name and Mobbin URL for each example. If the product or audience is missing, ask before you recommend a direction. Directory listing: {listing}',
        ),
        (
            'Compare a flow',
            'Paste this when the sequence matters, such as onboarding or checkout.',
            f'I am mapping a [flow] for [product]. Use the Mobbin MCP from {official} to search flows. Compare a few shipped products, keep each product name and Mobbin URL, and separate what is visible from what you recommend. Ask if the flow or the audience is missing. Directory listing: {listing}',
        ),
        (
            'Find website sections',
            'Paste this when you need page composition, such as a hero, pricing, or footer.',
            f'I am designing a [page] for [brand]. Use the Mobbin MCP from {official} to search website sections for a [section]. Bring back several products with their Mobbin URLs. Ask for the brand and the section if I left them out. Directory listing: {listing}',
        ),
        (
            'Save a collection',
            'Paste this after a search, when you want the results in your Mobbin account.',
            f'I want a Mobbin collection called [name] for [goal]. Use the Mobbin MCP from {official} to create the collection and save the screens or flows we picked. Add a short comment on the one that fits. If the workspace is unclear, ask before you save. Directory listing: {listing}',
        ),
    ]
    cards = ''.join(prompt_card(*item) for item in prompts)
    return f'''<section><h2>What can I ask an agent with the Mobbin MCP?</h2>
<p>An agent can search screens, flows, and website sections, and it can manage collections on the signed-in account. Standard search uses 0 AI credits, and a successful Deep Search uses 5 credits.</p>
<p>Search tools cover individual screens, ordered flows such as onboarding and checkout, and website sections such as heroes, pricing, testimonials, navigation, and footers. Saved-content tools list and read collections, create a collection, save screens, flows, or sections, and add a comment. They act on the signed-in account.</p>
<p>ChatGPT, Claude Desktop and Web, and the Codex app can show search results as an interactive gallery. Other clients that support MCP Apps can too. Each result includes a low-resolution preview and a high-resolution image URL. Image URLs expire after 30 days.</p>
{cards}
<p>Standard Search uses 0 AI credits. That includes {code("search_screens")} in standard mode, {code("search_flows")}, and {code("search_sections")}. A successful {code("search_screens")} call in deep mode uses 5 credits. A search with no results, or an error on Mobbin's side, uses 0. One message can trigger several calls, and each successful Deep Search call counts.</p>
<p>Pro includes 300 credits per month, enough for 60 successful Deep Searches. Team and Enterprise include 600 credits per member per month. Credits reset monthly on the subscription start day, even on a quarterly or yearly plan, and unused credits do not roll over. Team and Enterprise credits are not shared across the workspace.</p>
<p>An AI-credits beta started on 12 October 2026. During the beta, Deep Search keeps working after the included allowance, on the site and through MCP, without an extra charge. The end date is not set yet. The daily cap still applies: 500 deep-mode {code("search_screens")} calls per user, resetting at 00:00 UTC. MCP and the REST API are also limited to 60 requests per 60 seconds. A 429 response includes a Retry-After header. The daily Deep Search cap returns an error on the tool instead of a 429, and standard searches keep working.</p>
<p>You can see allowance and usage under Settings, then Billing and Usage. The {link("https://docs.mobbin.com/ai-credits", "AI credits")} page and the {link("https://docs.mobbin.com/rate-limits", "rate limits")} page are the source for these numbers.</p>
</section>'''


def library_table():
    L = _lp()
    rows = []
    for slug in LIBRARY_SLUGS:
        record = L.resource(slug)
        icon = f'<img class="vendor-icon" src="{L.E(record["icon"])}" width="27" height="27" alt="">' if record.get('icon') else ''
        name = f'<span class="name-cell">{icon}<a href="/resources/{slug}/">{L.E(record["name"])}</a></span>'
        fact = record['workflow']['capabilities'].get('mcp') or {}
        access = {True: 'Includes free access', False: 'Not on the free plan', None: ''}[fact.get('freeAccess')]
        mcp = 'Documented' + ('. ' + access if access else '')
        clients = L.clients(slug)
        if clients == 'Not established':
            clients = ''
        price = L.clean(record['workflow']['pricing']['summary'])
        if 'not established' in price.lower():
            price = ''
        rows.append(
            '<tr>'
            f'<td>{name}</td><td>{L.E(mcp)}</td><td>{L.E(clients)}</td><td>{L.E(price)}</td>'
            '</tr>'
        )
    head = ''.join(f'<th scope="col">{label}</th>' for label in ('Library', 'MCP', 'Clients', 'Price'))
    return (
        '<div class="compare-wrap"><table class="compare-table icon-table">'
        '<caption class="sr-only">Other UI libraries in the catalog that document an MCP.</caption>'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def libraries_html(B):
    return (
        '<section><h2>Which other UI libraries have an MCP?</h2>'
        '<p>These catalog records also document an MCP for UI references. The order is a reading order, and each row keeps the clients and price from that listing.</p>'
        + library_picks(B)
        + library_table()
        + '<p>A wider set of design servers, including Penpot, is on the <a href="/guides/design-inspiration-mcp/">design inspiration MCP comparison</a>. UI libraries without an MCP are on the <a href="/guides/mobbin-alternatives/">Mobbin alternatives</a> guide.</p>'
        '</section>'
    )


def build(B):
    L = _lp()
    body = setup_html() + ask_html() + libraries_html(B)
    faqs = [
        (
            'Is the Mobbin MCP free?',
            'No. The Free plan does not include the Mobbin MCP. Pro, Team, and Enterprise do. Pro is $10 per month billed yearly ($120 every 12 months), or $15 per month billed quarterly ($45 every 3 months), for one member. Team is $16 per member per month billed yearly ($192 per member every 12 months), or $24 per member per month billed quarterly ($72 per member every 3 months). Eligible students and educators can get 50% off individual Pro, shown from $5 per month, for 2 years. That discount does not apply to Team.',
        ),
        (
            'Does Mobbin have an API?',
            'Yes. The REST API is on Team and Enterprise plans. Free and Pro do not include it. Create a workspace key under Settings, then API keys, and send it as a bearer token. The base URL is https://api.mobbin.com. MCP access is separate and uses OAuth, with no API key.',
        ),
        (
            'Which clients can connect to the Mobbin MCP?',
            'Mobbin documents setup for Claude Desktop and Web, Claude Design, Claude Code, Cursor, ChatGPT, the Codex app, and Codex CLI, plus Figma, VS Code, Zed, and the other clients on this page. Any client that supports Streamable HTTP and OAuth can use https://api.mobbin.com/mcp.',
        ),
        (
            'What can an agent do with the Mobbin MCP?',
            'It can search screens, flows, and website sections, and it can list, read, and create collections, save screens, flows, or sections, and add a comment on the signed-in account. Standard search uses 0 AI credits. A successful Deep Search uses 5 credits. The request limit is 60 requests per 60 seconds per user.',
        ),
    ]
    entries = [(L.resource(slug)['name'], B.SITE + f'/resources/{slug}/') for slug in LIBRARY_SLUGS]
    faq_block = L.faq_html(faqs, 'What else do people ask about the Mobbin MCP?', 'These answers use Mobbin plan facts and the setup steps on this page. Open the Mobbin listing when you need the product record.')
    markdown = L.html_to_markdown(body) + '\n\n## What else do people ask about the Mobbin MCP?\n\n' + L.faq_markdown(faqs) + '\n'
    return body, [L.item_list('Other UI libraries with a documented MCP', entries), L.faq_schema(faqs)], markdown, faq_block


PAGE = {
    'path': PATH,
    'nav': 'Set up the Mobbin MCP',
    'title': 'Mobbin MCP plans, setup, and clients',
    'h1': 'Mobbin MCP: plans, setup, and clients',
    'meta': 'Mobbin MCP searches app screens, flows, and website sections on Pro, Team, and Enterprise. Setup covers Claude, Cursor, and ChatGPT.',
    'answer': 'Mobbin MCP lets an agent search screens, flows, and website sections. It is included on Pro, Team, and Enterprise, not the Free plan.',
    'updated': '2026-12-24',
    'related_heading': 'Which guides sit next to the Mobbin MCP setup?',
    'related_answer': 'These pages cover the Mobbin listing, Mobbin alternatives, and other design MCP servers. Open the alternatives guide when you need a library without Mobbin MCP.',
    'related': [
        ('/resources/mobbin/', 'Mobbin listing'),
        ('/guides/mobbin-alternatives/', 'Mobbin alternatives for screens and flows'),
        ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers'),
        ('/libraries/apps/', 'App libraries'),
        ('/collections/product-ui/', 'Product UI'),
    ],
    'build': build,
    'deck': 'How to connect the Mobbin MCP, which plans include it, and what to ask an agent.',
    'json': True,
}
