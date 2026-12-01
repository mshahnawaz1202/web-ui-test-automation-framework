# Testing Documentation — Phase 2

## 1. Objective and scope

Verify the Django blog through browser UI automation, Gherkin/BDD acceptance tests, and
isolated unit/integration tests. In scope: registration, login/logout, profile, post listing
and details, search, post creation, validation, Excel and database test data, Allure
reporting, and CI. Out of scope: unrelated application features.

## 2. Test layers and counts

| Layer | Location | Marker | Driver |
|---|---|---|---|
| Unit/integration | `tests/test_*.py` | `unit`/`integration` | pytest-django |
| Data providers | `tests/test_data_providers.py` | `data_provider` | openpyxl / Django ORM |
| Conventional UI | `tests/ui/test_ui.py` | `ui` | Playwright + page objects |
| Browser BDD | `tests/bdd/browser/test_browser_bdd.py` | `bdd`, `browser_bdd` | Playwright + page objects |

| Category | Logical definitions | Executed on Chromium |
|---|---:|---:|
| Unit and integration | 15 | 15 |
| Data providers | 6 | 6 |
| Conventional Playwright UI | 17 | 17 |
| Browser BDD / Gherkin | 13 | 20 (three Scenario Outlines expand) |
| **Total** | **51** | **58** |

The Chromium run executes **58 tests, and all 58 are executed and pass**.
`Scenario Outline` examples are reported separately: BDD-B02 (2 login rows), BDD-B04
(6 Excel login rows) and BDD-B07 (2 email rows) turn the 13 BDD definitions into
20 executed instances. Browser-matrix execution (Chromium + Firefox + WebKit) is a
separate dimension and is not counted as extra logical cases.

## 3. Design decisions

- **POM:** locators and interactions are encapsulated in `tests/pages/`; assertions remain
  in tests. `BasePage` and the `Navbar` component remove duplication. UI tests and browser
  BDD steps reuse the same page objects.
- **Consolidation:** scenarios that validated the same behaviour were merged into one test
  definition, and Excel rows are executed as data-driven sub-cases inside a single test.
  This removes redundant test executions without removing coverage.
- **Single BDD driver:** client-level BDD was removed because it duplicated the
  request/template assertions already covered by `tests/test_*_views.py` and the browser
  BDD suite. pytest-bdd, Gherkin feature files, Given/When/Then, Scenario Outlines and
  Playwright-driven steps remain in use.
- **Data sources:** only Excel and the Django ORM. `DataProvider` is the single façade;
  there is no separate database architecture and no other data-source dependency.
- **Fixtures:** `tests/conftest.py` (data, users, browser env), `tests/browser_support.py`
  (external CDN blocking), `tests/ui/conftest.py` and `tests/bdd/browser/conftest.py`
  (page objects).
- **Reporting:** `conftest.py` only enriches reports; it never changes a test outcome and
  never hides a failure.

## 4. Gherkin syntax and examples

```gherkin
@authentication @browser
Feature: Authentication through a real browser
  @BDD-B01
  Scenario: A registered user logs in through the browser
    Given a registered browser user "browseruser" exists
    When the user logs in through the login page with "browseruser" and "StrongPass!2345"
    Then the browser home page shows authenticated navigation

  @BDD-B02
  Scenario Outline: Login rejects incorrect credentials in the browser
    Given a registered browser user "browseruser" exists
    When the user logs in through the login page with "<username>" and "<password>"
    Then the browser login page shows an authentication error
    Examples:
      | username   | password           |
      | browseruser | WrongPassword!2345 |
      | unknown    | StrongPass!2345    |
```

`Scenario Outline` expands each `Examples` row into a separate test. Placeholder values are
bound to step parameters by `parsers.parse`/`parsers.re`. Browser scenarios are tagged
`@browser` and marked `browser_bdd`; they use Playwright and the shared page objects.

Browser feature files:

| Feature file | Scenarios |
|---|---|
| `browser_login.feature` | BDD-B01 valid login, BDD-B02 invalid-login outline, BDD-B03 empty credentials, BDD-B04 Excel-driven login |
| `browser_registration.feature` | BDD-B05 valid registration, BDD-B06 duplicate username, BDD-B07 email outline, BDD-B08 required username |
| `browser_search.feature` | BDD-B09 matching, BDD-B10 no results, BDD-B11 empty, BDD-B12 overlong |
| `browser_post.feature` | BDD-B13 authenticated post creation |

