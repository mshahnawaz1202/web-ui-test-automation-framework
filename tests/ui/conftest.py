"""Fixtures for the conventional Playwright UI test suite."""

import os

import pytest

from tests.browser_support import rewrite_unreachable_cdn_assets  # noqa: F401
from tests.pages import (
    AboutPage,
    BlogPage,
    HomePage,
    LoginPage,
    LogoutPage,
    ProfilePage,
    RegistrationPage,
)

# pytest-playwright's synchronous driver runs an asyncio event loop in the main
# thread.  Django 4.2 blocks synchronous ORM calls from such a context during
# test-database setup, so the documented test-only escape hatch is enabled.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")


def _page_object(page_object_class, page, live_server):
    return page_object_class(page, live_server.url)


@pytest.fixture
def home_page(page, live_server) -> HomePage:
    return _page_object(HomePage, page, live_server)


@pytest.fixture
def about_page(page, live_server) -> AboutPage:
    return _page_object(AboutPage, page, live_server)


@pytest.fixture
def login_page(page, live_server) -> LoginPage:
    return _page_object(LoginPage, page, live_server)


@pytest.fixture
def registration_page(page, live_server) -> RegistrationPage:
    return _page_object(RegistrationPage, page, live_server)


@pytest.fixture
def blog_page(page, live_server) -> BlogPage:
    return _page_object(BlogPage, page, live_server)


@pytest.fixture
def profile_page(page, live_server) -> ProfilePage:
    return _page_object(ProfilePage, page, live_server)


@pytest.fixture
def logout_page(page, live_server) -> LogoutPage:
    return _page_object(LogoutPage, page, live_server)
