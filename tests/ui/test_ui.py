"""Browser UI tests driven exclusively through the Page Object Model.

Scenarios are consolidated into distinct logical cases.  Excel datasets are
still executed row-by-row inside the data-driven tests so every workbook case
is exercised without one collected test per row.
"""

import re

import pytest
from django.contrib.auth import get_user_model
from playwright.sync_api import expect

from blog.models import Post
from tests.data import ExcelDataProvider
from tests.helpers import create_user, display_date
from tests.pages import (
    AboutPage,
    BlogPage,
    HomePage,
    LoginPage,
    LogoutPage,
    ProfilePage,
    RegistrationPage,
)

pytestmark = [pytest.mark.ui, pytest.mark.django_db(transaction=True)]

PASSWORD = "StrongPass!2345"

LOGIN_ROWS = ExcelDataProvider().login_data()
REGISTRATION_ROWS = ExcelDataProvider().registration_data()
SEARCH_ROWS = ExcelDataProvider().search_data()


# ---------------------------------------------------------------------------
# Home listing, detail and about
# ---------------------------------------------------------------------------


def test_ui_001_home_listing_and_post_detail(
    page, live_server, home_page: HomePage, blog_page: BlogPage
):
    user = create_user("shahnawaz")
    post = Post.objects.create(
        title="First Post", content="First content", author=user
    )

    response = home_page.open()

    assert response.status == 200
    expect(home_page.nav.root).to_be_visible()
    expect(home_page.nav.brand).to_be_visible()
    expect(home_page.nav.home_link).to_be_visible()
    expect(home_page.nav.about_link).to_be_visible()
    expect(home_page.nav.login_link).to_be_visible()
    expect(home_page.nav.register_link).to_be_visible()
    expect(home_page.articles).to_have_count(1)
    expect(home_page.article_titles).to_have_text("First Post")
    expect(home_page.article_content).to_have_text("First content")
    expect(home_page.article_metadata).to_contain_text("shahnawaz")
    expect(home_page.article_metadata).to_contain_text(display_date(post.date_posted))
    expect(home_page.sidebar).to_be_visible()

    home_page.first_article_title().click()

    expect(page).to_have_url(f"{live_server.url}/detail/{post.pk}/")
    expect(blog_page.heading).to_have_text("First Post")
    expect(blog_page.content).to_have_text("First content")
    expect(blog_page.metadata).to_contain_text("shahnawaz")
    expect(blog_page.images).to_have_count(1)


def test_ui_002_home_empty_state_and_about_navigation(
    page, live_server, home_page: HomePage, about_page: AboutPage
):
    response = home_page.open()

    assert response.status == 200
    expect(home_page.articles).to_have_count(0)
    expect(home_page.nav.root).to_be_visible()
    expect(home_page.sidebar).to_be_visible()

    home_page.nav.about_link.click()
    expect(page).to_have_url(f"{live_server.url}/about/")
    expect(about_page.heading).to_be_visible()

    about_page.nav.home_link.click()
    expect(page).to_have_url(f"{live_server.url}/")


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------


def test_ui_004_registration_valid_and_navigation_to_login(
    page, live_server, registration_page: RegistrationPage, login_page: LoginPage
):
    registration_page.open()
    expect(registration_page.heading).to_be_visible()
    registration_page.fill("hamza", "hamza@example.com", PASSWORD)
    registration_page.submit()

    expect(page).to_have_url(f"{live_server.url}/login/")
    expect(login_page.success_alert).to_contain_text("Your account has been created")
    assert get_user_model().objects.filter(username="hamza").count() == 1

    login_page.register_link.click()
    expect(page).to_have_url(f"{live_server.url}/register/")
    expect(registration_page.heading).to_be_visible()


def test_ui_004_registration_rejects_invalid_data(
    page, live_server, registration_page: RegistrationPage
):
    create_user("existing", "existing@example.com")

    attempts = [
        (
            "existing",
            "another@example.com",
            PASSWORD,
            PASSWORD,
            "A user with that username already exists.",
        ),
        ("mismatch", "mismatch@example.com", PASSWORD, "DifferentPass!2345", "The two password fields"),
        ("badmail", "a@b", PASSWORD, PASSWORD, "Enter a valid email address."),
        ("weak", "weak@example.com", "123", "123", "at least 8 characters"),
    ]

    for username, email, password1, password2, message in attempts:
        registration_page.open()
        registration_page.fill(username, email, password1, password2)
        registration_page.submit()
        expect(page).to_have_url(f"{live_server.url}/register/")
        expect(registration_page.body).to_contain_text(message)

    assert get_user_model().objects.count() == 1


