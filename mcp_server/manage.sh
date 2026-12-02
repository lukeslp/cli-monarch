#!/bin/bash
# The HTTP/SSE management commands are unavailable without a working transport.
echo "HTTP/SSE transport is not supported. See MCP_README.md for stdio setup." >&2
exit 1
