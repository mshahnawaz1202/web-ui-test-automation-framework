"""Logout confirmation page object."""

from __future__ import annotations

from playwright.sync_api import Locator

from .base_page import BasePage


class LogoutPage(BasePage):
    path = "/logout/"

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="You have been logged out !")

    @property
    def login_again_link(self) -> Locator:
        return self.page.get_by_role("link", name="Login Again", exact=True)

    def open(self, path: str | None = None):
        return super().open(path or self.path)
