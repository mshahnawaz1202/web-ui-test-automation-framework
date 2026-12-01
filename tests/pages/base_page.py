"""Shared behaviour for every page object."""

from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import Page, Response

if TYPE_CHECKING:  # avoid an import cycle with ``tests.pages``
    from .components.navbar import Navbar


class BasePage:
    """Common navigation and diagnostics helpers for page objects.

    Locators stay in the concrete page classes; this base class only provides
    behaviour that is genuinely shared (opening a path, reading the page title,
    and access to the shared navigation component).
    """

    path: str = "/"

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    @property
    def url(self) -> str:
        """Full URL of the current browser page."""
        return self.page.url

    @property
    def title(self) -> str:
        return self.page.title()

    @property
    def body(self):
        """Locator for the document body (useful for text assertions)."""
        return self.page.locator("body")

    @property
    def alerts(self):
        return self.page.locator(".alert")

    @property
    def success_alert(self):
        return self.page.locator(".alert-success")

    @property
    def error_alert(self):
        return self.page.locator(".alert-danger")

    @property
    def nav(self) -> Navbar:
        from .components.navbar import Navbar

        return Navbar(self.page)

    def open(self, path: str | None = None) -> Response | None:
        """Navigate to ``path`` relative to the application's base URL."""

        target = self.base_url + (path if path is not None else self.path)
        # `commit` returns as soon as the response is committed.  Locators and
        # assertions auto-wait for the DOM they need, so waiting for load (which
        # also waits on blocked CDN assets) would add latency without value.
        return self.page.goto(target, wait_until="commit")

    def open_path(self, path: str) -> Response | None:
        """Navigate to an explicit path (alias kept for readability in tests)."""

        return self.open(path)

    def expect_url(self, path: str) -> None:
        """Assert-style helper that returns the expected full URL."""

        return self.base_url + path
