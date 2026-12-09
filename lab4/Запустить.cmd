@echo off
rem Подготовка окружения, миграций и локального сервера Django.
setlocal
cd /d "%~dp0"
if exist "venv\Scripts\python.exe" goto dependencies
py -3.12 -c "import sys; assert sys.version_info >= (3, 12)" >nul 2>&1
if errorlevel 1 goto try_python
py -3.12 -m venv venv
if not errorlevel 1 goto dependencies
:try_python
python -c "import sys; assert sys.version_info >= (3, 12)" >nul 2>&1
if errorlevel 1 goto try_runtime
python -m venv venv
if not errorlevel 1 goto dependencies
:try_runtime
rem Резервный интерпретатор используется, если Python доступен через Codex.
if not exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" goto missing_python
"%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m venv venv
if not errorlevel 1 goto dependencies
:missing_python
echo Install Python 3.12 or newer and try again.
goto failed

:dependencies
rem Зависимости устанавливаются из закреплённого requirements.txt.
"venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto failed
rem Ключ создаётся один раз локально для стабильных сессий администратора.
if defined DJANGO_SECRET_KEY goto ready_key
if not exist .local-secret-key "venv\Scripts\python.exe" -c "from pathlib import Path; import secrets; Path('.local-secret-key').write_text(secrets.token_urlsafe(64), encoding='ascii')"
if errorlevel 1 goto failed
set /p DJANGO_SECRET_KEY=<.local-secret-key
:ready_key
"venv\Scripts\python.exe" manage.py migrate --noinput
if errorlevel 1 goto failed
"venv\Scripts\python.exe" manage.py seed_demo
if errorlevel 1 goto failed
"venv\Scripts\python.exe" manage.py check
if errorlevel 1 goto failed
if /I "%~1"=="--check" exit /b 0
rem Суперпользователь создаётся только при отсутствии существующего.
"venv\Scripts\python.exe" manage.py shell -c "from django.contrib.auth import get_user_model; import sys; sys.exit(0 if get_user_model().objects.filter(is_superuser=True).exists() else 1)"
if not errorlevel 1 goto server
echo Create your local administrator account. Password input is hidden.
"venv\Scripts\python.exe" manage.py createsuperuser
:server
echo Open http://127.0.0.1:8004/news/ or http://127.0.0.1:8004/admin/
echo Stop with Ctrl+C.
"venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8004
if errorlevel 1 goto failed
exit /b 0
:failed
echo Setup or launch failed. Review the message above.
pause
exit /b 1
