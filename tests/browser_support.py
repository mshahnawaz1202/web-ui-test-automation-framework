"""Test-only browser support shared by Playwright UI and browser BDD suites."""

from __future__ import annotations

import pytest

# The base template references public CDNs.  They are unavailable or slow in
# sandboxed/CI environments and are irrelevant to the behaviour under test, so
# browser tests abort those requests instead of waiting on them.  Application
# files are never changed.  Locators assert semantics/text, not CDN styling.
EXTERNAL_ASSET_HOSTS = (
    "maxcdn.bootstrapcdn.com",
    "code.jquery.com",
    "cdnjs.cloudflare.com",
    "cdn.jsdelivr.net",
)


@pytest.fixture(autouse=True)
def block_external_cdn_assets(page):
    """Abort external CDN requests once per shared browser page."""

    def _handler(route):
        route.abort()

    if not getattr(page, "_cdn_routes_installed", False):
        for host in EXTERNAL_ASSET_HOSTS:
            page.route(f"**://{host}/**", _handler)
        page._cdn_routes_installed = True
    yield
