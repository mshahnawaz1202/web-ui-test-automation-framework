import pytest
from django.contrib.auth import get_user_model

from blog.models import Post

pytestmark = pytest.mark.django_db


def test_py_001_post_str_returns_title_including_maximum_length(user):
    """PY-001: Post.__str__ returns the title, including a 100-character title."""
    post = Post.objects.create(
        title="Test Post",
        content="Some content",
        author=user,
    )
    assert str(post) == "Test Post"

    maximum_title = "T" * 100
    long_post = Post.objects.create(
        title=maximum_title,
        content="Some content",
        author=user,
    )
    assert str(long_post) == maximum_title
    assert len(str(long_post)) == 100


def test_py_003_deleting_author_cascades_to_posts(user, other_user):
    """PY-003: Deleting a post author deletes every post owned by that author."""
    Post.objects.create(title="First", content="First content", author=user)
    Post.objects.create(title="Second", content="Second content", author=user)
    assert Post.objects.count() == 2

    user.delete()

    assert Post.objects.count() == 0
    assert get_user_model().objects.filter(pk=other_user.pk).exists()
