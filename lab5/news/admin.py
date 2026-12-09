"""Админка связей: категория в списке, фильтр и изменение публикации на месте."""
from django.contrib import admin
from .models import Category, News

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'title')
    list_display_links = ('id', 'title')
    search_fields = ('title',)

@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'category', 'created_at', 'is_published')
    list_display_links = ('id', 'title')
    # Поле редактирования не входит в ссылки перехода к отдельной форме.
    list_editable = ('is_published',)
    list_filter = ('category', 'is_published', 'created_at')
    search_fields = ('title', 'content', 'category__title')
    # Категории подгружаются одним JOIN, без запроса для каждой строки.
    list_select_related = ('category',)
    readonly_fields = ('created_at', 'updated_at')
    fields = ('title', 'category', 'content', 'photo', 'is_published', 'created_at', 'updated_at')

admin.site.site_header = 'Администрирование учебного проекта'
admin.site.site_title = 'Лабораторная работа 5'
admin.site.index_title = 'Новости, категории и музыка'
