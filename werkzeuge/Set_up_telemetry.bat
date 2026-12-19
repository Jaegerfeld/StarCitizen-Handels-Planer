@echo off
rem Run once: sets up everything for the balance recorder (see README.md). English version of Telemetrie_einrichten.bat.
rem 1. separate Python environment %USERPROFILE%\.venvs\sc-telemetrie, 2. grpcio in it,
rem 3. turn on the telemetry of the game (user environment variable GRPC_CLIENT_SERVER_ENABLED=true, up to 4.10;
rem    from Star Citizen 5.0 also turn it on in the game, see the note at the end).
rem Installing Python and restarting the RSI Launcher stay manual; the window says how.
chcp 65001 >nul
title SC telemetry setup
set "VENV=%USERPROFILE%\.venvs\sc-telemetrie"
set "PY="
set "ALT="
py -3 -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && set "PY=python"
if defined PY goto einrichten
py -3 --version >nul 2>&1 && set "ALT=py -3"
if not defined ALT python --version >nul 2>&1 && set "ALT=python"
if defined ALT goto oldpython
goto nopython

:einrichten

echo [1/3] Python environment for the recorder: "%VENV%"
"%VENV%\Scripts\python.exe" -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && goto vorhanden
rem Missing, broken (its Python was removed) or too old: create it anew. The folder belongs to the recorder only.
%PY% -m venv --clear "%VENV%" || goto failed
echo       created.
goto paket
:vorhanden
echo       already there.
:paket
echo [2/3] Installing or updating grpcio ...
"%VENV%\Scripts\python.exe" -m pip install --upgrade --quiet --disable-pip-version-check grpcio || goto failed
echo       done.
echo [3/3] Turning on the telemetry of the game (GRPC_CLIENT_SERVER_ENABLED=true) ...
setx GRPC_CLIENT_SERVER_ENABLED true >nul || goto failed
echo       turned on.
echo.
echo Done. Three things are left:
echo   1. Quit the RSI Launcher from its icon in the notification area of the taskbar
echo      (right-click, Quit) and start it again. Just closing its window is not enough.
echo   2. In the game (from Star Citizen 5.0): Options, Comms, FOIP, VR ^& Head Tracking,
echo      set Game Telemetry to Yes and copy the Game Telemetry Passphrase.
echo   3. Before you play, start Record_balance.bat and keep its window open.
echo      The first time it asks for the passphrase: paste it and press Enter.
echo.
pause
exit /b 0

:oldpython
echo This Python is too old, the recorder needs 3.10 or newer. Found:
%ALT% --version
echo Please install a newer one, the old one can stay:
goto where

:nopython
echo Python is missing (looked for: py, python). Please install Python 3.10 or newer:
:where
echo   https://www.python.org/downloads/   - tick "Add python.exe to PATH" there
echo   or in PowerShell:   winget install Python.Python.3.12
echo Then start this file again.
echo.
pause
exit /b 1

:failed
echo.
echo Setup stopped. The message above says why.
echo Without internet, grpcio cannot be downloaded.
echo.
pause
exit /b 1
