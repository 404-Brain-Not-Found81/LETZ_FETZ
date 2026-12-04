@echo off
setlocal
cd /d "%~dp0"

rem Projektordner ist immer der Ordner dieser BAT-Datei.
if not exist "main.py" (
    echo FEHLER: main.py fehlt im Projektordner.
    pause
    exit /b 1
)

rem Zuerst den Windows-Python-Launcher, sonst python.exe verwenden.
set "PY_RUN="
where py >nul 2>&1
if not errorlevel 1 (
    py -3 -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
    if not errorlevel 1 set "PY_RUN=py -3"
)
if not defined PY_RUN (
    where python >nul 2>&1
    if not errorlevel 1 (
        python -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
        if not errorlevel 1 set "PY_RUN=python"
    )
)
if not defined PY_RUN (
    echo FEHLER: Python 3.10 oder neuer ist nicht installiert.
    echo Python installieren und dann erneut starten.
    pause
    exit /b 1
)

%PY_RUN% -B main.py
if errorlevel 1 (
    echo.
    echo FEHLER: LETZ_FETZ konnte nicht gestartet werden.
    echo Falls Python-Pakete fehlen: %PY_RUN% -m pip install -r requirements.txt
    pause
    exit /b 1
)
endlocal
