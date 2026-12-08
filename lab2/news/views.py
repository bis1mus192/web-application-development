"""Обработчики запросов лабораторной работы № 1."""

from django.http import HttpResponse
from django.shortcuts import render
from .models import News


def index(request):
    # Атрибуты запроса выводятся в терминал сервера по заданию.
    print(dir(request))
    return render(request, 'news/index.html', {'news': News.objects.order_by('pk')})


def test(request):
    return HttpResponse('<h1>Тестовая страница</h1>')
