from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile

from bookmarks.forms import BookmarkForm, SearchForm, ImportBookmarksForm
from bookmarks.models import Tag, Bookmark, Profile
from bookmarks.utils import normalize_url
User=get_user_model()

class TestBookmarkForm(TestCase):
    def setUp(self):
        self.user=User.objects.create_user(
            username="alice",
            password="testpass123"
        )

    def test_valid_bookmark_form(self):
        form_data={
            "title": "Django Documentation",
            "url": "https://docs.djangoproject.com/",
            "description": "Official Django documentation",
            "is_public": True,
            "tag_names": "Python, Django",
        }

        form=BookmarkForm(data=form_data, user=self.user)
        self.assertTrue(form.is_valid())

    def test_clean_tag_names(self):
        form_data = {
            "title": "Django Documentation",
            "url": "https://docs.djangoproject.com/",
            "description": "Official Django documentation",
            "is_public": True,
            "tag_names": "Python, Django, python",
        }
        form=BookmarkForm(data=form_data, user=self.user)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["tag_names"], ["python", "django"])

    def test_duplicate_url_validation(self):
        Bookmark.objects.create(
            user=self.user,
            title="Existing bookmark",
            url=normalize_url("https://docs.djangoproject.com/")
        )
        form_data = {
            "title": "Another bookmark",
            "url": "https://docs.djangoproject.com/",
            "description": "Another description",
            "is_public": True,
            "tag_names": "Django",
        }
        form = BookmarkForm(data=form_data, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("url", form.errors)

    def test_duplicate_url_ignores_case_and_trailing_slash(self):
        Bookmark.objects.create(
            user=self.user,
            title="Existing bookmark",
            url="https://dup.com",
        )
        for variant in ["https://dup.com/", "HTTPS://DUP.com", "https://DUP.com/"]:
            form = BookmarkForm(
                data={"title": "x", "url": variant, "tag_names": ""},
                user=self.user,
            )
            self.assertFalse(form.is_valid(), variant)
            self.assertIn("url", form.errors)

    def test_different_user_saves_same_url(self):
        Bookmark.objects.create(
            user=self.user,
            title="bookmark",
            url="https://docs.djangoproject.com/",
        )
        user2=User.objects.create_user(
            username="bob",
            password="testpass123",
        )

        form_data = {
            "title": "Another bookmark",
            "url": "https://docs.djangoproject.com/",
            "description": "Another description",
            "is_public": True,
            "tag_names": "Django",
        }
        form=BookmarkForm(data=form_data, user=user2)
        self.assertTrue(form.is_valid())

    def test_empty_tag_names(self):
        form_data = {
            "title": "Another bookmark",
            "url": "https://docs.djangoproject.com/",
            "description": "Another description",
            "is_public": True,
            "tag_names": "",
        }
        form=BookmarkForm(data=form_data, user=self.user)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["tag_names"], [])

    def test_tags_are_saved_and_associated_with_bookmark(self):
        form_data={
            "title": "Django Documentation",
            "url": "https://docs.djangoproject.com/",
            "description": "Official Django documentation",
            "is_public": True,
            "tag_names": "Python, Django",
        }
        form=BookmarkForm(data=form_data, user=self.user)
        self.assertTrue(form.is_valid())
        form.instance.user=self.user
        bookmark=form.save()
        self.assertEqual(bookmark.tags.count(),2)
        self.assertEqual(
            set(bookmark.tags.values_list("name", flat=True)),
            {"python", "django"},
        )
    def test_tag_over_max_length_is_invalid(self):
        form = BookmarkForm(
            data={"title": "x", "url": "https://long.com", "tag_names": "x" * 101},
            user=self.user,
        )
        self.assertFalse(form.is_valid())
        self.assertIn("tag_names", form.errors)

    def test_tag_at_max_length_is_valid(self):
        form = BookmarkForm(
            data={"title": "x", "url": "https://long.com", "tag_names": "x" * 100},
            user=self.user,
        )
        self.assertTrue(form.is_valid())


    def test_save_tags_reuses_existing_tag_ignoring_case(self):
        existing_tag = Tag.objects.create(name="Python")

        form_data = {
            "title": "Python Documentation",
            "url": "https://python.org/",
            "description": "Python documentation",
            "is_public": True,
            "tag_names": "python",
        }

        form = BookmarkForm(data=form_data, user=self.user)
        self.assertTrue(form.is_valid())

        form.instance.user = self.user
        bookmark = form.save()

        self.assertEqual(bookmark.tags.count(), 1)
        self.assertEqual(
            bookmark.tags.get().pk,
            existing_tag.pk,
        )

    def test_clean_tag_names_normalizes_multiple_spaces(self):
        form = BookmarkForm(
            data={
                "title": "Test",
                "url": "https://example.com",
                "tag_names": "machine   learning",
            },
            user=self.user,
        )

        self.assertTrue(form.is_valid())
        self.assertEqual(
            form.cleaned_data["tag_names"],
            ["machine learning"],
        )

    def test_clean_tag_names_normalizes_tabs_and_newlines(self):
        form = BookmarkForm(
            data={
                "title": "Test",
                "url": "https://example.com",
                "tag_names": "machine\tlearning, deep\nlearning",
            },
            user=self.user,
        )

        self.assertTrue(form.is_valid())
        self.assertEqual(
            form.cleaned_data["tag_names"],
            ["machine learning", "deep learning"],
        )

    def test_clean_tag_names_removes_duplicates_after_normalization(self):
        form = BookmarkForm(
            data={
                "title": "Test",
                "url": "https://example.com",
                "tag_names": "machine learning, machine   learning",
            },
            user=self.user,
        )

        self.assertTrue(form.is_valid())
        self.assertEqual(
            form.cleaned_data["tag_names"],
            ["machine learning"],
        )

    def test_normalize_url_preserves_fragment(self):
        url = normalize_url("https://example.com/guide#installation")

        self.assertEqual(
            url,
            "https://example.com/guide#installation",
        )

    def test_normalize_url_distinguishes_different_fragments(self):
        first = normalize_url("https://example.com/guide#installation")
        second = normalize_url("https://example.com/guide#configuration")

        self.assertNotEqual(first, second)
