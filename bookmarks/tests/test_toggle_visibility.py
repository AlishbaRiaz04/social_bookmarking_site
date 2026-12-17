from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from bookmarks.models import Bookmark

User = get_user_model()


class ToggleVisibilityTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="testpass123")
        self.bob = User.objects.create_user("bob", password="testpass123")
        self.bookmark = Bookmark.objects.create(
            user=self.alice, title="Mine", url="https://mine.example.com", is_public=False
        )
        self.url = reverse("toggle_visibility", args=[self.bookmark.pk])

    def test_owner_can_make_public_via_htmx(self):
        self.client.login(username="alice", password="testpass123")
        response = self.client.post(self.url, HTTP_HX_REQUEST="true")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Make private")
        self.bookmark.refresh_from_db()
        self.assertTrue(self.bookmark.is_public)

    def test_toggle_twice_returns_to_private(self):
        self.client.login(username="alice", password="testpass123")
        self.client.post(self.url, HTTP_HX_REQUEST="true")
        response = self.client.post(self.url, HTTP_HX_REQUEST="true")

        self.assertContains(response, "Make public")
        self.bookmark.refresh_from_db()
        self.assertFalse(self.bookmark.is_public)

    def test_non_htmx_post_redirects_to_list(self):
        self.client.login(username="alice", password="testpass123")
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse("bookmark_list"))

    def test_other_user_cannot_toggle(self):
        self.client.login(username="bob", password="testpass123")
        response = self.client.post(self.url, HTTP_HX_REQUEST="true")

        self.assertEqual(response.status_code, 404)
        self.bookmark.refresh_from_db()
        self.assertFalse(self.bookmark.is_public)

    def test_get_is_not_allowed(self):
        self.client.login(username="alice", password="testpass123")
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_anonymous_is_redirected_to_login(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)