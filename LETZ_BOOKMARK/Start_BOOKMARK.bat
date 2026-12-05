@echo off
setlocal
cd /d "%~dp0"
set PYTHONDONTWRITEBYTECODE=1
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>nul
    if not errorlevel 1 (
        py -3 main.py
        goto :finish
    )
)
where python >nul 2>nul
if not errorlevel 1 (
    python -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>nul
    if not errorlevel 1 (
        python main.py
        goto :finish
    )
)
echo Python 3.10 oder neuer wird benoetigt: https://www.python.org/downloads/
pause
exit /b 1
:finish
if errorlevel 1 (
    echo Das Programm wurde mit einem Fehler beendet.
    pause
    exit /b 1
)
exit /b 0
