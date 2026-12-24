@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 where py >nul 2>&1
 if errorlevel 1 (python -m venv .venv) else (py -3 -m venv .venv)
)
if not exist .venv\Scripts\python.exe goto fail
set "P=.venv\Scripts\python.exe"
"%P%" -m pip install -r requirements.txt || goto fail
"%P%" manage.py migrate || goto fail
"%P%" manage.py shell -c "from django.contrib.auth import get_user_model; import sys; sys.exit(0 if get_user_model().objects.filter(is_superuser=True).exists() else 1)"
if errorlevel 1 (
 "%P%" manage.py createsuperuser || goto fail
)
echo http://127.0.0.1:8000/panel/
"%P%" manage.py runserver 127.0.0.1:8000 --noreload
exit /b
:fail
echo Python 3.12 va internet ulanishini tekshiring.
pause

