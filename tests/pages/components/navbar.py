"""Navigation bar component used by every application page."""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class Navbar:
    """Encapsulates the shared Bootstrap navbar and its authentication state."""

    def __init__(self, page: Page) -> None:
        self.page = page

    @property
    def root(self) -> Locator:
        return self.page.locator("nav.navbar")

    @property
    def brand(self) -> Locator:
        return self.page.get_by_role("link", name="Django Blog")

    @property
    def home_link(self) -> Locator:
        return self.page.get_by_role("link", name="Home")

    @property
    def about_link(self) -> Locator:
        return self.page.get_by_role("link", name="About", exact=True)

    @property
    def login_link(self) -> Locator:
        return self.page.get_by_role("link", name="Login", exact=True)

    @property
    def register_link(self) -> Locator:
        return self.page.get_by_role("link", name="Register", exact=True)

    @property
    def profile_link(self) -> Locator:
        return self.page.get_by_role("link", name="Profile", exact=True)

    @property
    def create_post_link(self) -> Locator:
        return self.page.get_by_role("link", name="Create Post", exact=True)

    @property
    def logout_link(self) -> Locator:
        return self.page.get_by_role("link", name="Logout", exact=True)

    @property
    def toggler(self) -> Locator:
        return self.page.locator("button.navbar-toggler")

    @property
    def menu(self) -> Locator:
        return self.page.locator("#navbarText")

    @property
    def search_input(self) -> Locator:
        # Search results pages also render their own form; use the first one
        # (the shared navigation search field) to keep this component reusable.
        return self.page.locator("input[name='q']").first

    @property
    def search_button(self) -> Locator:
        return self.page.get_by_role("button", name="Search", exact=True).first

    def open_navigation(self) -> None:
        """Expand the collapsed mobile navigation menu."""

        self.toggler.click()

    def search(self, term: str) -> None:
        """Submit a search term from the shared navbar search form."""

        self.search_input.fill(term)
        self.search_button.click()

    def follow(self, destination: str) -> None:
        """Click a named navigation link via its accessible name."""

        self.page.get_by_role("link", name=destination, exact=True).click()
