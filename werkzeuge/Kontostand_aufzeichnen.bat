@echo off
rem Kontostand-Aufzeichnung fuer den Reiter "Sitzungen" (siehe README.md).
chcp 65001 >nul
set "PY=%USERPROFILE%\.venvs\sc-telemetrie\Scripts\python.exe"
if not exist "%PY%" set "PY=py"
title SC Kontostand-Aufzeichnung
"%PY%" -u "%~dp0kontostand_aufzeichnen.py" %*
pause
