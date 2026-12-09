"""Вариант 8: один альбом содержит несколько песен со своим порядком."""
from datetime import timedelta
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

class Album(models.Model):
    title = models.CharField('Название', max_length=150)
    year = models.PositiveSmallIntegerField('Год выпуска', validators=[MinValueValidator(1), MaxValueValidator(9999)])
    cover = models.ImageField('Обложка', upload_to='covers/%Y/%m/', blank=True)
    artist = models.CharField('Исполнитель', max_length=150)

    class Meta:
        verbose_name = 'Альбом'
        verbose_name_plural = 'Альбомы'
        ordering = ['-year', 'title', 'pk']

    def __str__(self):
        return f'{self.artist} - {self.title} ({self.year})'

class Song(models.Model):
    # Песня всегда принадлежит альбому: NULL и пустое значение запрещены.
    # CASCADE удаляет песни вместе с альбомом; album.songs возвращает их QuerySet.
    # default не задан: пользователь выбирает существующий альбом самостоятельно.
    album = models.ForeignKey(Album, verbose_name='Альбом', on_delete=models.CASCADE,
                              related_name='songs', null=False, blank=False)
    title = models.CharField('Название', max_length=150)
    duration = models.DurationField('Длительность', validators=[MinValueValidator(timedelta(seconds=1))],
                                    help_text='Формат ЧЧ:ММ:СС, например 00:03:45.')
    track_number = models.PositiveSmallIntegerField('Номер трека', default=1, validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = 'Песня'
        verbose_name_plural = 'Песни'
        ordering = ['track_number', 'pk']
        # Один номер нельзя присвоить двум песням в пределах одного альбома.
        constraints = [models.UniqueConstraint(fields=['album', 'track_number'], name='unique_album_track')]

    def __str__(self):
        return f'{self.track_number}. {self.title}'
