"""Excel test-data provider built on openpyxl.

The workbook ``tests/data/excel/testdata.xlsx`` stores one dataset per worksheet.
Rows are returned as dictionaries keyed by the worksheet's header row, which
makes them directly usable with pytest parameterization and pytest-bdd fixtures.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from openpyxl import load_workbook

DEFAULT_WORKBOOK = Path(__file__).resolve().parent / "excel" / "testdata.xlsx"


class ExcelDataProvider:
    """Read datasets from an Excel workbook.

    Missing files, missing worksheets and empty required cells raise explicit
    errors so a data problem can never be mistaken for an application failure.
    """

    def __init__(self, workbook: Path | str | None = None) -> None:
        self.workbook_path = Path(workbook) if workbook else DEFAULT_WORKBOOK

    def sheet_names(self) -> list[str]:
        """Names of all worksheets in the workbook."""

        self._require_workbook()
        workbook = load_workbook(self.workbook_path, read_only=True, data_only=True)
        try:
            return list(workbook.sheetnames)
        finally:
            workbook.close()

    def get_dataset(
        self,
        sheet: str,
        required_columns: tuple[str, ...] = (),
    ) -> list[dict[str, Any]]:
        """Return all data rows of ``sheet`` as dictionaries.

        Blank rows are ignored.  Cells that are ``None`` become empty strings so
        scenarios can model "empty username" etc. explicitly.  When
        ``required_columns`` is given, a missing/blank value in any of those
        columns raises ``ValueError`` with the worksheet row number.
        """

        self._require_workbook()
        workbook = load_workbook(self.workbook_path, read_only=True, data_only=True)
        try:
            if sheet not in workbook.sheetnames:
                raise ValueError(
                    f"Worksheet '{sheet}' not found in {self.workbook_path.name}. "
                    f"Available worksheets: {', '.join(workbook.sheetnames)}"
                )
            worksheet = workbook[sheet]
            rows = worksheet.iter_rows(values_only=True)
            try:
                headers = next(rows)
            except StopIteration:
                raise ValueError(f"Worksheet '{sheet}' has no header row") from None

            header_names = [str(cell).strip() if cell is not None else "" for cell in headers]
            if not header_names or not any(header_names):
                raise ValueError(f"Worksheet '{sheet}' has an empty header row")
            missing_headers = [
                column for column in required_columns if column not in header_names
            ]
            if missing_headers:
                raise ValueError(
                    f"Worksheet '{sheet}' is missing columns: {', '.join(missing_headers)}"
                )

            dataset: list[dict[str, Any]] = []
            for row_number, values in enumerate(rows, start=2):
                if values is None or all(value is None for value in values):
                    continue
                record: dict[str, Any] = {}
                for index, header in enumerate(header_names):
                    if not header:
                        continue
                    value = values[index] if index < len(values) else None
                    record[header] = "" if value is None else value
                for column in required_columns:
                    if str(record.get(column, "")).strip() == "":
                        raise ValueError(
                            f"Worksheet '{sheet}' row {row_number} has no value "
                            f"for required column '{column}'"
                        )
                dataset.append(record)

            if not dataset:
                raise ValueError(f"Worksheet '{sheet}' contains no data rows")
            return dataset
        finally:
            workbook.close()

    # Dataset aliases used by UI and BDD tests.
    def login_data(self) -> list[dict[str, Any]]:
        # Empty username/password are valid negative scenarios, so only the
        # identifiers are required here.
        return self.get_dataset("login", ("case_id", "expected"))

    def registration_data(self) -> list[dict[str, Any]]:
        return self.get_dataset("registration", ("case_id", "expected"))

    def search_data(self) -> list[dict[str, Any]]:
        return self.get_dataset("search", ("case_id", "expected"))

    def post_data(self) -> list[dict[str, Any]]:
        return self.get_dataset("post", ("case_id", "expected"))

    def _require_workbook(self) -> None:
        if not self.workbook_path.is_file():
            raise FileNotFoundError(
                f"Excel test-data workbook not found: {self.workbook_path}"
            )
