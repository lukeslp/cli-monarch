"""Exercise the actual MCP stdio transport using fixture-backed tool calls."""

import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_SERVER = """
import asyncio
from datetime import date
import json
from pathlib import Path
import sys
from mcp_server import server
from monarchmoney import responses

class FixedDate(date):
    @classmethod
    def today(cls):
        return cls(2024, 12, 15)

responses.date = FixedDate
fixtures = Path(sys.argv[1])

class FixtureClient:
    async def get_budgets(self):
        return json.loads((fixtures / "get_budgets.json").read_text())

    async def get_cashflow_summary(self, limit=100, start_date=None, end_date=None):
        assert limit == 100, "Dates must not be passed as the limit argument"
        assert start_date == "2024-12-01"
        assert end_date == "2024-12-31"
        return json.loads((fixtures / "get_cashflow_summary.json").read_text())

async def get_fixture_client():
    return FixtureClient()

server.get_mm = get_fixture_client
asyncio.run(server.main())
"""


class TestMCPTransport(unittest.TestCase):
    def test_stdio_initialize_list_and_call(self):
        asyncio.run(asyncio.wait_for(self.roundtrip(), timeout=20))

    async def roundtrip(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        with tempfile.TemporaryDirectory() as home:
            parameters = StdioServerParameters(
                command=sys.executable,
                args=["-c", FIXTURE_SERVER, str(ROOT / "tests")],
                env={**os.environ, "HOME": home, "PYTHONPATH": str(ROOT)},
            )
            async with stdio_client(parameters) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    listing = await session.list_tools()
                    self.assertEqual(
                        {tool.name for tool in listing.tools},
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
                    budgets = await session.call_tool("get_budgets", {})
                    rows = json.loads(budgets.content[0].text)
                    self.assertEqual(len(rows), 2)
                    self.assertEqual(rows[0]["budgeted"], 100)
                    self.assertEqual(rows[0]["spent"], 200)
                    self.assertEqual(rows[0]["remaining"], -100)
                    self.assertEqual(rows[0]["percentage"], 200)
                    cashflow = await session.call_tool(
                        "get_cashflow",
                        {"start_date": "2024-12-01", "end_date": "2024-12-31"},
                    )
                    data = json.loads(cashflow.content[0].text)
                    self.assertEqual(data["summary"][0]["summary"]["sumIncome"], 50000)


if __name__ == "__main__":
    unittest.main()
