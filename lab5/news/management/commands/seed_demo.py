"""Демонстрационные новости; существующие записи сохраняются."""
from datetime import timedelta
from io import BytesIO
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw
from news.models import News, Category
from music.models import Album, Song


class Command(BaseCommand):
    help = 'Добавить демонстрационные новости только в пустую таблицу.'

    def handle(self, *args, **options):
        culture, _ = Category.objects.get_or_create(title='Культура')
        technology, _ = Category.objects.get_or_create(title='Технологии')
        # Старые записи получают категорию, но их текст и изображения сохраняются.
        News.objects.filter(category__isnull=True).update(category=technology)
        if not Album.objects.exists():
            album = Album.objects.create(title='Горизонты', year=2026, artist='Учебный ансамбль')
            for number, title in [(3, 'Возвращение'), (1, 'Рассвет'), (2, 'Путь')]:
                Song.objects.create(album=album, title=title, track_number=number,
                                    duration=timedelta(minutes=3, seconds=number*15))
            Album.objects.create(title='Городские истории', year=2025, artist='Студия звука')
        if News.objects.exists():
            self.stdout.write('Новости уже есть. Существующие записи сохранены.')
            return
        examples = [
            ('Проект готов к работе', 'Настроены Django, база SQLite и маршруты приложения.', True),
            ('Шаблоны вместо строк HTML', 'Контроллер передаёт новости и заголовок через context.\nШаблон выводит данные циклом for.', True),
            ('Заметка редактора', 'Эта запись показывает поле «Опубликовано» и доступна для редактирования в админке.', False),
            ('Админка на русском языке', 'Добавлены понятные подписи, поиск по названию и содержимому, сортировка и фильтры.', True),
        ]
        # Разные даты позволяют наглядно проверить сортировку по убыванию.
        base = timezone.now() - timedelta(hours=len(examples))
        with transaction.atomic():
            for number, (title, content, published) in enumerate(examples):
                item = News.objects.create(title=title, content=content + '\n\n' + ('Учебный проект показывает работу шаблонов Django, связанных моделей, тегов и фильтров. ' * 8), is_published=published,
                                           category=culture if number % 2 else technology)
                News.objects.filter(pk=item.pk).update(created_at=base + timedelta(hours=number))
            # update() меняет базу напрямую; перечитываем дату перед сохранением фото.
            item.refresh_from_db()
            image = Image.new('RGB', (800, 200), '#24574e')
            draw = ImageDraw.Draw(image)
            draw.text((34, 38), 'DJANGO / LAB 05', fill='white', font_size=40)
            draw.text((36, 110), 'Templates  >  Context  >  HTML', fill='#d7eae2', font_size=26)
            buffer = BytesIO()
            image.save(buffer, 'PNG')
            item.photo.save('lab3-demo.png', ContentFile(buffer.getvalue()), save=True)
        self.stdout.write(self.style.SUCCESS(f'Создано новостей: {len(examples)}. Фотография сохранена в media.'))
