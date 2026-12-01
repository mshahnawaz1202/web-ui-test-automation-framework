import pytest

from blog.forms import PostForm

pytestmark = pytest.mark.django_db


def test_py_007_post_form_accepts_valid_data_and_exposes_expected_fields():
    """PY-007: PostForm is valid and exposes only title and content."""
    form = PostForm(data={"title": "Valid post", "content": "Valid content"})

    assert form.is_valid(), form.errors
    assert list(form.fields) == ["title", "content"]
    assert form.cleaned_data["title"] == "Valid post"
    assert form.cleaned_data["content"] == "Valid content"


def test_py_008_post_form_rejects_missing_title_or_content_and_accepts_boundary():
    """PY-008/PY-009: Empty title/content are invalid; one-character values are valid."""
    for data, invalid_field in (
        ({"title": "", "content": "Content"}, "title"),
        ({"title": "Valid title", "content": ""}, "content"),
    ):
        form = PostForm(data=data)
        assert not form.is_valid()
        assert invalid_field in form.errors

    assert PostForm(data={"title": "T", "content": "Content"}).is_valid()
    assert PostForm(data={"title": "Valid title", "content": "C"}).is_valid()


def test_py_010_post_form_enforces_100_character_title_boundary():
    """PY-010/PY-011: 100 characters are accepted; 101 characters are rejected."""
    allowed = PostForm(data={"title": "T" * 100, "content": "Content"})
    assert allowed.is_valid(), allowed.errors

    rejected = PostForm(data={"title": "T" * 101, "content": "Content"})
    assert not rejected.is_valid()
    assert "title" in rejected.errors
    assert "100 characters" in str(rejected.errors["title"])
