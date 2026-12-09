"""Проверки внешнего ключа, представления и реальных форм админки."""
from django.contrib.auth import get_user_model
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.urls import reverse
from .models import Category, News

class NewsTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(title='Технологии')
        self.item = News.objects.create(title='Первая новость', content='Содержание', category=self.category)
        self.user = get_user_model().objects.create_superuser('editor', password=None)

    def test_reverse_relation(self):
        self.assertEqual(list(self.category.news.all()), [self.item])

    def test_protect(self):
        with self.assertRaises(ProtectedError):
            self.category.delete()
        self.assertTrue(News.objects.filter(pk=self.item.pk).exists())

    def test_old_nullable_record(self):
        old = News.objects.create(title='Старая запись')
        self.assertIsNone(old.category_id)
        self.assertContains(self.client.get(reverse('index')), 'Не назначена')

    def test_join_avoids_n_plus_one(self):
        News.objects.create(title='Ещё запись', category=self.category)
        with self.assertNumQueries(1):
            response = self.client.get(reverse('index'))
        self.assertContains(response, 'Технологии')
        self.assertEqual(response.context['title'], 'Список новостей')

    def test_empty(self):
        News.objects.all().delete()
        self.assertContains(self.client.get(reverse('index')), 'Новостей пока нет')

    def test_html_escaped(self):
        self.item.content = '<script>alert(1)</script>'
        self.item.save()
        response = self.client.get(reverse('index'))
        self.assertNotContains(response, '<script>alert(1)</script>')
        self.assertContains(response, '&lt;script&gt;')

    def test_admin_requires_category(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('admin:news_news_add'), {'title': 'Нет категории', 'content': 'Текст'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('category', response.context['adminform'].form.errors)

    def test_admin_create_and_search(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('admin:news_news_add'),
            {'title': 'Новость через форму', 'category': self.category.pk, 'content': 'Текст', 'is_published': 'on'})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(News.objects.filter(title='Новость через форму', category=self.category).exists())
        response = self.client.get(reverse('admin:news_news_changelist'), {'q': 'через форму'})
        self.assertEqual(response.context['cl'].result_count, 1)

    def test_admin_category_filter(self):
        self.client.force_login(self.user)
        other = Category.objects.create(title='Культура')
        News.objects.create(title='Другая категория', category=other)
        response = self.client.get(reverse('admin:news_news_changelist'), {'category__id__exact': self.category.pk})
        self.assertEqual(list(response.context['cl'].result_list), [self.item])

    def test_admin_list_editable(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('admin:news_news_changelist'), {
            'form-TOTAL_FORMS': '1', 'form-INITIAL_FORMS': '1',
            'form-MIN_NUM_FORMS': '0', 'form-MAX_NUM_FORMS': '1000',
            'form-0-id': self.item.pk, '_save': 'Сохранить'})
        self.assertEqual(response.status_code, 302)
        self.item.refresh_from_db()
        self.assertFalse(self.item.is_published)
