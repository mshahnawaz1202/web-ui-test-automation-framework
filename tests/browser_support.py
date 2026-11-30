"""Test-only browser support shared by Playwright UI and browser BDD suites."""

from __future__ import annotations

import pytest

# The application's base template loads Bootstrap, jQuery and Popper from
# public CDNs.  Where maxcdn/code.jquery are unreachable, jsDelivr serves the
# same versions.  These routes are installed only in the browser test context;
# no application file is changed.
CDN_REWRITES = {
    "https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/css/bootstrap.min.css": (
        "https://cdn.jsdelivr.net/npm/bootstrap@4.0.0/dist/css/bootstrap.min.css"
    ),
    "https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js": (
        "https://cdn.jsdelivr.net/npm/bootstrap@4.0.0/dist/js/bootstrap.min.js"
    ),
    "https://code.jquery.com/jquery-3.2.1.slim.min.js": (
        "https://cdn.jsdelivr.net/npm/jquery@3.2.1/dist/jquery.slim.min.js"
    ),
    "https://cdnjs.cloudflare.com/ajax/libs/popper.js/1.12.9/umd/popper.min.js": (
        "https://cdn.jsdelivr.net/npm/popper.js@1.12.9/dist/umd/popper.min.js"
    ),
}


@pytest.fixture(autouse=True)
def rewrite_unreachable_cdn_assets(page):
    for original, replacement in CDN_REWRITES.items():
        page.route(
            original,
            lambda route, request, target=replacement: route.continue_(url=target),
        )
    yield
