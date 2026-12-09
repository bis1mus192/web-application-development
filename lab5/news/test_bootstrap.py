"""Функциональные проверки новых тегов, полной новости и безопасного вывода."""
from django.test import TestCase
from django.urls import reverse
from .models import Category, News

class BootstrapTests(TestCase):
    def setUp(self):
        category = Category.objects.create(title='Культура')
        self.item = News.objects.create(title='Первая', content=' '.join(f'слово{i}' for i in range(70)), category=category)
        News.objects.create(title='Вторая', content='Короткий текст', category=category)

    def test_tags_and_fallback(self):
        response = self.client.get(reverse('index'))
        for value in ['bootstrap@5.3.9', 'text-danger', 'text-success', '№ 1', '№ 2',
                      'Последние новости', 'Сейчас:', 'placeholder.svg', 'Категория:']:
            self.assertContains(response, value)

    def test_preview_and_detail(self):
        response = self.client.get(reverse('index'))
        self.assertContains(response, 'слово49')
        self.assertNotContains(response, 'слово50')
        detail = self.client.get(self.item.get_absolute_url())
        self.assertContains(detail, 'слово69')
        self.assertContains(response, self.item.get_absolute_url())

    def test_missing_detail(self):
        self.assertEqual(self.client.get(reverse('news_detail', args=[99999])).status_code, 404)

    def test_detail_escape(self):
        self.item.content = '<script>alert(1)</script>'
        self.item.save()
        self.assertContains(self.client.get(self.item.get_absolute_url()), '&lt;script&gt;')

    def test_home(self):
        self.assertRedirects(self.client.get('/'), reverse('index'))
