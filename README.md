# TestCraft

A production-style test automation framework built with **Playwright + Python**, combining UI testing, API testing, data-driven test design, AI-assisted failure analysis, and a fully automated CI/CD pipeline.

[![TestCraft Suite](https://github.com/rehman935/testcraft/actions/workflows/tests.yml/badge.svg)](https://github.com/rehman935/testcraft/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.11-blue)
![Playwright](https://img.shields.io/badge/playwright-latest-45ba4b)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## Overview

TestCraft is an end-to-end automation framework demonstrating how a modern QA team structures tests for **maintainability, speed, and debuggability** — not just "tests that pass locally." It targets two public practice sites:

- **[SauceDemo](https://www.saucedemo.com)** — UI test target (login flows, multiple simulated user behaviors)
- **[Automation Exercise](https://automationexercise.com)** — REST API target, and the source for hybrid API+UI tests

## Key Features

| Feature | Description |
|---|---|
| 🧩 **Page Object Model** | Locators and page actions isolated from test logic via a shared `BasePage` |
| 🔀 **Data-driven testing** | Tests parametrized from external JSON fixtures, not hardcoded values |
| 🔗 **Hybrid API + UI testing** | Fetches live data via REST, then verifies it renders correctly in the UI — no stale hardcoded expectations |
| 🤖 **AI-assisted failure analysis** | On any failure, Claude generates a plain-English root-cause hypothesis, attached directly to the report |
| 📊 **Rich reporting** | Allure dashboards (screenshots + AI analysis per failure) alongside a lightweight self-contained HTML report |
| 🎥 **Flake control** | Playwright trace, video, and screenshot capture — `retain-on-failure`, zero overhead on passing runs |
| ⚙️ **CI/CD** | GitHub Actions — API and UI suites run in parallel jobs, with a dedicated job to publish the merged Allure report |
| 🔐 **Environment-based config** | `.env`-driven URLs and secrets — no hardcoded environments or credentials |

## Project Structure

```
testcraft/
├── .github/workflows/
│   └── tests.yml            # CI/CD pipeline (parallel jobs + report publishing)
├── pages/
│   ├── base_page.py          # Shared Playwright actions (click, fill, get_text...)
│   └── login_page.py         # SauceDemo login page object
├── tests/
│   ├── test_login.py         # Data-driven UI login tests
│   ├── test_api.py           # Pure API tests, no browser
│   └── test_hybrid.py        # API-driven data feeding a UI assertion
├── data/
│   └── users.json            # Test data — valid/invalid user sets
├── utils/
│   ├── api_client.py         # Thin requests wrapper for API tests
│   ├── data_loader.py        # JSON test data loader
│   └── ai_helper.py          # Claude-powered failure analysis
├── conftest.py                # Shared fixtures, hooks, config
├── pytest.ini                  # Test runner configuration
├── requirements.txt
├── .env                        # Local environment config (not committed)
└── .gitignore
```

## Prerequisites

- Python 3.9+ (3.11 recommended)
- [Node.js](https://nodejs.org) not required locally (only used inside CI for the Allure CLI)
- A free [Anthropic API key](https://console.anthropic.com) (optional — only needed for AI failure analysis)
- [Allure commandline](https://allurereport.org/docs/install/) for viewing local Allure reports:
  ```bash
  brew install allure       # macOS
  ```

## Setup

```bash
git clone https://github.com/rehman935/testcraft.git
cd testcraft

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
playwright install
```

Create a `.env` file in the project root:

```env
BASE_URL=https://www.saucedemo.com
API_BASE_URL=https://automationexercise.com/api
ANTHROPIC_API_KEY=your-api-key-here
```

> `ANTHROPIC_API_KEY` is optional. Without it, AI failure analysis is skipped gracefully — no tests will break.

## Running Tests

Run the full suite:
```bash
pytest tests/ -v
```

Run only UI or only API tests:
```bash
pytest tests/test_login.py tests/test_hybrid.py -v   # UI
pytest tests/test_api.py -v                             # API
```

Run by marker:
```bash
pytest -m smoke -v         # fast, critical-path tests
pytest -m regression -v    # full regression suite
```

Run in parallel across CPU cores:
```bash
pytest tests/ -v -n auto
```

## Test Data

Test users and expected outcomes live in `data/users.json`, covering SauceDemo's full set of simulated behaviors (`standard_user`, `locked_out_user`, `problem_user`, `performance_glitch_user`, `error_user`, `visual_user`). Add new cases there — no test code changes required.

## Reporting

**HTML report** (generated automatically every run):
```
reports/report.html
```

**Allure report** (richer — includes screenshots and AI failure analysis):
```bash
allure serve reports/allure-results
```

Every failing test's Allure entry includes:
- 📸 A screenshot at the moment of failure
- 🤖 An AI-generated hypothesis of the likely root cause

## Debugging Failures

On any failure, TestCraft automatically retains (in `test-results/`):
- `trace.zip` — full interactive timeline (DOM snapshots, network, console)
- A failure screenshot
- A video recording of the entire test

Open a trace:
```bash
playwright show-trace test-results/*/trace.zip
```

## CI/CD

Every push and pull request to `main` triggers `.github/workflows/tests.yml`:

1. **`api-tests`** and **`ui-tests`** run in parallel, on separate runners
2. **`publish-report`** waits for both, merges their results, and builds a full browsable Allure report
3. All artifacts (raw results, HTML report, final Allure site) are downloadable from the run's **Actions** page

Required repository secret:
| Name | Purpose |
|---|---|
| `ANTHROPIC_API_KEY` | Enables AI failure analysis in CI (optional — pipeline runs fine without it) |

## Architecture Notes

- **Fixture-driven design** — `conftest.py` composes browser context, page objects, and API clients as reusable, dependency-resolved fixtures rather than repeated setup code per test.
- **Fails-safe AI integration** — the AI helper never raises; a missing key or API error degrades to a plain message instead of breaking the run.
- **Screenshot/AI capture avoids fixture teardown ordering issues** by hooking into `pytest_runtest_makereport` directly (reading `item.funcargs`) rather than relying on fixture teardown, which is unreliable once dependent fixtures have already closed.

## Tech Stack

`Playwright` · `pytest` · `pytest-playwright` · `pytest-xdist` · `pytest-html` · `Allure` · `Anthropic Claude API` · `GitHub Actions`

## License

MIT