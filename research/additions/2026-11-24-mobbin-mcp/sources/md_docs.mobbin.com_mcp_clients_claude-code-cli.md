> ## Documentation Index
> Fetch the complete documentation index at: https://docs.mobbin.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Claude Code CLI

## Setup

### Recommended setup

The Claude Code CLI uses the connectors from your Claude account when you sign in with a Claude
subscription (Pro, Max, Team, or Enterprise).

1. Set up the verified Mobbin connector in
   [Claude Desktop and Web](https://docs.mobbin.com/mcp/clients/claude-desktop-web.md).

2. Sign in to the Claude Code CLI with the same Claude account:

   ```bash theme={null}
   claude /login
   ```

3. Start a new Claude Code session and confirm **Mobbin** is in the list of MCP servers:

   ```bash theme={null}
   claude /mcp
   ```

> [!NOTE]
>
> Connectors don't load when the Claude Code CLI uses an API key, `claude setup-token`, or a
> third-party provider such as Amazon Bedrock or Google Vertex AI. Run `claude /status` to check how
> you're signed in, or use the CLI-only setup below.

### CLI-only setup (not recommended)

1. Run the following commands in your terminal to install the Mobbin plugin, which includes the
   Mobbin MCP server and skills:

   ```bash theme={null}
   claude plugin marketplace add mobbin/skills
   claude plugin install mobbin@mobbin
   ```

2. Start a new Claude Code session in your terminal. In the list of MCP servers, select
   **plugin:mobbin:mobbin**.

   ```bash theme={null}
   claude /mcp
   ```

3. Select **Authenticate**.

4. A browser window will open automatically. Sign in with your Mobbin account to authorize access.

## Usage

Once connected, try:

Search Mobbin for onboarding screens from banking apps

Search Mobbin for onboarding screens from banking apps


This documentation is built and hosted on [Mintlify](https://mintlify.com), a developer documentation platform.