## 5. Excel integration

`tests/data/excel/testdata.xlsx` has four worksheets: `login` (valid, wrong password,
unknown user, empty username, empty password, empty credentials), `registration` (valid,
duplicate, mismatch, bad email, missing username), `search` (match, no result, empty,
overlong) and `post` (valid, missing title, missing content). `ExcelDataProvider` returns
lists of dictionaries. All rows are executed at runtime by
`test_ui_004_registration_from_excel_data`, `test_ui_005_login_from_excel_data`,
`test_ui_011_search_from_excel_data` and BDD-B04. Empty required cells are valid negative
cases; only identifiers are validated as required. Regenerate with
`python tests/data/excel/generate_testdata.py`.

## 6. Database integration

`DatabaseDataProvider` uses the Django ORM and the pytest-django test database. It provides
user/profile retrieval, post filtering by author/title/content, counts and summaries.
`DataProvider` lets tests pick a source without knowing the implementation:
`data_provider.dataset("login", source="excel")` and `db_data.get_post_by_title(...)`.

## 7. Reporting

Every run regenerates `allure-results/` plus `reports/pytest.log`. Allure records passed,
failed and skipped results; failed browser tests attach a full-page screenshot (with a
viewport fallback), URL, title, captured logs and browser information. `environment.properties`
records Python, OS, package versions, browser/mode, data sources and log path. Failure
attachments are wrapped in `try/except` so they never mask the original failure.

## 8. Execution commands

```powershell
python -m pytest --browser chromium --headed       # full suite, visible Chromium
python -m pytest -m ui --browser chromium --headed # UI tests only, visible browser
python -m pytest -m browser_bdd --browser chromium --headed  # BDD only, visible browser
python -m pytest -m "not ui and not bdd"           # unit/integration + data providers
python -m pytest -m data_provider                  # Excel + database provider tests
python -m pytest -m ui --headed --slowmo 250       # slower, more visible UI actions
python -m pytest --browser webkit                  # full suite on WebKit
$env:TEST_HEADED = "0"; python -m pytest --browser chromium  # force headless
```

Local runs are headed by default; CI runs headless because the `CI` environment
variable is set. Actions run at normal speed unless `--slowmo <ms>` is supplied.
`TEST_HEADED=0` forces headless locally. Run one pytest command at a time: each
run launches its own Chromium window.

## 9. GitHub Actions

`.github/workflows/ci.yml` runs on push to
`main`/`testcases`/`pytest`/`phase2-implementation`, PR opened/synchronized/reopened to
those branches, and manual dispatch. The Django-checks job runs `check` and `migrate`; the
test job installs app + test dependencies and the selected Playwright browser with system
dependencies, runs the full suite, and uploads Allure results and diagnostics via
`actions/upload-artifact@v4`. The matrix still covers Chromium, Firefox and WebKit. A push
to the target branch after a merge runs the tests against the merged state. Least-privilege
`contents: read`; `DJANGO_SECRET_KEY` comes from repository secrets.

## 10. Measured results

| Metric | Current suite (Chromium) |
|---|---:|
| Logical test definitions | 51 |
| Tests executed | 58 |
| Passed | 58 |
| Failed / skipped / errors | 0 / 0 / 0 |
| Complete suite (headless) | 27–30 s (latest 30.09 s) |
| UI suite (headed, default local) | 27.49 s (17 tests) |
| Unit/integration + data providers | 3.30 s (21 tests, no browser) |

The remaining time is real browser automation plus the Django live server. Fixed `sleep()`
calls are absent, external CDN requests are blocked, and the test-only settings module uses
a fast password hasher to avoid PBKDF2 overhead in user-creation/login flows. The browser
suite reuses one Chromium context/page per run (cookies and viewport are reset per test),
the live server binds to `127.0.0.1`, and page objects wait for `commit` rather than full
`load`, since Playwright locators already auto-wait.

All 58 tests were also executed one at a time in separate processes: UI 17/17, browser BDD
20/20 and unit/data 21/21 passed, confirming there is no execution-order dependency.

## 11. Known limitations

- Chromium is the locally verified browser in this optimization run. Firefox and WebKit
  remain configured and exercised by the unchanged CI matrix, but were not re-verified
  locally in this session.
- GitHub Actions results are only claimed when a remote run has actually completed; no
  remote run was triggered during this local optimization session.
- The Allure CLI is not a Python dependency; HTML rendering requires a separate install.
