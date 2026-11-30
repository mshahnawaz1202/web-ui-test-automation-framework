import pytest
from django.contrib.auth import get_user_model

from users.models import Profile

pytestmark = pytest.mark.django_db


def test_py_005_new_user_creates_exactly_one_profile():
    """PY-005: A newly created User automatically receives exactly one Profile.

    The documented behaviour is that the post-save receiver in
    ``users/signals.py`` runs automatically.  This test intentionally creates a
    User through the ORM without importing ``users.signals`` so that it
    verifies the real application wiring, not an isolated direct call.
    """
    user = get_user_model().objects.create_user(
        username="signaluser",
        email="signaluser@example.com",
        password="StrongPass!2345",
    )

    assert Profile.objects.filter(user=user).count() == 1


def test_py_006_saving_existing_user_does_not_create_second_profile():
    """PY-006: Re-saving an existing user does not duplicate the profile."""
    user = get_user_model().objects.create_user(
        username="existing",
        email="existing@example.com",
        password="StrongPass!2345",
    )
    # Precondition from the documentation: an existing user and profile.  The
    # post-save receiver already created the profile, so retrieve it instead of
    # inserting a second row (the OneToOneField forbids that).
    profile = Profile.objects.get(user=user)

    # Call the receiver directly for both branches.  The connected receiver
    # stays connected, so application wiring is unchanged for other tests.
    from users.signals import create_profile

    create_profile(sender=get_user_model(), instance=user, created=False)
    user.save()
    # Re-invoking the created=True branch must also stay idempotent.
    create_profile(sender=get_user_model(), instance=user, created=True)

    assert Profile.objects.filter(user=user).count() == 1
    assert Profile.objects.get(user=user).pk == profile.pk
