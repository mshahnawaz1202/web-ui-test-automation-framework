"""Tests of the centralized Excel and database data providers."""

from __future__ import annotations

import pytest

from blog.models import Post
from tests.data import DataProvider, DatabaseDataProvider, ExcelDataProvider
from tests.helpers import create_user

pytestmark = pytest.mark.data_provider


def test_excel_provider_lists_worksheets_and_all_datasets():
    provider = ExcelDataProvider()

    assert provider.sheet_names() == ["login", "registration", "search", "post"]

    login_rows = provider.login_data()
    assert len(login_rows) == 6
    assert login_rows[0]["case_id"] == "LOGIN-01"
    assert login_rows[0]["expected"] == "valid"
    assert any(row["username"] == "" for row in login_rows)
    assert {"case_id", "username", "password", "expected"} <= login_rows[0].keys()

    assert len(provider.registration_data()) == 5
    assert len(provider.search_data()) == 5
    assert len(provider.post_data()) == 3


def test_excel_provider_reports_missing_worksheet_columns_and_workbook(tmp_path):
    with pytest.raises(ValueError, match="Worksheet 'missing' not found"):
        ExcelDataProvider().get_dataset("missing")

    with pytest.raises(ValueError, match="missing columns: absent_column"):
        ExcelDataProvider().get_dataset(
            "login", required_columns=("absent_column",)
        )

    with pytest.raises(FileNotFoundError, match="Excel test-data workbook not found"):
        ExcelDataProvider(tmp_path / "missing.xlsx").sheet_names()


def test_data_provider_facade_selects_excel_source_and_validates_unknown_source():
    provider = DataProvider()

    assert provider.dataset("login", source="excel")[0]["case_id"] == "LOGIN-01"
    with pytest.raises(ValueError, match="Unsupported test-data source 'xml'"):
        DataProvider.validate_source("xml")
    with pytest.raises(ValueError, match="Database datasets are entity-based"):
        provider.dataset("login", source="database")


@pytest.mark.django_db
def test_database_provider_retrieves_user_and_profile():
    create_user("dbprovideruser", email="dbprovider@example.com", with_profile=True)

    provider = DatabaseDataProvider()
    summary = provider.user_summary("dbprovideruser")

    assert summary["username"] == "dbprovideruser"
    assert summary["email"] == "dbprovider@example.com"
    assert summary["profile_image"].endswith("default.png")
    assert provider.count_users() == 1
    assert provider.get_user("dbprovideruser").username == "dbprovideruser"
    assert provider.get_profile("dbprovideruser").user.username == "dbprovideruser"


@pytest.mark.django_db
def test_database_provider_filters_posts():
    author = create_user("dbproviderauthor")
    Post.objects.create(title="Alpha Post", content="alpha", author=author)
    Post.objects.create(title="Beta Post", content="special beta", author=author)

    provider = DatabaseDataProvider()

    assert len(provider.get_posts()) == 2
    assert len(provider.get_posts(author_username="dbproviderauthor")) == 2
    assert len(provider.get_posts(title_contains="Alpha")) == 1
    assert len(provider.get_posts(text_contains="special")) == 1
    assert provider.get_post_by_title("Beta Post").content == "special beta"
    assert provider.count_posts() == 2


def test_framework_configuration_defaults_and_validation():
    """Framework-level configuration: supported browsers and default data source."""
    from tests.config.browser_config import SUPPORTED_BROWSERS, browser_from_environment

    assert SUPPORTED_BROWSERS == ("chromium", "firefox", "webkit")
    assert browser_from_environment() in (None, *SUPPORTED_BROWSERS)

    assert DataProvider.validate_source("EXCEL") == "excel"
    assert DataProvider.validate_source("Database") == "database"
