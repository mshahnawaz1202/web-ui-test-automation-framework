import pytest
from django.contrib.auth import get_user_model

from users.forms import UserRegisterForm

pytestmark = pytest.mark.django_db

VALID_PASSWORD = "StrongPass!2345"


def registration_data(**overrides):
    data = {
        "username": "newuser",
        "email": "newuser@example.com",
        "password1": VALID_PASSWORD,
        "password2": VALID_PASSWORD,
    }
    data.update(overrides)
    return data


def test_py_012_user_register_form_accepts_valid_data_and_saves_user():
    """PY-012: Valid registration data produces a valid form and a saved User."""
    form = UserRegisterForm(data=registration_data())

    assert form.is_valid(), form.errors

    saved_user = form.save()

    assert saved_user.pk is not None
    assert saved_user.username == "newuser"
    assert saved_user.email == "newuser@example.com"
    assert get_user_model().objects.filter(username="newuser").count() == 1


def test_py_013_user_register_form_rejects_existing_username():
    """PY-013: A duplicate username is rejected."""
    get_user_model().objects.create_user(
        username="existing",
        email="existing@example.com",
        password=VALID_PASSWORD,
    )

    form = UserRegisterForm(data=registration_data(username="existing"))

    assert not form.is_valid()
    assert "username" in form.errors
    assert "already exists" in str(form.errors["username"])


def test_py_014_016_registration_rejects_mismatch_email_and_weak_passwords():
    """PY-014/PY-015/PY-016: Invalid passwords and emails are rejected."""
    mismatched = UserRegisterForm(
        data=registration_data(
            password1=VALID_PASSWORD,
            password2="DifferentPass!2345",
        )
    )
    assert not mismatched.is_valid()
    assert "password2" in mismatched.errors
    assert "match" in str(mismatched.errors["password2"])

    for email in ("", "not-an-email"):
        email_form = UserRegisterForm(data=registration_data(email=email))
        assert not email_form.is_valid()
        assert "email" in email_form.errors

    for password in ("Ab1!", "12345678", "password", "alice123"):
        weak = UserRegisterForm(
            data=registration_data(
                username="alice",
                email="alice@example.com",
                password1=password,
                password2=password,
            )
        )
        assert not weak.is_valid()
        assert "password2" in weak.errors
