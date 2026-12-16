from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from bookmarks.models import Bookmark

User=get_user_model()

class ImportBookmarkTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user(
            username="alice",
            password="testpassword123"
        )
        self.client.force_login(self.user)
        self.url=reverse("import_bookmarks")

    def create_html_file(self, content):
        return SimpleUploadedFile(
            "bookmarks.html",
            content.encode("utf-8"),
            content_type="text/html",
        )
    def test_import_page_loads(self):
        response=self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_import_creates_bookmarks(self):
        html = """
        <html>
            <a href="https://docs.djangoproject.com/">
                Django Documentation
            </a>
            <a href="https://www.python.org/">
                Python
            </a>
        </html>
        """
        response=self.client.post(
            self.url,
            {"html_file": self.create_html_file(html)}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Bookmark.objects.filter(user=self.user).count(), 2)
    def test_imported_bookmarks_are_private(self):
        html="""
        <a href="https://www.python.org/">Python</a>
        """
        self.client.post(
            self.url,
            {"html_file": self.create_html_file(html)}
        )

        bookmark=Bookmark.objects.get(user=self.user)
        self.assertFalse(bookmark.is_public)

    def test_existing_bookmark_is_skipped(self):
        Bookmark.objects.create(
            user=self.user,
            title="Python",
            url="https://www.python.org/",
        )
        html = """
        <a href="https://www.python.org/">Python</a>
        """
        self.client.post(
            self.url,
            {"html_file": self.create_html_file(html)}
        )
        self.assertEqual(
            Bookmark.objects.filter(user=self.user).count(),
            1
        )

    def test_invalid_urls_re_skipped(self):
        html = """
        <a href="javascript:alert('hello')">Invalid</a>
        <a href="mailto:test@example.com">Email</a>
        <a href="https://www.python.org/">Python</a>
        """
        self.client.post(
            self.url,
            {"html_file": self.create_html_file(html)}
        )
        self.assertEqual(
            Bookmark.objects.filter(user=self.user).count(), 1
        )

    def test_unauthenticated_user_cannot_import(self):
        self.client.logout()

        response=self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)