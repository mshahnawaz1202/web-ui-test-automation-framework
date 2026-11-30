"""Registration page object."""

from __future__ import annotations

from playwright.sync_api import Locator

from .base_page import BasePage


class RegistrationPage(BasePage):
    path = "/register/"

    @property
    def username(self) -> Locator:
        return self.page.locator("#id_username")

    @property
    def email(self) -> Locator:
        return self.page.locator("#id_email")

    @property
    def password1(self) -> Locator:
        return self.page.locator("#id_password1")

    @property
    def password2(self) -> Locator:
        return self.page.locator("#id_password2")

    @property
    def submit_button(self) -> Locator:
        return self.page.get_by_role("button", name="Sign Up", exact=True)

    @property
    def login_link(self) -> Locator:
        return self.page.get_by_role("link", name="Sign In", exact=True)

    @property
    def heading(self) -> Locator:
        return self.page.get_by_text("Join Today")

    @property
    def validation_errors(self) -> Locator:
        return self.page.locator(".invalid-feedback")

    def open(self, path: str | None = None):
        return super().open(path or self.path)

    def fill(
        self,
        username: str,
        email: str,
        password1: str,
        password2: str | None = None,
    ) -> None:
        """Fill the registration form without submitting it."""

        self.username.fill(username)
        self.email.fill(email)
        self.password1.fill(password1)
        self.password2.fill(password1 if password2 is None else password2)

    def submit(self) -> None:
        self.submit_button.click()

    def register(
        self,
        username: str,
        email: str,
        password1: str,
        password2: str | None = None,
    ) -> None:
        """Convenience flow used by UI and BDD scenarios."""

        self.open()
        self.fill(username, email, password1, password2)
        self.submit()
