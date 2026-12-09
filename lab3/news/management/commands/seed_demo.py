"""Демонстрационные новости; существующие записи сохраняются."""
from datetime import timedelta
from io import BytesIO
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw
from news.models import News


class Command(BaseCommand):
    help = 'Добавить демонстрационные новости только в пустую таблицу.'

    def handle(self, *args, **options):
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
                item = News.objects.create(title=title, content=content, is_published=published)
                News.objects.filter(pk=item.pk).update(created_at=base + timedelta(hours=number))
            # update() меняет базу напрямую; перечитываем дату перед сохранением фото.
            item.refresh_from_db()
            image = Image.new('RGB', (800, 200), '#24574e')
            draw = ImageDraw.Draw(image)
            draw.text((34, 38), 'DJANGO / LAB 03', fill='white', font_size=40)
            draw.text((36, 110), 'Templates  >  Context  >  HTML', fill='#d7eae2', font_size=26)
            buffer = BytesIO()
            image.save(buffer, 'PNG')
            item.photo.save('lab3-demo.png', ContentFile(buffer.getvalue()), save=True)
        self.stdout.write(self.style.SUCCESS(f'Создано новостей: {len(examples)}. Фотография сохранена в media.'))
