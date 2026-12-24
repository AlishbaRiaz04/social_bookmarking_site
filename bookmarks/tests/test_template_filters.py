from django.test import SimpleTestCase

from bookmarks.templatetags.bookmark_filters import domain_name


class DomainNameFilterTests(SimpleTestCase):

    def test_extracts_domain_from_https_url(self):
        result = domain_name("https://docs.djangoproject.com/en/")
        self.assertEqual(result, "docs.djangoproject.com")

    def test_extracts_domain_from_http_url(self):
        result = domain_name("http://example.com/page")
        self.assertEqual(result, "example.com")

    def test_removes_www_prefix_from_domain(self):
        result = domain_name("https://www.example.com/page")
        self.assertEqual(result, "example.com")