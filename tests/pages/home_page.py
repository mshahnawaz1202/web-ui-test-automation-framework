"""Home/listing page object."""

from __future__ import annotations

from playwright.sync_api import Locator

from .base_page import BasePage


class HomePage(BasePage):
    path = "/"

    @property
    def articles(self) -> Locator:
        return self.page.locator("article.media")

    @property
    def article_titles(self) -> Locator:
        return self.page.locator("h2 a.article-title")

    @property
    def article_content(self) -> Locator:
        return self.page.locator(".article-content")

    @property
    def article_metadata(self) -> Locator:
        return self.page.locator(".article-metadata")

    @property
    def sidebar(self) -> Locator:
        return self.page.get_by_text("Our Sidebar")

    def open(self, path: str | None = None):
        return super().open(path or self.path)

    def open_post(self, title: str) -> None:
        """Click the article title link with the given text."""

        self.page.get_by_role("link", name=title, exact=True).click()

    def first_article_title(self) -> Locator:
        return self.article_titles.first
