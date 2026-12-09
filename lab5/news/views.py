"""Список новостей с категориями; JOIN устраняет повторные запросы к БД."""
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from .models import News

def home(request):
    return redirect('index')

def index(request):
    context = {'news': News.objects.select_related('category').all(), 'title': 'Список новостей'}
    return render(request, 'news/index.html', context)

def test(request):
    return HttpResponse('<h1>Тестовая страница</h1>')


def detail(request, pk):
    # Несуществующий идентификатор даёт штатный 404 вместо исключения сервера.
    item = get_object_or_404(News.objects.select_related('category'), pk=pk)
    return render(request, 'news/detail.html', {'item': item, 'title': item.title})
