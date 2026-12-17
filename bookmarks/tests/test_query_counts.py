from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from bookmarks.models import Bookmark, Tag

User = get_user_model()

class QueryCountTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password='testpass123')
        self.client.login(username='alice', password='testpass123')

    def count(self, url):
        with CaptureQueriesContext(connection) as ctx:
            self.client.get(url)
        return len(ctx)

    def add_bookmarks(self, start, end):
        for i in range(start, end):
            b = Bookmark.objects.create(
                user=self.user, title=f'b{i}', url=f'https://x.com/{i}', is_public=True
            )
            b.tags.add(Tag.objects.get_or_create(name=f'tag{i}')[0])

    def test_public_list_queries_do_not_grow(self):
        self.add_bookmarks(0, 3)
        few = self.count('/public/')
        self.add_bookmarks(3, 10)
        self.assertEqual(few, self.count('/public/'))

    def test_my_bookmarks_queries_do_not_grow(self):
        self.add_bookmarks(0, 3)
        few = self.count('/')
        self.add_bookmarks(3, 10)
        self.assertEqual(few, self.count('/'))

    def test_users_page_queries_do_not_grow(self):
        for i in range(3):
            User.objects.create_user(f'u{i}')
        few = self.count('/users/')
        for i in range(3, 9):
            User.objects.create_user(f'u{i}')
        self.assertEqual(few, self.count('/users/'))
