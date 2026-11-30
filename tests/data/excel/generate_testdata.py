"""Regenerate the sample Excel test-data workbook.

Usage (from the repository root)::

    .venv\\Scripts\\python.exe tests/data/excel/generate_testdata.py

The generated workbook is committed so tests need no setup beyond installing
``openpyxl``.  Run this script only when the sample datasets need to change.
"""

from pathlib import Path

from openpyxl import Workbook

OUTPUT = Path(__file__).resolve().parent / "testdata.xlsx"

SHEETS: dict[str, tuple[tuple[str, ...], list[tuple[object, ...]]]] = {
    "login": (
        ("case_id", "username", "password", "expected", "description"),
        [
            ("LOGIN-01", "exceluser", "StrongPass!2345", "valid", "Valid credentials"),
            ("LOGIN-02", "exceluser", "WrongPassword!2345", "invalid", "Invalid password"),
            ("LOGIN-03", "unknown-user", "StrongPass!2345", "invalid", "Unknown username"),
            ("LOGIN-04", "", "StrongPass!2345", "invalid", "Empty username"),
            ("LOGIN-05", "exceluser", "", "invalid", "Empty password"),
            ("LOGIN-06", "", "", "invalid", "Empty credentials"),
        ],
    ),
    "registration": (
        ("case_id", "username", "email", "password1", "password2", "expected", "description"),
        [
            ("REG-01", "excelreguser", "excelreg@example.com", "StrongPass!2345", "StrongPass!2345", "valid", "Valid registration"),
            ("REG-02", "excelreguser", "other@example.com", "StrongPass!2345", "StrongPass!2345", "duplicate", "Duplicate username"),
            ("REG-03", "excelregnew", "excelregnew@example.com", "StrongPass!2345", "DifferentPass!2345", "invalid", "Password mismatch"),
            ("REG-04", "excelregnew", "bad-email", "StrongPass!2345", "StrongPass!2345", "invalid", "Invalid email"),
            ("REG-05", "", "empty@example.com", "StrongPass!2345", "StrongPass!2345", "invalid", "Missing username"),
        ],
    ),
    "search": (
        ("case_id", "term", "expected", "description"),
        [
            ("SEARCH-01", "Automation", "results", "Matching title"),
            ("SEARCH-02", "special", "results", "Matching content"),
            ("SEARCH-03", "no-such-post", "no_results", "No matches"),
            ("SEARCH-04", "", "all", "Empty search"),
            ("SEARCH-05", "x" * 101, "invalid", "Overlong input"),
        ],
    ),
    "post": (
        ("case_id", "title", "content", "expected", "description"),
        [
            ("POST-01", "Excel Post", "Created from Excel data", "valid", "Valid post"),
            ("POST-02", "", "Missing title", "invalid", "Missing title"),
            ("POST-03", "Valid title", "", "invalid", "Missing content"),
        ],
    ),
}


def main() -> None:
    workbook = Workbook()
    workbook.remove(workbook.active)
    for sheet_name, (headers, rows) in SHEETS.items():
        worksheet = workbook.create_sheet(sheet_name)
        worksheet.append(headers)
        for row in rows:
            worksheet.append(list(row))
    workbook.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
