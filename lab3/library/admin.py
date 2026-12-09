# Поля таблицы, фильтры и поиск книг в административной панели.
from django.contrib import admin
from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'year', 'isbn', 'pages', 'is_available')
    list_filter = ('is_available', 'year')
    search_fields = ('title', 'author', 'isbn')
