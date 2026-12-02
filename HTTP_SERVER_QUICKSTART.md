# HTTP transport status

I support local stdio MCP only. The former HTTP/SSE wrapper did not connect incoming requests to the MCP transport. Its launcher and management script now exit with an explanation, and the unusable systemd service example has been removed.

Use [MCP setup](MCP_README.md) for the supported server and its transport test.

MIT; see [LICENSE](LICENSE).
