# Лабораторная работа 2 — Модели и CRUD

Выполнил: Рождествин Даниил Сергеевич, группа ПИЖ-б-о-25-2.
Преподаватель: Новикова Е. Н. Вариант 8 — Книги.

Проект продолжает лабораторную № 1 и поставляется отдельно, чтобы обе работы можно было запускать независимо.

## Выполнено

- Общая часть: модель News, миграция, автоматические даты, необязательная фотография и __str__.
- Вариант 8: приложение library и модель Book с title, author, year, isbn, is_available; поле pages добавлено миграцией 0002.
- Создание записей тремя способами, чтение через all/filter/get/exclude, обновление через save, удаление через delete.
- Настройка MEDIA_ROOT/MEDIA_URL и обслуживание изображений при DEBUG=True.
- Выборка книг после 2000 года: `Book.objects.filter(year__gt=2000)`.
- Тесты CRUD, исключений get(), временных полей и границы 2000/2001 года.

## Запуск

В Windows распакуйте проект и запустите **Запустить.cmd**. Нужен Python 3.12 или новее и интернет для первой установки зависимостей. Скрипт создаёт venv, устанавливает пакеты, применяет миграции и запускает демонстрационный сценарий через Django shell. Повторный запуск сценария при непустых таблицах не меняет существующие записи.

Адреса:

- http://127.0.0.1:8002/news/ — новости и загруженное изображение.
- http://127.0.0.1:8002/books/ — каталог и книги после 2000 года.
- http://127.0.0.1:8002/news/test/ — маршрут из лабораторной 1.

Ручной запуск из папки lab2 (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py shell -c "exec(open('demo_crud.py', encoding='utf-8').read())"
.\venv\Scripts\python.exe manage.py runserver 127.0.0.1:8002
```

На Linux/macOS вместо `venv\Scripts\python.exe` используйте `venv/bin/python`.

## Проверки и работа через shell

```powershell
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe -m pip check
.\venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\venv\Scripts\python.exe manage.py test news library
.\venv\Scripts\python.exe manage.py showmigrations news library
.\venv\Scripts\python.exe manage.py sqlmigrate news 0001
.\venv\Scripts\python.exe manage.py shell
```

В интерактивной консоли импортируйте `from library.models import Book`, затем выполните `Book.objects.filter(year__gt=2000)`. Для общей части импортируйте `from news.models import News`.

Для изменения данных через /admin/ создайте собственного пользователя командой `python manage.py createsuperuser`. Общего пароля администратора в проекте нет.

В report находятся отчёт Word/PDF, снимки страниц и сохранённые результаты команд. Скриншоты журналов показывают фактический вывод shell, открытый в браузере для чтения; это не снимки интерактивного терминала. Полный сценарий расположен в demo_crud.py.

База db.sqlite3, venv и media не публикуются: они воспроизводятся при запуске. SECRET_KEY берётся из DJANGO_SECRET_KEY или генерируется временно; для сохранения административных сессий между перезапусками задайте собственный постоянный DJANGO_SECRET_KEY. Настройки DEBUG=True и встроенная раздача media предназначены для локальной учебной работы.
