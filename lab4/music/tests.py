"""Порядок треков, ограничения БД и удаление связанных записей через админку."""
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from .models import Album, Song

class MusicTests(TestCase):
    def setUp(self):
        self.album = Album.objects.create(title='Горизонты', year=2026, artist='Ансамбль')
        for number in [3, 1, 2]:
            Song.objects.create(album=self.album, title=f'Песня {number}', track_number=number,
                                duration=timedelta(minutes=number))
        self.user = get_user_model().objects.create_superuser('editor', password=None)

    def test_order_and_reverse(self):
        self.assertEqual(list(self.album.songs.values_list('track_number', flat=True)), [1, 2, 3])

    def test_unique_track(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Song.objects.create(album=self.album, title='Дубликат', track_number=1, duration=timedelta(minutes=1))

    def test_required_album(self):
        song = Song(title='Без альбома', track_number=1, duration=timedelta(minutes=1))
        with self.assertRaises(ValidationError):
            song.full_clean()

    def test_positive_duration(self):
        song = self.album.songs.first()
        song.duration = timedelta(0)
        with self.assertRaises(ValidationError):
            song.full_clean()

    def test_catalog_prefetch(self):
        with self.assertNumQueries(2):
            response = self.client.get(reverse('music:index'))
        self.assertContains(response, 'Песня 1')

    def test_admin_create_link(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('admin:music_song_add'), {'album': self.album.pk,
            'title': 'Через админку', 'duration': '00:03:45', 'track_number': '4'})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(self.album.songs.filter(title='Через админку').exists())

    def test_admin_filter_year(self):
        self.client.force_login(self.user)
        old = Album.objects.create(title='Архив', year=2025, artist='Ансамбль')
        Song.objects.create(album=old, title='Архивный трек', track_number=1, duration=timedelta(minutes=2))
        response = self.client.get(reverse('admin:music_song_changelist'), {'album__year': '2026'})
        self.assertEqual(response.context['cl'].result_count, 3)

    def test_admin_cascade(self):
        self.client.force_login(self.user)
        other = Album.objects.create(title='Сохранить', year=2025, artist='Другой')
        Song.objects.create(album=other, title='Остаётся', track_number=1, duration=timedelta(minutes=2))
        url = reverse('admin:music_album_delete', args=[self.album.pk])
        self.assertContains(self.client.get(url), 'Песня 1')
        self.assertEqual(self.client.post(url, {'post': 'yes'}).status_code, 302)
        self.assertFalse(Song.objects.filter(album_id=self.album.pk).exists())
        self.assertTrue(other.songs.exists())
