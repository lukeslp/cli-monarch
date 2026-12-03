"""Fixture tests that can run without installing the network client dependencies."""

import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "responses", ROOT / "monarchmoney" / "responses.py"
)
responses = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(responses)


class TestResponseShapes(unittest.TestCase):
    def fixture(self, name):
        return json.loads((ROOT / "tests" / name).read_text())

    def test_budget_month_and_api_remaining(self):
        payload = self.fixture("get_budgets.json")
        rows = responses.budget_rows(payload, "2024-12-01")
        self.assertEqual(len(rows), 2)
        self.assertEqual(
            rows[0],
            {"category": "1", "budgeted": 100, "spent": 200, "remaining": -100},
        )
        self.assertEqual(rows[1]["budgeted"], 110)
        self.assertEqual(responses.budget_rows(payload, "2025-03-01"), [])
        self.assertEqual(responses.budget_rows(payload, "2025-01-01")[0]["spent"], 0)

    def test_category_lookup_zero_budget_and_rollover(self):
        payload = self.fixture("get_budgets.json")
        entry = payload["budgetData"]["monthlyAmountsByCategory"][0]
        entry["category"]["id"] = "9"
        entry["monthlyAmounts"][0].update(
            plannedCashFlowAmount=0, actualAmount=None, remainingAmount=25
        )
        row = responses.budget_rows(payload, "2024-12-01")[0]
        self.assertEqual(row["category"], "Auto & Transport")
        self.assertEqual(row["budgeted"], 0)
        self.assertEqual(row["spent"], 0)
        self.assertEqual(row["remaining"], 25)

    def test_cashflow_summary_list(self):
        payload = self.fixture("get_cashflow_summary.json")
        self.assertEqual(
            responses.cashflow_totals(payload),
            {"sumIncome": 50000, "sumExpense": -10000.1},
        )
        self.assertEqual(
            responses.cashflow_totals({"summary": []}),
            {"sumIncome": 0, "sumExpense": 0},
        )

    def test_unexpected_shape_does_not_silently_report_no_data(self):
        with self.assertRaises(KeyError):
            responses.budget_rows({"budgets": []})
        with self.assertRaises(KeyError):
            responses.cashflow_totals({})


if __name__ == "__main__":
    unittest.main()
