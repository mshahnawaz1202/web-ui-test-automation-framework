from django import forms

from .models import Post


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "content"]


class SearchForm(forms.Form):
    """Validation for the blog search query (empty means 'show all')."""

    q = forms.CharField(required=False, max_length=100, strip=True)
