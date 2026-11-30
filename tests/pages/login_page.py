"""Login page object."""

from __future__ import annotations

from playwright.sync_api import Locator

from .base_page import BasePage


class LoginPage(BasePage):
    path = "/login/"

    @property
    def username(self) -> Locator:
        return self.page.locator("#id_username")

    @property
    def password(self) -> Locator:
        return self.page.locator("#id_password")

    @property
    def submit_button(self) -> Locator:
        return self.page.get_by_role("button", name="Login", exact=True)

    @property
    def register_link(self) -> Locator:
        return self.page.get_by_role("link", name="Sign Up", exact=True)

    @property
    def legend(self) -> Locator:
        return self.page.get_by_text("Login Here")

    @property
    def error_message(self) -> Locator:
        return self.page.get_by_text("Please enter a correct username and password.")

    @property
    def form(self) -> Locator:
        return self.page.locator("form:has(#id_username)")

    def open(self, path: str | None = None):
        return super().open(path or self.path)

    def fill(self, username: str, password: str) -> None:
        """Fill the login form without submitting it."""

        self.username.fill(username)
        self.password.fill(password)

    def submit(self) -> None:
        self.submit_button.click()

    def submit_without_html_validation(self) -> None:
        """Post the form even when required fields are blank.

        Browsers block a normal click on a form with ``required`` inputs; using
        the DOM submit method lets the test exercise Django's server-side
        validation for the empty-username/empty-password datasets.
        """

        self.form.evaluate("(form) => form.submit()")

    def login(self, username: str, password: str, *, expect_success: bool = False) -> None:
        """Convenience flow used by UI and BDD scenarios.

        ``expect_success`` waits for the post-login redirect so callers that
        immediately navigate to an authenticated page (for example create-post)
        never race the session cookie being set.
        """

        self.open()
        self.fill(username, password)
        self.submit()
        if expect_success:
            self.page.wait_for_url(f"{self.base_url}/")
