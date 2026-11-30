"""Gherkin scenarios executed through Playwright and the shared page objects.

These steps drive the real browser.  The Django-client BDD scenarios in
``tests/bdd/test_bdd.py`` remain available separately under the ``api_bdd``
marker, so API-level and UI-level acceptance checks stay distinct.
"""

from __future__ import annotations

import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenario, then, when

from blog.models import Post
from tests.data import ExcelDataProvider
from tests.helpers import DEFAULT_PASSWORD, create_user

pytestmark = [
    pytest.mark.bdd,
    pytest.mark.browser_bdd,
    pytest.mark.django_db(transaction=True),
]

LOGIN_ROWS = ExcelDataProvider().login_data()


# ---------------------------------------------------------------------------
# Scenario bindings
# ---------------------------------------------------------------------------


@scenario("features/browser_login.feature", "A registered user logs in through the browser")
def test_bdd_b01_browser_valid_login():
    pass


@scenario("features/browser_login.feature", "Login rejects incorrect credentials in the browser")
def test_bdd_b02_browser_invalid_login():
    pass


@scenario("features/browser_login.feature", "Empty credentials are rejected in the browser")
def test_bdd_b03_browser_empty_credentials():
    pass


@pytest.mark.parametrize("excel_login_row", LOGIN_ROWS, ids=[r["case_id"] for r in LOGIN_ROWS])
@scenario("features/browser_login.feature", "Login data is read from the Excel workbook")
def test_bdd_b04_browser_login_from_excel(excel_login_row):
    pass


@scenario(
    "features/browser_registration.feature",
    "A visitor registers with valid details in the browser",
)
def test_bdd_b05_browser_valid_registration():
    pass


@scenario(
    "features/browser_registration.feature",
    "Registration rejects an existing username in the browser",
)
def test_bdd_b06_browser_duplicate_registration():
    pass


@scenario(
    "features/browser_registration.feature",
    "Registration validates email format in the browser",
)
def test_bdd_b07_browser_email_validation():
    pass


@scenario(
    "features/browser_registration.feature",
    "Registration requires a username in the browser",
)
def test_bdd_b08_browser_required_username():
    pass


@scenario("features/browser_search.feature", "A valid search shows matching posts")
def test_bdd_b09_browser_search_matching():
    pass


@scenario("features/browser_search.feature", "A search with no matches shows the empty state")
def test_bdd_b10_browser_search_no_results():
    pass


@scenario("features/browser_search.feature", "An empty search shows all posts")
def test_bdd_b11_browser_search_empty():
    pass


@scenario("features/browser_search.feature", "An overlong search term is rejected")
def test_bdd_b12_browser_search_invalid():
    pass


@scenario("features/browser_post.feature", "An authenticated user creates a valid post")
def test_bdd_b13_browser_create_post():
    pass


# ---------------------------------------------------------------------------
# Browser login steps
# ---------------------------------------------------------------------------


@given(parsers.parse('a registered browser user "{username}" exists'))
def registered_browser_user(username):
    create_user(username)


@when(
    parsers.parse(
        'the user logs in through the login page with "{username}" and "{password}"'
    )
)
def login_through_browser(login_page, username, password):
    login_page.login(username, password)


@then("the browser home page shows authenticated navigation")
def browser_authenticated_navigation(home_page):
    expect(home_page.nav.profile_link).to_be_visible()
    expect(home_page.nav.logout_link).to_be_visible()


@then("the browser login page shows an authentication error")
def browser_login_error(login_page):
    expect(login_page.error_message).to_be_visible()


@when("the user submits empty credentials through the login page")
def browser_empty_credentials(login_page):
    login_page.open()
    login_page.submit_without_html_validation()


@then("the browser login page shows a required-field error")
def browser_required_field_error(login_page):
    expect(login_page.body).to_contain_text("This field is required.")


@given("the Excel login dataset is available")
def excel_dataset_available(excel_login_row):
    assert {"case_id", "username", "password", "expected"} <= excel_login_row.keys()
    # The workbook's valid-login row uses this account; other rows deliberately
    # target wrong/unknown/empty credentials.
    create_user("exceluser")


@when("the user logs in with the Excel dataset row")
def excel_row_login(excel_login_row, login_page):
    username = str(excel_login_row["username"])
    password = str(excel_login_row["password"])
    login_page.open()
    login_page.fill(username, password)
    if username and password:
        login_page.submit()
    else:
        login_page.submit_without_html_validation()


@then("the browser shows the result expected by the Excel dataset")
def excel_row_result(excel_login_row, page, live_server, home_page, login_page):
    if excel_login_row["expected"] == "valid":
        expect(page).to_have_url(f"{live_server.url}/")
        expect(home_page.nav.profile_link).to_be_visible()
    else:
        expect(page).to_have_url(f"{live_server.url}/login/")
        expect(login_page.nav.login_link).to_be_visible()
        if str(excel_login_row["username"]) and str(excel_login_row["password"]):
            expect(login_page.error_message).to_be_visible()
        else:
            expect(login_page.body).to_contain_text("This field is required.")


