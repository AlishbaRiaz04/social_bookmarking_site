from unittest.mock import patch

from django.db import IntegrityError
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

class EditBookmarkTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            password="testpass123"
        )

        self.client.login(
            username="alice",
            password="testpass123"
        )

        self.bookmark = Bookmark.objects.create(                user=self.user,
            title="Python Roadmap",
            url="https://roadmap.sh/python",
            description="Learn Python",
            is_public=False
        )

    def test_owner_can_access_edit_page(self):
        response = self.client.get(
            reverse("edit_bookmark", args=[self.bookmark.pk])
        )

        self.assertEqual(response.status_code, 200)

    def test_owner_can_update_bookmark(self):
        response = self.client.post(
            reverse("edit_bookmark", args=[self.bookmark.pk]),
            {
                "title": "Updated Python Roadmap",
                "url": "https://roadmap.sh/python",
                "description": "Updated description",
                "is_public": True,
                "tag_names": "python, django, backend",
            }
        )

        self.bookmark.refresh_from_db()

        self.assertRedirects(response, reverse("bookmark_list"))
        self.assertEqual(self.bookmark.title, "Updated Python Roadmap")
        self.assertEqual(self.bookmark.description, "Updated description")
        self.assertTrue(self.bookmark.is_public)

        tag_names = list(
            self.bookmark.tags.values_list("name", flat=True)
        )
        self.assertCountEqual(
            tag_names,
            ["python", "django", "backend"]
        )

    def test_user_cannot_edit_another_users_bookmark(self):
        bob = User.objects.create_user(
            username="bob",
            password="testpass123"
        )

        self.client.logout()
        self.client.login(
            username="bob",
            password="testpass123"
        )

        response = self.client.get(
            reverse("edit_bookmark", args=[self.bookmark.pk])
        )

        self.assertEqual(response.status_code, 404)

class DeleteBookmarkTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            password="testpass123"
        )

        self.client.login(
            username="alice",
            password="testpass123"
            )

        self.bookmark = Bookmark.objects.create(
            user=self.user,
            title="Python Roadmap",
            url="https://roadmap.sh/python",
            description="Learn Python",
            is_public=False
        )
    def test_owner_can_delete_bookmark(self):
        response=self.client.post(
            reverse("delete_bookmark", args=[self.bookmark.pk])
        )
        self.assertRedirects(response, reverse("bookmark_list"))
        self.assertFalse(
            Bookmark.objects.filter(pk=self.bookmark.pk).exists())

    def test_get_request_does_not_delete_bookmark(self):
        response = self.client.get(
            reverse("delete_bookmark", args=[self.bookmark.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Bookmark.objects.filter(pk=self.bookmark.pk).exists())

    def test_user_cannot_delete_another_users_bookmark(self):
        User.objects.create_user(
            username="bob",
            password="testpass123"
        )
        self.client.logout()
        self.client.login(
            username="bob",
            password="testpass123"
        )
        response = self.client.post(
            reverse("delete_bookmark", args=[self.bookmark.pk])
        )
        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Bookmark.objects.filter(pk=self.bookmark.pk).exists()
        )

class PublicBookmarkTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user(
            username="alice",
            password="testpass123"
        )
        self.public_bookmark=Bookmark.objects.create(
            user=self.user,
            title="Python Roadmap",
            url="https://roadmap.sh/python",
            is_public=True
        )
        self.private_bookmark=Bookmark.objects.create(
            user=self.user,
            title="Private Notes",
            url="https://example.com/private",
            is_public=False,
        )

    def test_anonymous_user_can_access_public_bookmarks(self):
        response=self.client.get(
            reverse("public_bookmarks")
        )
        self.assertEqual(response.status_code, 200)

    def test_public_bookmarks_appear(self):
        response=self.client.get(
            reverse("public_bookmarks")
        )
        self.assertIn(
            self.public_bookmark,
            response.context["bookmarks"]
        )
    def test_private_bookmarks_do_not_appear(self):
        response=self.client.get(
            reverse("public_bookmarks")
        )
        self.assertNotIn(
            self.private_bookmark,
            response.context["bookmarks"]
        )

class DetailPageActionsTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password='testpass123')
        self.bob = User.objects.create_user('bob', password='testpass123')
        self.bookmark = Bookmark.objects.create(
            user=self.alice, title='Alice page', url='https://alice.example.com', is_public=True,
        )
        self.url = reverse('bookmark_detail', args=[self.bookmark.pk])
        self.edit_url = reverse('edit_bookmark', args=[self.bookmark.pk])
        self.follow_url = reverse('follow_user', args=[self.alice.profile.pk])

    def test_owner_sees_edit_delete_and_no_follow(self):
        self.client.login(username='alice', password='testpass123')
        response = self.client.get(self.url)
        self.assertContains(response, self.edit_url)
        self.assertContains(response, reverse('delete_bookmark', args=[self.bookmark.pk]))
        self.assertNotContains(response, self.follow_url)
        self.assertContains(response, 'Back to My Bookmarks')

    def test_other_user_sees_follow_but_no_edit(self):
        self.client.login(username='bob', password='testpass123')
        response = self.client.get(self.url)
        self.assertContains(response, self.follow_url)
        self.assertNotContains(response, self.edit_url)
        self.assertContains(response, 'Back to Explore')

    def test_other_user_sees_unfollow_when_already_following(self):
        self.bob.profile.following.add(self.alice.profile)
        self.client.login(username='bob', password='testpass123')
        response = self.client.get(self.url)
        self.assertContains(response, reverse('unfollow_user', args=[self.alice.profile.pk]))

    def test_visitor_sees_login_prompt(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Log in')
        self.assertNotContains(response, self.edit_url)
        self.assertNotContains(response, self.follow_url)

    def test_private_bookmark_hidden_from_others(self):
        self.bookmark.is_public = False
        self.bookmark.save()
        self.client.login(username='bob', password='testpass123')
        self.assertEqual(self.client.get(self.url).status_code, 404)

class CreateBookmarkTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            password="testpass123"
        )
        self.client.login(
            username="alice",
            password="testpass123"
        )

    @patch("bookmarks.views.Bookmark.save")
    def test_duplicate_url_integrity_error_shows_form_error(self, mock_save):
        error = IntegrityError("duplicate key value violates unique constraint")

        diagnostic = type(
            "Diagnostic",
            (),
            {"constraint_name": "unique_bookmark_per_user"}
        )()

        cause = Exception("database error")
        cause.diag = diagnostic
        error.__cause__ = cause

        mock_save.side_effect = error

        response = self.client.post(
            reverse("create_bookmark"),
            {
                "title": "Python Documentation",
                "url": "https://python.org/",
                "description": "Python documentation",
                "is_public": True,
                "tag_names": "",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("url", response.context["form"].errors)
        self.assertContains(response, "You have already bookmarked this URL.")

    @patch("bookmarks.views.Bookmark.save")
    def test_unrelated_integrity_error_is_reraised(self, mock_save):
        mock_save.side_effect = IntegrityError("unrelated constraint")

        with self.assertRaises(IntegrityError):
            self.client.post(
                reverse("create_bookmark"),
                {
                    "title": "Python Documentation",
                    "url": "https://python.org/",
                    "description": "Python documentation",
                    "is_public": True,
                    "tag_names": "",
                }
            )






