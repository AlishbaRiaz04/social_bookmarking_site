
from django.contrib.auth import get_user_model
from django.test import TestCase

from bookmarks.models import Bookmark, Profile

User = get_user_model()


class SharedFeedTests(TestCase):

    def setUp(self):
        self.alice = User.objects.create_user(
            username="alice",
            password="testpass123"
        )
        self.bob = User.objects.create_user(
            username="bob",
            password="testpass123"
        )
        self.charlie = User.objects.create_user(
            username="charlie",
            password="testpass123"
        )

        self.alice_profile = self.alice.profile
        self.bob_profile = self.bob.profile
        self.charlie_profile = self.charlie.profile

        # Alice follows Bob, but not Charlie.
        self.alice_profile.following.add(self.bob_profile)

        self.public_bookmark = Bookmark.objects.create(
            user=self.bob,
            title="Public Python Notes",
            url="https://example.com/public/",
            description="Python learning resources",
            is_public=True
        )

        self.private_bookmark = Bookmark.objects.create(
            user=self.bob,
            title="Private Django Notes",
            url="https://example.com/private/",
            description="Private notes",
            is_public=False
        )

        self.unfollowed_bookmark = Bookmark.objects.create(
            user=self.charlie,
            title="Charlie's Python Notes",
            url="https://example.com/charlie/",
            description="Python notes",
            is_public=True
        )

    def test_shared_feed_requires_login(self):
        response = self.client.get("/feed/")

        self.assertEqual(response.status_code, 302)

    def test_feed_shows_public_bookmarks_from_followed_users(self):
        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.get("/feed/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            self.public_bookmark,
            response.context["bookmarks"]
        )

    def test_feed_does_not_show_private_bookmarks(self):
        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.get("/feed/")

        self.assertNotIn(
            self.private_bookmark,
            response.context["bookmarks"]
        )

    def test_feed_does_not_show_bookmarks_from_unfollowed_users(self):
        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.get("/feed/")

        self.assertNotIn(
            self.unfollowed_bookmark,
            response.context["bookmarks"]
        )

    def test_feed_recreates_missing_profile(self):
        self.alice.profile.delete()

        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.get("/feed/")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            Profile.objects.filter(user=self.alice).exists()
        )