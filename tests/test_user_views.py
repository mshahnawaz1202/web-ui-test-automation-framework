import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from users.forms import UserRegisterForm
from users.models import Profile

pytestmark = pytest.mark.django_db

PASSWORD = "StrongPass!2345"


def test_py_025_027_registration_get_post_and_duplicate_username(client):
    """PY-025..PY-027: Registration renders, creates a user and rejects duplicates."""
    form_page = client.get(reverse("register"))
    assert form_page.status_code == 200
    assert "users/register.html" in [
        template.name for template in form_page.templates
    ]
    assert isinstance(form_page.context["form"], UserRegisterForm)

    created = client.post(
        reverse("register"),
        data={
            "username": "newuser",
            "email": "newuser@example.com",
            "password1": PASSWORD,
            "password2": PASSWORD,
        },
        follow=True,
    )
    assert created.redirect_chain == [(reverse("login"), 302)]
    user = get_user_model().objects.get(username="newuser")
    assert user.email == "newuser@example.com"
    assert "Your account has been created. You can now login" in created.content.decode()

    duplicate = client.post(
        reverse("register"),
        data={
            "username": user.username,
            "email": "another@example.com",
            "password1": PASSWORD,
            "password2": PASSWORD,
        },
    )
    assert duplicate.status_code == 200
    assert "users/register.html" in [
        template.name for template in duplicate.templates
    ]
    assert "username" in duplicate.context["form"].errors
    assert get_user_model().objects.filter(username=user.username).count() == 1
    assert get_user_model().objects.count() == 1


def test_py_028_032_login_logout_and_profile(client, user):
    """PY-028..PY-032: Authentication, rejection, logout and profile access."""
    valid = client.post(
        reverse("login"),
        data={"username": user.username, "password": PASSWORD},
    )
    assert valid.status_code == 302
    assert valid.url == reverse("blog-home")
    assert client.session["_auth_user_id"] == str(user.pk)

    home_content = client.get(reverse("blog-home")).content.decode()
    assert "Profile" in home_content
    assert "Create Post" in home_content
    assert "Logout" in home_content

    client.post(reverse("logout"))
    assert "_auth_user_id" not in client.session

    for username, password in (
        ("alice", "WrongPassword!2345"),
        ("unknown", PASSWORD),
    ):
        rejected = client.post(
            reverse("login"),
            data={"username": username, "password": password},
        )
        assert rejected.status_code == 200
        assert "users/login.html" in [
            template.name for template in rejected.templates
        ]
        assert "_auth_user_id" not in client.session
        assert "Please enter a correct username and password." in rejected.content.decode()

    anonymous_profile = client.get(reverse("profile"))
    assert anonymous_profile.status_code == 302
    assert anonymous_profile.url == f"{reverse('login')}?next={reverse('profile')}"

    profile = Profile.objects.get(user=user)
    client.force_login(user)
    authenticated_profile = client.get(reverse("profile"))
    assert authenticated_profile.status_code == 200
    assert "users/profile.html" in [
        template.name for template in authenticated_profile.templates
    ]
    assert authenticated_profile.context["user"] == user
    content = authenticated_profile.content.decode()
    assert user.username in content
    assert user.email in content
    assert profile.image.url in content
