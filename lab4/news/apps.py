# Конфигурация news подключается через INSTALLED_APPS в настройках проекта.
from django.apps import AppConfig


class NewsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'news'

    # Название раздела на главной странице админки.
    verbose_name = 'Новости'
