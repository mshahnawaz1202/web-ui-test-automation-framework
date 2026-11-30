"""Central browser configuration.

Supported engines are Chromium, Firefox and WebKit.  They can be selected on
the command line (``--browser firefox``) or through ``TEST_BROWSER``; headed
execution is selected with ``--headed`` or ``TEST_HEADED=1``.
"""

from __future__ import annotations

import os

SUPPORTED_BROWSERS = ("chromium", "firefox", "webkit")


def browser_from_environment() -> str | None:
    """Return a validated browser name from ``TEST_BROWSER``/``BROWSER``."""

    value = (os.environ.get("TEST_BROWSER") or os.environ.get("BROWSER") or "").strip().lower()
    if not value:
        return None
    if value not in SUPPORTED_BROWSERS:
        raise ValueError(
            f"Unsupported browser '{value}'. "
            f"Supported browsers: {', '.join(SUPPORTED_BROWSERS)}"
        )
    return value


def headed_from_environment() -> bool:
    """Return True when ``TEST_HEADED`` requests a visible browser window."""

    value = (os.environ.get("TEST_HEADED") or "").strip().lower()
    return value in {"1", "true", "yes", "on"}
