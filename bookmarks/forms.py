from django import forms
from .models import Bookmark, Tag
from .utils import normalize_url


class BookmarkForm(forms.ModelForm):
    tag_names= forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            "placeholder": "Enter tags separated by commas",
            "class": "form-control",
        })
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["tag_names"].initial=",".join(
                self.instance.tags.values_list("name", flat=True)
            )
        self.user = user

    class Meta:
        model = Bookmark
        fields = ["title", "url", "description", "is_public"]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter bookmark title",
                "class": "form-control",
            }),
            "url": forms.URLInput(attrs={
                "placeholder": "Enter URL of bookmark",
                "class": "form-control",
            }),
            "description": forms.Textarea(attrs={
                "placeholder": "Enter bookmark description",
                "class": "form-control",
                "rows": 4,
            }),
            "is_public": forms.CheckboxInput(),
        }

    def clean_tag_names(self):
        tags = self.cleaned_data["tag_names"].split(",")
        seen = set()
        cleaned_tags = []
        max_length=Tag._meta.get_field("name").max_length

        for tag in tags:
            tag = " ".join(tag.split()).lower()

            if len(tag) > max_length:
                raise forms.ValidationError(
                    f"Tags can be at most {max_length} characters long."
                )

            if tag and tag not in seen:
                cleaned_tags.append(tag)
                seen.add(tag)

        return cleaned_tags

    def clean_url(self):
        url =normalize_url(self.cleaned_data["url"])

        if self.user:
            duplicates = Bookmark.objects.filter(
                user=self.user,
                url=url,
            )

            if self.instance.pk:
                duplicates = duplicates.exclude(pk=self.instance.pk)

            if duplicates.exists():
                raise forms.ValidationError(
                    "You have already bookmarked this URL."
                )

        return url

    def save_tags(self):
        tag_objects = []

        for tag_name in self.cleaned_data["tag_names"]:
            tag, created = Tag.objects.get_or_create(
                name__iexact=tag_name,
                defaults={"name": tag_name},
            )
            tag_objects.append(tag)

        self.instance.tags.set(tag_objects)

    def save(self, commit=True):
        bookmark = super().save(commit=False)

        if commit:
            bookmark.save()
            self.save_tags()
        else:
            self.save_m2m = self.save_tags

        return bookmark

class SearchForm(forms.Form):
    query=forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            "placeholder": "Search Bookmark...",
            "class": "form-control"
    }),
    )

class ImportBookmarksForm(forms.Form):
    html_file=forms.FileField(
        widget=forms.FileInput()
    )

    def clean_html_file(self):
        html_file=self.cleaned_data["html_file"]
        name=html_file.name
        size=html_file.size

        if not name.lower().endswith((".html", ".htm")):
            raise forms.ValidationError("Only accept html files")

        if size > 5 * 1024 * 1024:
            raise forms.ValidationError("Maximum size allowed is 5MB")

        return html_file

