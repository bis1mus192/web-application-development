# Проверки новостей выполняются Django test client без запуска браузера.
from contextlib import redirect_stdout
from io import StringIO

from django.test import SimpleTestCase
from django.urls import resolve, reverse

from . import views


class NewsRoutesTests(SimpleTestCase):
    def test_index_response_and_request_inspection(self):
        output = StringIO()
        with redirect_stdout(output):
            response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b'Hello world')
        self.assertIn('COOKIES', output.getvalue())
        self.assertIs(resolve('/news/').func, views.index)

    def test_nested_test_page(self):
        self.assertEqual(reverse('test'), '/news/test/')
        response = self.client.get('/news/test/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode('utf-8'), '<h1>Тестовая страница</h1>')

    def test_unknown_and_old_top_level_routes(self):
        self.assertEqual(self.client.get('/test/').status_code, 404)
        self.assertEqual(self.client.get('/news/missing/').status_code, 404)
