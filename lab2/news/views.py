# Обработчики новостей: принимают HttpRequest и формируют HTTP-ответ.
"""Обработчики запросов лабораторной работы № 1."""

from django.http import HttpResponse
from django.shortcuts import render
from .models import News


def index(request):
    # Главная страница приложения соответствует пустому пути в news/urls.py.
    # Атрибуты запроса выводятся в терминал сервера по заданию.
    print(dir(request))
    return render(request, 'news/index.html', {'news': News.objects.order_by('pk')})


def test(request):
    # Вложенный адрес проверяет подключение маршрутов через include().
    return HttpResponse('<h1>Тестовая страница</h1>')
