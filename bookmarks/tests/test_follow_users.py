
from django.test import TestCase
from django.contrib.auth import get_user_model
from bookmarks.models import Profile
from django.urls import reverse

User = get_user_model()


class FollowUserTests(TestCase):

    def setUp(self):
        self.alice = User.objects.create_user(
            username="alice",
            password="testpass123"
        )
        self.bob = User.objects.create_user(
            username="bob",
            password="testpass123"
        )

        self.alice_profile = self.alice.profile
        self.bob_profile = self.bob.profile

    def test_user_can_follow_another_user(self):
        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/follow/{self.bob_profile.pk}/"
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(
            self.bob_profile,
            self.alice_profile.following.all()
        )

    def test_user_can_unfollow_another_user(self):
        self.alice_profile.following.add(self.bob_profile)

        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/unfollow/{self.bob_profile.pk}/"
        )

        self.assertEqual(response.status_code, 302)
        self.assertNotIn(
            self.bob_profile,
            self.alice_profile.following.all()
        )

    def test_user_cannot_follow_themselves(self):
        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/follow/{self.alice_profile.pk}/"
        )

        self.assertEqual(response.status_code, 302)
        self.assertNotIn(
            self.alice_profile,
            self.alice_profile.following.all()
        )

    def test_discover_users_excludes_current_user(self):
        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.get("/users/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            self.bob_profile,
            response.context["page_obj"]
        )
        self.assertNotIn(
            self.alice_profile,
            response.context["page_obj"]
        )


    def test_htmx_follow_returns_unfollow_button(self):
        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/follow/{self.bob_profile.pk}/",
            HTTP_HX_REQUEST="true"
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Unfollow")
        self.assertIn(
            self.bob_profile,
            self.alice_profile.following.all()
        )

    def test_htmx_unfollow_returns_follow_button(self):
        self.alice_profile.following.add(self.bob_profile)

        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/unfollow/{self.bob_profile.pk}/",
            HTTP_HX_REQUEST="true"
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Follow")
        self.assertNotContains(response, "Unfollow")
        self.assertNotIn(
            self.bob_profile,
            self.alice_profile.following.all()
        )

    def test_htmx_follow_returns_updated_button(self):
        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/follow/{self.bob_profile.pk}/",
            HTTP_HX_REQUEST="true"
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "bookmarks/partials/follow_button.html"
        )
        self.assertContains(response, "Unfollow")

        self.assertTrue(
            self.alice_profile.following.filter(
                pk=self.bob_profile.pk
            ).exists()
        )

    def test_htmx_unfollow_returns_updated_button(self):
        self.alice_profile.following.add(self.bob_profile)

        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/unfollow/{self.bob_profile.pk}/",
            HTTP_HX_REQUEST="true"
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "bookmarks/partials/follow_button.html"
        )
        self.assertContains(response, "Follow")

        self.assertFalse(
            self.alice_profile.following.filter(
                pk=self.bob_profile.pk
            ).exists()
        )
    def test_follow_htmx_response_shows_unfollow_button(self):
        self.client.login(username="alice", password="testpass123")

        response = self.client.post(
            f"/follow/{self.bob_profile.pk}/",
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Unfollow")

    def test_unfollow_htmx_response_shows_follow_button(self):
        self.alice_profile.following.add(self.bob_profile)
        self.client.login(username="alice", password="testpass123")

        response = self.client.post(
            f"/unfollow/{self.bob_profile.pk}/",
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, ">Follow<")

    def test_follow_user_recreates_missing_profile(self):
        self.alice.profile.delete()

        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/follow/{self.bob_profile.pk}/"
        )

        self.assertEqual(response.status_code, 302)

        alice_profile = Profile.objects.get(user=self.alice)

        self.assertTrue(
            alice_profile.following.filter(
                pk=self.bob_profile.pk
            ).exists()
        )

    def test_unfollow_user_recreates_missing_profile(self):
        self.alice.profile.delete()

        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/unfollow/{self.bob_profile.pk}/"
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Profile.objects.filter(user=self.alice).exists()
        )

    def test_follow_missing_profile_with_htmx(self):
        self.alice.profile.delete()

        self.client.login(
            username="alice",
            password="testpass123"
        )

        response = self.client.post(
            f"/follow/{self.bob_profile.pk}/",
            HTTP_HX_REQUEST="true"
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Unfollow")
        self.assertTrue(
            Profile.objects.filter(user=self.alice).exists()
        )