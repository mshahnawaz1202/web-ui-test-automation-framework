# Testing Documentation — Phase 2

## 1. Objective and scope

Verify the Django blog through browser UI automation, Gherkin/BDD acceptance tests, and
isolated unit/integration tests. In scope: registration, login/logout, profile, post listing
and details, search, post creation, validation, Excel and database test data, Allure
reporting, and CI. Out of scope: unrelated application features.

## 2. Test layers

| Layer | Location | Marker | Driver |
|---|---|---|---|
| Unit/integration | `tests/test_*.py` | `unit`/`integration` | pytest-django |
| Data providers | `tests/test_data_providers.py` | `data_provider` | openpyxl / Django ORM |
| Conventional UI | `tests/ui/test_ui.py` | `ui` | Playwright + page objects |
| Client-level BDD | `tests/bdd/test_bdd.py` | `bdd`, `api_bdd` | Django test client |
| Browser BDD | `tests/bdd/browser/test_browser_bdd.py` | `bdd`, `browser_bdd` | Playwright + page objects |

## 3. Design decisions

- **POM:** locators and interactions are encapsulated in `tests/pages/`; assertions remain
  in tests. `BasePage` and the `Navbar` component remove duplication.
- **Two BDD modes:** the existing Django-client scenarios are preserved for fast
  request/template checks; new browser scenarios exercise the real UI, reusing page objects.
- **Data sources:** only Excel and the Django ORM. `DataProvider` is the single façade;
  there is no separate database architecture and no other data-source dependency.
- **Fixtures:** `tests/conftest.py` (data, users, browser env), `tests/browser_support.py`
  (external CDN blocking), `tests/ui/conftest.py` and `tests/bdd/browser/conftest.py` (page objects).
- **Reporting:** `conftest.py` only enriches reports; it never changes a test outcome.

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
`@browser` and marked `browser_bdd`; client scenarios carry `api_bdd`.

## 5. Excel integration

`tests/data/excel/testdata.xlsx` has four worksheets: `login` (valid, wrong password,
unknown user, empty username, empty password, empty credentials), `registration` (valid,
duplicate, mismatch, bad email, missing username), `search` (match, no result, empty,
overlong) and `post` (valid, missing title, missing content). `ExcelDataProvider` returns
lists of dictionaries; pytest parameterization and an Excel-driven BDD scenario consume
them at runtime. Empty required cells are valid negative cases; only identifiers are
validated as required. Regenerate with `python tests/data/excel/generate_testdata.py`.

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
python -m pytest
python -m pytest -m ui
python -m pytest -m browser_bdd
python -m pytest -m api_bdd
python -m pytest -m data_provider
python -m pytest -m ui --headed --browser firefox
python -m pytest --browser webkit
python -m pytest tests/test_signals.py::test_py_006_saving_existing_user_does_not_create_second_profile
```

## 9. GitHub Actions

`.github/workflows/ci.yml`: push to `main`/`testcases`/`pytest`/`phase2-implementation`,
PR opened/synchronized/reopened to those branches, and manual dispatch. The Django-checks
job runs `check` and `migrate`; the test job installs app + test dependencies and the
selected Playwright browser with system dependencies, runs the full suite, and uploads
Allure results and diagnostics via `actions/upload-artifact@v4`. A push to the target
branch after a merge runs the tests against the merged state. Least-privilege
`contents: read`; `DJANGO_SECRET_KEY` comes from repository secrets.

## 10. Known limitations

- Firefox/WebKit verification depends on the local/remote availability of those browser
  binaries; see the final delivery notes for the verified status.
- The Allure CLI is not a Python dependency; HTML rendering requires a separate install.
- GitHub Actions results are only verified remotely when a run has actually completed.
