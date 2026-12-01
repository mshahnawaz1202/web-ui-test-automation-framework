def pytest_configure(config):
    """Register the feature tags used by the browser Gherkin files."""
    for feature_tag in (
        "registration",
        "authentication",
        "blog_viewing",
        "blog_creation",
        "profile",
    ):
        config.addinivalue_line(
            "markers",
            f"{feature_tag}: Gherkin feature tag {feature_tag}",
        )
