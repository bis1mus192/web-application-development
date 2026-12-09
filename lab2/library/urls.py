# Маршрут каталога внутри префикса books/, заданного в проекте.
from django.urls import path
from .views import index

urlpatterns = [path('', index, name='books')]
