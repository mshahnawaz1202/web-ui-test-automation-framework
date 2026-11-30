"""Profile page object."""

from __future__ import annotations

from playwright.sync_api import Locator

from .base_page import BasePage


class ProfilePage(BasePage):
    path = "/profile/"

    @property
    def heading(self) -> Locator:
        return self.page.locator("h2.account-heading")

    @property
    def email(self) -> Locator:
        return self.page.locator("p.text-secondary")

    @property
    def image(self) -> Locator:
        return self.page.locator("img.account-img")

    def open(self, path: str | None = None):
        return super().open(path or self.path)
