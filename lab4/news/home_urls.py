"""Корень сайта перенаправляет на ленту, не перехватывая адреса приложений."""
from django.urls import path
from .views import home
urlpatterns = [path('', home, name='home')]
