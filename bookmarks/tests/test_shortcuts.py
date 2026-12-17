from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class ShortcutMarkupTests(TestCase):
    def setUp(self):
        User.objects.create_user("alice", password="testpass123")

    def test_logged_in_page_has_htmx_shortcuts(self):
        self.client.login(username="alice", password="testpass123")
        response = self.client.get(reverse("public_bookmarks"))

        self.assertContains(response, "shortcuts.js")
        self.assertContains(response, f'hx-get="{reverse("create_bookmark")}"')
        self.assertContains(response, "key=='n'")
        self.assertContains(response, 'id="nav-search"')

    def test_anonymous_page_has_no_create_shortcut(self):
        response = self.client.get(reverse("public_bookmarks"))

        self.assertNotContains(response, "key=='n'")
        self.assertContains(response, 'id="nav-search"')