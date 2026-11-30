"""Small shared test helpers (data setup, not page interaction)."""

from __future__ import annotations

from django.contrib.auth import get_user_model

from users.models import Profile

DEFAULT_PASSWORD = "StrongPass!2345"


def create_user(
    username: str = "shahnawaz",
    email: str | None = None,
    password: str = DEFAULT_PASSWORD,
    with_profile: bool = False,
):
    """Create an application user in the test database.

    ``users.signals.create_profile`` already creates a profile for every user;
    ``with_profile`` only asserts that guarantee instead of inserting a second
    one (the OneToOneField forbids that).
    """

    user = get_user_model().objects.create_user(
        username=username,
        email=email or f"{username}@example.com",
        password=password,
    )
    if with_profile:
        profile, _ = Profile.objects.get_or_create(user=user)
        assert profile.user_id == user.pk
    return user


def display_date(value) -> str:
    """Format a post date exactly as the templates do."""

    return value.strftime("%B %d, %Y")
