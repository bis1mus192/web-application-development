# Проверки новостей выполняются Django test client без запуска браузера.
from contextlib import redirect_stdout
from io import StringIO
from django.test import TestCase
from .models import News


class NewsCrudTests(TestCase):
    def test_constructor_save_and_timestamps(self):
        item = News(title='Новость')
        self.assertIsNone(item.pk)
        item.save()
        self.assertIsNotNone(item.pk)
        self.assertEqual(item.id, item.pk)
        self.assertTrue(item.is_published)
        self.assertEqual(item.content, '')
        created, updated = item.created_at, item.updated_at
        item.title = 'Изменено'
        item.save()
        item.refresh_from_db()
        self.assertEqual(item.created_at, created)
        self.assertGreaterEqual(item.updated_at, updated)
        self.assertEqual(str(item), 'Изменено')

    def test_filter_get_exclude_and_delete(self):
        first = News.objects.create(title='Повтор', content='Первый')
        News.objects.create(title='Повтор', content='Второй')
        News.objects.create(title='Другая')
        self.assertEqual(News.objects.filter(title='Повтор').count(), 2)
        with self.assertRaises(News.MultipleObjectsReturned):
            News.objects.get(title='Повтор')
        with self.assertRaises(News.DoesNotExist):
            News.objects.get(pk=99999)
        self.assertEqual(News.objects.exclude(title='Повтор').count(), 1)
        pk = first.pk
        first.delete()
        self.assertFalse(News.objects.filter(pk=pk).exists())

    def test_pages(self):
        News.objects.create(title='Тестовая новость', content='Текст')
        with redirect_stdout(StringIO()):
            self.assertContains(self.client.get('/news/'), 'Тестовая новость')
        self.assertContains(self.client.get('/news/test/'), 'Тестовая страница')
