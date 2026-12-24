from django.contrib.auth import get_user_model
from django.test import TestCase

from bookmarks.models import Profile

User = get_user_model()


class ProfileSignalTests(TestCase):
    def test_profile_is_created_when_user_is_created(self):
        user = User.objects.create_user(
            username="charlie",
            password="testpass123"
        )

        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_profile_is_not_duplicated_when_user_is_updated(self):
        user = User.objects.create_user(
            username="david",
            password="testpass123"
        )

        user.first_name = "David"
        user.save()

        self.assertEqual(Profile.objects.filter(user=user).count(), 1)