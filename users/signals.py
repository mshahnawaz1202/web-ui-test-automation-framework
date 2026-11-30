"""Application signals for the users app.

A ``post_save`` receiver keeps exactly one :class:`~users.models.Profile` for
every Django user.  ``get_or_create`` makes profile creation idempotent: the
receiver can safely run more than once (for example after a fixture reload or a
manual re-save) without violating the one-to-one database constraint.
"""

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """Ensure a newly created user has exactly one profile."""

    if created:
        Profile.objects.get_or_create(user=instance)
