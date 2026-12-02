"""
Tests for the Monarch Money CLI tool.

Tests cover core functionality including commands, LLM integration, and error handling.
"""

import pytest
from click.testing import CliRunner
from cli.main import cli


class TestCLIBasics:
    """Test basic CLI functionality."""

    def setup_method(self):
        """Set up test runner."""
        self.runner = CliRunner()

    def test_cli_help(self):
        """Test that CLI help displays correctly."""
        result = self.runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "Monarch Money CLI" in result.output
        assert "accounts" in result.output
        assert "transactions" in result.output
        assert "budgets" in result.output
        assert "insights" in result.output
        assert "chat" in result.output

    def test_cli_version(self):
        """Test version flag."""
        result = self.runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output

    def test_verbose_flag(self):
        """Test verbose flag is recognized."""
        result = self.runner.invoke(cli, ["--verbose", "--help"])
        assert result.exit_code == 0
        # Verbose mode should be enabled but still show help
        assert "Monarch Money CLI" in result.output


class TestAccountsCommand:
    """Test accounts command."""

    def setup_method(self):
        """Set up test runner."""
        self.runner = CliRunner()

    def test_accounts_help(self):
        """Test accounts help displays."""
        result = self.runner.invoke(cli, ["accounts", "--help"])
        assert result.exit_code == 0
        assert "List all accounts" in result.output


class TestTransactionsCommand:
    """Test transactions command group."""

    def setup_method(self):
        """Set up test runner."""
        self.runner = CliRunner()

    def test_transactions_help(self):
        """Test transactions help displays."""
        result = self.runner.invoke(cli, ["transactions", "--help"])
        assert result.exit_code == 0
        assert "Manage and view transactions" in result.output

    def test_transactions_list_help(self):
        """Test transactions list help."""
        result = self.runner.invoke(cli, ["transactions", "list", "--help"])
        assert result.exit_code == 0
        assert "List recent transactions" in result.output
        assert "--start" in result.output
        assert "--end" in result.output
        assert "--limit" in result.output

    def test_transactions_search_help(self):
        """Test transactions search help."""
        result = self.runner.invoke(cli, ["transactions", "search", "--help"])
        assert result.exit_code == 0
        assert "Search transactions" in result.output


class TestBudgetsCommand:
    """Test budgets command group."""

    def setup_method(self):
        """Set up test runner."""
        self.runner = CliRunner()

    def test_budgets_help(self):
        """Test budgets help displays."""
        result = self.runner.invoke(cli, ["budgets", "--help"])
        assert result.exit_code == 0
        assert "Manage budgets" in result.output

    def test_budgets_show_help(self):
        """Test budgets show help."""
        result = self.runner.invoke(cli, ["budgets", "show", "--help"])
        assert result.exit_code == 0
        assert "Show current budget status" in result.output

    def test_budgets_summary_help(self):
        """Test budgets summary help."""
        result = self.runner.invoke(cli, ["budgets", "summary", "--help"])
        assert result.exit_code == 0
        assert "overall budget summary" in result.output


class TestInsightsCommand:
    """Test insights command group (LLM-powered)."""

    def setup_method(self):
        """Set up test runner."""
        self.runner = CliRunner()

    def test_insights_help(self):
        """Test insights help displays."""
        result = self.runner.invoke(cli, ["insights", "--help"])
        assert result.exit_code == 0
        assert "LLM-powered financial insights" in result.output

    def test_insights_ask_help(self):
        """Test insights ask help."""
        result = self.runner.invoke(cli, ["insights", "ask", "--help"])
        assert result.exit_code == 0
        assert "natural language question" in result.output
        assert "--provider" in result.output
        assert "--model" in result.output

    def test_insights_analyze_help(self):
        """Test insights analyze help."""
        result = self.runner.invoke(cli, ["insights", "analyze", "--help"])
        assert result.exit_code == 0
        assert "comprehensive spending analysis" in result.output


class TestChatCommand:
    """Test chat command (interactive LLM chat)."""

    def setup_method(self):
        """Set up test runner."""
        self.runner = CliRunner()

    def test_chat_help(self):
        """Test chat help displays."""
        result = self.runner.invoke(cli, ["chat", "--help"])
        assert result.exit_code == 0
        assert "interactive chat session" in result.output
        assert "--provider" in result.output
        assert "--model" in result.output


class TestLoginCommand:
    """Test login command."""

    def setup_method(self):
        """Set up test runner."""
        self.runner = CliRunner()

    def test_login_help(self):
        """Test login help displays."""
        result = self.runner.invoke(cli, ["login", "--help"])
        assert result.exit_code == 0
        assert "Interactive login" in result.output


@pytest.fixture
def fixture_client(monkeypatch):
    """Use API fixtures without logging in or creating session files."""
    from datetime import date
    import json
    from pathlib import Path
    from unittest.mock import AsyncMock, Mock
    from monarchmoney import responses

    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls(2024, 12, 15)

    fixture_dir = Path(__file__).parent
    client = Mock()
    client.login = AsyncMock()
    for method in ("get_budgets", "get_cashflow_summary"):
        payload = json.loads((fixture_dir / f"{method}.json").read_text())
        setattr(client, method, AsyncMock(return_value=payload))
    monkeypatch.setattr(responses, "date", FixedDate)
    monkeypatch.setattr(
        "monarchmoney.monarchmoney.MonarchMoney", Mock(return_value=client)
    )
    return client


def test_budget_display_uses_current_month_fixture(fixture_client):
    result = CliRunner().invoke(cli, ["budgets", "show"])
    assert result.exit_code == 0, result.output
    for amount in ("$100.00", "$200.00", "$-100.00", "$110.00"):
        assert amount in result.output
    assert "Over Budget!" in result.output
    fixture_client.get_budgets.assert_awaited_once()


def test_budget_json_keeps_raw_response(fixture_client):
    result = CliRunner().invoke(cli, ["budgets", "show", "--json"])
    assert result.exit_code == 0, result.output
    assert '"monthlyAmountsByCategory"' in result.output
    assert '"plannedCashFlowAmount"' in result.output


def test_cashflow_summary_uses_aggregate_list(fixture_client):
    result = CliRunner().invoke(cli, ["budgets", "summary"])
    assert result.exit_code == 0, result.output
    for value in ("$50,000.00", "$10,000.10", "$39,999.90", "80.0%"):
        assert value in result.output


def test_financial_context_uses_budget_and_cashflow_fixtures(fixture_client):
    from cli.commands.insights import _build_financial_context

    context = _build_financial_context(
        {},
        {},
        fixture_client.get_budgets.return_value,
        fixture_client.get_cashflow_summary.return_value,
    )
    assert "Budgeted $100.00, Spent $200.00" in context
    assert "Income: $50,000.00" in context
    assert "Expenses: $10,000.10" in context


@pytest.mark.parametrize(
    "command", [["insights", "ask", "test"], ["insights", "analyze"], ["chat"]]
)
def test_missing_provider_fails_before_loading_financial_data(monkeypatch, command):
    import importlib
    from unittest.mock import Mock

    for module in ("cli.commands.insights", "cli.commands.chat"):
        monkeypatch.setattr(importlib.import_module(module), "get_provider", None)
    constructor = Mock(side_effect=AssertionError("Must not load financial data"))
    monkeypatch.setattr("monarchmoney.monarchmoney.MonarchMoney", constructor)
    result = CliRunner().invoke(cli, command)
    assert result.exit_code != 0
    assert "standalone install" in result.output
    constructor.assert_not_called()
