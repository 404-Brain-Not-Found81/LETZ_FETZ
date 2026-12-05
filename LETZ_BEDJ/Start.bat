@echo off
title LETZ BEDJ - BETA_V0.7.1
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 bootstrap.py
) else (
  python bootstrap.py
)
if errorlevel 1 (
  echo Start fehlgeschlagen. System-Python 3.10+, Internetzugang und Schreibrechte pruefen. Bei fehlenden Rechten als Administrator starten.
  pause
)
