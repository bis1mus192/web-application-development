"""Модель новости: подписи полей используются также в формах админки."""
from django.db import models


class Category(models.Model):
    """Одна категория объединяет много новостей без повторения её названия."""
    title = models.CharField('Наименование категории', max_length=150, db_index=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['title', 'pk']

    def __str__(self):
        return self.title


class News(models.Model):
    # NULL сохраняет старые новости при миграции; форма требует выбрать категорию.
    # PROTECT запрещает удаление используемой категории; default не ссылается
    # на несуществующий id. Обратный доступ: category.news.all().
    category = models.ForeignKey(Category, verbose_name='Категория',
                                 on_delete=models.PROTECT, related_name='news',
                                 null=True, blank=False)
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

    def my_func(self):
        # Шаблон вызывает метод без аргументов автоматически, без круглых скобок.
        return 'Последние новости'

    def get_absolute_url(self):
        # Именованный маршрут сохраняет ссылки при изменении префикса адреса.
        from django.urls import reverse
        return reverse('news_detail', kwargs={'pk': self.pk})

    def __str__(self):
        # Читаемая подпись объекта в списках, формах и журнале действий.
        return self.title
