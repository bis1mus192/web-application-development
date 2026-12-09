"""Каталог альбомов: prefetch_related получает песни вторым запросом на всю страницу."""
from django.shortcuts import render
from .models import Album
def index(request):
    return render(request, 'music/index.html', {'albums': Album.objects.prefetch_related('songs')})