class TestSearchForm(TestCase):

    def test_query_submission(self):
        form=SearchForm(data={"query":"Django"})

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["query"], "Django")

    def test_empty_query_raise_validation_error(self):
        form=SearchForm(data={"query": ""})
        self.assertFalse(form.is_valid())
        self.assertIn("query", form.errors)

    def test_maximum_length_of_query(self):
        query="a"*201
        form=SearchForm(data={"query":query})
        self.assertFalse(form.is_valid())
        self.assertIn("query", form.errors)

class TestImportBookmarksForm(TestCase):
    def test_valid_html_file_upload(self):
        html_file=SimpleUploadedFile(
            "bookmark.html",
            b"<html><body>Bookmarks</body></html>",
            content_type="text/html",
        )
        form=ImportBookmarksForm(
            files={"html_file": html_file}
        )
        self.assertTrue(form.is_valid())

    def test_invalid_file_extension(self):
        txt_file=SimpleUploadedFile(
            "bookmarks.txt",
            b"<html><body>Bookmarks</body></html>",
            content_type="text/html",
        )
        form=ImportBookmarksForm(files={"html_file":txt_file})
        self.assertFalse(form.is_valid())
        self.assertIn("html_file", form.errors)

    def test_file_size_limit(self):
        file_content=b"a"*(5*1024*1024+1)
        html_file = SimpleUploadedFile(
            "bookmarks.html",
            file_content,
            content_type="text/html",
        )
        form=ImportBookmarksForm(
            files={"html_file": html_file}
        )
        self.assertFalse(form.is_valid())
        self.assertIn("html_file", form.errors)
