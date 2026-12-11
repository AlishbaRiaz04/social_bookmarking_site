from django.contrib.auth import get_user_model
from django.test import TestCase
from django.db import IntegrityError
from bookmarks.models import Bookmark, Tag, Profile

User = get_user_model()
class TestBookmark(TestCase):

    def test_bookmark_creation(self):
        user=User.objects.create_user(
            username="alice",
            password="testpass123",
        )
        bookmark=Bookmark.objects.create(
            title="Test bookmark",
            url="https://example.com/bookmark/",
            is_public=True,
            user=user
        )
        tag=Tag.objects.create(name="python")
        bookmark.tags.add(tag)
        self.assertEqual(bookmark.title, "Test bookmark")
        self.assertEqual(bookmark.user, user)
        self.assertIn(tag, bookmark.tags.all())

    def test_bookmark_default_visibility(self):
        user=User.objects.create_user(
            username="bob",
            password="testpass123",
        )
        bookmark=Bookmark.objects.create(
            title="Test bookmark",
            url="https://example.com/bookmark/",
            user=user
        )
        self.assertFalse(bookmark.is_public)

    def test_str_method_of_bookmark(self):
        user=User.objects.create_user(
            username="bulb",
            password="testpass123",
        )
        bookmark=Bookmark.objects.create(
            title="Test bookmark",
            url="https://example.com/bookmark/",
            user=user
        )
        self.assertEqual(str(bookmark), "Test bookmark")

    def test_user_cannot_save_same_url_twice(self):
        user=User.objects.create_user(
            username="jam",
            password="testpass123",
        )
        bookmark = Bookmark.objects.create(
            title="Test bookmark",
            url="https://example.com/bookmark/",
            user=user
        )

        with self.assertRaises(IntegrityError):
            Bookmark.objects.create(
                title="Second bookmark",
                url="https://example.com/bookmark/",
                user=user
            )

    def test_different_users_can_save_same_url(self):
        user1=User.objects.create_user(
            username="sami",
            password="testpass123",
        )
        user2=User.objects.create_user(
            username="jam",
            password="testpass123",
        )
        bookmark1=Bookmark.objects.create(
            title="Test bookmark",
            url="https://example.com/bookmark/",
            user=user1
        )
        bookmark2=Bookmark.objects.create(
            title="Test bookmark",
            url="https://example.com/bookmark/",
            user=user2
        )
        self.assertEqual(Bookmark.objects.count(), 2)
