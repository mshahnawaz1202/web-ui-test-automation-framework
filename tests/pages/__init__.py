"""Page Object Model for the Django Blog web UI.

Each class keeps the locators and interactions for one page (or one shared UI
component) in a single place.  Test modules import these classes instead of
writing locators inline.
"""

from .about_page import AboutPage
from .base_page import BasePage
from .blog_page import BlogPage
from .components.navbar import Navbar
from .home_page import HomePage
from .login_page import LoginPage
from .logout_page import LogoutPage
from .profile_page import ProfilePage
from .registration_page import RegistrationPage

__all__ = [
    "AboutPage",
    "BasePage",
    "BlogPage",
    "HomePage",
    "LoginPage",
    "LogoutPage",
    "Navbar",
    "ProfilePage",
    "RegistrationPage",
]
