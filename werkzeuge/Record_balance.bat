@echo off
rem Balance recorder for the "Sessions" tab (see README.md). Same program as Kontostand_aufzeichnen.bat, window in English.
chcp 65001 >nul
set "PY=%USERPROFILE%\.venvs\sc-telemetrie\Scripts\python.exe"
if not exist "%PY%" set "PY=py"
title SC Balance Recorder
"%PY%" -u "%~dp0kontostand_aufzeichnen.py" --lang en %*
pause
