"""Blog post detail, create-post and search-results page object."""

from __future__ import annotations

from playwright.sync_api import Locator

from .base_page import BasePage


class BlogPage(BasePage):
    """Actions and locators shared by the blog's secondary screens."""

    create_path = "/create-post/"

    @property
    def articles(self) -> Locator:
        """Article cards, also used on the search results page."""

        return self.page.locator("article.media")

    @property
    def heading(self) -> Locator:
        return self.page.locator("h2 a.article-title")

    @property
    def article_titles(self) -> Locator:
        """Article title links (also used on search results)."""

        return self.page.locator("h2 a.article-title")

    @property
    def content(self) -> Locator:
        return self.page.locator(".article-content")

    @property
    def metadata(self) -> Locator:
        return self.page.locator(".article-metadata")

    @property
    def images(self) -> Locator:
        return self.page.locator("article.media img")

    @property
    def create_heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Create Post")

    @property
    def title_field(self) -> Locator:
        return self.page.locator("#id_title")

    @property
    def content_field(self) -> Locator:
        return self.page.locator("#id_content")

    @property
    def save_button(self) -> Locator:
        return self.page.get_by_role("button", name="Save", exact=True)

    @property
    def not_found_heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Not Found")

    @property
    def search_heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Search", exact=True)

    @property
    def search_message(self) -> Locator:
        return self.page.locator(".search-message")

    @property
    def search_empty(self) -> Locator:
        return self.page.locator(".search-empty")

    def open_detail(self, post_id: int):
        return self.open(f"/detail/{post_id}/")

    def open_create(self):
        return self.open(self.create_path)

    def open_search(self, term: str | None = None):
        """Open the search page, optionally with a query-string term."""

        from urllib.parse import quote

        path = "/search/"
        if term is not None:
            path += f"?q={quote(term)}"
        return self.open(path)

    def fill_post_form(self, title: str, content: str) -> None:
        self.title_field.fill(title)
        self.content_field.fill(content)

    def submit_post(self) -> None:
        self.save_button.click()

    def create_post(self, title: str, content: str) -> None:
        """Convenience flow used by UI and BDD scenarios."""

        self.open_create()
        self.fill_post_form(title, content)
        self.submit_post()
