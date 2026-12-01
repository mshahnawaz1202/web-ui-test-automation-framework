import pytest
from django.urls import reverse

from blog.forms import PostForm
from blog.models import Post

pytestmark = pytest.mark.django_db


def test_py_017_home_lists_all_posts_and_handles_empty_state(client, user):
    """PY-017: The public home view renders all posts, including the empty case."""
    empty = client.get(reverse("blog-home"))
    assert empty.status_code == 200
    assert "blog/home.html" in [template.name for template in empty.templates]
    assert len(empty.context["posts"]) == 0

    for index in range(2):
        Post.objects.create(
            title=f"Post {index}",
            content=f"Content {index}",
            author=user,
        )

    response = client.get(reverse("blog-home"))
    assert response.status_code == 200
    assert len(response.context["posts"]) == 2
    assert list(response.context["posts"]) == list(Post.objects.all())


def test_py_018_019_about_page_and_post_detail_or_404(client, user):
    """PY-018/PY-019: About renders; detail renders a post or returns 404."""
    about = client.get(reverse("blog-about"))
    assert about.status_code == 200
    assert "blog/about.html" in [template.name for template in about.templates]
    assert about.context["title"] == "About"

    post = Post.objects.create(
        title="Detail Post",
        content="Detail content",
        author=user,
    )
    detail = client.get(reverse("detail", args=[post.pk]))
    assert detail.status_code == 200
    assert "blog/post_detail.html" in [template.name for template in detail.templates]
    assert detail.context["post"] == post

    unknown = client.get(reverse("detail", args=[999999]))
    assert unknown.status_code == 404


def test_py_020_024_create_post_authorization_creation_and_validation(client, user):
    """PY-020..PY-024: Anonymous redirects, authenticated creation and validation."""
    for method in ("get", "post"):
        anonymous = (
            client.get(reverse("create_post"))
            if method == "get"
            else client.post(
                reverse("create_post"),
                data={"title": "Anonymous", "content": "Should not be saved"},
            )
        )
        assert anonymous.status_code == 302
        assert anonymous.url == f"{reverse('login')}?next={reverse('create_post')}"

    assert Post.objects.count() == 0

    client.force_login(user)
    form_page = client.get(reverse("create_post"))
    assert form_page.status_code == 200
    assert isinstance(form_page.context["form"], PostForm)
    assert not form_page.context["form"].is_bound

    created = client.post(
        reverse("create_post"),
        data={"title": "New Post", "content": "New content"},
        follow=True,
    )
    assert created.redirect_chain == [(reverse("blog-home"), 302)]
    post = Post.objects.get()
    assert post.title == "New Post"
    assert post.content == "New content"
    assert post.author == user
    assert "The post has been created successfully." in created.content.decode()

    Post.objects.all().delete()

    invalid_cases = (
        ({"title": "", "content": "Content"}, "title"),
        ({"title": "T" * 101, "content": "Content"}, "title"),
        ({"title": "Valid title", "content": ""}, "content"),
    )
    for data, invalid_field in invalid_cases:
        response = client.post(reverse("create_post"), data=data)
        assert response.status_code == 200
        assert "blog/create_post.html" in [
            template.name for template in response.templates
        ]
        assert invalid_field in response.context["form"].errors
        assert Post.objects.count() == 0

    boundary = client.post(
        reverse("create_post"),
        data={"title": "T" * 100, "content": "Content"},
    )
    assert boundary.status_code == 302
    assert boundary.url == reverse("blog-home")
    assert Post.objects.count() == 1
