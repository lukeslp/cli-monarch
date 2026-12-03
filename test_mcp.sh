#!/bin/bash
# Exercise MCP initialization, tool discovery, and fixture-backed calls over stdio.
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
exec "${PYTHON:-python3}" - <<'PY'
import unittest

suite = unittest.defaultTestLoader.discover("tests", pattern="test_mcp.py")
if suite.countTestCases() == 0:
    raise SystemExit("No MCP tests found")
result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(0 if result.wasSuccessful() else 1)
PY
