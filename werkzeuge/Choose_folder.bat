@echo off
rem Choose and remember the folder of the balance recorder (see README.md). Same program as Kontostand_Speicherort_waehlen.bat, window in English.
chcp 65001 >nul
set "PY=%USERPROFILE%\.venvs\sc-telemetrie\Scripts\python.exe"
if not exist "%PY%" set "PY=py"
"%PY%" -u "%~dp0kontostand_aufzeichnen.py" --lang en --choose
pause