def test_ui_004_registration_from_excel_data(
    page, live_server, registration_page: RegistrationPage
):
    """Every registration worksheet row is executed as a data-driven sub-case."""

    expected_errors = {
        "REG-02": "A user with that username already exists.",
        "REG-03": "The two password fields",
        "REG-04": "Enter a valid email address.",
        "REG-05": "This field is required.",
    }

    registration_page.open()

    # Rows keep workbook order because REG-02 intentionally duplicates the
    # username created by REG-01.
    for row in REGISTRATION_ROWS:
        if row["expected"] == "duplicate" and not get_user_model().objects.filter(
            username=row["username"]
        ).exists():
            create_user(row["username"])

        registration_page.fill(
            str(row["username"]),
            str(row["email"]),
            str(row["password1"]),
            str(row["password2"]),
        )
        registration_page.submit()

        if row["expected"] == "valid":
            expect(page).to_have_url(f"{live_server.url}/login/")
            assert get_user_model().objects.filter(username=row["username"]).count() == 1
        else:
            expect(page).to_have_url(f"{live_server.url}/register/")
            if not str(row["username"]):
                assert registration_page.username.evaluate(
                    "element => element.validity.valueMissing"
                )
            elif registration_page.email.evaluate(
                "element => element.validity.typeMismatch"
            ):
                assert registration_page.email.input_value() == str(row["email"])
            else:
                expect(registration_page.body).to_contain_text(
                    expected_errors[str(row["case_id"])]
                )
            assert (
                get_user_model().objects.filter(username=row["username"]).count()
                == (1 if row["expected"] == "duplicate" else 0)
            )

        if row["expected"] == "valid":
            # The valid row redirects to login; reopen the form for the next
            # dataset.  Failed rows already re-render the registration form.
            registration_page.open()


# ---------------------------------------------------------------------------
# Login and logout
# ---------------------------------------------------------------------------


def test_ui_005_login_valid_and_navigation(
    page, live_server, login_page: LoginPage, home_page: HomePage
):
    create_user("shahnawaz")
    login_page.open()
    login_page.fill("shahnawaz", PASSWORD)
    login_page.submit()

    expect(page).to_have_url(f"{live_server.url}/")
    expect(home_page.nav.profile_link).to_be_visible()
    expect(home_page.nav.create_post_link).to_be_visible()
    expect(home_page.nav.logout_link).to_be_visible()
    expect(home_page.nav.login_link).to_have_count(0)
    expect(home_page.nav.register_link).to_have_count(0)


def test_ui_005_login_rejects_invalid_credentials(
    page, live_server, login_page: LoginPage
):
    create_user("shahnawaz")

    for username, password in (
        ("shahnawaz", "WrongPassword!2345"),
        ("unknown", PASSWORD),
    ):
        login_page.open()
        login_page.fill(username, password)
        login_page.submit()
        expect(page).to_have_url(f"{live_server.url}/login/")
        expect(login_page.error_message).to_be_visible()
        expect(login_page.nav.login_link).to_be_visible()


def test_ui_005_login_from_excel_data(
    page, live_server, login_page: LoginPage, home_page: HomePage
):
    """Every login worksheet row is executed as a data-driven sub-case."""

    create_user("exceluser")
    login_page.open()

    # Invalid rows re-render the form in place.  The valid row authenticates and
    # redirects away, so it runs last and needs no session reset or reload.
    ordered_rows = sorted(LOGIN_ROWS, key=lambda row: row["expected"] == "valid")

    for row in ordered_rows:
        login_page.fill(str(row["username"]), str(row["password"]))
        if str(row["username"]) and str(row["password"]):
            login_page.submit()
        else:
            login_page.submit_without_html_validation()

        if row["expected"] == "valid":
            expect(page).to_have_url(f"{live_server.url}/")
            expect(home_page.nav.profile_link).to_be_visible()
        else:
            expect(page).to_have_url(f"{live_server.url}/login/")
            expect(home_page.nav.login_link).to_be_visible()
            if str(row["username"]) and str(row["password"]):
                expect(login_page.error_message).to_be_visible()
            else:
                expect(login_page.body).to_contain_text("This field is required.")


