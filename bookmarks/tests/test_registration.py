
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class RegistrationTests(TestCase):

    def test_registration_page_loads(self):
        response = self.client.get(reverse("register"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "registration/register.html")

    def test_user_can_register_successfully(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "alice",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            }
        )

        self.assertTrue(
            User.objects.filter(username="alice").exists()
        )
        self.assertRedirects(response, reverse("bookmark_list"))

    def test_registration_rejects_duplicate_username(self):
        User.objects.create_user(
            username="alice",
            password="ExistingPassword123!"
        )

        response = self.client.post(
            reverse("register"),
            {
                "username": "alice",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.filter(username="alice").count(), 1)

    def test_registration_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "bob",
                "password1": "StrongPassword123!",
                "password2": "DifferentPassword123!",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="bob").exists())

    def test_registration_rejects_weak_password(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "charlie",
                "password1": "123",
                "password2": "123",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="charlie").exists())
    def test_user_is_logged_in_after_signup(self):
        self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'complex-pass-123',
            'password2': 'complex-pass-123',
        })
        self.assertIn('_auth_user_id', self.client.session)

    def test_logged_in_user_is_redirected_from_register(self):
        User.objects.create_user('alice', password='testpass123')
        self.client.login(username='alice', password='testpass123')
        response = self.client.get(reverse('register'))
        self.assertRedirects(response, reverse('bookmark_list'))