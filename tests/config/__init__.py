"""Centralized framework configuration."""

from .browser_config import browser_from_environment, headed_from_environment

__all__ = ["browser_from_environment", "headed_from_environment"]
