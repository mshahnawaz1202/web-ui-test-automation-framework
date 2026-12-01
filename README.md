# Building a Web UI Test Automation Framework

A university Software Testing Phase 2 project: a Django blog application exercised by a
Playwright (Python) browser-automation framework with Page Object Model, BDD/Gherkin,
Excel and database test data, Allure reporting, and GitHub Actions CI. Browser
automation targets Chromium (Google Chrome's engine) only.

## Table of contents

- [Quick start](#quick-start)
- [1. Project overview and objectives](#1-project-overview-and-objectives)
- [2. Technologies](#2-technologies)
- [3. Folder structure](#3-folder-structure)
- [4. Prerequisites and installation](#4-prerequisites-and-installation)
- [5. Environment configuration](#5-environment-configuration)
- [6. Running tests](#6-running-tests)
- [7. Page Object Model](#7-page-object-model)
- [8. BDD, Gherkin and Playwright](#8-bdd-gherkin-and-playwright)
- [9. Test data management](#9-test-data-management)
- [10. Allure reporting](#10-allure-reporting)
- [11. Example scenarios](#11-example-scenarios)
- [12. How to add tests](#12-how-to-add-tests)
- [13. GitHub Actions, branches and pull requests](#13-github-actions-branches-and-pull-requests)
- [14. Troubleshooting](#14-troubleshooting)

## Quick start

The fastest way to set up the environment is the tracked setup script:

```bash
# Linux / macOS / Git Bash
bash ./setup_environment.sh
```

```powershell
# Windows
powershell -ExecutionPolicy Bypass -File .\setup_environment.ps1
```

It creates/reuses `.venv`, installs application and test dependencies, installs
Chromium, runs Django checks/migrations, and prepares `allure-results/` and `reports/`. Then run:

```powershell
python -m pytest                                     # all 58 tests (headless)
python -m pytest -m ui --browser chromium            # conventional UI tests only
allure generate allure-results -o allure-report --clean
```

See [§4](#4-prerequisites-and-installation) for manual setup and
[§6](#6-running-tests) for all execution options.

## 1. Project overview and objectives

The application is a small Django blog (users, registration, login, profile, posts, search).
The framework demonstrates: web UI automation on Chromium (Chrome), modular and
reusable test architecture, BDD with Gherkin, data-driven execution from Excel and the
Django ORM, failure diagnostics, and automated CI on push/pull request/merge.

## 2. Technologies

Python 3.12, Django 4.2, pytest 8, pytest-django, pytest-bdd, pytest-playwright,
Playwright 1.55, Allure-pytest, openpyxl, GitHub Actions.

## 3. Folder structure

```
.
├── blog/                      Django blog app (models, views, search, templates)
├── users/                     Django users app (models, signal, views, templates)
├── django_project/            Settings and URLs
├── tests/
│   ├── pages/                 Page Object Model (BasePage, LoginPage, ... / Navbar)
│   ├── config/browser_config.py   Central browser configuration
│   ├── data/                  Excel + database providers and sample workbook
│   ├── ui/test_ui.py          Playwright UI tests using page objects
│   ├── bdd/
│   │   └── browser/           Playwright-driven Gherkin scenarios (browser_bdd)
│   ├── test_*.py              Unit/integration and data-provider tests
│   ├── conftest.py            Shared fixtures, browser env config, markers
│   └── browser_support.py     Shared external-CDN blocking fixture
├── conftest.py                Allure metadata, logs, screenshots, summaries
├── pytest.ini                 Pytest configuration and markers
├── requirements*.txt          Application and test dependencies
└── .github/workflows/ci.yml   CI workflow
```

## 4. Prerequisites and installation

### Installation

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope Process Bypass
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-test.txt
python -m playwright install chromium
```

`python -m playwright install chromium` downloads the Chromium browser binary used by
the suite (no browser binaries are stored in Git). On Linux CI add `--with-deps` so the
required system libraries are installed too.

Then prepare the database and verify the Django configuration:

```powershell
python manage.py migrate
python manage.py check
```

### Automated environment setup script

Two tracked setup scripts at the repository root do all of the above in one step:
create/reuse `.venv`, install application + test dependencies, install Chromium,
run Django checks/migrations, and prepare `allure-results/` and `reports/`. They do
**not** create `screenshots/`.

```powershell
# Windows
powershell -ExecutionPolicy Bypass -File .\setup_environment.ps1
```

```bash
# Linux / macOS / Git Bash
bash ./setup_environment.sh
```

## 5. Environment configuration

| Variable | Purpose | Default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Django secret key (GitHub secret in CI) | development fallback |
| `DJANGO_DB_NAME` | SQLite database path | `db.sqlite3` |
| `TEST_BROWSER` | Engine for runs that omit `--browser` (Chromium is the supported target) | `chromium` |
| `TEST_HEADED` | `1`/`true` = headed, `0`/`false` = headless | headless |
| `TEST_DATA_SOURCE` | `excel` or `database` dataset selection | `excel` |

## 6. Running tests

Chromium (Google Chrome's engine) is the only target browser. Runs are **headless by
default** (fastest, least variable, and identical to CI); add `--headed` to watch the
browser. Actions run at normal speed; add `--slowmo 100` (or `250`) to slow them down.

Run only **one** pytest command at a time. Each run launches its own Chromium
instance, so two overlapping runs compete for CPU and run slower.

### Test execution commands

All commands below assume the virtual environment is active.

```powershell
# Run all tests (58: 37 browser + 21 non-browser)
python -m pytest

# Run all browser tests: UI + browser BDD (37)
python -m pytest -m "ui or browser_bdd" --browser chromium

# Run non-browser tests: unit, integration and data providers (21)
python -m pytest -m "not ui and not bdd"

# Run BDD tests (20)
python -m pytest -m browser_bdd --browser chromium

# Run conventional UI tests (17)
python -m pytest -m ui --browser chromium

# Run browser tests with slow motion (300 ms per action)
python -m pytest -m "ui or browser_bdd" --browser chromium --headed --slowmo 300

# Collect tests without executing them
python -m pytest --collect-only -q

# Display the 10 slowest tests
python -m pytest --durations=10
```

| Selection | Command | Tests |
|---|---|---:|
| All tests | `python -m pytest` | 58 |
| Browser tests (UI + browser BDD) | `python -m pytest -m "ui or browser_bdd"` | 37 |
| Non-browser tests | `python -m pytest -m "not ui and not bdd"` | 21 |
| BDD scenarios | `python -m pytest -m browser_bdd` | 20 |
| Conventional UI | `python -m pytest -m ui` | 17 |

`bdd` selects the same 20 scenarios as `browser_bdd`; `browser_bdd` is the explicit
browser-driven marker. The 21 non-browser tests never launch a browser. Markers can be
combined, for example `python -m pytest -m "ui or browser_bdd"`.

`--durations=10` already appears in `addopts` (`pytest.ini`), so every run prints the ten
slowest tests; passing the flag again is harmless.

Chromium is the only supported browser; install its binary with
`python -m playwright install chromium`. `TEST_BROWSER` (or `--browser`) can still select
another Playwright engine, but Firefox and WebKit are not part of the supported suite or
CI. Pytest-django creates and destroys a separate test database, so `db.sqlite3` is
unaffected.

### Watch the browser (headed)

Runs are headless by default. Add `--headed` (or set `TEST_HEADED=1`) to watch the
browser:

```powershell
python -m pytest -m ui --browser chromium --headed            # UI only, visible
python -m pytest -m browser_bdd --browser chromium --headed   # BDD only, visible
python -m pytest --browser chromium --headed                  # all 58, visible
```

Headed mode is slower (UI ~32 s vs ~17 s headless) and is intended for demos and
debugging, not for timing measurements.

### Change the browser speed (slow motion)

Use Playwright's `--slowmo` option (pytest-playwright 0.7.0) to add a delay after each
browser action (click, fill, navigation). It does not modify the tests or add
`time.sleep()`.

```powershell
# UI tests, 300 ms per browser action
python -m pytest -m ui --browser chromium --headed --slowmo 300

# Browser BDD tests
python -m pytest -m browser_bdd --browser chromium --headed --slowmo 300

# All browser tests
python -m pytest -m "ui or browser_bdd" --browser chromium --headed --slowmo 300
```

| `--slowmo` value | Effect |
|---:|---|
| `0` | Normal speed (default) |
| `100` | Slightly slower |
| `250` | Clearly visible |
| `300` | Slower demonstration |
| `500` | Slow demonstration |
| `1000` | Very slow |

Only browser tests are affected. Slow motion increases total execution time, so the
measured times below use the default speed (`--slowmo 0`). To make it permanent for local
runs, add `--slowmo=250` to `addopts` in `pytest.ini`, but do not use it for CI.

### Measured execution time (Chromium)

| Metric | Current suite |
|---|---:|
| Logical test definitions | 51 |
| Tests executed | 58 |
| Passed | 58 |
| Failed / skipped | 0 / 0 |
| Complete suite (headless) | 31–44 s (runs: 43.8, 33.3, 31.6, 32.0 s) |
| UI suite (headed, default local) | 27.49 s (17 tests) |

The unit/integration and data-provider subset starts no browser, so its runtime is only
Django setup plus fast assertions. The remaining time is real browser automation plus the
Django live server; CI time is reported by the Chromium job.

## 7. Page Object Model

`tests/pages/` contains `BasePage` (navigation, URL, response, shared alerts), `Navbar`
(shared component), and `HomePage`, `AboutPage`, `LoginPage`, `RegistrationPage`,
`BlogPage`, `ProfilePage`, `LogoutPage`. Locators live in page classes; tests keep the
assertions. Both `tests/ui/test_ui.py` and browser BDD steps import the same page objects.

```python
def test_login(login_page, home_page):
    login_page.login("user", "password")
    expect(home_page.nav.profile_link).to_be_visible()
```

## 8. BDD, Gherkin and Playwright

- Feature files: `tests/bdd/browser/features/*.feature` (browser-level, Playwright).
- `@scenario` in `test_browser_bdd.py` binds `Given`/`When`/`Then` steps to tests; steps
  use the shared page objects and Playwright `expect`.
- `Scenario Outline` + `Examples` tables drive multiple datasets (see BDD-B02 and
  BDD-B07). The Excel-driven browser scenario BDD-B04 runs every `login` worksheet row;
  `excel_login_row` supplies the row to its steps.
- Browser scenarios carry both `bdd` and `browser_bdd`. Client-level BDD was removed
  because its request/template assertions are already covered by
  `tests/test_*_views.py` and the browser BDD suite.

## 9. Test data management

Two sources are supported — Excel and the Django ORM database:

- `tests/data/excel_provider.py` reads `tests/data/excel/testdata.xlsx` with `openpyxl`.
  Worksheets: `login`, `registration`, `search`, `post`. Missing files/sheets/columns
  raise clear errors; blank cells become empty strings for negative scenarios.
- `tests/data/database_provider.py` centralizes ORM reads (`get_user`, `get_profile`,
  `get_posts`, `get_post_by_title`, `user_summary`). No second database layer.
- `tests/data/providers.py` (`DataProvider`, `get_data_provider`) is the facade used by
  fixtures `data_provider`, `excel_data`, `db_data`. Tests request data, not mechanics.
- Regenerate the sample workbook: `python tests/data/excel/generate_testdata.py`.
- Real usage: `test_ui_005_login_from_excel_data`, `test_ui_004_registration_from_excel_data`,
  `test_ui_011_search_from_excel_data`, `test_bdd_b04_browser_login_from_excel`, and
  `test_ui_012_database_provider_supports_ui_assertions`.

## 10. Allure reporting

`pytest.ini` writes `allure-results/` on every run. `conftest.py` writes
`environment.properties`, `categories.json`, and `reports/pytest.log`, and attaches
failure screenshots, page URL/title, captured logs/stdout/stderr and browser details.
Screenshot failures are swallowed so they cannot hide the real test failure.

### Allure reporting commands

The `allure` commands require the Allure command-line tool to be installed and available on
`PATH` (see the prerequisite note at the end of this section).

```powershell
# Generate test results (allure-pytest writes them during the run)
python -m pytest --alluredir=allure-results

# Build the HTML report (--clean clears the report output folder only)
allure generate allure-results -o allure-report --clean

# Open the HTML report (starts a local server and opens a browser)
allure open allure-report

# Alternatively, serve the report directly from the result files
allure serve allure-results
```

`pytest.ini` already sets `--alluredir=allure-results` and `--clean-alluredir` in
`addopts`, so a plain `python -m pytest` also writes fresh results and removes the
previous result files before the run; passing `--alluredir=allure-results` explicitly is
equivalent. `allure generate --clean` removes the previous `allure-report/` output but
does **not** delete `allure-results/`.

Optional single-file report (no server required):

```powershell
allure generate allure-results -o allure-single --clean --single-file
```

Testing evidence screenshots are stored in `screenshots/`:

1. **Run the suite** — full pytest terminal output, 58 tests passed:
   ![Pytest terminal output](screenshots/terminal-output.png)
2. **Confirm CI** — GitHub Actions run with Django checks and the Chromium test job green:
   ![GitHub Actions](screenshots/github-actions.png)
3. **Open the report** — Allure overview showing 58 test cases and 100% success:
   ![Allure overview](screenshots/allure-report.png)
4. **Inspect suites** — suite-level results (tests, tests.ui, tests.bdd, tests.bdd.browser):
   ![Allure suites](screenshots/allure-suites.png)
5. **Inspect BDD behaviors** — Gherkin/BDD scenario results:
   ![Allure behaviors](screenshots/allure-behaviors.png)

Failure screenshots from UI tests are also written to this folder by `conftest.py`
when a test fails. Only PNG evidence images are stored here.

`allure serve` and `allure open` keep a local web server running and print the URL
(by default `http://127.0.0.1:<port>/`); press `Ctrl+C` in PowerShell to stop it.
The Allure CLI (2.35.1) requires Java 17+ and is installed separately from the
Python dependencies. In this environment a portable JRE + Allure CLI were installed
under `%TEMP%\opencode\allure-tools`; set `JAVA_HOME` to the JRE folder and prepend
`allure-2.35.1\bin` to `PATH` before running the commands.

CI uploads
`allure-results/` and diagnostics as artifacts.

## 11. Example scenarios

Login: valid, wrong password, unknown user, empty username, empty password, empty
credentials. Search: matching title/content, different inputs, no results, empty,
overlong. Forms: valid/invalid registration, duplicate username, required fields,
valid/invalid post submission. All browser cases use page objects and assert both
positive and negative outcomes.

## 12. How to add tests

1. UI test: add a method to the relevant page object, then a test in `tests/ui/test_ui.py`
   using the page-object fixture and `playwright.sync_api.expect`.
2. BDD: add a `.feature` scenario, bind it with `@scenario`, and add reusable steps. Use
   `Scenario Outline` + `Examples` for multiple datasets; feed Excel via a parametrized
   scenario and `excel_login_row`-style fixtures.
3. Data: add a worksheet/column to `tests/data/excel/generate_testdata.py`, regenerate,
   and expose it through an `ExcelDataProvider` alias.

## 13. GitHub Actions, branches and pull requests

`.github/workflows/ci.yml` runs on pushes to `main`, `testcases`, `pytest` and
`phase2-implementation`; on opened/updated PRs to those branches (so a merge into the
target triggers a push run against the merged state); and manually. Jobs run Django
checks/migrations and the full suite on Chromium, then upload
Allure results and diagnostics. Permissions are `contents: read`; the secret key comes
from the `DJANGO_SECRET_KEY` repository secret.

Branch rules: keep `testcases` and `pytest` intact; never force-push or delete them.
Implement on a topic branch (e.g. `phase2-implementation`), push it, open a PR, review
the diff, then merge into the agreed integration branch `main`. Do not commit
`.venv/`, `__pycache__/`, browser binaries, `db.sqlite3`, `allure-results/` or logs.

Issue tracking: use GitHub Issues with labels `bug`, `enhancement`, `test`, `documentation`;
reference the issue number in the branch name and PR description. PRs should state the
scenarios changed, commands run, and results.

## 14. Troubleshooting

| Problem | Fix |
|---|---|
| Browser not installed | `python -m playwright install <browser>` |
| PowerShell blocks venv activation | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` |
| Unknown marker | Use markers declared in `pytest.ini`/conftest or register new ones |
| Excel workbook missing | `python tests/data/excel/generate_testdata.py` |
| Django async-unsafe error | `tests/ui/conftest.py` sets `DJANGO_ALLOW_ASYNC_UNSAFE` |
| CDN assets are slow/unreachable | Browser tests block external CDN requests via `tests/browser_support.py` |
| Allure CLI missing | Install it separately; result files are still generated |
