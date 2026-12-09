"""Список новостей, поиск и форма административной панели."""
from django.contrib import admin
from .models import News


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    # Поля становятся столбцами таблицы новостей.
    list_display = ('id', 'title', 'created_at', 'updated_at', 'is_published')
    # Редактирование доступно по идентификатору и названию.
    list_display_links = ('id', 'title')
    search_fields = ('title', 'content')
    list_filter = ('is_published', 'created_at')
    readonly_fields = ('created_at', 'updated_at')
    fields = ('title', 'content', 'photo', 'is_published', 'created_at', 'updated_at')


admin.site.site_header = 'Администрирование новостей'
admin.site.site_title = 'Лабораторная работа 3'
admin.site.index_title = 'Управление приложениями'
