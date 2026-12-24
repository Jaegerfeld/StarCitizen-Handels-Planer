@echo off
rem Positionen aus /showlocation fuer die Rohstoffkarte Nyx I an- oder abschalten (siehe README.md).
chcp 65001 >nul
rem Zuerst die Umgebung der Einrichtung, sonst ein installiertes Python ab 3.10, sonst sagen, was zu tun ist.
set "VPY=%USERPROFILE%\.venvs\sc-telemetrie\Scripts\python.exe"
set "PY="
"%VPY%" -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && set PY="%VPY%"
if not defined PY py -3 -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && set "PY=python"
if not defined PY goto nopython
%PY% -u "%~dp0kontostand_aufzeichnen.py" --positionen fragen
pause
exit /b

:nopython
echo Der Rekorder ist noch nicht eingerichtet: Python 3.10 oder neuer wurde nicht gefunden.
echo   1. Python installieren: https://www.python.org/downloads/   - dabei "Add python.exe to PATH" anhaken
echo      oder in PowerShell:   winget install Python.Python.3.12
echo   2. Telemetrie_einrichten.bat einmal starten.
echo   3. Danach diese Datei noch einmal starten.
echo.
pause
exit /b 1
