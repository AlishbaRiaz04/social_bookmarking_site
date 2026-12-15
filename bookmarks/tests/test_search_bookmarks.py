
from django.test import TestCase
from django.contrib.auth import get_user_model
from bookmarks.models import Bookmark, Tag

User = get_user_model()


class SearchBookmarkTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            password="testpass123"
        )

        self.bookmark = Bookmark.objects.create(
            user=self.user,
            title="Python Fundamentals",
            url="https://example.com/public/",
            description="Python basics to become AI/ML engineer",
            is_public=True
        )

        self.tag = Tag.objects.create(name="python")
        self.bookmark.tags.add(self.tag)

    def test_search_finds_bookmark_by_title(self):
        response = self.client.get(
            "/search/",
            {"query": "Fundamentals"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.bookmark, response.context["results"])

    def test_search_finds_bookmark_by_description(self):
        response = self.client.get(
            "/search/",
            {"query": "AI/ML"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.bookmark, response.context["results"])

    def test_search_finds_bookmark_by_tag(self):
        response = self.client.get(
            "/search/",
            {"query": "python"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.bookmark, response.context["results"])

    def test_search_does_not_show_private_bookmarks(self):
        private_bookmark = Bookmark.objects.create(
            user=self.user,
            title="Private Django Notes",
            url="https://example.com/private/",
            description="My private notes",
            is_public=False
        )

        response = self.client.get(
            "/search/",
            {"query": "Django"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(private_bookmark, response.context["results"])

    def test_empty_search_returns_no_results(self):
        response = self.client.get(
            "/search/",
            {"query": ""}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["results"].count(), 0)
