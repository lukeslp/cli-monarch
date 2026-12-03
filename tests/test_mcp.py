"""Exercise the MCP stdio transport with fixture-backed Monarch responses."""

from contextlib import asynccontextmanager
from datetime import timedelta
import json
from pathlib import Path
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


ROOT = Path(__file__).resolve().parents[1]
SERVER = """
import asyncio
from datetime import date
import json
from pathlib import Path
import sys
from unittest.mock import patch

with patch('pathlib.Path.home', return_value=Path(sys.argv[1])):
    from mcp_server import server

def fixture(name):
    return json.loads((Path('tests') / name).read_text())

class FixtureMonarch:
    async def get_budgets(self):
        return fixture('get_budgets.json')

    async def get_cashflow_summary(self, *, start_date, end_date):
        assert start_date == '2024-12-01'
        assert end_date == '2024-12-31'
        return fixture('get_cashflow_summary.json')

server._mm_instance = FixtureMonarch()
with patch('monarchmoney.responses.date') as clock:
    clock.today.return_value = date(2024, 12, 1)
    asyncio.run(server.main())
"""


class TestMCPTransport(unittest.IsolatedAsyncioTestCase):
    @asynccontextmanager
    async def session(self):
        with tempfile.TemporaryDirectory() as home:
            parameters = StdioServerParameters(
                command=sys.executable,
                args=["-c", SERVER, home],
                cwd=str(ROOT),
            )
            async with stdio_client(parameters) as (read, write):
                async with ClientSession(
                    read, write, read_timeout_seconds=timedelta(seconds=10)
                ) as session:
                    initialized = await session.initialize()
                    self.assertEqual(initialized.serverInfo.name, "monarch-money")
                    self.assertIsNotNone(initialized.capabilities.tools)
                    yield session

    async def test_initialize_and_discover_all_tools(self):
        async with self.session() as session:
            result = await session.list_tools()
            self.assertEqual(len(result.tools), 7)
            self.assertEqual(
                {tool.name for tool in result.tools},
                {
                    "get_accounts",
                    "get_transactions",
                    "get_budgets",
                    "get_cashflow",
                    "search_transactions",
                    "get_spending_summary",
                    "get_net_worth",
                },
            )

    async def test_budget_call(self):
        async with self.session() as session:
            result = await session.call_tool("get_budgets", {})
            self.assertFalse(result.isError)
            self.assertEqual(len(result.content), 1)
            self.assertEqual(
                json.loads(result.content[0].text),
                [
                    {
                        "category": "1",
                        "budgeted": 100,
                        "spent": 200,
                        "remaining": -100,
                        "percentage": 200,
                    },
                    {
                        "category": "2",
                        "budgeted": 110,
                        "spent": 0,
                        "remaining": 110,
                        "percentage": 0,
                    },
                ],
            )

    async def test_cashflow_call(self):
        async with self.session() as session:
            result = await session.call_tool(
                "get_cashflow",
                {"start_date": "2024-12-01", "end_date": "2024-12-31"},
            )
            self.assertFalse(result.isError)
            self.assertEqual(len(result.content), 1)
            expected = json.loads(
                (ROOT / "tests" / "get_cashflow_summary.json").read_text()
            )
            self.assertEqual(json.loads(result.content[0].text), expected)


if __name__ == "__main__":
    unittest.main()
