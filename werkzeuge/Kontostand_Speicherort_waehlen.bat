@echo off
rem Speicherort der Kontostand-Aufzeichnung waehlen und merken (siehe README.md).
chcp 65001 >nul
set "PY=%USERPROFILE%\.venvs\sc-telemetrie\Scripts\python.exe"
if not exist "%PY%" set "PY=py"
"%PY%" -u "%~dp0kontostand_aufzeichnen.py" --waehlen
pause
