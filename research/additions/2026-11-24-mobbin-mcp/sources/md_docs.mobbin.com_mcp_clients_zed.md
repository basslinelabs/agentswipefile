> ## Documentation Index
> Fetch the complete documentation index at: https://docs.mobbin.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Zed

## Setup

1. Open Zed's user `settings.json` file and add the following configuration, keeping any existing
   settings and context servers:

   ```json theme={null}
   {
     "context_servers": {
       "mobbin": {
         "url": "https://api.mobbin.com/mcp"
       }
     }
   }
   ```

2. Open **Settings > AI**, then click **Configure** next to **MCP Servers**.

3. Authenticate the **mobbin** server. In the browser window that opens, sign in with your Mobbin
   account and authorize access.

4. Back in Zed, the server should show "Server is active".

5. Set up a [model provider](https://zed.dev/docs/ai/llm-providers) for Zed's built-in agent if you
   haven't already.

## Usage

Once connected, try:

Search Mobbin for onboarding screens from banking apps

Search Mobbin for onboarding screens from banking apps


This documentation is built and hosted on [Mintlify](https://mintlify.com), a developer documentation platform.