"""Адреса приложения news относительно префикса news/."""

from django.urls import path
from .views import index, test

urlpatterns = [
    path('', index, name='index'),
    path('test/', test, name='test'),
]
