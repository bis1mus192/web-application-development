"""Проверки поведения шаблона и реальных форм админки на отдельной тестовой базе."""
from datetime import datetime, timezone
from io import BytesIO, StringIO
from tempfile import TemporaryDirectory
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image
from .models import News


class TemplateTests(TestCase):
    def test_context_order_and_date_format(self):
        old = News.objects.create(title='Старая')
        new = News.objects.create(title='Новая')
        News.objects.filter(pk=old.pk).update(created_at=datetime(2026, 1, 1, tzinfo=timezone.utc))
        News.objects.filter(pk=new.pk).update(created_at=datetime(2026, 12, 9, 9, 30, tzinfo=timezone.utc))
        response = self.client.get('/news/')
        self.assertTemplateUsed(response, 'news/index.html')
        self.assertEqual(response.context['title'], 'Список новостей')
        self.assertEqual(list(response.context['news']), [new, old])
        # 09:30 UTC отображается как 12:30 в Europe/Moscow.
        self.assertContains(response, '2026-12-09 12:30:00')

    def test_empty_list(self):
        self.assertContains(self.client.get('/news/'), 'Новостей пока нет')

    def test_html_is_escaped_and_photo_is_optional(self):
        News.objects.create(title='<script>alert(1)</script>', content='<b>Текст</b>\nСтрока 2')
        response = self.client.get('/news/')
        self.assertContains(response, '&lt;script&gt;')
        self.assertContains(response, '&lt;b&gt;Текст&lt;/b&gt;<br>Строка 2', html=False)
        self.assertNotContains(response, '<script>alert(1)</script>')
        self.assertNotContains(response, 'class="photo"')

    def test_same_date_uses_pk_for_stable_order(self):
        first = News.objects.create(title='Первая')
        second = News.objects.create(title='Вторая')
        News.objects.update(created_at=datetime(2026, 12, 9, tzinfo=timezone.utc))
        self.assertEqual(list(News.objects.all()), [second, first])


class AdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # Этот пароль существует только в автоматически удаляемой тестовой базе.
        cls.user = get_user_model().objects.create_superuser('test-editor', password='Test-only-7391!')

    def setUp(self):
        self.media = TemporaryDirectory()
        self.settings_override = override_settings(MEDIA_ROOT=self.media.name)
        self.settings_override.enable()
        self.addCleanup(self.media.cleanup)
        self.addCleanup(self.settings_override.disable)
        self.client.force_login(self.user)

    def test_login_required_and_password_login(self):
        self.client.logout()
        response = self.client.get(reverse('admin:news_news_changelist'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)
        self.assertTrue(self.client.login(username='test-editor', password='Test-only-7391!'))
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 200)

    def test_russian_labels_and_edit_links(self):
        item = News.objects.create(title='Проверка ссылок')
        response = self.client.get(reverse('admin:news_news_changelist'))
        self.assertContains(response, 'Наименование')
        self.assertContains(response, 'Дата публикации')
        self.assertContains(response, 'Опубликовано')
        # В строке должны быть две ссылки изменения: id и title.
        url = reverse('admin:news_news_change', args=[item.pk])
        self.assertContains(response, f'href="{url}"', count=2)
        self.assertEqual(News._meta.verbose_name_plural, 'Новости')

    def test_search_title_and_content_and_filter(self):
        one = News.objects.create(title='Уникальный заголовок', is_published=True)
        two = News.objects.create(title='Вторая', content='Секретное слово', is_published=False)
        url = reverse('admin:news_news_changelist')
        for term, expected in [('Уникальный', one), ('Секретное', two)]:
            response = self.client.get(url, {'q': term})
            self.assertEqual(list(response.context['cl'].queryset), [expected])
        response = self.client.get(url, {'is_published__exact': '0'})
        self.assertEqual(list(response.context['cl'].queryset), [two])

    def test_add_edit_delete_without_photo(self):
        # Проверяем POST формы админки, а не только вызов ORM.
        response = self.client.post(reverse('admin:news_news_add'), {
            'title': 'Добавлено без фото', 'content': '', 'is_published': 'on', '_save': 'Сохранить'})
        self.assertEqual(response.status_code, 302)
        item = News.objects.get(title='Добавлено без фото')
        self.assertFalse(item.photo)
        response = self.client.post(reverse('admin:news_news_change', args=[item.pk]), {
            'title': 'Изменено без фото', 'content': 'Новый текст', '_save': 'Сохранить'})
        self.assertEqual(response.status_code, 302)
        item.refresh_from_db()
        self.assertEqual(item.title, 'Изменено без фото')
        self.assertFalse(item.is_published)
        response = self.client.post(reverse('admin:news_news_delete', args=[item.pk]), {'post': 'yes'})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(News.objects.filter(pk=item.pk).exists())

    def test_upload_photo_through_admin(self):
        buffer = BytesIO()
        Image.new('RGB', (20, 20), '#24574e').save(buffer, 'PNG')
        upload = SimpleUploadedFile('test.png', buffer.getvalue(), content_type='image/png')
        response = self.client.post(reverse('admin:news_news_add'), {
            'title': 'Новость с фото', 'content': 'Иллюстрация', 'photo': upload, 'is_published': 'on'})
        self.assertEqual(response.status_code, 302)
        item = News.objects.get(title='Новость с фото')
        self.assertTrue(item.photo.storage.exists(item.photo.name))
        self.assertContains(self.client.get('/news/'), item.photo.url)

    def test_required_title(self):
        response = self.client.post(reverse('admin:news_news_add'), {'title': '', 'content': ''})
        self.assertEqual(response.status_code, 200)
        self.assertIn('title', response.context['adminform'].form.errors)
        self.assertEqual(News.objects.count(), 0)

    def test_seed_does_not_change_existing_records(self):
        News.objects.create(title='Моя новость')
        call_command('seed_demo', stdout=StringIO())
        self.assertEqual(list(News.objects.values_list('title', flat=True)), ['Моя новость'])

    def test_seed_creates_ordered_news_and_photo_once(self):
        call_command('seed_demo', stdout=StringIO())
        items = list(News.objects.all())
        self.assertEqual(len(items), 4)
        self.assertEqual(items[0].title, 'Админка на русском языке')
        self.assertTrue(items[0].photo.storage.exists(items[0].photo.name))
        dates = [item.created_at for item in items]
        self.assertTrue(all(left > right for left, right in zip(dates, dates[1:])))
        call_command('seed_demo', stdout=StringIO())
        self.assertEqual(News.objects.count(), 4)
