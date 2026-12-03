# Werkzeuge

## Spieldaten lesen (`spieldaten/`)

`katalog_bauen.py` baut aus der `Data.p4k` von Star Citizen den Gegenstands-Katalog `gegenstaende_katalog.json` für das Inventar (Namen DE/EN, Gruppe, Größe, Güteklasse, Qualitätsbänder der Ressourcen). Bei jedem neuen Patch einmal laufen lassen und die JSON committen:

```
py werkzeuge/spieldaten/katalog_bauen.py --p4k "F:\Roberts Space Industries\StarCitizen\LIVE\Data.p4k"
```

`p4k.py` liest einzelne Dateien aus der p4k (zstd, Python 3.14+), `dcb.py` die Spieldatenbank `Game2.dcb` (DataCore Version 8). Beide lesen nur und verändern nichts.

Ausführlich mit Tutorial, allen Einstellungen, Fehlerhilfe und Ausschalten: [TELEMETRIE.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRIE.md) (liegt auch im Paket). English: [TELEMETRY.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRY.md).

## Kontostand-Aufzeichnung (`Kontostand_aufzeichnen.bat`)

Schreibt deinen aUEC-Kontostand mit, während du spielst: eine Zeile je Änderung in `kontostand.jsonl`, mit Uhrzeit, Stand und Schiffsklasse. Daraus zeigt der Reiter **Sitzungen**, wie sich dein Konto in jeder Sitzung tatsächlich entwickelt hat, also mit Verkauf, Tanken, Reparatur, Strafen und Prämien.

**Herunterladen:** [SC_Kontostand_Rekorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Kontostand_Rekorder.zip) (Windows) enthält alles in einem Ordner: `Telemetrie_einrichten.bat`, `Kontostand_aufzeichnen.bat`, `Kontostand_Speicherort_waehlen.bat`, `Rekorder_Autostart.bat`, das Programm `kontostand_aufzeichnen.py`, diese Anleitung, die ausführliche Beschreibung `TELEMETRIE.md` (englisch `TELEMETRY.md`) und die Lizenz. Den Link gibt es auch im Reiter **Sitzungen** (Handels-Planer und SC Cockpit, Bereich Pilot). Entpack den Ordner an einen festen Platz, zum Beispiel unter Dokumente.

**Einmal einrichten**

