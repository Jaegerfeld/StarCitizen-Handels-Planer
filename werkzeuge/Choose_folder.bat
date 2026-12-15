@echo off
rem Choose and remember the folder of the balance recorder (see README.md). Same program as Kontostand_Speicherort_waehlen.bat, window in English.
chcp 65001 >nul
rem Own environment of the setup first, else an installed Python 3.10 or newer, else say what to do.
set "VPY=%USERPROFILE%\.venvs\sc-telemetrie\Scripts\python.exe"
set "PY="
"%VPY%" -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && set PY="%VPY%"
if not defined PY py -3 -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && set "PY=python"
if not defined PY goto nopython
%PY% -u "%~dp0kontostand_aufzeichnen.py" --lang en --choose
pause
exit /b

:nopython
echo The recorder is not set up yet: Python 3.10 or newer was not found.
echo   1. Install Python: https://www.python.org/downloads/   - tick "Add python.exe to PATH" there
echo      or in PowerShell:   winget install Python.Python.3.12
echo   2. Start Set_up_telemetry.bat once.
echo   3. Then start this file again.
echo.
pause
exit /b 1
