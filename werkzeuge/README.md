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

**Herunterladen:** [SC_Kontostand_Rekorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Kontostand_Rekorder.zip) (Windows) enthält alles in einem Ordner: `Telemetrie_einrichten.bat`, `Kontostand_aufzeichnen.bat`, `Kontostand_Speicherort_waehlen.bat`, `Rekorder_Autostart.bat`, das Programm `kontostand_aufzeichnen.py`, diese Anleitung, die ausführliche Beschreibung `TELEMETRIE.md` und die Lizenz. Auf Englisch gibt es dasselbe Programm als [SC_Balance_Recorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Balance_Recorder.zip); beide Pakete schreiben in dieselben Dateien. Den Link gibt es auch im Reiter **Sitzungen** (Handels-Planer und SC Cockpit, Bereich Pilot). Entpack den Ordner an einen festen Platz, zum Beispiel unter Dokumente.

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

**Neue Fassung:** Neues Paket irgendwo entpacken und darin `Aktualisieren.bat` starten. Es findet den bisherigen Ordner, schließt den Rekorder nach Rückfrage, ersetzt die Programmdateien und lässt Kontostand und Einstellungen unberührt. Die Fassung steht in `rekorder_version.json`.

**Live für die Bordanzeige:** Neben `kontostand.jsonl` entsteht `zustand.json` mit dem letzten Stand aus dem Datenstrom (Schiff, Treibstoff, Waffen, Täuschkörper, Vitalwerte, Umgebung, Kontostand), etwa alle 2 Sekunden ersetzt. Die Übersicht des SC Cockpits zeigt sie live an, wenn du dort unter **📡 Datenquellen** den Ordner `StarCitizen` verbindest.

Bis 1.35.0 lag die Datei unter `%USERPROFILE%\SC-Cockpit\`. Beim ersten Start kopiert das Programm sie an den neuen Ort, die alte bleibt liegen.

**Gut zu wissen**

- Der Kontostand sagt nicht, wofür Geld kam oder ging. Auftragsprämien und Schiffskäufe zählen mit.
- Die Feldnummern stammen aus einem eigenen Probelauf mit 4.10.3, weil CIG kein Schema veröffentlicht. Verschiebt ein Patch das Feld, meldet das Programm „Kontostand nicht gefunden“ und schreibt nichts Falsches.
- In `kontostand.jsonl` stehen nur Uhrzeit, Kontostand und Schiffsklasse, in `zustand.json` nur die oben genannten Bordwerte. Spielername und Kennungen kommen in keine der beiden Dateien, und das Programm sendet nichts nach außen.

---

## Balance recorder (English)

The same program with English start files and an English window is the package [SC_Balance_Recorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Balance_Recorder.zip) (Windows). Its guide: [README_recorder.en.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/werkzeuge/README_recorder.en.md), everything in detail: [TELEMETRY.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRY.md).