1. Python 3.10 oder neuer muss installiert sein ([python.org](https://www.python.org/downloads/), dabei „Add python.exe to PATH“ anhaken, oder in PowerShell `winget install Python.Python.3.12`).
2. `Telemetrie_einrichten.bat` doppelklicken. Es legt eine eigene Python-Umgebung unter `%USERPROFILE%\.venvs\sc-telemetrie` an, installiert dort `grpcio` und schaltet die Telemetrie des Spiels ein (`setx GRPC_CLIENT_SERVER_ENABLED true`, gilt bis 4.10). Ein zweiter Lauf schadet nicht, er aktualisiert nur `grpcio`.
3. Danach den RSI Launcher **über das Symbol im Infobereich** der Taskleiste beenden und neu starten. Den Launcher nur zu schließen oder bloß das Spiel neu zu starten reicht nicht.

Von Hand geht es auch: `py -m pip install grpcio` und `setx GRPC_CLIENT_SERVER_ENABLED true`.
Ab 5.0 kommt laut GameGlass-Doku stattdessen `server.game.telemetry.enabled = 1` in die `user.cfg`; das ist noch nicht geprüft.

**Jedes Mal**

`Kontostand_aufzeichnen.bat` doppelklicken, das Fenster offen lassen und spielen. Das Programm wartet selbst, bis das Spiel läuft, und hält Spielneustarts aus. Beenden mit Strg+C.

**Wo liegt die Datei?** Das Fenster zeigt es beim Start. Standard ist ein Ordner neben dem LIVE-Ordner von Star Citizen, zum Beispiel `C:\Program Files\Roberts Space Industries\StarCitizen\SC-Cockpit\kontostand.jsonl`. Findet das Programm Star Citizen nicht oder darf es dort nicht schreiben, nimmt es `%LOCALAPPDATA%\SC-Cockpit\`.

**Eigener Ort:** `Kontostand_Speicherort_waehlen.bat` doppelklicken und einen Ordner auswählen. Die Wahl bleibt gespeichert (in `%APPDATA%\SC-Cockpit\rekorder.json`). Liegt am alten Ort schon eine Datei, wird sie mitkopiert. **Spiel umgezogen?** Das Programm merkt sich die zuletzt beschriebene Datei. Schreibt es danach woanders hin (neuer LIVE-Ordner, anderer gewählter Ordner), übernimmt es den bisherigen Verlauf beim Start einmal in die neue Datei und sagt es im Fenster; die alte Datei bleibt liegen. Fehlt der gewählte Ordner, schreibt es automatisch neben den gefundenen LIVE-Ordner und nennt den Grund. Nur für einen einzelnen Lauf geht auch `Kontostand_aufzeichnen.bat --datei D:\irgendwo\kontostand.jsonl`.

**Autostart:** Beim ersten Start fragt das Fenster einmal, ob die Aufzeichnung mit Windows starten soll. Bei **j** legt es einen Eintrag im Autostart-Ordner an (minimiert, zeigt bei jedem Start auf den aktuellen Ordner). Ändern jederzeit mit `Rekorder_Autostart.bat`.

**Live für die Bordanzeige:** Neben `kontostand.jsonl` entsteht `zustand.json` mit dem letzten Stand aus dem Datenstrom (Schiff, Treibstoff, Waffen, Täuschkörper, Vitalwerte, Umgebung, Kontostand), etwa alle 2 Sekunden ersetzt. Die Übersicht des SC Cockpits zeigt sie live an, wenn du dort unter **📡 Datenquellen** den Ordner `StarCitizen` verbindest.

Bis 1.35.0 lag die Datei unter `%USERPROFILE%\SC-Cockpit\`. Beim ersten Start kopiert das Programm sie an den neuen Ort, die alte bleibt liegen.

**Gut zu wissen**

- Der Kontostand sagt nicht, wofür Geld kam oder ging. Auftragsprämien und Schiffskäufe zählen mit.
- Die Feldnummern stammen aus einem eigenen Probelauf mit 4.10.3, weil CIG kein Schema veröffentlicht. Verschiebt ein Patch das Feld, meldet das Programm „Kontostand nicht gefunden“ und schreibt nichts Falsches.
- In `kontostand.jsonl` stehen nur Uhrzeit, Kontostand und Schiffsklasse, in `zustand.json` nur die oben genannten Bordwerte. Spielername und Kennungen kommen in keine der beiden Dateien, und das Programm sendet nichts nach außen.

---

## Balance recorder (`Kontostand_aufzeichnen.bat`)

Full guide with tutorial, all settings, troubleshooting and how to turn it off: [TELEMETRY.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRY.md) (also in the package).

Records your aUEC balance while you play: one line per change in `kontostand.jsonl` (time, balance, ship class). The **Sessions** tab uses it to show how your balance actually changed in each session.

Download: [SC_Kontostand_Rekorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Kontostand_Rekorder.zip) (Windows) has everything in one folder; the **Sessions** tab links it too.

Setup:
1. Install Python 3.10 or newer (python.org, tick "Add python.exe to PATH", or `winget install Python.Python.3.12`).
2. Double-click `Telemetrie_einrichten.bat`. It creates a Python environment in `%USERPROFILE%\.venvs\sc-telemetrie`, installs `grpcio` there and turns the game's telemetry on (`setx GRPC_CLIENT_SERVER_ENABLED true`).
3. Fully quit the RSI Launcher from the tray icon and start it again.

Then double-click the .bat before playing and keep the window open.

The file goes next to the Star Citizen LIVE folder (`…\StarCitizen\SC-Cockpit\kontostand.jsonl`), or to `%LOCALAPPDATA%\SC-Cockpit\` if that folder is not found or not writable. The window shows the path at start. To pick your own folder, run `Kontostand_Speicherort_waehlen.bat`; the choice is remembered. After the game moved, the tool carries the history from the file it wrote last into the new file once at start and says so; the old file stays. If the chosen folder is gone, it writes next to the LIVE folder it finds and tells you why. `--datei` sets a path for a single run. At the first start the window asks once whether to start with Windows; change it any time with `Rekorder_Autostart.bat`. Next to the file, `zustand.json` holds the latest state of the stream (ship, fuel, weapons, decoys, vitals, environment, balance) for the live board of the SC Cockpit, replaced about every 2 seconds. Only these values plus time, balance and ship class are written, and nothing is sent anywhere. The field numbers come from a 4.10.3 probe. If a patch moves them, the tool reports "Kontostand nicht gefunden" instead of writing wrong numbers.
