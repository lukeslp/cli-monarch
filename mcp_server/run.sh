#!/bin/bash
# Launcher script for Monarch Money MCP Server

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."
exec "${PYTHON:-python3}" -m mcp_server.server
