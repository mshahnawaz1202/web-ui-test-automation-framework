"""Database test-data provider using the existing Django ORM.

Tests use the pytest-django test database; no second connection or separate
database layer is introduced.  This provider only centralizes *reads* that were
previously scattered across test modules.
"""

from __future__ import annotations

from typing import Any

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractBaseUser
from django.db.models import Q

from blog.models import Post
from users.models import Profile


class DatabaseDataProvider:
    """Reusable retrieval methods for application test data."""

    @staticmethod
    def get_user(username: str) -> AbstractBaseUser:
        """Fetch a user by username, raising ``User.DoesNotExist`` if absent."""

        return get_user_model().objects.get(username=username)

    @staticmethod
    def get_profile(username: str) -> Profile:
        """Fetch the single profile created by the post-save signal."""

        return Profile.objects.get(user__username=username)

    @staticmethod
    def get_posts(
        author_username: str | None = None,
        title_contains: str | None = None,
        text_contains: str | None = None,
    ) -> list[Post]:
        """Return posts, optionally filtered by author, title or body text."""

        queryset = Post.objects.all()
        if author_username:
            queryset = queryset.filter(author__username=author_username)
        if title_contains:
            queryset = queryset.filter(title__icontains=title_contains)
        if text_contains:
            queryset = queryset.filter(
                Q(title__icontains=text_contains) | Q(content__icontains=text_contains)
            )
        return list(queryset.order_by("pk"))

    @staticmethod
    def get_post_by_title(title: str) -> Post:
        return Post.objects.get(title=title)

    @staticmethod
    def count_users() -> int:
        return get_user_model().objects.count()

    @staticmethod
    def count_posts() -> int:
        return Post.objects.count()

    @staticmethod
    def user_summary(username: str) -> dict[str, Any]:
        """Return the fields a profile test needs, separated from test logic."""

        user = DatabaseDataProvider.get_user(username)
        profile = DatabaseDataProvider.get_profile(username)
        return {
            "username": user.username,
            "email": user.email,
            "profile_image": profile.image.url,
            "profile_id": profile.pk,
        }
