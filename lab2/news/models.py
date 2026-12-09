# Модели данных приложения news; класс модели описывает таблицу базы.
from django.db import models


class News(models.Model):
    title = models.CharField(max_length=150)
    content = models.TextField(blank=True)
    # Даты устанавливаются ORM автоматически при создании и сохранении.
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # ImageField хранит путь к файлу; blank=True разрешает форму без фотографии.
    photo = models.ImageField(upload_to='photos/%Y/%m/%d', blank=True)
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return self.title
