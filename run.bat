@echo off
title Digital Love Letter - Django Server
cd /d "%~dp0"
echo ========================================================
echo   Starting Digital Love Letter Django Server...
echo ========================================================
echo.
python manage.py check
if errorlevel 1 (
    echo.
    echo Error found in Django configuration.
    pause
    exit /b %errorlevel%
)
echo.
echo Server starting at http://127.0.0.1:8000/
echo Admin portal at: http://127.0.0.1:8000/admin/
echo   Username: admin
echo   Password: adminpassword123
echo.
echo Press Ctrl+C in this window to stop the server.
echo.
python manage.py runserver 127.0.0.1:8000
pause
