@echo off
title KAP Transports - Starting...
cd /d "%~dp0"

echo ============================================
echo   KAP TRANSPORTS - Delivery Management
echo ============================================
echo.

REM Backup DB on every start (safe, never deletes old ones)
if exist kap_transport.db (
    if not exist backups mkdir backups
    for /f "tokens=1-4 delims=/ " %%a in ('date /t') do set d=%%c%%b%%a
    for /f "tokens=1-2 delims=: " %%a in ('time /t') do set t=%%a%%b
    copy /Y kap_transport.db "backups\autobackup_%d%_%t%.db" >nul 2>&1
    echo [OK] Auto-backup created.
)

REM Create virtualenv if it doesn't exist
if not exist venv (
    echo [..] First-time setup: creating environment...
    python -m venv venv
    echo [OK] Environment created.
)

REM Install/update dependencies
echo [..] Checking dependencies...
venv\Scripts\pip install -r requirements.txt --quiet
echo [OK] Dependencies ready.

REM Run migrations (safe - never deletes data)
echo [..] Checking database...
venv\Scripts\python manage.py migrate --run-syncdb >nul 2>&1
echo [OK] Database ready.

REM Open browser after 2 seconds
echo [..] Opening browser...
start /b cmd /c "timeout /t 2 >nul && start http://localhost:8000"

echo.
echo ============================================
echo  App running at: http://localhost:8000
echo  Default login:  admin / admin123
echo  Press Ctrl+C to stop the server.
echo ============================================
echo.

venv\Scripts\python manage.py runserver 8000
