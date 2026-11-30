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
    """Apply TEST_BROWSER / TEST_HEADED when no CLI flag was supplied.

    pytest-playwright reads ``config.option.browser`` during test generation,
    so setting it here (before collection) makes environment configuration work
    exactly like ``--browser`` on the command line.
    """

    browser_names = config.option.browser or []
    if not browser_names:
        browser = browser_from_environment()
        if browser:
            config.option.browser = [browser]

    if not config.option.headed and headed_from_environment():
        config.option.headed = True

    config.addinivalue_line(
        "markers", "browser_bdd: Gherkin scenarios driven through a real browser"
    )
    config.addinivalue_line(
        "markers", "api_bdd: Gherkin scenarios executed with the Django test client"
    )
    config.addinivalue_line(
        "markers", "data_provider: tests of the centralized test-data providers"
    )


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
