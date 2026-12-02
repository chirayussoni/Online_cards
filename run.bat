@echo off
title Digital Love Letter - Django Server
cd /d "%~dp0"

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

echo ========================================================
echo   Starting Digital Love Letter Django Server...
echo ========================================================
echo.
%PY% manage.py check
if errorlevel 1 (
    echo.
    echo Error found in Django configuration.
    pause
    exit /b %errorlevel%
)
%PY% manage.py migrate --noinput
echo.
echo Server starting at http://127.0.0.1:8000/
echo Your letters:      http://127.0.0.1:8000/dashboard/
echo Admin portal at:   http://127.0.0.1:8000/admin/
echo.
echo Press Ctrl+C in this window to stop the server.
echo.
%PY% manage.py runserver 127.0.0.1:8000
pause
