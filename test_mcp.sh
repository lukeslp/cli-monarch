#!/bin/bash
# Exercise MCP initialization, tool discovery, and fixture-backed calls over stdio.
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
exec "${PYTHON:-python3}" -m unittest discover -s tests -p test_mcp.py -v
