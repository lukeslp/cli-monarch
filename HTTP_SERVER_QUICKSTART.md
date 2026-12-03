# HTTP server management

I use [stdio MCP](MCP_README.md) for financial queries. The HTTP wrapper does not route incoming requests to the MCP transport. A successful health check does not establish a working MCP connection.

From the repository root:

```bash
./mcp_server/manage.sh start
./mcp_server/manage.sh status
./mcp_server/manage.sh logs
./mcp_server/manage.sh stop
```

The script also accepts `restart` and `test`. The HTTP server binds to `127.0.0.1:8100`; `test` checks `/health` only. The PID file is `~/.mm/mcp_http.pid`, and output goes to `~/.mm/logs/mcp_http.log`. Run `mm login` first to create the session and logging directory.

For an existing systemd installation:

```bash
sudo systemctl status monarch-mcp
sudo systemctl stop monarch-mcp
sudo journalctl -u monarch-mcp -f
```

The service definition is [monarch-mcp.service](monarch-mcp.service). Its account and paths must match the installation.

MIT; see [LICENSE](LICENSE).
