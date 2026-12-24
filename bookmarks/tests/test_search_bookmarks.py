
from django.contrib.auth import get_user_model
from django.test import TestCase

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
        self.assertIn(self.bookmark, response.context["page_obj"])

    def test_search_finds_bookmark_by_description(self):
        response = self.client.get(
            "/search/",
            {"query": "AI/ML"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.bookmark, response.context["page_obj"])

    def test_search_finds_bookmark_by_tag(self):
        response = self.client.get(
            "/search/",
            {"query": "python"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.bookmark, response.context["page_obj"])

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
        self.assertNotIn(private_bookmark, response.context["page_obj"])

    def test_empty_search_returns_no_results(self):
        response = self.client.get(
            "/search/",
            {"query": ""}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].paginator.count, 0)


class SearchVisibilityTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="testpass123")
        self.bob = User.objects.create_user("bob", password="testpass123")
        self.private = Bookmark.objects.create(
            user=self.alice, title="Zebra secret", url="https://secret.example.com",
            description="hidden notes", is_public=False,
        )
        self.public = Bookmark.objects.create(
            user=self.alice, title="Zebra public", url="https://open.example.com",
            description="shared notes", is_public=True,
        )

    def titles(self, query, login_as=None):
        if login_as:
            self.client.login(username=login_as, password="testpass123")
        response = self.client.get("/search/", {"query": query})
        return [b.title for b in response.context["page_obj"]]

    def test_owner_finds_own_private_bookmark(self):
        self.assertIn("Zebra secret", self.titles("zebra", login_as="alice"))

    def test_other_user_cannot_find_private_bookmark(self):
        found = self.titles("zebra", login_as="bob")
        self.assertIn("Zebra public", found)
        self.assertNotIn("Zebra secret", found)

    def test_anonymous_cannot_find_private_bookmark(self):
        self.assertNotIn("Zebra secret", self.titles("zebra"))

    def test_search_matches_url(self):
        self.assertIn("Zebra public", self.titles("open.example.com"))

    def test_multiple_words_must_all_match(self):
        self.assertIn("Zebra public", self.titles("zebra shared"))
        self.assertNotIn("Zebra public", self.titles("zebra missingword"))

    def test_words_can_match_different_fields(self):
        tag = Tag.objects.create(name="python")
        self.public.tags.add(tag)
        self.assertIn("Zebra public", self.titles("zebra python"))