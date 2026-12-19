@echo off
rem Einmal ausfuehren: richtet alles fuer die Kontostand-Aufzeichnung ein (siehe README.md).
rem 1. eigene Python-Umgebung %USERPROFILE%\.venvs\sc-telemetrie, 2. grpcio darin,
rem 3. Telemetrie des Spiels einschalten (Benutzer-Umgebungsvariable GRPC_CLIENT_SERVER_ENABLED=true, bis 4.10;
rem    ab Star Citizen 5.0 zusaetzlich im Spiel einschalten, siehe Hinweis am Ende).
rem Python selbst und der Neustart des RSI Launchers bleiben Handarbeit; das Fenster sagt, wie.
chcp 65001 >nul
title SC Telemetrie einrichten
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

echo [1/3] Python-Umgebung fuer die Aufzeichnung: "%VENV%"
"%VENV%\Scripts\python.exe" -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>&1 && goto vorhanden
rem Fehlt, ist defekt (ihr Python wurde entfernt) oder zu alt: neu anlegen. Der Ordner gehoert nur dem Rekorder.
%PY% -m venv --clear "%VENV%" || goto fehler
echo       angelegt.
goto paket
:vorhanden
echo       vorhanden.
:paket
echo [2/3] grpcio installieren oder aktualisieren ...
"%VENV%\Scripts\python.exe" -m pip install --upgrade --quiet --disable-pip-version-check grpcio || goto fehler
echo       fertig.
echo [3/3] Telemetrie des Spiels einschalten (GRPC_CLIENT_SERVER_ENABLED=true) ...
setx GRPC_CLIENT_SERVER_ENABLED true >nul || goto fehler
echo       eingeschaltet.
echo.
echo Fertig. Jetzt noch drei Dinge:
echo   1. Den RSI Launcher ueber sein Symbol im Infobereich der Taskleiste beenden
echo      (Rechtsklick, Quit) und neu starten. Nur das Fenster zu schliessen reicht nicht.
echo   2. Im Spiel (ab Star Citizen 5.0): Options, Comms, FOIP, VR ^& Head Tracking,
echo      dort Game Telemetry auf Yes stellen und die Game Telemetry Passphrase kopieren.
echo   3. Vor jedem Spielen Kontostand_aufzeichnen.bat starten und das Fenster offen lassen.
echo      Beim ersten Mal fragt es nach der Passphrase: einfuegen und Enter.
echo.
pause
exit /b 0

:oldpython
echo Dieses Python ist zu alt, der Rekorder braucht 3.10 oder neuer. Gefunden:
%ALT% --version
echo Bitte ein neueres installieren, das alte darf bleiben:
goto woher

:nopython
echo Python fehlt (gesucht: py, python). Bitte Python 3.10 oder neuer installieren:
:woher
echo   https://www.python.org/downloads/   - dabei "Add python.exe to PATH" anhaken
echo   oder in PowerShell:   winget install Python.Python.3.12
echo Danach diese Datei noch einmal starten.
echo.
pause
exit /b 1

:fehler
echo.
echo Einrichtung abgebrochen. Die Meldung oben sagt, woran es lag.
echo Ohne Internet kann grpcio nicht geladen werden.
echo.
pause
exit /b 1