def test_ui_006_logout_via_navbar_link(
    page, live_server, login_page: LoginPage, home_page: HomePage, logout_page: LogoutPage
):
    create_user("shahnawaz")
    login_page.login("shahnawaz", PASSWORD, expect_success=True)

    home_page.nav.logout_link.click()

    expect(page).to_have_url(f"{live_server.url}/logout/")
    expect(logout_page.heading).to_be_visible()
    expect(logout_page.login_again_link).to_be_visible()
    expect(home_page.nav.login_link).to_be_visible()
    expect(home_page.nav.register_link).to_be_visible()

    logout_page.login_again_link.click()
    expect(page).to_have_url(f"{live_server.url}/login/")


# ---------------------------------------------------------------------------
# Blog posts and forms
# ---------------------------------------------------------------------------


def test_ui_007_post_detail_and_unknown_post_404(
    page, live_server, home_page: HomePage, blog_page: BlogPage
):
    user = create_user("shahnawaz")
    post = Post.objects.create(
        title="Detail Post", content="Detail content", author=user
    )
    home_page.open()
    home_page.open_post("Detail Post")

    expect(page).to_have_url(f"{live_server.url}/detail/{post.pk}/")
    expect(blog_page.heading).to_have_text("Detail Post")
    expect(blog_page.content).to_have_text("Detail content")
    expect(blog_page.metadata).to_contain_text("shahnawaz")
    expect(blog_page.metadata).to_contain_text(display_date(post.date_posted))

    response = blog_page.open_detail(999999)
    assert response.status == 404
    expect(blog_page.body).to_contain_text("Not Found")
    expect(blog_page.not_found_heading).to_be_visible()


def test_ui_008_create_post_with_valid_data(
    page, live_server, login_page: LoginPage, blog_page: BlogPage, home_page: HomePage
):
    create_user("shahnawaz")
    login_page.login("shahnawaz", PASSWORD, expect_success=True)
    blog_page.open_create()

    expect(blog_page.create_heading).to_be_visible()
    blog_page.fill_post_form("UI Post", "UI content")
    blog_page.submit_post()

    expect(page).to_have_url(f"{live_server.url}/")
    expect(home_page.success_alert).to_contain_text(
        "The post has been created successfully."
    )
    expect(home_page.article_titles).to_have_text("UI Post")
    assert (
        Post.objects.filter(title="UI Post", author__username="shahnawaz").count() == 1
    )


def test_ui_008_create_post_rejects_invalid_forms(
    page, live_server, login_page: LoginPage, blog_page: BlogPage
):
    create_user("shahnawaz")
    login_page.login("shahnawaz", PASSWORD, expect_success=True)
    blog_page.open_create()

    blog_page.submit_post()
    expect(page).to_have_url(f"{live_server.url}/create-post/")
    assert blog_page.title_field.evaluate("element => element.validity.valueMissing")
    assert blog_page.content_field.evaluate("element => element.validity.valueMissing")
    assert Post.objects.count() == 0

    expect(blog_page.title_field).to_have_attribute("maxlength", "100")
    blog_page.title_field.evaluate(
        "(element, value) => { element.value = value; "
        "element.dispatchEvent(new Event('input', { bubbles: true })); }",
        "T" * 101,
    )
    blog_page.content_field.fill("Content")
    blog_page.submit_post()
    expect(page).to_have_url(f"{live_server.url}/create-post/")
    validation_message = blog_page.title_field.evaluate(
        "element => element.validationMessage"
    )
    body_text = blog_page.body.inner_text()
    assert "100" in validation_message or "100 characters" in body_text
    assert Post.objects.count() == 0


def test_ui_008_create_post_requires_login(page, live_server, blog_page: BlogPage):
    response = blog_page.open_create()

    assert response.status == 200
    expect(page).to_have_url(f"{live_server.url}/login/?next=/create-post/")
    expect(page.get_by_text("Login Here")).to_be_visible()
    assert Post.objects.count() == 0


# ---------------------------------------------------------------------------
# Profile and shared navigation
# ---------------------------------------------------------------------------


