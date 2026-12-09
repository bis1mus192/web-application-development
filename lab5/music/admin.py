"""Связанные песни видны в списке и внутри формы альбома."""
from django.contrib import admin
from .models import Album, Song

class SongInline(admin.TabularInline):
    model = Song
    extra = 1
    fields = ('track_number', 'title', 'duration')

@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'artist', 'year')
    list_display_links = ('id', 'title')
    list_editable = ('year',)
    list_filter = ('year',)
    search_fields = ('title', 'artist')
    inlines = [SongInline]

@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ('id', 'track_number', 'title', 'album', 'duration')
    list_display_links = ('id', 'title')
    list_editable = ('duration',)
    # Год берётся из связанной таблицы Album через ORM-путь album__year.
    list_filter = ('album__year', 'album')
    search_fields = ('title', 'album__title', 'album__artist')
    list_select_related = ('album',)
    ordering = ('track_number', 'pk')
