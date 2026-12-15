
from django.test import TestCase
from django.contrib.auth import get_user_model
from bookmarks.models import Profile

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

        self.alice_profile = Profile.objects.create(
            user=self.alice
        )
        self.bob_profile = Profile.objects.create(
            user=self.bob
        )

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
            response.context["profiles"]
        )
        self.assertNotIn(
            self.alice_profile,
            response.context["profiles"]
        )
