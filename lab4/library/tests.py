# Проверки CRUD, валидации и строгой границы year > 2000 на тестовой базе.
from django.test import TestCase
from django.core.exceptions import ValidationError
from .models import Book


class BookCrudTests(TestCase):
    def create_book(self, year, isbn):
        return Book.objects.create(title=f'Книга {year}', author='Автор', year=year, isbn=isbn, pages=120)

    def test_strict_year_boundary(self):
        self.create_book(1999, 'TEST-1999')
        self.create_book(2000, 'TEST-2000')
        modern = self.create_book(2001, 'TEST-2001')
        self.assertEqual(list(Book.objects.filter(year__gt=2000)), [modern])

    def test_crud_and_exclude(self):
        book = self.create_book(2020, 'TEST-CRUD')
        self.assertEqual(Book.objects.get(pk=book.pk).title, 'Книга 2020')
        book.pages = 240
        book.is_available = False
        book.save()
        book.refresh_from_db()
        self.assertEqual(book.pages, 240)
        self.assertFalse(Book.objects.exclude(is_available=False).exists())
        pk = book.pk
        book.delete()
        self.assertFalse(Book.objects.filter(pk=pk).exists())

    def test_validation_and_string(self):
        book = Book(title='Книга', author='Автор', year=2020, isbn='TEST', pages=0)
        with self.assertRaises(ValidationError):
            book.full_clean()
        self.assertEqual(str(book), 'Книга')

    def test_books_page(self):
        self.create_book(2020, 'TEST-PAGE')
        self.assertContains(self.client.get('/books/'), 'Книга 2020')
