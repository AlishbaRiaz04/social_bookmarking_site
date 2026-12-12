from django.contrib.auth import get_user_model
from django.test import TestCase
from django.db import IntegrityError
from bookmarks.models import Bookmark, Tag, Profile

User = get_user_model()
class TestBookmark(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            password="testpass123",
        )

    def test_bookmark_creation(self):
        bookmark = Bookmark.objects.create(
            title="Test bookmark",
            url="https://example.com/bookmark/",
            is_public=True,
            user=self.user
        )
        tag = Tag.objects.create(name="python")
        bookmark.tags.add(tag)

        self.assertEqual(bookmark.title, "Test bookmark")
        self.assertEqual(bookmark.user, self.user)
        self.assertIn(tag, bookmark.tags.all())

    def test_bookmark_default_visibility(self):
        bookmark = Bookmark.objects.create(
            title="Test bookmark",
            url="https://example.com/bookmark/",
            user=self.user
        )

        self.assertFalse(bookmark.is_public)

    def test_str_method_of_bookmark(self):
        bookmark = Bookmark.objects.create(
            title="Test bookmark",
            url="https://example.com/bookmark/",
            user=self.user
        )

        self.assertEqual(str(bookmark), "Test bookmark")

    def test_user_cannot_save_same_url_twice(self):
        Bookmark.objects.create(
            title="First bookmark",
            url="https://example.com/bookmark/",
            user=self.user
        )

        with self.assertRaises(IntegrityError):
            Bookmark.objects.create(
                title="Second bookmark",
                url="https://example.com/bookmark/",
                user=self.user
            )

    def test_different_users_can_save_same_url(self):
        another_user = User.objects.create_user(
            username="jam",
            password="testpass123",
        )

        Bookmark.objects.create(
            title="First bookmark",
            url="https://example.com/bookmark/",
            user=self.user
        )
        Bookmark.objects.create(
            title="Second bookmark",
            url="https://example.com/bookmark/",
            user=another_user
        )

        self.assertEqual(Bookmark.objects.count(), 2)

class TestTag(TestCase):

    def test_tag_string_represent_its_name(self):
        tag=Tag.objects.create(
            name="python"
        )
        self.assertEqual(str(tag), "python")

    def test_tag_with_names_differing_in_capitalization_cannot_be_saved(self):
        tag=Tag.objects.create(
            name="Python"
        )
        with self.assertRaises(IntegrityError):
            Tag.objects.create(
                name="python"
            )
class TestProfile(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            password="testpass123",
        )
    def test_profile_creation_and_string_representation(self):
        profile=Profile.objects.create(
            user=self.user
        )
        self.assertEqual(profile.user, self.user)
        self.assertEqual(str(profile), "alice's profile")

    def test_follow_relationship(self):
        profile1=Profile.objects.create(
            user=self.user,
        )
        user2=User.objects.create_user(
            username="bob",
            password="testpass123"
        )
        profile2=Profile.objects.create(
            user=user2
        )
        profile1.following.add(profile2)
        self.assertIn(profile2, profile1.following.all())
        self.assertIn(profile1, profile2.followers.all())








