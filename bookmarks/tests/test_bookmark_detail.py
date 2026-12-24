
from django.contrib.auth import get_user_model
from django.test import TestCase

from bookmarks.models import Bookmark

User = get_user_model()


class BookmarkDetailTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            password="testpass123"
        )

        self.other_user = User.objects.create_user(
            username="bob",
            password="testpass123"
        )

        self.public_bookmark = Bookmark.objects.create(
            user=self.user,
            title="Python Fundamentals",
            url="https://example.com/public/",
            description="Learn Python fundamentals",
            is_public=True
        )

        self.private_bookmark = Bookmark.objects.create(
            user=self.user,
            title="Private Django Notes",
            url="https://example.com/private/",
            description="My private notes",
            is_public=False
        )

    def test_anyone_can_view_public_bookmark(self):
        response = self.client.get(
            f"/bookmark/{self.public_bookmark.pk}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["bookmark"],
            self.public_bookmark
        )

    def test_owner_can_view_private_bookmark(self):
        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.get(
            f"/bookmark/{self.private_bookmark.pk}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["bookmark"],
            self.private_bookmark
        )

    def test_other_user_cannot_view_private_bookmark(self):
        self.client.login(
            username="bob",
            password="testpass123"
        )

        response = self.client.get(
            f"/bookmark/{self.private_bookmark.pk}/"
        )

        self.assertEqual(response.status_code, 404)

    def test_nonexistent_bookmark_returns_404(self):
        response = self.client.get("/bookmark/99999/")

        self.assertEqual(response.status_code, 404)

