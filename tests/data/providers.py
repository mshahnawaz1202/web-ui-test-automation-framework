"""Central entry point for all supported test-data sources.

Only two sources are in scope: ``excel`` and ``database``.  Tests request a
dataset by name and source without needing to know how it is read.
"""

from __future__ import annotations

import os
from typing import Any

from .database_provider import DatabaseDataProvider
from .excel_provider import ExcelDataProvider

SUPPORTED_SOURCES = ("excel", "database")
DEFAULT_SOURCE = os.environ.get("TEST_DATA_SOURCE", "excel").strip().lower()


class DataProvider:
    """Facade over the Excel and database providers."""

    def __init__(self, excel_workbook: str | os.PathLike[str] | None = None) -> None:
        self.excel = ExcelDataProvider(excel_workbook)
        self.database = DatabaseDataProvider()

    def dataset(self, name: str, source: str | None = None) -> list[dict[str, Any]]:
        """Return an Excel dataset by worksheet name.

        ``source`` is accepted so callers can select the source uniformly; only
        Excel currently exposes named datasets (the database provider exposes
        entity-oriented methods such as ``get_user``).
        """

        selected = (source or DEFAULT_SOURCE).strip().lower()
        if selected == "excel":
            return self.excel.get_dataset(name)
        if selected == "database":
            raise ValueError(
                "Database datasets are entity-based; use "
                "DataProvider.database.<method>() instead."
            )
        raise ValueError(
            f"Unsupported test-data source '{selected}'. "
            f"Supported sources: {', '.join(SUPPORTED_SOURCES)}"
        )

    @staticmethod
    def validate_source(source: str) -> str:
        selected = source.strip().lower()
        if selected not in SUPPORTED_SOURCES:
            raise ValueError(
                f"Unsupported test-data source '{source}'. "
                f"Supported sources: {', '.join(SUPPORTED_SOURCES)}"
            )
        return selected


def get_data_provider(excel_workbook: str | os.PathLike[str] | None = None) -> DataProvider:
    """Factory used by fixtures in UI, BDD and unit tests."""

    return DataProvider(excel_workbook)
