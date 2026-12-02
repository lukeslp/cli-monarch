"""Read the budget and cashflow shapes returned by the Monarch client."""

from datetime import date


def budget_rows(payload, month=None):
    """Return category amounts for one month, defaulting to the current month.

    Category names live in categoryGroups, not in the monthly amount records.
    Preserve the API's remaining amount, which can include rollovers.
    """
    month = month or date.today().strftime("%Y-%m-01")
    names = {
        category["id"]: category["name"]
        for group in payload.get("categoryGroups", [])
        for category in group.get("categories", [])
    }
    rows = []
    for entry in payload["budgetData"]["monthlyAmountsByCategory"]:
        category = entry["category"]
        for amounts in entry["monthlyAmounts"]:
            if amounts["month"] != month:
                continue
            rows.append(
                {
                    "category": names.get(category["id"], category["id"]),
                    "budgeted": amounts["plannedCashFlowAmount"] or 0,
                    "spent": abs(amounts["actualAmount"] or 0),
                    "remaining": amounts["remainingAmount"] or 0,
                }
            )
    return rows


def cashflow_totals(payload):
    """Read income and expenses from the summary aggregate list."""
    summaries = [entry["summary"] for entry in payload["summary"]]
    return {
        key: sum(summary.get(key) or 0 for summary in summaries)
        for key in ("sumIncome", "sumExpense")
    }
