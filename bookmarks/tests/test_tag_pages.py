from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from bookmarks.models import Bookmark, Tag

User = get_user_model()

class TagPageTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password='testpass123')
        self.bob = User.objects.create_user('bob', password='testpass123')
        self.tag = Tag.objects.create(name='python')
        self.public = Bookmark.objects.create(
            user=self.alice, title='Public one', url='https://a.com', is_public=True)
        self.private = Bookmark.objects.create(
            user=self.alice, title='Private one', url='https://b.com', is_public=False)
        self.public.tags.add(self.tag)
        self.private.tags.add(self.tag)
        self.url = reverse('tag_bookmarks', args=['python'])

    def titles(self, response):
        return [b.title for b in response.context['page_obj']]

    def test_visitor_sees_only_public(self):
        self.assertEqual(self.titles(self.client.get(self.url)), ['Public one'])

    def test_other_user_cannot_see_private(self):
        self.client.login(username='bob', password='testpass123')
        self.assertNotIn('Private one', self.titles(self.client.get(self.url)))

    def test_owner_sees_own_private(self):
        self.client.login(username='alice', password='testpass123')
        self.assertIn('Private one', self.titles(self.client.get(self.url)))

    def test_unknown_tag_is_404(self):
        self.assertEqual(self.client.get(reverse('tag_bookmarks', args=['nope'])).status_code, 404)