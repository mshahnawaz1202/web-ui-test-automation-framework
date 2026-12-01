# Building a Web UI Test Automation Framework

A university Software Testing Phase 2 project: a Django blog application exercised by a
Playwright (Python) browser-automation framework with Page Object Model, BDD/Gherkin,
Excel and database test data, Allure reporting, and GitHub Actions CI. Browser
automation supports Chromium, Firefox and WebKit (cross-browser).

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
Chromium, Firefox and WebKit, runs Django checks/migrations, and prepares
`allure-results/` and `reports/`. Then run:

```powershell
python -m pytest                     # all 58 Chromium tests at once
python -m pytest -m ui               # UI tests only
allure generate allure-results -o allure-report --clean
```

See [§4](#4-prerequisites-and-installation) for manual setup and
[§6](#6-running-tests) for all execution options.

## 1. Project overview and objectives

The application is a small Django blog (users, registration, login, profile, posts, search).
The framework demonstrates: web UI automation across Chromium/Firefox/WebKit, modular and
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

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope Process Bypass
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-test.txt
python manage.py migrate
python manage.py check
```

Browser binaries are downloaded separately (no browser binaries are stored in Git):

```powershell
python -m playwright install chromium
python -m playwright install firefox
python -m playwright install webkit
# Linux CI: python -m playwright install --with-deps <browser>
```

### Automated environment setup script

Two tracked setup scripts at the repository root do all of the above in one step:
create/reuse `.venv`, install application + test dependencies, install Chromium,
Firefox and WebKit, run Django checks/migrations, and prepare `allure-results/`
and `reports/`. They do **not** create `screenshots/`.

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
| `TEST_BROWSER` | `chromium`, `firefox` or `webkit` when no `--browser` flag | `chromium` |
| `TEST_HEADED` | `1`/`true` = headed, `0`/`false` = headless | headed locally, headless in CI |
| `TEST_DATA_SOURCE` | `excel` or `database` dataset selection | `excel` |

## 6. Running tests

Chromium is the default browser. Local runs open a **visible Chromium window**;
CI runs headless. Actions run at normal speed. Add `--slowmo 100` (or `250`) to
slow Playwright actions down for a demonstration.

Run only **one** pytest command at a time. Each run opens its own Chromium
window, so two overlapping runs produce two windows and slower execution.

To force headless mode locally:

```powershell
$env:TEST_HEADED = "0"
python -m pytest --browser chromium
```

### Run each suite separately

| Suite | Command | Tests |
|---|---|---:|
| UI (Playwright) | `python -m pytest -m ui --browser chromium --headed` | 17 |
| BDD (Gherkin) | `python -m pytest -m browser_bdd --browser chromium --headed` | 20 |
| Unit/integration and data providers | `python -m pytest -m "not ui and not bdd"` | 21 |

```powershell
# UI tests only (browser opens)
python -m pytest -m ui --browser chromium --headed

# Browser BDD/Gherkin tests only (browser opens)
python -m pytest -m browser_bdd --browser chromium --headed

# Unit, integration and Excel/database provider tests only (no browser)
python -m pytest -m "not ui and not bdd"
```

### Run all suites at once

```powershell
python -m pytest --browser chromium --headed
```

This opens the browser and executes all **58 tests** (17 UI + 20 BDD +
21 unit/data). Plain `python -m pytest` runs the same suite because Chromium is
the default and local runs are headed.

### Change the browser speed (slow motion)

Use Playwright's `--slowmo` option to add a delay after each browser action
(click, fill, navigation). It does not modify the tests or add `time.sleep()`.

```powershell
# UI tests, 300 ms per browser action
python -m pytest -m ui --browser chromium --headed --slowmo 300

# BDD tests
python -m pytest -m browser_bdd --browser chromium --headed --slowmo 300

# All 58 tests
python -m pytest --browser chromium --headed --slowmo 300
```

| `--slowmo` value | Effect |
|---:|---|
| `0` | Normal speed (default) |
| `100` | Slightly slower |
| `250` | Clearly visible |
| `500` | Slow demonstration |
| `1000` | Very slow |

Only browser tests are affected; the 21 unit/data tests never launch a browser.
Slow motion increases total execution time, so the measured times below use the
default speed (`--slowmo 0`). To make slow motion permanent for local runs, add
`--slowmo=250` to `addopts` in `pytest.ini`, but do not use it for CI.

### Other useful selections

```powershell
python -m pytest -m data_provider                 # Excel/DB provider tests
python -m pytest -m ui --browser firefox          # Firefox
python -m pytest --browser webkit                 # WebKit
python -m pytest -k login                         # by keyword
python -m pytest --collect-only                   # list tests
python -m pytest --browser chromium --browser firefox --browser webkit  # all three
```

Markers can be combined, e.g. `python -m pytest -m "ui or browser_bdd"`.
Pytest-django creates and destroys a separate test database; `db.sqlite3` is unaffected.

### Measured execution time (Chromium)

| Metric | Current suite |
|---|---:|
| Logical test definitions | 51 |
| Tests executed | 58 |
| Passed | 58 |
| Failed / skipped | 0 / 0 |
| Complete suite (headless) | 27–30 s (latest 30.09 s) |
| UI suite (headed, default local) | 27.49 s (17 tests) |

The unit/integration and data-provider subset starts no browser, so its runtime is only
Django setup plus fast assertions. The remaining time is real browser automation plus the
Django live server; cross-browser CI time is reported separately by each matrix job.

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

```powershell
# Generate result files (pytest already does this on every run)
python -m pytest

# Serve a fresh report directly from the result files (opens a local web server)
allure serve allure-results --host 127.0.0.1 --port 64222

# Or build a static HTML report once, then open/serve it
allure generate allure-results -o allure-report --clean
allure open allure-report --host 127.0.0.1 --port 64222

# Self-contained single HTML file: double-click allure-single/index.html (no server)
allure generate allure-results -o allure-single --clean --single-file
```

The committed `allure-report.html` is regenerated from the latest Chromium run
(58 tests). Regenerate it from `allure-results/` with the Allure CLI whenever
new results are produced:

Testing evidence screenshots are stored in `screenshots/`:

1. **Run the suite** — full pytest terminal output, 58 tests passed:
   ![Pytest terminal output](screenshots/terminal-output.png)
2. **Confirm CI** — GitHub Actions run with Django checks, Chromium, Firefox and WebKit all green:
   ![GitHub Actions](screenshots/github-actions.png)
3. **Open the report** — Allure overview showing 58 test cases and 100% success:
   ![Allure overview](screenshots/allure-report.png)
4. **Inspect suites** — suite-level results (tests, tests.ui, tests.bdd, tests.bdd.browser):
   ![Allure suites](screenshots/allure-suites.png)
5. **Inspect BDD behaviors** — Gherkin/BDD scenario results:
   ![Allure behaviors](screenshots/allure-behaviors.png)

Failure screenshots from UI tests are also written to this folder by `conftest.py`
when a test fails. Only PNG evidence images are stored here.

`allure serve` and `allure open` keep a local web server running; open
`http://127.0.0.1:64222/` in your browser and press `Ctrl+C` in PowerShell to
stop it. The Allure CLI (2.35.1) requires Java 17+ and is installed separately
from the Python dependencies. In this environment a portable JRE + Allure CLI
were installed under `%TEMP%\opencode\allure-tools`; set `JAVA_HOME` to the JRE
folder and prepend `allure-2.35.1\bin` to `PATH` before running the commands.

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
checks/migrations and the full suite in a Chromium/Firefox/WebKit matrix, then upload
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
