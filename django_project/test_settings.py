"""Settings used by the automated test suite.

The production settings remain the default for ``manage.py`` and deployments.
Tests only need password hashing to be correct, not deliberately slow, so the
cheap hasher removes seconds of CPU time from user-creation and login flows.
"""

from .settings import *  # noqa: F401,F403

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
