"""Centralized test-data access.

Tests obtain data through :mod:`tests.data.providers`, never by opening a file
or querying the ORM directly.
"""

from .database_provider import DatabaseDataProvider
from .excel_provider import ExcelDataProvider
from .providers import DataProvider, get_data_provider

__all__ = [
    "DataProvider",
    "DatabaseDataProvider",
    "ExcelDataProvider",
    "get_data_provider",
]
