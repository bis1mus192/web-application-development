"""Обработчики запросов лабораторной работы № 1."""

from django.http import HttpResponse


def index(request):
    # Атрибуты запроса выводятся в терминал сервера по заданию.
    print(dir(request))
    return HttpResponse('Hello world')


def test(request):
    return HttpResponse('<h1>Тестовая страница</h1>')
