from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from bookmarks.models import Bookmark

User=get_user_model()

class BookmarkListViewTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user(
            username="alice",
            password="testpass123"
        )
        self.client.login(
            username="alice",
            password="testpass123"
        )
        self.bookmark=Bookmark.objects.create(
            user=self.user,
            title="Test bookmark",
            url="https://roadmap.sh/python",
        )
    def test_authenticated_user_can_see_bookmark_list(self):
        response=self.client.get(reverse("bookmark_list"))
        self.assertEqual(response.status_code, 200)

    def test_users_bookmarks_appear(self):
        response=self.client.get(reverse("bookmark_list"))
        self.assertIn(self.bookmark, response.context["bookmarks"])

    def test_user_data_isolation(self):
        user2=User.objects.create_user(
            username="bob",
            password="testpass123"
        )
        bookmark2=Bookmark.objects.create(
            user=user2,
            title="bob's bookmark",
            url="https://htmx.org/",
        )
        response=self.client.get(reverse("bookmark_list"))
        self.assertNotIn(bookmark2, response.context["bookmarks"])



