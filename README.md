# cli-monarch

I use cli-monarch to query Monarch Money accounts, transactions, budgets, and cashflow from a Python client or command line. The package installs the `mm` command and the equivalent `monarch` alias; Python imports use `monarchmoney`.

## Install from source

Python 3.10 or later is required. From the repository root:

```bash
python3 -m pip install -e .
mm --help
monarch --help
```

Dependencies are listed in `pyproject.toml` and `requirements.txt`. Installation needs access to those packages unless they are already available locally. I do not assume the package has been published to PyPI.

## Use the CLI

```bash
mm login
mm accounts
mm balance
mm transactions list --limit 25
mm transactions search "groceries"
mm budgets show
mm budgets summary
```

`mm accounts --json`, `mm transactions list --json`, and `mm budgets show --json` return the underlying client response. Use `--help` on a command for its options.

The CLI uses encrypted session files in `~/.mm/`, with the encryption key stored beside the session. Logs and the optional balance cache also live under `~/.mm/`. These files can contain financial data; keep that directory private.

## Python client

```python
import asyncio
from monarchmoney import MonarchMoney

async def show_accounts():
    client = MonarchMoney(use_secure_storage=True)
    await client.login(use_saved_session=True)
    print(await client.get_accounts())

asyncio.run(show_accounts())
```

Run `mm login` first to save a session. The client also provides `interactive_login()` for interactive authentication, including MFA. The root `main.py` is a legacy export example: running it explicitly logs in and writes JSON files in the current directory.

## MCP

The local stdio server exposes account, transaction, budget, cashflow, spending summary, and net worth tools. See [MCP setup](MCP_README.md) for configuration and testing.

HTTP/SSE transport is unsupported. The old HTTP entry points exit with a setup message, and there is no HTTP service to install.

## Current limits

- Monarch access requires an account, authentication, and a network connection. This is an unofficial client and depends on Monarch's API behavior.
- `budgets show` and the MCP budget tool display current-month category rows from `budgetData.monthlyAmountsByCategory`. Category names come from `categoryGroups`, with IDs used when names are missing. Remaining amounts come from the API, including any rollovers. Group-level and flexible-expense totals are available in the raw JSON but are not expanded into display rows.
- `budgets summary` uses the current month's cashflow aggregate list.
- `insights` and `chat` are experimental integrations with an unbundled `llm_providers` module. They are unavailable in a standalone install and exit before loading financial data when that module is absent. No automatic search of a private library directory is performed. With a provider installed, these commands send financial context to the selected provider.
- A successful help command or tool listing does not verify authentication or live Monarch access.

## Build and test

With the build and test tools already installed:

```bash
make builddist
python3 -m pytest tests/ -q
bash test_mcp.sh
```

`make builddist` invokes the setuptools checks, source distribution, and wheel build. The MCP test performs initialization, tool discovery, and fixture-backed tool calls over stdio without logging in to Monarch. Tests use sanitized fixtures and mocked responses.

## License and upstream code

MIT; see [LICENSE](LICENSE). The Python client in `monarchmoney/` and its API fixtures derive from [hammem/monarchmoney](https://github.com/hammem/monarchmoney). I retain the upstream MIT copyright and permission notice. This repository adds the CLI and MCP integration.
