@echo off
rem Turn the autostart of the balance recorder on or off (see README.md). Same program as Rekorder_Autostart.bat, window in English.
chcp 65001 >nul
set "PY=%USERPROFILE%\.venvs\sc-telemetrie\Scripts\python.exe"
if not exist "%PY%" set "PY=py"
"%PY%" -u "%~dp0kontostand_aufzeichnen.py" --lang en --autostart ask
pause
