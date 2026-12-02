"""Retired entry point for the incomplete HTTP/SSE transport.

Use the stdio server described in MCP_README.md.
"""

if __name__ == "__main__":
    raise SystemExit(
        "HTTP/SSE transport is not supported. Use python3 -m mcp_server.server "
        "with a stdio MCP client; see MCP_README.md."
    )
