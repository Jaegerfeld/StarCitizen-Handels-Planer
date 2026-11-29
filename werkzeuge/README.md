# Werkzeuge

## Kontostand-Aufzeichnung (`Kontostand_aufzeichnen.bat`)

Schreibt deinen aUEC-Kontostand mit, während du spielst: eine Zeile je Änderung in `kontostand.jsonl`, mit Uhrzeit, Stand und Schiffsklasse. Daraus zeigt der Reiter **Sitzungen**, wie sich dein Konto in jeder Sitzung tatsächlich entwickelt hat, also mit Verkauf, Tanken, Reparatur, Strafen und Prämien.

**Einmal einrichten**

1. Python 3.10 oder neuer installieren, danach `grpcio`:
   ```
   py -m pip install grpcio
   ```
2. Telemetrie des Spiels einschalten (bis 4.10):
   ```
   setx GRPC_CLIENT_SERVER_ENABLED true
   ```
   Danach den RSI Launcher **über das Symbol im Infobereich** der Taskleiste beenden und neu starten. Den Launcher nur zu schließen oder bloß das Spiel neu zu starten reicht nicht.
   Ab 5.0 kommt laut GameGlass-Doku stattdessen `server.game.telemetry.enabled = 1` in die `user.cfg`; das ist noch nicht geprüft.

**Jedes Mal**

`Kontostand_aufzeichnen.bat` doppelklicken, das Fenster offen lassen und spielen. Das Programm wartet selbst, bis das Spiel läuft, und hält Spielneustarts aus. Beenden mit Strg+C.

Die Datei liegt unter `%USERPROFILE%\SC-Cockpit\kontostand.jsonl`, also außerhalb von OneDrive. Ein anderer Ort geht mit `Kontostand_aufzeichnen.bat --datei D:\irgendwo\kontostand.jsonl`.

**Gut zu wissen**

- Der Kontostand sagt nicht, wofür Geld kam oder ging. Auftragsprämien und Schiffskäufe zählen mit.
- Die Feldnummern stammen aus einem eigenen Probelauf mit 4.10.3, weil CIG kein Schema veröffentlicht. Verschiebt ein Patch das Feld, meldet das Programm „Kontostand nicht gefunden“ und schreibt nichts Falsches.
- Geschrieben werden nur Uhrzeit, Kontostand und Schiffsklasse. Spielername und Kennungen kommen nicht in die Datei, und das Programm sendet nichts nach außen.

---

## Balance recorder (`Kontostand_aufzeichnen.bat`)

Records your aUEC balance while you play: one line per change in `kontostand.jsonl` (time, balance, ship class). The **Sessions** tab uses it to show how your balance actually changed in each session.

Setup:
1. Run `py -m pip install grpcio`.
2. Run `setx GRPC_CLIENT_SERVER_ENABLED true`.
3. Fully quit the RSI Launcher from the tray icon and start it again.

Then double-click the .bat before playing and keep the window open.

The file goes to `%USERPROFILE%\SC-Cockpit\kontostand.jsonl`, or wherever `--datei` points. Only the time, balance and ship class are written, and nothing is sent anywhere. The field numbers come from a 4.10.3 probe. If a patch moves them, the tool reports "Kontostand nicht gefunden" instead of writing wrong numbers.
