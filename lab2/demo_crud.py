# Учебный сценарий CRUD выполняется через Django shell; eval получает только строки из этого файла.
"""Воспроизводимый сценарий: python manage.py shell -c "exec(open('demo_crud.py', encoding='utf-8').read())"."""
from io import BytesIO
from django.core.files.base import ContentFile
from django.db import connection, transaction
from PIL import Image, ImageDraw
from news.models import News
from library.models import Book


def show(expression):
    print('>>> ' + expression)
    value = eval(expression, globals())
    print(value)
    return value


def main():
    if News.objects.exists() or Book.objects.exists():
        print('Демонстрационные данные уже есть. Существующие записи не изменены.')
        return
    # Все изменения базы сценария выполняются в одной транзакции.
    with transaction.atomic():
        print('ОБЩАЯ ЧАСТЬ — NEWS')
        global news1, news2, news3, news7
        # Конструктор ещё не сохраняет строку: первичный ключ появится после save().
        news1 = News(title='Новость 1', content='Контент новости 1')
        show('news1.pk')
        news1.save()
        show('news1.pk')
        news2 = News(title='Новость 2', content='Контент новости 2')
        news2.save()
        news3 = News()
        news3.title, news3.content = 'Новость 3', 'Контент новости 3'
        news3.save()
        show("News.objects.create(title='Новость 4', content='Контент новости 4')")
        show("News.objects.create(title='Новость 5', content='Контент новости 5')")
        show("News.objects.create(title='Новость 6', content='Первый текст новости 6')")
        news7 = News.objects.create(title='Новость 6', content='Второй текст новости 6')
        show('list(News.objects.all())')
        show("list(News.objects.filter(title='Новость 6').values_list('title', 'content'))")
        show("News.objects.get(title='Новость 5')")
        news7.title = 'Новость 7 обновлена'
        news7.save()
        show('News.objects.get(pk=news7.pk).title')
        show('news7.delete()')
        show("list(News.objects.exclude(title='Новость 4').values_list('title', flat=True))")
        show('list(News.objects.values_list("title", "is_published"))')
        image = Image.new('RGB', (480, 160), '#173b65')
        ImageDraw.Draw(image).text((28, 62), 'Django media / Lab 2', fill='white', font_size=32)
        buffer = BytesIO()
        image.save(buffer, 'PNG')
        news1.photo.save('lab2.png', ContentFile(buffer.getvalue()), save=True)
        show('news1.photo.name')
        show('news1.pk == news1.id')
        show('connection.queries[-1]["sql"]')
        print('\nИНДИВИДУАЛЬНОЕ ЗАДАНИЕ — ВАРИАНТ 8')
        global book1, book2
        book1 = Book(title='Design Patterns', author='Erich Gamma et al.', year=1994,
                     isbn='9780201633610', pages=395)
        show('book1.pk')
        book1.save()
        show('book1.pk')
        book2 = Book.objects.create(title='Clean Code', author='Robert C. Martin', year=2008,
                                    isbn='9780132350884', pages=464)
        Book.objects.create(title='Code Complete', author='Steve McConnell', year=2004,
                            isbn='9780735619678', pages=960)
        show('list(Book.objects.values_list("title", "year", "pages"))')
        show('list(Book.objects.filter(year__gt=2000).values_list("title", "year"))')
        show('Book.objects.get(isbn="9780132350884")')
        # Update: изменяем атрибут экземпляра и явно сохраняем его.
        book2.is_available = False
        book2.save()
        show('Book.objects.get(pk=book2.pk).is_available')
        temporary = Book.objects.create(title='Временная книга', author='Учебный пример',
                                       year=2026, isbn='DEMO-TEMP', pages=100)
        deleted_pk = temporary.pk
        print('>>> temporary.delete()')
        print(temporary.delete())
        print('>>> Book.objects.filter(pk=deleted_pk).exists()')
        print(Book.objects.filter(pk=deleted_pk).exists())
        show('list(Book.objects.exclude(is_available=False).values_list("title", flat=True))')
        print('\nСТРУКТУРА ТАБЛИЦ SQLITE')
        with connection.cursor() as cursor:
            for table in ('news_news', 'library_book'):
                cursor.execute(f'PRAGMA table_info({table})')
                print(table, [(row[1], row[2]) for row in cursor.fetchall()])


main()
