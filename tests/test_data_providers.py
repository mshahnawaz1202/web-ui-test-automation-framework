"""Tests of the centralized Excel and database data providers."""

from __future__ import annotations

import pytest

from blog.models import Post
from tests.data import DataProvider, DatabaseDataProvider, ExcelDataProvider
from tests.helpers import create_user

pytestmark = pytest.mark.data_provider


# ---------------------------------------------------------------------------
# Excel provider
# ---------------------------------------------------------------------------


def test_excel_provider_lists_all_worksheets():
    sheets = ExcelDataProvider().sheet_names()

    assert sheets == ["login", "registration", "search", "post"]


def test_excel_provider_returns_login_dataset():
    rows = ExcelDataProvider().login_data()

    assert len(rows) == 6
    assert rows[0]["case_id"] == "LOGIN-01"
    assert rows[0]["expected"] == "valid"
    assert any(row["username"] == "" for row in rows)
    assert {"case_id", "username", "password", "expected"} <= rows[0].keys()


def test_excel_provider_returns_registration_and_search_datasets():
    provider = ExcelDataProvider()

    assert len(provider.registration_data()) == 5
    assert len(provider.search_data()) == 5
    assert len(provider.post_data()) == 3


def test_excel_provider_reports_missing_worksheet():
    with pytest.raises(ValueError, match="Worksheet 'missing' not found"):
        ExcelDataProvider().get_dataset("missing")


def test_excel_provider_validates_required_columns():
    with pytest.raises(ValueError, match="missing columns: absent_column"):
        ExcelDataProvider().get_dataset(
            "login", required_columns=("absent_column",)
        )


def test_excel_provider_reports_missing_workbook(tmp_path):
    with pytest.raises(FileNotFoundError, match="Excel test-data workbook not found"):
        ExcelDataProvider(tmp_path / "missing.xlsx").sheet_names()


def test_data_provider_facade_selects_excel_source():
    provider = DataProvider()

    assert provider.dataset("login", source="excel")[0]["case_id"] == "LOGIN-01"
    with pytest.raises(ValueError, match="Unsupported test-data source 'xml'"):
        DataProvider.validate_source("xml")


# ---------------------------------------------------------------------------
# Database provider
# ---------------------------------------------------------------------------


@pytest.mark.django_db
def test_database_provider_retrieves_user_and_profile():
    create_user("dbprovideruser", email="dbprovider@example.com", with_profile=True)

    summary = DatabaseDataProvider().user_summary("dbprovideruser")

    assert summary["username"] == "dbprovideruser"
    assert summary["email"] == "dbprovider@example.com"
    assert summary["profile_image"].endswith("default.png")
    assert DatabaseDataProvider().count_users() == 1


@pytest.mark.django_db
def test_database_provider_filters_posts():
    author = create_user("dbproviderauthor")
    Post.objects.create(title="Alpha Post", content="alpha", author=author)
    Post.objects.create(title="Beta Post", content="special beta", author=author)

    provider = DatabaseDataProvider()

    assert len(provider.get_posts()) == 2
    assert len(provider.get_posts(title_contains="Alpha")) == 1
    assert len(provider.get_posts(text_contains="special")) == 1
    assert provider.get_post_by_title("Beta Post").content == "special beta"
    assert provider.count_posts() == 2
