import pytest
from django.contrib.auth import get_user_model

from users.models import Profile
from users.signals import create_profile

pytestmark = pytest.mark.django_db


def test_py_005_new_user_gets_exactly_one_profile_and_receiver_is_idempotent():
    """PY-005/PY-006: The post-save signal creates one profile and never duplicates it."""
    user = get_user_model().objects.create_user(
        username="signaluser",
        email="signaluser@example.com",
        password="StrongPass!2345",
    )

    assert Profile.objects.filter(user=user).count() == 1
    profile = Profile.objects.get(user=user)

    # Both branches of the connected receiver must stay idempotent.
    create_profile(sender=get_user_model(), instance=user, created=False)
    user.save()
    create_profile(sender=get_user_model(), instance=user, created=True)

    assert Profile.objects.filter(user=user).count() == 1
    assert Profile.objects.get(user=user).pk == profile.pk
