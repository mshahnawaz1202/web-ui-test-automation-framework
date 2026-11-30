"""Fixtures shared by browser-based BDD steps."""

from __future__ import annotations

import os

import pytest

from tests.browser_support import rewrite_unreachable_cdn_assets  # noqa: F401
from tests.data import ExcelDataProvider
from tests.helpers import create_user
from tests.pages import BlogPage, HomePage, LoginPage, ProfilePage, RegistrationPage

os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")


def pytest_configure(config: pytest.Config) -> None:
    """Register the tags used by the browser feature files."""

    config.addinivalue_line("markers", "browser: Playwright-driven Gherkin scenario")
    for number in range(1, 14):
        config.addinivalue_line(
            "markers", f"BDD-B{number:02d}: browser Gherkin scenario BDD-B{number:02d}"
        )


@pytest.fixture
def browser_context() -> dict:
    """Mutable state shared between Given/When/Then steps of one scenario."""

    return {}


@pytest.fixture
def browser_user(db):
    """A user created through the ORM for browser login scenarios."""

    return create_user("browseruser")


@pytest.fixture
def home_page(page, live_server) -> HomePage:
    return HomePage(page, live_server.url)


@pytest.fixture
def login_page(page, live_server) -> LoginPage:
    return LoginPage(page, live_server.url)


@pytest.fixture
def login_page(page, live_server) -> LoginPage:
    return LoginPage(page, live_server.url)


@pytest.fixture
def registration_page(page, live_server) -> RegistrationPage:
    return RegistrationPage(page, live_server.url)


@pytest.fixture
def blog_page(page, live_server) -> BlogPage:
    return BlogPage(page, live_server.url)


@pytest.fixture
def profile_page(page, live_server) -> ProfilePage:
    return ProfilePage(page, live_server.url)


@pytest.fixture
def excel_login_row(request) -> dict:
    """The Excel row selected by a parametrized browser scenario.

    When the scenario is not parametrized, the first workbook row is used so
    the fixture is still safe to request from step definitions.
    """

    callspec = getattr(request.node, "callspec", None)
    if callspec and "excel_login_row" in callspec.params:
        return callspec.params["excel_login_row"]
    return ExcelDataProvider().login_data()[0]
