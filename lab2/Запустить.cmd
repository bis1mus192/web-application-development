@echo off
rem Подготовка окружения, применение миграций и запуск локального сервера.
setlocal
cd /d "%~dp0"
if exist "venv\Scripts\python.exe" goto dependencies

py -3.12 -c "import sys; assert sys.version_info >= (3, 12)" >nul 2>&1
if not errorlevel 1 (
    py -3.12 -m venv venv
    goto verify_env
)
python -c "import sys; assert sys.version_info >= (3, 12)" >nul 2>&1
if not errorlevel 1 (
    python -m venv venv
    goto verify_env
)
if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" (
    "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m venv venv
    goto verify_env
)
echo Python 3.12 or newer was not found. Install Python and try again.
goto failed

:verify_env
if not exist "venv\Scripts\python.exe" goto failed

:dependencies
"venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto failed
"venv\Scripts\python.exe" manage.py migrate --noinput
if errorlevel 1 goto failed
"venv\Scripts\python.exe" manage.py check
if errorlevel 1 goto failed
"venv\Scripts\python.exe" manage.py shell -c "exec(open('demo_crud.py', encoding='utf-8').read())"
if errorlevel 1 goto failed
if /I "%~1"=="--check" exit /b 0
echo.
echo Open http://127.0.0.1:8002/news/
echo Open http://127.0.0.1:8002/books/
echo Stop the server with Ctrl+C.
"venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8002
if errorlevel 1 goto failed
exit /b 0

:failed
echo Setup or launch failed. Review the message above.
pause
exit /b 1
