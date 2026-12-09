"""Именованные маршруты списка, полной новости и сохранённой тестовой страницы."""
from django.urls import path
from .views import index, test, detail
urlpatterns = [path('', index, name='index'), path('test/', test, name='test'),
               path('<int:pk>/', detail, name='news_detail')]
