from django.contrib.auth import get_user_model
from django.test import TestCase

from bookmarks.forms import BookmarkForm
from bookmarks.models import Tag, Bookmark, Profile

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
            url="https://docs.djangoproject.com/",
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
