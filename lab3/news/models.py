"""Модель новости: подписи полей используются также в формах админки."""
from django.db import models


class News(models.Model):
    title = models.CharField('Наименование', max_length=150)
    content = models.TextField('Контент', blank=True)
    # Даты устанавливаются автоматически и доступны в форме только для чтения.
    created_at = models.DateTimeField('Дата публикации', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    # В базе хранится путь; blank=True разрешает форму без фотографии.
    photo = models.ImageField('Фото', upload_to='photos/%Y/%m/%d', blank=True)
    is_published = models.BooleanField('Опубликовано', default=True)

    class Meta:
        verbose_name = 'Новость'
        verbose_name_plural = 'Новости'
        # Новые записи идут первыми; pk задаёт порядок при одинаковых датах.
        ordering = ['-created_at', '-pk']

    def __str__(self):
        # Читаемая подпись объекта в списках, формах и журнале действий.
        return self.title
