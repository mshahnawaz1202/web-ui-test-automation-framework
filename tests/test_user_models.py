import pytest

from users.models import Profile

pytestmark = pytest.mark.django_db


def test_py_004_profile_str_returns_username_profile(user):
    """PY-004: Profile.__str__ returns '<username> Profile'."""
    # The post-save signal creates the profile; use that single profile.
    profile = Profile.objects.get(user=user)

    assert str(profile) == "alice Profile"
