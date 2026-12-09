# Данные каталога и выборка книг после 2000 года передаются в HTML-шаблон.
from django.shortcuts import render
from .models import Book


def index(request):
    return render(request, 'library/index.html', {
        'books': Book.objects.order_by('pk'),
        'modern_books': Book.objects.filter(year__gt=2000).order_by('year', 'pk'),
    })
