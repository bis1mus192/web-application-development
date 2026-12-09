# Обработчики новостей: принимают HttpRequest и формируют HTTP-ответ.
"""Обработчики запросов лабораторной работы № 1."""

from django.http import HttpResponse


def index(request):
    # Главная страница приложения соответствует пустому пути в news/urls.py.
    # Атрибуты запроса выводятся в терминал сервера по заданию.
    print(dir(request))
    return HttpResponse('Hello world')


def test(request):
    # Вложенный адрес проверяет подключение маршрутов через include().
    return HttpResponse('<h1>Тестовая страница</h1>')