# ---------------------------------------------------------------------------
# Browser registration steps
# ---------------------------------------------------------------------------


@given("the visitor is on the browser registration page")
def visitor_on_browser_registration(registration_page):
    registration_page.open()


@when(parsers.parse('the visitor registers "{username}" with valid details'))
def browser_valid_registration(registration_page, username):
    registration_page.register(username, f"{username}@example.com", DEFAULT_PASSWORD)


@then("the browser shows the login page with a success message")
def browser_registration_success(page, live_server, login_page):
    expect(page).to_have_url(f"{live_server.url}/login/")
    expect(login_page.success_alert).to_contain_text("Your account has been created")


@given(parsers.parse('the browser user "{username}" already exists'))
def browser_user_exists(username):
    create_user(username)


@when(parsers.parse('the visitor registers the existing username "{username}"'))
def browser_duplicate_registration(registration_page, username):
    registration_page.register(username, f"other-{username}@example.com", DEFAULT_PASSWORD)


@then("the browser shows a duplicate username error")
def browser_duplicate_error(registration_page):
    expect(registration_page.body).to_contain_text(
        "A user with that username already exists."
    )


@when(
    parsers.parse(
        'the visitor registers with username "{username}" and email "{email}"'
    )
)
def browser_email_registration(registration_page, username, email):
    registration_page.register(username, email, DEFAULT_PASSWORD)


@then("the browser shows a registration validation error")
def browser_registration_validation_error(registration_page):
    # Some malformed values are rejected by the browser's native email input;
    # others reach Django and are rejected server-side.  Both are valid UI
    # outcomes, but an assertion must still be made in either case.
    if registration_page.email.evaluate("element => element.validity.typeMismatch"):
        assert "bad-email" in registration_page.email.input_value()
    else:
        expect(registration_page.body).to_contain_text("Enter a valid email address.")


@when("the visitor submits the registration form without a username")
def browser_missing_username(registration_page):
    registration_page.open()
    registration_page.fill("", "required@example.com", DEFAULT_PASSWORD)
    registration_page.submit()


@then("the browser flags the missing username as required")
def browser_username_required(registration_page):
    assert registration_page.username.evaluate(
        "element => element.validity.valueMissing"
    )


# ---------------------------------------------------------------------------
# Browser search steps
# ---------------------------------------------------------------------------


@given("posts exist for browser searching")
def browser_posts_exist():
    author = create_user("browserauthor")
    Post.objects.create(title="Automation Post", content="alpha content", author=author)
    Post.objects.create(title="Other Post", content="special content", author=author)


@when(parsers.parse('the visitor searches for "{term}"'))
def browser_search(home_page, term):
    home_page.open()
    home_page.nav.search(term)


@then("the browser shows one matching article")
def browser_search_matches(blog_page):
    expect(blog_page.articles).to_have_count(1)
    expect(blog_page.article_titles).to_have_text("Automation Post")


@then("the browser shows the no-results message")
def browser_search_no_results(blog_page):
    expect(blog_page.search_empty).to_be_visible()
    expect(blog_page.articles).to_have_count(0)


@when("the visitor searches for an empty term")
def browser_empty_search(home_page):
    home_page.open()
    home_page.nav.search("")


@then("the browser shows all posts")
def browser_all_posts(blog_page):
    expect(blog_page.articles).to_have_count(2)
    expect(blog_page.search_message).to_contain_text("Showing all posts")


@when("the visitor searches with an overlong term")
def browser_overlong_search(blog_page):
    blog_page.open_search("x" * 101)


@then("the browser shows a search validation error")
def browser_search_validation_error(blog_page):
    expect(blog_page.search_message).to_contain_text("100 characters or fewer")


# ---------------------------------------------------------------------------
# Browser post creation steps
# ---------------------------------------------------------------------------


@given("the browser user is logged in")
def browser_user_logged_in(browser_user, login_page):
    login_page.login(browser_user.username, DEFAULT_PASSWORD, expect_success=True)


@when(
    parsers.parse('the user creates a post titled "{title}" with content "{content}"')
)
def browser_create_post(blog_page, title, content):
    blog_page.create_post(title, content)


@then("the browser home page shows the new post")
def browser_post_visible(home_page, blog_page, db_data):
    expect(home_page.nav.root).to_be_visible()
    expect(blog_page.article_titles).to_have_text("BDD Browser Post")
    stored = db_data.get_post_by_title("BDD Browser Post")
    assert stored.author.username == "browseruser"
