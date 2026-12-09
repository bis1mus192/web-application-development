"""Контроллер передаёт объекты модели в шаблон вместо сборки HTML строками."""
from django.http import HttpResponse
from django.shortcuts import render
from .models import News


def index(request):
    # all() наследует сортировку News.Meta.ordering.
    # По заданию выводим все записи вместе с признаком публикации.
    context = {'news': News.objects.all(), 'title': 'Список новостей'}
    return render(request, 'news/index.html', context=context)


def test(request):
    # Сохранён вложенный маршрут из первой лабораторной работы.
    return HttpResponse('<h1>Тестовая страница</h1>')
