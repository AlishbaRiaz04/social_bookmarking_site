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

        self.private_only_tag = Tag.objects.create(name='secret-tag')

        self.private_only_bookmark = Bookmark.objects.create(
            user=self.alice,
            title='Secret bookmark',
            url='https://secret.com',
            is_public=False,
        )

        self.private_only_bookmark.tags.add(self.private_only_tag)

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

    def test_other_user_cannot_access_private_only_tag(self):
        self.client.login(username='bob', password='testpass123')

        url = reverse('tag_bookmarks', args=['secret-tag'])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_visitor_cannot_access_private_only_tag(self):
        url = reverse('tag_bookmarks', args=['secret-tag'])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)