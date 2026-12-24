from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from bookmarks.models import Bookmark, Profile

User = get_user_model()

class BookmarkPaginationTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user(
            username="alice",
            password="testpass123"
        )
        self.client.force_login(self.user)

        for i in range(12):
            Bookmark.objects.create(
                user=self.user,
                title=f"Bookmark {i}",
                url=f"https://example.com/{i}",
            )
    def test_second_page_contains_remaining_bookmarks(self):
        response=self.client.get(
            reverse("bookmark_list"),
            {"page": 2}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 2)

    def test_invalid_page_returns_last_page(self):
        response=self.client.get(
            reverse("bookmark_list"),
            {"page": 999}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].number, 2)


class SearchPaginationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="bob",
            password="testpassword123"
        )

        for i in range(12):
            Bookmark.objects.create(
                user=self.user,
                title=f"Django Bookmark {i}",
                url=f"https://example.com/django/{i}",
                is_public=True,
            )

        # This private bookmark must not appear in search results.
        Bookmark.objects.create(
            user=self.user,
            title="Django Private Bookmark",
            url="https://example.com/private/",
            is_public=False,
        )

    def test_search_first_page_contains_ten_results(self):
        response = self.client.get(
            reverse("search_bookmarks"),
            {"query": "Django"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 10)

    def test_search_second_page_contains_remaining_results(self):
        response = self.client.get(
            reverse("search_bookmarks"),
            {"query": "Django", "page": 2}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 2)

    def test_search_pagination_preserves_query(self):
        response = self.client.get(
            reverse("search_bookmarks"),
            {"query": "Django", "page": 2}
        )

        self.assertEqual(
            response.context["search_query"],
            "Django"
        )
        self.assertContains(
            response,
            "query=Django&page=1"
        )

    def test_private_bookmarks_are_excluded(self):
        response = self.client.get(
            reverse("search_bookmarks"),
            {"query": "Django"}
        )

        self.assertEqual(
            response.context["page_obj"].paginator.count,
            12
        )


class SharedFeedPaginationTests(TestCase):
    def setUp(self):
        self.viewer = User.objects.create_user(
            username="viewer",
            password="testpassword123"
        )
        self.followed_user = User.objects.create_user(
            username="followed",
            password="testpassword123"
        )
        self.unfollowed_user = User.objects.create_user(
            username="unfollowed",
            password="testpassword123"
        )

        self.viewer_profile, _ = Profile.objects.get_or_create(
            user=self.viewer
        )
        self.followed_profile, _ = Profile.objects.get_or_create(
            user=self.followed_user
        )
        self.unfollowed_profile, _ = Profile.objects.get_or_create(
            user=self.unfollowed_user
        )

        self.viewer_profile.following.add(self.followed_profile)

        self.client.force_login(self.viewer)

        # Create 12 public bookmarks from the followed user.
        for i in range(12):
            Bookmark.objects.create(
                user=self.followed_user,
                title=f"Public Bookmark {i}",
                url=f"https://example.com/public/{i}",
                is_public=True
            )

        # This private bookmark must not appear in the feed.
        Bookmark.objects.create(
            user=self.followed_user,
            title="Private Bookmark",
            url="https://example.com/private/",
            is_public=False
        )

        # This bookmark must not appear because the viewer doesn't
        # follow this user.
        Bookmark.objects.create(
            user=self.unfollowed_user,
            title="Unfollowed User Bookmark",
            url="https://example.com/unfollowed/",
            is_public=True
        )

    def test_shared_feed_first_page_contains_ten_bookmarks(self):
        response = self.client.get(reverse("shared_feed"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 10)
        self.assertEqual(
            response.context["page_obj"].paginator.count,
            12
        )

    def test_shared_feed_second_page_contains_remaining_bookmarks(self):
        response = self.client.get(
            reverse("shared_feed"),
            {"page": 2}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 2)

    def test_shared_feed_excludes_private_and_unfollowed_bookmarks(self):
        response = self.client.get(reverse("shared_feed"))

        page_obj = response.context["page_obj"]

        self.assertEqual(page_obj.paginator.count, 12)

        for bookmark in page_obj:
            self.assertTrue(bookmark.is_public)
            self.assertEqual(bookmark.user, self.followed_user)

class DiscoverUsersPaginationTests(TestCase):
    def setUp(self):
        self.viewer = User.objects.create_user(
            username="viewer",
            password="testpassword123"
        )
        self.client.force_login(self.viewer)

        for i in range(12):
            User.objects.create_user(
                username=f"user{i:02d}",
                password="testpassword123"
            )

    def test_discover_users_first_page_contains_ten_users(self):
        response = self.client.get(reverse("discover_users"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 10)
        self.assertEqual(
            response.context["page_obj"].paginator.count,
            12
        )

    def test_discover_users_second_page_contains_remaining_users(self):
        response = self.client.get(
            reverse("discover_users"),
            {"page": 2}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 2)

    def test_discover_users_excludes_current_user(self):
        response = self.client.get(reverse("discover_users"))

        displayed_users = [
            profile.user for profile in response.context["page_obj"]
        ]

        self.assertNotIn(self.viewer, displayed_users)

    def test_discover_users_shows_public_bookmark_count(self):
        public_user = User.objects.get(username="user00")
        private_user = User.objects.get(username="user01")

        Bookmark.objects.create(
            user=public_user,
            title="Public 1",
            url="https://example.com/public-1",
            is_public=True,
        )
        Bookmark.objects.create(
            user=public_user,
            title="Public 2",
            url="https://example.com/public-2",
            is_public=True,
        )
        Bookmark.objects.create(
            user=public_user,
            title="Private",
            url="https://example.com/private",
            is_public=False,
        )
        Bookmark.objects.create(
            user=private_user,
            title="Private only",
            url="https://example.com/private-only",
            is_public=False,
        )

        response = self.client.get(reverse("discover_users"))

        profiles = {
            profile.user.username: profile
            for profile in response.context["page_obj"]
        }

        self.assertEqual(profiles["user00"].public_bookmark_count, 2)
        self.assertEqual(profiles["user01"].public_bookmark_count, 0)
        self.assertEqual(profiles["user02"].public_bookmark_count, 0)
        self.assertContains(response, "Public bookmarks: 2")
        self.assertContains(response, "Public bookmarks: 0")