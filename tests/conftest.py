"""Shared fixtures and environment-driven browser configuration."""

from __future__ import annotations

import os

import pytest
from django.contrib.auth import get_user_model

from tests.config.browser_config import (
    browser_from_environment,
    headed_from_environment,
)
from tests.data import DataProvider, DatabaseDataProvider, get_data_provider

PASSWORD = "StrongPass!2345"


def pytest_configure(config: pytest.Config) -> None:
    """Apply browser engine and visibility defaults.

    Runs are headless by default (fastest, least variable, and identical to CI).
    Pass ``--headed`` or set ``TEST_HEADED=1`` to watch the browser.  ``CI`` never
    forces headed mode.

    pytest-playwright reads ``config.option.browser`` during test generation,
    so setting it here (before collection) makes environment configuration work
    exactly like ``--browser`` on the command line.
    """

    browser_names = config.option.browser or []
    if not browser_names:
        browser = browser_from_environment()
        if browser:
            config.option.browser = [browser]

    headed_setting = (os.environ.get("TEST_HEADED") or "").strip().lower()
    if not config.option.headed:
        if headed_setting in {"1", "true", "yes", "on"}:
            config.option.headed = True
        elif headed_setting in {"0", "false", "no", "off"}:
            config.option.headed = False
        elif headed_from_environment():
            config.option.headed = True

    config.addinivalue_line(
        "markers", "browser_bdd: Gherkin scenarios driven through a real browser"
    )
    config.addinivalue_line(
        "markers", "data_provider: tests of the centralized test-data providers"
    )


@pytest.fixture(scope="session")
def shared_page(browser):
    """One Chromium context/page for the whole run.

    A fresh context per test is the default pytest-playwright behaviour, but it
    is pure overhead here because every test already resets cookies, storage and
    viewport.  Reusing the page keeps tests isolated while avoiding 37 context
    and page creations.
    """

    context = browser.new_context()
    page = context.new_page()
    try:
        yield page
    finally:
        context.close()


DEFAULT_VIEWPORT = {"width": 1280, "height": 720}


@pytest.fixture
def page(shared_page):
    """Reset browser state so each test starts isolated, then reuse the page.

    Cookies are the only cross-test authentication state; Django keeps sessions
    in cookies, so clearing them is sufficient.  The viewport is reset only
    when a previous test changed it, avoiding a round trip on every test.
    """

    shared_page.context.clear_cookies()
    if shared_page.viewport_size != DEFAULT_VIEWPORT:
        shared_page.set_viewport_size(DEFAULT_VIEWPORT)
    yield shared_page


@pytest.fixture
def user(db):
    """A normal registered user used by isolated Pytest tests."""

    return get_user_model().objects.create_user(
        username="alice",
        email="alice@example.com",
        password=PASSWORD,
    )


@pytest.fixture
def other_user(db):
    """A second user, useful for cascade and ownership assertions."""

    return get_user_model().objects.create_user(
        username="bob",
        email="bob@example.com",
        password=PASSWORD,
    )


@pytest.fixture
def data_provider() -> DataProvider:
    """Centralized access to Excel and database test data."""

    return get_data_provider()


@pytest.fixture
def excel_data(data_provider: DataProvider):
    return data_provider.excel


@pytest.fixture
def db_data() -> DatabaseDataProvider:
    return DatabaseDataProvider()
