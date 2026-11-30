"""About page object."""

from __future__ import annotations

from playwright.sync_api import Locator

from .base_page import BasePage


class AboutPage(BasePage):
    path = "/about/"

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="About Page !")

    def open(self, path: str | None = None):
        return super().open(path or self.path)
