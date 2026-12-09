"""Русское название музыкального приложения в административной панели."""
from django.apps import AppConfig
class MusicConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'music'
    verbose_name = 'Музыка'
