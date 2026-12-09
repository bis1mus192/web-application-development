"""Список новостей с категориями; JOIN устраняет повторные запросы к БД."""
from django.http import HttpResponse
from django.shortcuts import redirect, render
from .models import News

def home(request):
    return redirect('index')

def index(request):
    context = {'news': News.objects.select_related('category').all(), 'title': 'Список новостей'}
    return render(request, 'news/index.html', context)

def test(request):
    return HttpResponse('<h1>Тестовая страница</h1>')
