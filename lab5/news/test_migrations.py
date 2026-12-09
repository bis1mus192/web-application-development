"""Миграция 0003 должна сохранять новости, созданные ещё без категорий."""
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

class MigrationTests(TransactionTestCase):
    def test_existing_news_survives(self):
        executor = MigrationExecutor(connection)
        old = [('news', '0002_alter_news_options_alter_news_content_and_more')]
        executor.migrate(old)
        historical = executor.loader.project_state(old).apps.get_model('news', 'News')
        item = historical.objects.create(title='До добавления связи', content='Сохранить текст')
        try:
            executor = MigrationExecutor(connection)
            target = [('news', '0003_category_news_category')]
            executor.migrate(target)
            updated = executor.loader.project_state(target).apps.get_model('news', 'News').objects.get(pk=item.pk)
            self.assertEqual(updated.content, 'Сохранить текст')
            self.assertIsNone(updated.category_id)
        finally:
            # Возвращаем последнее состояние схемы для последующих тестов.
            executor = MigrationExecutor(connection)
            executor.migrate(executor.loader.graph.leaf_nodes())
