from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm, SearchForm
from .models import Post


def home(request):
    context = {"posts": Post.objects.all()}
    return render(request, "blog/home.html", context)


def about(request):
    return render(request, "blog/about.html", {"title": "About"})


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    context = {"post": post}
    return render(request, "blog/post_detail.html", context)


def search(request):
    """Filter posts by title/content.

    An empty query lists all posts; an overlong query is rejected by
    ``SearchForm`` and reported to the user instead of raising a server error.
    """

    form = SearchForm(request.GET)
    posts = Post.objects.none()
    message = ""

    if form.is_valid():
        term = form.cleaned_data["q"]
        if term:
            posts = Post.objects.filter(
                Q(title__icontains=term) | Q(content__icontains=term)
            ).order_by("-date_posted")
            message = f"Showing results for '{term}'."
        else:
            posts = Post.objects.all()
            message = "Showing all posts. Enter a search term to filter."
    else:
        message = "Search term must be 100 characters or fewer."

    context = {"posts": posts, "form": form, "search_message": message}
    return render(request, "blog/search.html", context)


@login_required
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.author = request.user
            user.save()
            messages.success(request, "The post has been created successfully.")
            return redirect("blog-home")
        else:
            messages.error(request, "Please correct the following errors:")
    else:
        form = PostForm()
    return render(request, "blog/create_post.html", {"form": form})
