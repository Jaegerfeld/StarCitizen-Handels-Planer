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

**Herunterladen:** [SC_Kontostand_Rekorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Kontostand_Rekorder.zip) (Windows) enthält alles in einem Ordner: `Telemetrie_einrichten.bat`, `Kontostand_aufzeichnen.bat`, `Kontostand_Speicherort_waehlen.bat`, `Rekorder_Autostart.bat`, `Positionen_erfassen.bat`, den Ordner `StreamDeck` mit der Taste FUND, das Programm `kontostand_aufzeichnen.py` mit `positionen.py`, diese Anleitung, die ausführliche Beschreibung `TELEMETRIE.md` und die Lizenz. Auf Englisch gibt es dasselbe Programm als [SC_Balance_Recorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Balance_Recorder.zip); beide Pakete schreiben in dieselben Dateien. Den Link gibt es auch im Reiter **Sitzungen** (Handels-Planer und SC Cockpit, Bereich Pilot). Entpack den Ordner an einen festen Platz, zum Beispiel unter Dokumente.

**Einmal einrichten**

1. Python 3.10 oder neuer muss installiert sein ([python.org](https://www.python.org/downloads/), dabei „Add python.exe to PATH“ anhaken, oder in PowerShell `winget install Python.Python.3.12`).
2. `Telemetrie_einrichten.bat` doppelklicken. Es legt eine eigene Python-Umgebung unter `%USERPROFILE%\.venvs\sc-telemetrie` an, installiert dort `grpcio` und schaltet die Telemetrie des Spiels ein (`setx GRPC_CLIENT_SERVER_ENABLED true`, gilt bis 4.10). Ein zweiter Lauf schadet nicht, er aktualisiert nur `grpcio`.
3. Danach den RSI Launcher **über das Symbol im Infobereich** der Taskleiste beenden und neu starten. Den Launcher nur zu schließen oder bloß das Spiel neu zu starten reicht nicht.

4. **Ab Star Citizen 5.0:** im Spiel **Options → Comms, FOIP, VR & Head Tracking** öffnen, **Game Telemetry** auf **Yes** stellen und die **Game Telemetry Passphrase** kopieren. Der Rekorder fragt beim ersten Start danach.

Von Hand geht es auch: `py -m pip install grpcio` und `setx GRPC_CLIENT_SERVER_ENABLED true` (bis 4.10). Statt des Menüs geht laut CIG auch `server.game.telemetry.enabled = 1` und `server.game.telemetry.passphrase = …` in der `user.cfg` (Ordner `LIVE`); eine Passphrase von dort nimmt der Rekorder von selbst.

**Jedes Mal**

`Kontostand_aufzeichnen.bat` doppelklicken, das Fenster offen lassen und spielen. Das Programm wartet selbst, bis das Spiel läuft, und hält Spielneustarts aus. Beenden mit Strg+C.

**Passphrase:** Beim ersten Start und immer, wenn das Spiel sie ablehnt (etwa nach **New Passphrase** im Spiel), fragt das Fenster danach. Mit Rechtsklick oder Strg+V einfügen und Enter drücken; die Eingabe bleibt unsichtbar. Der Rekorder merkt sie sich nur auf diesem Rechner in `%APPDATA%\SC-Cockpit\rekorder.json`.

**Wo liegt die Datei?** Das Fenster zeigt es beim Start. Standard ist ein Ordner neben dem LIVE-Ordner von Star Citizen, zum Beispiel `C:\Program Files\Roberts Space Industries\StarCitizen\SC-Cockpit\kontostand.jsonl`. Findet das Programm Star Citizen nicht oder darf es dort nicht schreiben, nimmt es `%LOCALAPPDATA%\SC-Cockpit\`.

**Eigener Ort:** `Kontostand_Speicherort_waehlen.bat` doppelklicken und einen Ordner auswählen. Die Wahl bleibt gespeichert (in `%APPDATA%\SC-Cockpit\rekorder.json`). Liegt am alten Ort schon eine Datei, wird sie mitkopiert. **Spiel umgezogen?** Das Programm merkt sich die zuletzt beschriebene Datei. Schreibt es danach woanders hin (neuer LIVE-Ordner, anderer gewählter Ordner), übernimmt es den bisherigen Verlauf beim Start einmal in die neue Datei und sagt es im Fenster; die alte Datei bleibt liegen. Fehlt der gewählte Ordner, schreibt es automatisch neben den gefundenen LIVE-Ordner und nennt den Grund. Nur für einen einzelnen Lauf geht auch `Kontostand_aufzeichnen.bat --datei D:\irgendwo\kontostand.jsonl`.

**Autostart:** Beim ersten Start fragt das Fenster einmal, ob die Aufzeichnung mit Windows starten soll. Bei **j** legt es einen Eintrag im Autostart-Ordner an (minimiert, zeigt bei jedem Start auf den aktuellen Ordner). Ändern jederzeit mit `Rekorder_Autostart.bat`.

**Positionen für die Rohstoffkarte Nyx I (ab Rekorder 3.1.0, freiwillig):** Beim ersten Start fragt das Fenster einmal, ob der Rekorder Positionen aus `/showlocation` erfassen soll. Der Spielbefehl `/showlocation` legt deine Position in die Zwischenablage. Der Rekorder liest die Zwischenablage nur, wenn sie sich ändert, und behält nur diesen Text; alles andere verwirft er. Er rechnet auf Breite, Länge und Höhe über Nyx I um und schreibt `positionen_nyx1.json` neben `kontostand.jsonl`. Die [Rohstoffkarte Nyx I](https://jaegerfeld.github.io/sc-guides/SC_Nyx_I_Rohstoffkarte_Guide.html) zeigt die Positionen, sobald du dort die Datei verbindest (Chrome oder Edge). Das braucht keine Telemetrie.

- **t (Fund-Taste):** Eine Position zählt als Fund, wenn du höchstens 10 Sekunden vorher **Strg+Alt+Umschalt+F** drückst, sonst als Wegpunkt. So kommen `/showlocation` für andere Werkzeuge (etwa VerseGuide) nicht als Fund auf die Karte. Bequem als Stream-Deck- oder VoiceAttack-Taste: erst die Kombination, dann `/showlocation`. **Fertige Stream-Deck-Taste FUND** im Ordner `StreamDeck` des Pakets: ein Profil je Gerät zum Importieren, das Symbol und die Anleitung `ANLEITUNG_FUND_Taste.md` (auch für den Nachbau von Hand). `Aktualisieren.bat` bringt diesen Ordner nicht mit; wer den Rekorder schon hat, holt ihn aus dem Zip. Ab 3.1.1 behält der Rekorder das F der Kombination für sich, damit das Spiel kein Kreismenü öffnet. Eine andere Kombination trägst du in `rekorder.json` als `"fund_taste": "Strg+Alt+F9"` ein.
- **a (alle):** Jede `/showlocation` auf Nyx I zählt als Fund.

Startet der Rekorder per Autostart minimiert, fragt er nicht (das Fenster sähe niemand); dann fragt `Aktualisieren.bat` beim Wechsel auf 3.1.0. Ändern jederzeit mit `Positionen_erfassen.bat`. Die Datei hält die letzten 24 Stunden. Nur Nyx I: Andere Orte speichert der Rekorder nicht. Die Umrechnung stammt aus einer eigenen Messreihe (24.12.2026, Abweichung zu VerseGuide unter 0,05°); ob sie über Patches hält, ist noch offen.

**Neue Fassung:** Neues Paket irgendwo entpacken und darin `Aktualisieren.bat` starten. Es findet den bisherigen Ordner, schließt den Rekorder nach Rückfrage, ersetzt die Programmdateien und lässt Kontostand und Einstellungen unberührt. Die Fassung steht in `rekorder_version.json`.

**Live für die Bordanzeige:** Neben `kontostand.jsonl` entsteht `zustand.json` mit dem letzten Stand aus dem Datenstrom (Schiff, Treibstoff, Waffen, Täuschkörper, Vitalwerte, Umgebung, Kontostand), etwa alle 2 Sekunden ersetzt. Die Übersicht des SC Cockpits zeigt sie live an, wenn du dort unter **📡 Datenquellen** den Ordner `StarCitizen` verbindest.

Bis 1.35.0 lag die Datei unter `%USERPROFILE%\SC-Cockpit\`. Beim ersten Start kopiert das Programm sie an den neuen Ort, die alte bleibt liegen.

**Gut zu wissen**

- Der Kontostand sagt nicht, wofür Geld kam oder ging. Auftragsprämien und Schiffskäufe zählen mit.
- Die Feldnummern stammen aus einem eigenen Probelauf mit 4.10.3 und stimmen mit der Beschreibung überein, die CIG mit 5.0 veröffentlicht hat. Verschiebt ein Patch das Feld, meldet das Programm „Kontostand nicht gefunden“ und schreibt nichts Falsches.
- In `kontostand.jsonl` stehen nur Uhrzeit, Kontostand und Schiffsklasse, in `zustand.json` nur die oben genannten Bordwerte und der Spielzustand, in `positionen_nyx1.json` nur Zeit, Breite, Länge, Höhe und Fund oder Wegpunkt. Spielername, Kennungen und die Passphrase kommen in keine der beiden Dateien, und das Programm sendet nichts nach außen. `rekorder.json` mit der Passphrase nicht weitergeben.
- Unabhängiges Fan-Werkzeug, nicht von Cloud Imperium Games oder Roberts Space Industries unterstützt. Es liest nur die Telemetrie auf deinem Rechner und löst nie eine Aktion im Spiel aus.
- Fragen, Fehler und Datenschutz: [Issues im Repo](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/issues).

---

## Balance recorder (English)

The same program with English start files and an English window is the package [SC_Balance_Recorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Balance_Recorder.zip) (Windows). Its guide: [README_recorder.en.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/werkzeuge/README_recorder.en.md), everything in detail: [TELEMETRY.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRY.md).
