from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from bookmarks.models import Bookmark

User=get_user_model()

SAMPLE_EXPORT = b"""<!DOCTYPE NETSCAPE-Bookmark-file-1>
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
<DT><H3>Dev</H3>
<DL><p>
<DT><A HREF="https://a.com/" ADD_DATE="1" TAGS="Python, Django" PRIVATE="0">A site</A>
<DD>Some description of A
<DT><A HREF="https://b.com" PRIVATE="1">B site</A>
<DT><A HREF="https://c.com" TAGS="x">C site</A>
<DD>Desc C
</DL><p>
<DT><A HREF="javascript:alert(1)">bad</A>
</DL><p>"""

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

    def test_empty_html_shows_warning_message(self):
        html = "<html><head><title>Empty</title></head><body></body></html>"

        response = self.client.post(
            self.url,
            {"html_file": self.create_html_file(html)}
        )

        self.assertRedirects(response, reverse("bookmark_list"))
        messages_list = list(response.wsgi_request._messages)

        self.assertEqual(len(messages_list), 1)
        self.assertIn(
            "No bookmarks were found",
            str(messages_list[0]),
        )
        self.assertEqual(
            Bookmark.objects.filter(user=self.user).count(),
            0,
        )

class ImportTagsAndDescriptionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("alice", password="testpass123")
        self.client.login(username="alice", password="testpass123")

    def do_import(self, content=SAMPLE_EXPORT):
        return self.client.post(
            "/import/",
            {"html_file": SimpleUploadedFile("bookmarks.html", content)},
        )

    def test_description_is_only_the_dd_text(self):
        self.do_import()
        a = Bookmark.objects.get(user=self.user, url="https://a.com")
        self.assertEqual(a.description, "Some description of A")

    def test_tags_are_imported_and_lowercased(self):
        self.do_import()
        a = Bookmark.objects.get(user=self.user, url="https://a.com")
        self.assertEqual(
            sorted(a.tags.values_list("name", flat=True)), ["django", "python"]
        )

    def test_private_unless_explicitly_public(self):
        self.do_import()
        self.assertTrue(Bookmark.objects.get(url="https://a.com").is_public)
        self.assertFalse(Bookmark.objects.get(url="https://b.com").is_public)
        self.assertFalse(Bookmark.objects.get(url="https://c.com").is_public)

    def test_unsafe_links_are_skipped(self):
        self.do_import()
        self.assertEqual(Bookmark.objects.filter(user=self.user).count(), 3)

    def test_reimport_does_not_create_duplicates(self):
        self.do_import()
        self.do_import()
        self.assertEqual(Bookmark.objects.filter(user=self.user).count(), 3)

    def test_imported_tags_normalize_multiple_spaces(self):
        html = '<a href="https://example.com" TAGS="Machine   Learning">Example</a>'
        self.do_import(html.encode("utf-8"))

        bookmark = Bookmark.objects.get(user=self.user)
        self.assertEqual(
            list(bookmark.tags.values_list("name", flat=True)),
            ["machine learning"],
        )

    def test_imported_tags_normalize_tabs_and_newlines(self):
        html = '<a href="https://example.com" TAGS="Machine\tLearning, Deep\nLearning">Example</a>'
        self.do_import(html.encode("utf-8"))

        bookmark = Bookmark.objects.get(user=self.user)
        self.assertEqual(
            sorted(bookmark.tags.values_list("name", flat=True)),
            ["deep learning", "machine learning"],
        )

    def test_imported_tags_deduplicate_after_normalization(self):
        html = '<a href="https://example.com" TAGS="Machine Learning, machine   learning">Example</a>'
        self.do_import(html.encode("utf-8"))

        bookmark = Bookmark.objects.get(user=self.user)
        self.assertEqual(
            list(bookmark.tags.values_list("name", flat=True)),
            ["machine learning"],
        )
