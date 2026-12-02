# Monarch Money MCP setup

I expose Monarch Money queries through a local stdio MCP server. The server provides seven tools: `get_accounts`, `get_transactions`, `get_budgets`, `get_cashflow`, `search_transactions`, `get_spending_summary`, and `get_net_worth`.

## Install and authenticate

From the repository root, with Python 3.10 or later:

```bash
python3 -m pip install -e .
mm login
python3 -m mcp_server.server
```

The last command waits for an MCP client on stdin. It is not an interactive command prompt. The package declares the MCP SDK dependency in `pyproject.toml`; it does not require the experimental LLM provider module.

## Configure a stdio client

Add a server entry to a client that supports stdio MCP. Replace the interpreter path below with the absolute path to the Python environment where cli-monarch is installed:

```json
{
  "mcpServers": {
    "monarch-money": {
      "command": "/path/to/venv/bin/python3",
      "args": ["-m", "mcp_server.server"]
    }
  }
}
```

Restart the client after saving its configuration. The server uses the session belonging to the user who runs it, so authenticate as that user with `mm login`. No client configuration is installed automatically.

For a source checkout, `bash mcp_server/run.sh` resolves the repository relative to the launcher. Set `PYTHON` to the installed environment's interpreter if needed.

## Verify the transport

```bash
bash test_mcp.sh
```

This runs a stdio subprocess test with MCP initialization, discovery of all seven tools, and budget/cashflow calls backed by fixtures. It requires the package dependencies but no saved session or live Monarch connection. It does not validate a client application's configuration.

## Limits and data access

The server's tools query Monarch using a saved session. Live calls need network access. The budget tool displays current-month category amounts; group and flexible-expense totals are not expanded into rows. A connected MCP client can read the returned financial data. The server uses the same `~/.mm/` session and logging directory as the CLI.

HTTP/SSE transport is unsupported. The former wrapper did not route MCP messages, so its entry points now exit instead of reporting a healthy service. There is no supported systemd or remote HTTP deployment.

For CLI usage, Python examples, and upstream attribution, see [README](README.md). MIT; see [LICENSE](LICENSE).
