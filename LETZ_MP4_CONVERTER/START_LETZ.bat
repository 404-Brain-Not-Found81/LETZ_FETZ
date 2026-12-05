@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
title L.E.T.Z. MP4 CONVERTER
set "PYTHON_CMD="
py -3 -c "import sys,tkinter; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 set "PYTHON_CMD=py -3"
if not defined PYTHON_CMD (
    python -c "import sys,tkinter; assert sys.version_info >= (3,10)" >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=python"
)
if not defined PYTHON_CMD (
    echo Python mit Tkinter fehlt. Automatische Installation wird gestartet...
    where winget >nul 2>&1
    if errorlevel 1 goto missing
    winget install --id Python.Python.3.13 --exact --source winget --accept-package-agreements --accept-source-agreements --silent --disable-interactivity
    if errorlevel 1 goto missing
    if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" set "PYTHON_CMD="%LOCALAPPDATA%\Programs\Python\Python313\python.exe""
    if not defined PYTHON_CMD if exist "%ProgramFiles%\Python313\python.exe" set "PYTHON_CMD="%ProgramFiles%\Python313\python.exe""
    if not defined PYTHON_CMD goto missing
)
%PYTHON_CMD% -c "import mutagen; assert mutagen.version >= (1,47)" >nul 2>&1
if errorlevel 1 (
    %PYTHON_CMD% -m pip --disable-pip-version-check install --no-cache-dir -r requirements.txt
    if errorlevel 1 goto dependencies
)
%PYTHON_CMD% -B main.py
if errorlevel 1 (
    echo.
    echo Start fehlgeschlagen. Siehe Fehlermeldung oben.
    pause
)
exit /b
:missing
echo Python konnte nicht automatisch eingerichtet werden. Bitte Python 3.10+ mit Tcl/Tk installieren.
pause
exit /b 1

:dependencies
echo MP3-Metadatenbibliothek konnte nicht installiert werden. Internet und Python-pip pruefen.
pause
exit /b 1
