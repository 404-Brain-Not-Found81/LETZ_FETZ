@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONDONTWRITEBYTECODE=1

title Termin-Tool

where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    py -3 -B termin_tool.py
    goto :end
)

where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    python -B termin_tool.py
    goto :end
)

echo Python 3 wurde nicht gefunden.
echo Bitte Python 3 fuer Windows installieren und danach diese Datei erneut starten.
pause

:end
endlocal