def test_ui_009_profile_authenticated_then_anonymous(
    page, live_server, login_page: LoginPage, profile_page: ProfilePage
):
    create_user("shahnawaz", with_profile=True)
    login_page.login("shahnawaz", PASSWORD, expect_success=True)
    profile_page.open()

    expect(profile_page.heading).to_have_text("shahnawaz")
    expect(profile_page.email).to_have_text("shahnawaz@example.com")
    expect(profile_page.image).to_be_visible()
    assert "default.png" in profile_page.image.get_attribute("src")

    profile_page.nav.logout_link.click()
    profile_page.open()
    expect(page).to_have_url(f"{live_server.url}/login/?next=/profile/")
    expect(page.get_by_text("Login Here")).to_be_visible()


def test_ui_010_navigation_reflects_auth_state_and_mobile_toggle(
    page, live_server, home_page: HomePage, login_page: LoginPage
):
    home_page.open()
    expect(home_page.nav.login_link).to_be_visible()
    expect(home_page.nav.register_link).to_be_visible()
    expect(home_page.nav.profile_link).to_have_count(0)
    expect(home_page.nav.create_post_link).to_have_count(0)
    expect(home_page.nav.logout_link).to_have_count(0)

    create_user("shahnawaz", with_profile=True)
    login_page.login("shahnawaz", PASSWORD, expect_success=True)

    expect(home_page.nav.profile_link).to_be_visible()
    expect(home_page.nav.create_post_link).to_be_visible()
    expect(home_page.nav.logout_link).to_be_visible()
    expect(home_page.nav.login_link).to_have_count(0)
    expect(home_page.nav.register_link).to_have_count(0)

    home_page.nav.profile_link.click()
    expect(page).to_have_url(f"{live_server.url}/profile/")
    home_page.nav.create_post_link.click()
    expect(page).to_have_url(f"{live_server.url}/create-post/")
    home_page.nav.home_link.click()
    expect(page).to_have_url(f"{live_server.url}/")

    page.set_viewport_size({"width": 375, "height": 812})
    home_page.open()
    expect(home_page.nav.toggler).to_be_visible()
    expect(home_page.nav.menu).not_to_have_class(re.compile(r"\bshow\b"))
    home_page.nav.open_navigation()
    expect(home_page.nav.menu).to_be_visible()
    home_page.nav.about_link.click()
    expect(page.get_by_role("heading", name="About Page !")).to_be_visible()


# ---------------------------------------------------------------------------
# Search and database provider
# ---------------------------------------------------------------------------


def test_ui_011_search_from_excel_data(
    page, home_page: HomePage, blog_page: BlogPage, db_data
):
    """Every search worksheet row is executed as a data-driven sub-case."""

    author = create_user("searchauthor")
    Post.objects.create(title="Automation Post", content="alpha content", author=author)
    Post.objects.create(title="Other Post", content="special content", author=author)
    home_page.open()

    for row in SEARCH_ROWS:
        term = str(row["term"])
        if row["expected"] == "invalid":
            blog_page.open_search(term)
        else:
            home_page.open()
            home_page.nav.search(term)

        expect(blog_page.search_heading).to_be_visible()
        if row["expected"] == "results":
            expect(blog_page.search_message).to_contain_text("Showing results for")
            expect(blog_page.articles).to_have_count(1)
            assert len(db_data.get_posts(text_contains=term)) == 1
        elif row["expected"] == "no_results":
            expect(blog_page.search_empty).to_be_visible()
            expect(blog_page.articles).to_have_count(0)
        elif row["expected"] == "all":
            expect(blog_page.search_message).to_contain_text("Showing all posts")
            expect(blog_page.articles).to_have_count(2)
        else:
            expect(blog_page.search_message).to_contain_text("100 characters or fewer")


def test_ui_012_database_provider_supports_ui_assertions(
    page, live_server, login_page: LoginPage, blog_page: BlogPage, db_data
):
    user = create_user("shahnawaz", with_profile=True)
    login_page.login("shahnawaz", PASSWORD, expect_success=True)
    blog_page.create_post("Database Post", "From the database provider")

    stored_post = db_data.get_post_by_title("Database Post")
    stored_user = db_data.user_summary("shahnawaz")

    expect(page).to_have_url(f"{live_server.url}/")
    assert stored_post.author == user
    assert stored_post.content == "From the database provider"
    assert stored_user["email"] == "shahnawaz@example.com"
    assert "default.png" in stored_user["profile_image"]
