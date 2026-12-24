# Telemetrie und Game.log – was wir lesen, wie du es nutzt

Stand: Star Citizen LIVE 5.0.0, Kontostand-Rekorder 3.0.0, 19.12.2026 (Messungen zu den Feldern aus 4.10.3).
[English version](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRY.md)

Diese Beschreibung erklärt, welche Daten der Handels-Planer und das [SC Cockpit](https://jaegerfeld.github.io/sc-cockpit/) aus deinem Spiel lesen. Sie zeigt Schritt für Schritt, wie du alles einrichtest, und was jede Einstellung bewirkt. Sie trennt dabei, was wir gemessen haben, was andere dokumentieren und was nur vermutet ist.

## Auf einen Blick

Wir lesen aus **zwei Quellen**. Beide liegen nur auf deinem Rechner.

1. **Die Telemetrie** ist ein Live-Datenstrom, den Star Citizen selbst anbietet. Ein Browser kann ihn nicht direkt lesen. Dafür gibt es ein kleines Hilfsprogramm, den **Kontostand-Rekorder**, das Werte daraus in eine Datei schreibt.
2. **Das Game.log** ist eine Textdatei, die das Spiel bei jedem Start neu anlegt (dazu ältere Logs im Ordner `logbackups`). Die liest die Webseite direkt, wenn du im Reiter **Sitzungen** den Log-Ordner lädst. Dafür brauchst du nichts zu installieren.

| Was du siehst | Quelle | Brauchst du den Rekorder? |
|---|---|---|
| Letzter Shard, Server, letzter Ort, letztes Schiff, letzter Absturz | Game.log | nein |
| Verlorene eigene Schiffe je Sitzung | Game.log | nein |
| Käufe und Verkäufe am Warenterminal (Ware, Menge, Preis, Ort) | Game.log | nein |
| **Aus dem Log erkannt** im Fracht-Logbuch | Game.log | nein |
| Ruf: abgeschlossene Aufträge je Organisation | Game.log | nein |
| Kontoverlauf je Sitzung (Spalte **Konto**, Karte **Zuletzt**) | Telemetrie | **ja** |
| **⏱ Messung**: was eine Fahrt gebracht hat | Telemetrie + Game.log | **ja** |
| Beschriftung von Kontoänderungen als Kauf oder Verkauf | Telemetrie + Game.log | **ja** |
| Bordanzeige im SC Cockpit: Schiff, Treibstoff, Waffen, Täuschkörper, Vitalwerte | Telemetrie | **ja** |

Du kannst also mit dem Game.log allein schon viel nutzen. Den Rekorder brauchst du nur, wenn du wissen willst, wie sich dein Kontostand tatsächlich entwickelt hat, oder wenn du im SC Cockpit die Bordanzeige live sehen willst.

## Was die Telemetrie ist

- Star Citizen stellt einen Datenstrom auf `127.0.0.1:2942` bereit. Diese Adresse erreicht nur dein eigener Rechner, nicht das Netz. Technisch ist es gRPC, Dienst `sc.game.telemetry.v1.GameTelemetryService`, Methode `TelemetryStream`.
- Er kommt von CIG. Mit 5.0 hat CIG ihn offiziell beschrieben, mit allen Feldern: [Star Citizen SDK, Telemetry](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/telemetry/). Dazu gehören Vitalwerte, Ort, Schiffsstatus, Waffen, Spielzustand, verfolgter Auftrag und Ereignisse.
- Der Strom läuft nur, solange das Spiel läuft, und er ist ausgeschaltet, bis du ihn einschaltest (siehe Tutorial).
- **Seit 5.0 braucht er eine Passphrase.** Das Spiel erzeugt sie, du kopierst sie im Spiel und gibst sie einmal im Rekorder ein. Ohne sie gibt das Spiel keine Daten heraus.
- Die Felder haben im Strom nur Nummern. Unsere Zuordnung stammt aus einem eigenen Probelauf mit 4.10.3. Sie stimmt mit der Beschreibung überein, die CIG mit 5.0 veröffentlicht hat (zum Beispiel 6.2.4 = `uec_balance`, 3.2.2 = `class_name`).
- Der Rekorder ist ein unabhängiges Fan-Werkzeug, nicht von Cloud Imperium Games oder Roberts Space Industries unterstützt. Er liest nur und löst nie eine Aktion im Spiel aus.

### Was in LIVE 4.10.3 ankommt (gemessen am 29. und 30.11.2026)

- Etwa 17 Nachrichten je Sekunde, jede ein vollständiger Abzug aller Werte.
- **aUEC-Kontostand**: Feld 6.2.4. Der Wert stimmte genau mit der Anzeige im Spiel überein, beim Kaufen und Verkaufen auf die aUEC genau.
- **Schiff**: Klassenname im Feld 3.2.2, zum Beispiel `ARGO_MOLE_Teach`.
- Außerdem kommen Vitalwerte, Haltung und Sitz, Treibstoff, Waffen und Täuschkörper. Diese Bedeutungen haben wir aus den Werten erschlossen, eine Dokumentation der Feldnummern gibt es nicht. Die Bordanzeige des SC Cockpits zeigt sie an (siehe unten). Mit der Anzeige im Spiel abgeglichen haben wir bisher Puls und Schwerkraft (01.12.2026: 60 bpm und 1,00 G im mobiGlas). Dabei zeigte sich, dass die erste Zuordnung dieser beiden Felder um eine Stelle versetzt war; das ist seit Cockpit 0.28.1 korrigiert. Die übrigen Bordwerte sind nicht einzeln gegengeprüft.

### Neu in 5.0 (laut CIG, noch nicht von uns genutzt)

- **Ort** als Kette vom System bis zum lokalen Ort, dazu die Zuständigkeit und ob du in einer Waffenruhezone bist.
- **Verfolgter Auftrag** mit Titel, Auftraggeber, aktuellem Ziel und Ablaufzeit, außerdem **CrimeStat**, **Quantensprung** mit Ziel und Restzeit, Schilde und Zustand des Schiffs.
- **Spielzustand** (Menü, Ladebildschirm, im Spiel) und ein Zähler je Abzug. Beides schreibt der Rekorder ab 3.0.0 in `zustand.json`.
- Fracht und Inventar kommen auch in 5.0 nicht im Strom. Sie bleiben im Game.log.

### Was in 4.10.3 nicht ankam

- **Der Ort.** Die Doku führt ihn nicht als PTU-Feld, im Probelauf fehlte er trotzdem, zu Fuß wie im Schiff. Deshalb kommt der Ort weiter aus dem Game.log.
- **Fracht.** Weder im leeren noch im beladenen Schiff kam ein Feld dazu, das nach Fracht aussieht. Fracht steht nur im Game.log.
- Alle Felder, die die Doku als PTU-Felder führt: verfolgter Auftrag, Shard, Universumszeit, Schilde, Rumpf, CrimeStat.

### Was wir davon nutzen

- **Für den Kontoverlauf** zwei Felder: **Kontostand** und **Schiffsklasse**. Nur sie schreibt der Rekorder in `kontostand.jsonl`.
- **Für die Bordanzeige** des SC Cockpits (ab Handels-Planer 1.46.0) schreibt er zusätzlich `zustand.json`: Schiffsklasse, Flugwerte wie Treibstoff, Energiegruppen, Waffen, Täuschkörper, Vitalwerte (Gesundheit, Sauerstoff, Hunger, Durst, Körpertemperatur, Puls), Haltung, Kontostand und Umgebung. Was genau drinsteht und was nicht, steht unter [Die Datei `zustand.json`](#die-datei-zustandjson-ab-1460).

## Was wir aus dem Game.log lesen

Das Game.log ist ausführlich. Wir werten nur bestimmte Zeilen aus:

- **Sitzung**: Beitritt zum Shard, Region, Server, Spielende und Absturz.
- **Ort und Schiff**: wo du warst und welches Schiff du zuletzt geflogen hast. Shard-Namen, wie das Spiel sie beim Beitritt zeigt, kommen aus einer Tabelle eigener Screenshots. Sie gelten nur für den Spielstand, zu dem sie erfasst wurden.
- **Verluste**: zerstörte eigene Schiffe.
- **Warenhandel**:
  - Kauf (`SendCommodityBuyRequest`): Preis, Menge, Laden und eine **Kennnummer der Ware** (`resourceGUID`). Einen Warennamen enthält die Zeile nicht.
  - Verkauf (`SendCommoditySellRequest`): Betrag und Menge.
  - Nach jedem Kauf listet das Spiel die eigenen Kisten am Ort (`AddPlayerCommodityItem`). Aus dem Unterschied vorher/nachher ergeben sich die gekauften Kisten. Das übernehmen wir nur, wenn genau eine Ware zur gekauften Menge passt.
  - **Welche Ware es war**, ergibt sich auf vier Wegen, in dieser Reihenfolge:
    1. aus der Tabelle [`waren_kennnummern.json`](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/waren_kennnummern.json), die jeder Bau mitbringt (seit 1.44.0 alle 201 Waren des Spiels, aus den Spieldaten von Patch 4.10.3 gelesen; Taranite, Gold und Ranta Dung zusätzlich von Hand geprüft);
    2. aus Kennnummern, die dein Logbuch bei früheren Übernahmen gemerkt hat (im Browser);
    3. aus der Warenliste, die das Spiel beim Öffnen des Terminals ins Log schreibt, wenn sie nur eine Ware zulässt, auch über mehrere Läden hinweg;
    4. als **Vorschlag nach dem Preis**: Passt der Preis je SCU an diesem Ort zu genau einer Ware in unseren Preisdaten (erst genau auf ±1 aUEC, sonst ±0,5 %), wählt das Logbuch sie vor. Das ist eine Vermutung, weil Community-Preise Tage alt sein können; du bestätigst sie einzeln.
- **Ruf**: abgeschlossene Aufträge mit Auftraggeber.

Das Game.log enthält auch deinen Spielernamen, deinen Account und Serveradressen. Die Seite liest die Dateien nur in deinem Browser und schickt nichts weg. Chrome fragt beim Laden trotzdem „Dateien hochladen?“, so heißt sein Dialog für jede Ordnerauswahl.

## Tutorial

### Teil 1: Einmal einrichten (etwa 10 Minuten)

Du brauchst Windows und Python 3.10 oder neuer.

1. **Python prüfen.** Öffne PowerShell und tipp `py --version`. Steht dort 3.10 oder höher, geht es weiter mit Schritt 2. Sonst installiere Python von [python.org](https://www.python.org/downloads/) und hak dabei „Add python.exe to PATH“ an, oder tipp in PowerShell `winget install Python.Python.3.12`.
2. **Paket holen.** Öffne den [Handels-Planer](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/) oder das [SC Cockpit](https://jaegerfeld.github.io/sc-cockpit/) (Bereich **Pilot**), dann den Reiter **Sitzungen**, und klick **⬇ Kontostand-Rekorder (Windows)**. Oder lade direkt [SC_Kontostand_Rekorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Kontostand_Rekorder.zip).
3. **Entpacken.** Entpack den Ordner `SC-Kontostand-Rekorder` an einen festen Platz, zum Beispiel unter Dokumente. Darin liegen fünf Startdateien, das Programm, diese Beschreibung und die Lizenz.
4. **Einrichten.** Doppelklick auf `Telemetrie_einrichten.bat`. Das Fenster arbeitet drei Schritte ab und meldet jeden:
   - `[1/3]` legt eine eigene Python-Umgebung unter `%USERPROFILE%\.venvs\sc-telemetrie` an. Dein übriges Python bleibt unberührt.
   - `[2/3]` installiert dort das Paket `grpcio`, das den Datenstrom lesen kann. Dafür braucht es Internet.
   - `[3/3]` setzt für dein Windows-Konto die Variable `GRPC_CLIENT_SERVER_ENABLED=true`. Bis 4.10 schaltete sie die Telemetrie ein. Ob 5.0 sie noch braucht, haben wir nicht geprüft; sie schadet nicht.
5. **Launcher neu starten.** Das ist der Schritt, an dem es am häufigsten hakt. Eine neue Windows-Variable sehen nur Programme, die danach starten. Der RSI Launcher läuft aber im Hintergrund weiter, auch wenn du sein Fenster schließt, und startet das Spiel. Also: Rechtsklick auf das RSI-Symbol im Infobereich der Taskleiste (unten rechts, eventuell hinter dem Pfeil), **Quit**, dann den Launcher neu starten. Nur das Spiel neu zu starten reicht nicht.
6. **Im Spiel einschalten (ab 5.0).** Im Spiel **Options → Comms, FOIP, VR & Head Tracking** öffnen. Dort **Game Telemetry** auf **Yes** stellen. **Local Services Access** bleibt auf *Local Only*, **Game Telemetry Actions** bleibt aus, der Rekorder braucht sie nicht. Darunter steht die **Game Telemetry Passphrase**: kopieren. Mit **New Passphrase** erzeugst du eine neue; dann fragt der Rekorder beim nächsten Verbinden wieder danach.

Statt im Menü geht es auch über die Datei `user.cfg` im Ordner `LIVE` (laut CIG): `server.game.telemetry.enabled = 1` schaltet ein, `server.game.telemetry.passphrase = …` legt die Passphrase fest. Steht dort eine Passphrase, nimmt der Rekorder sie von selbst.

Einen zweiten Lauf von `Telemetrie_einrichten.bat` verträgt alles. Er meldet die Umgebung als „vorhanden“ und aktualisiert nur `grpcio`.

### Teil 2: Bei jedem Spielen aufzeichnen

1. Doppelklick auf `Kontostand_aufzeichnen.bat`, **bevor oder während** du spielst. Das Fenster zeigt zuerst, wohin es schreibt, zum Beispiel:
   ```
   Kontostand-Aufzeichnung → C:\Program Files\Roberts Space Industries\StarCitizen\SC-Cockpit\kontostand.jsonl
     (neben dem LIVE-Ordner von Star Citizen; ändern mit Kontostand_Speicherort_waehlen.bat)
   Beenden mit Strg+C. Das Fenster darf offen bleiben, während du spielst.
   Warte auf das Spiel … (Telemetrie eingeschaltet? Siehe README.md neben diesem Programm)
   ```
   Steht in der Klammer „Ausweichordner“, hat das Programm Star Citizen nicht gefunden oder durfte dort nicht schreiben.
   Beim ersten Start fragt das Fenster nach der **Passphrase** (Tutorial Teil 1, Schritt 6). Füg sie ein (Rechtsklick oder Strg+V) und drück Enter. Die Eingabe bleibt unsichtbar, damit sie in einem Stream nicht zu sehen ist. Der Rekorder merkt sie sich auf diesem Rechner. Lehnt das Spiel sie später ab, etwa nach **New Passphrase**, fragt er wieder.
2. Sobald das Spiel läuft, erscheint „Verbunden – warte auf den Kontostand …“. Im Universum folgt bei jeder Änderung eine Zeile, zum Beispiel:
   ```
   19:42:10  1.250.000 aUEC
   19:48:31  1.170.000 aUEC  (-80.000 aUEC)
   ```
3. Lass das Fenster offen. Beendest du das Spiel oder stürzt es ab, wartet das Programm einfach auf den nächsten Start und versucht es alle 10 Sekunden neu. Zum Beenden drückst du Strg+C oder schließt das Fenster.

### Teil 3: Kontoverlauf ansehen

1. Öffne den Reiter **Sitzungen** und klick **📁 Log-Ordner laden …**. Wähle `…\Roberts Space Industries\StarCitizen\LIVE` (oder `PTU`).
2. Klick **💰 Kontostand-Datei laden …** und wähle die `kontostand.jsonl`. Den Ort hat das Fenster des Rekorders beim Start angezeigt. Chrome und Edge merken sich die Datei für den nächsten Besuch.
3. Die Karte **Zuletzt** zeigt jetzt den Stand am Anfang und am Ende der Sitzung und den Unterschied. Aufgeklappt stehen die größeren Änderungen mit Uhrzeit und Schiff. Änderungen unter 1.000 aUEC sind zu einer Zeile zusammengefasst. In der Tabelle steht der Betrag je Sitzung in der Spalte **Konto**.

Gezählt wird alles, was dein Konto bewegt: Warenhandel, Auftragsprämien, Tanken, Reparatur, Versicherung, Strafen, Schiffs- und Teilekäufe.

### Teil 4: Eine Fahrt messen

1. Lade Log-Ordner und Kontostand-Datei wie in Teil 3.
2. Klick vor der Fahrt im Feld **⏱ Messung** auf **Messung ab jetzt**. Hast du den Start verpasst, klapp bei **Zuletzt** die Änderungen auf und klick bei der passenden auf **ab hier messen**.
3. Fahr deine Route: kaufen, fliegen, verkaufen.
4. Lade danach den Log-Ordner neu (**⟳ Neu einlesen** oder **📁 Log-Ordner laden …**), damit die neuen Käufe und Verkäufe dazukommen. Dann klick **Messung beenden**.
5. Die Messung zeigt jede Kontoänderung mit neuem Stand und am Ende das Delta. Kontoänderungen, die zu einem Kauf oder Verkauf im Log passen, sind beschriftet, zum Beispiel „🛒 Kauf 24 SCU Taranite · Samson & Son's Salvage Center“. Was ohne Beschriftung bleibt, war kein Warenhandel am Terminal, zum Beispiel Versicherung, Tanken oder eine Prämie.

**Wie die Beschriftung zustande kommt:** Eine Kontoänderung bekommt einen Handel aus dem Log, wenn die Richtung stimmt (Kauf = Abbuchung), der Betrag bis auf 1 aUEC gleich ist und beide höchstens 90 Sekunden auseinanderliegen. Passen mehrere, gewinnt der zeitlich nächste. Gemessen lagen Kontoänderung und Logzeile 0 bis 3 Sekunden auseinander.

### Teil 5: Käufe und Verkäufe ins Fracht-Logbuch übernehmen

Dieser Teil braucht nur das Game.log, keinen Rekorder.

1. Lade im Reiter **Sitzungen** den Log-Ordner.
2. Öffne das **Fracht-Logbuch** (im Cockpit: **Fracht → Logbuch**). Oben steht eine Zeile mit **Abgleich einschalten**. Klick darauf. Ab diesem Moment zählen deine Käufe und Verkäufe, ältere bleiben außen vor.
3. Nach dem Handeln lies im Reiter **Sitzungen** den Log-Ordner neu ein.
4. Im Logbuch erscheint **📒 Aus dem Log erkannt** mit jedem Kauf und Verkauf: Ware, Menge, Ort, Kisten und Preis. Klick **Alle übernehmen** oder je Zeile **Übernehmen**. Was nicht passt, nimmst du mit **Verwerfen** heraus.
5. Fehlt eine Angabe, steht in der Zeile „⚠ Bitte wählen“ und daneben das passende Feld. Möglich sind die Ware, der Ort, die Kisten („3 × 8, 1 × 4“, nur mit „Kistengrößen abfragen“, sonst schätzt das Logbuch sie aus der Menge) und bei Handel direkt am Schiff, ob die Ware auf ein Schiff ging oder aus einem kam.
   - Steht dort „💡 Ware nach dem Preis erkannt: …“, ist die Ware vorgewählt. Prüf sie und klick in dieser Zeile **Übernehmen**. **Alle übernehmen** und die Automatik lassen solche Zeilen stehen.
   - Mit jeder Übernahme merkt sich das Logbuch, welche Ware zu dieser Kennnummer gehört. Beim nächsten Kauf derselben Ware steht „✓ Ware von einer früheren Übernahme gemerkt.“, und der Reiter **Sitzungen** beschriftet die Kontoänderung mit dem Namen.
   - **gemerkte Waren-Kennnummern kopieren** unten im Feld kopiert deine gemerkten Einträge im Format von [`waren_kennnummern.json`](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/waren_kennnummern.json). Direkt unter der Zeile `"kennnummern": {` eingefügt, kennt der nächste Bau diese Waren für alle von Anfang an. So füllt sich die Tabelle nach und nach.
6. Dabei gilt eine Regel: **Gekaufte Ware liegt danach im Inventar der Station, verkaufte kommt von dort.** Lädst du Ware ins Schiff, verschiebst du sie im Logbuch selbst, per Ziehen oder Klick.

## Einstellungen und was sie bewirken

### Im Spiel und in Windows

| Einstellung | Wirkung | Rückgängig |
|---|---|---|
| `GRPC_CLIENT_SERVER_ENABLED=true` (setzt `Telemetrie_einrichten.bat`, gilt bis 4.10) | Das Spiel öffnet den Datenstrom auf `127.0.0.1:2942`, nur für deinen Rechner. Programme auf deinem Rechner können ihn lesen, solange das Spiel läuft. Ob der Strom die Leistung des Spiels merklich kostet, haben wir nicht gemessen; im Probelauf ist uns nichts aufgefallen. | Siehe [Ausschalten und entfernen](#ausschalten-und-entfernen). |
| **Game Telemetry** = Yes (im Spiel: Options → Comms, FOIP, VR & Head Tracking; ab 5.0) | Das Spiel öffnet den Datenstrom auf `127.0.0.1:2942`, nur für deinen Rechner, und gibt Daten nur mit der Passphrase heraus. | Auf No stellen. |
| **Game Telemetry Passphrase** / **New Passphrase** (ab 5.0) | Die Passphrase, die jedes Programm mitschicken muss. Eine neue macht die alte ungültig; laufende Verbindungen enden. | – |
| `server.game.telemetry.enabled = 1`, `server.game.telemetry.passphrase = …` in der `user.cfg` (ab 5.0, laut CIG) | Dasselbe wie die beiden Einstellungen im Menü. Eine Passphrase von dort nimmt der Rekorder vor der gemerkten. Selbst ausprobiert haben wir die `user.cfg` nicht. | Zeilen löschen. |

### Rekorder

| Einstellung | Wirkung |
|---|---|
| Standard-Speicherort | Ein Ordner `SC-Cockpit` neben dem LIVE-Ordner, zum Beispiel `C:\Program Files\Roberts Space Industries\StarCitizen\SC-Cockpit\`. Das Programm sucht Star Citizen an den üblichen Orten auf allen Laufwerken. Findet es nichts oder darf es dort nicht schreiben, nimmt es `%LOCALAPPDATA%\SC-Cockpit\`. |
| `Kontostand_Speicherort_waehlen.bat` | Öffnet eine Ordnerauswahl. Die Wahl bleibt gespeichert (in `%APPDATA%\SC-Cockpit\rekorder.json`) und gilt vor dem Standard. Liegt am bisherigen Ort schon eine Datei, wird sie mitkopiert. |
| Umzug des Spiels | Das Programm merkt sich die zuletzt beschriebene Datei. Liegt das Ziel beim nächsten Start woanders (neuer LIVE-Ordner, anderer gewählter Ordner), übernimmt es den bisherigen Verlauf einmal in die neue Datei, nach Zeit sortiert, und sagt es im Fenster. Die alte Datei bleibt liegen. Fehlt der gewählte Ordner, schreibt es neben den gefundenen LIVE-Ordner und nennt den Grund. Im Reiter **Sitzungen** dann „Andere Kontostand-Datei …“ und die neue Datei wählen; endet die geladene Datei lange vor der neuesten Sitzung, weist die Seite darauf hin. |
| `Kontostand_aufzeichnen.bat --datei D:\pfad\kontostand.jsonl` | Anderer Ort nur für diesen einen Lauf, ohne die gemerkte Wahl zu ändern. |
| Passphrase (ab 3.0.0) | Fragt das Fenster beim ersten Start und immer dann, wenn das Spiel sie ablehnt. Gemerkt wird sie in `%APPDATA%\SC-Cockpit\rekorder.json`, im Klartext wie im Spielprofil. Steht eine in der `user.cfg`, gilt die. Läuft der Rekorder minimiert per Autostart, wartet er, bis du sein Fenster öffnest; eine abgelehnte Passphrase schickt er nicht noch einmal. |
| Autostart (ab 1.46.0) | Beim ersten Start fragt das Fenster einmal: „Soll die Aufzeichnung künftig automatisch mit Windows starten (minimiert)? [j/N]“. Bei **j** legt es im Autostart-Ordner von Windows (`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\SC-Kontostand-Rekorder.bat`) einen Eintrag an. Er startet `Kontostand_aufzeichnen.bat` nach dem Anmelden minimiert, das Fenster wartet dann auf das Spiel. Bei jedem Start zeigt der Eintrag wieder auf den aktuellen Ordner, auch wenn du den Rekorder verschoben hast. Die Antwort steht in `rekorder.json`. |
| `Rekorder_Autostart.bat` | Fragt erneut und schaltet den Autostart an oder ab. Ohne Rückfrage geht es mit `Kontostand_aufzeichnen.bat --autostart an` oder `--autostart aus`. |
| Positionen (ab 3.1.0) | Beim ersten Start fragt das Fenster einmal, ob Positionen aus `/showlocation` für die Rohstoffkarte Nyx I erfasst werden sollen (**t** = Fund nur mit Fund-Taste Strg+Alt+Umschalt+F, **a** = alle als Fund, sonst aus). Ein Hintergrund-Faden liest die Zwischenablage nur, wenn Windows eine Änderung meldet, und behält nur Text der Form `Coordinates: x:… y:… z:…`. Er schreibt `positionen_nyx1.json` neben `kontostand.jsonl` (Zeit, Breite, Länge, Höhe, `fund` oder `weg`, letzte 24 Stunden). Braucht keine Telemetrie. Die Antwort und eine eigene Fund-Taste (`fund_taste`) stehen in `rekorder.json`. |
| `Positionen_erfassen.bat` | Fragt erneut. Ohne Rückfrage: `Kontostand_aufzeichnen.bat --positionen aus`, `taste` oder `alle`. |
| Alte Datei unter `%USERPROFILE%\SC-Cockpit\` (bis Version 1.35.0) | Wird beim ersten Start einmal an den neuen Ort kopiert. Die alte bleibt liegen. |

Die Reihenfolge ist: `--datei`, dann der gewählte Ordner, dann neben LIVE, dann `%LOCALAPPDATA%`.

### Die Datei `kontostand.jsonl`

Jede Zeile ist ein JSON-Objekt, die Zeiten in UTC (Beispielwerte):

```
{"t": "2026-11-30T18:41:55Z", "verbunden": true}
{"t": "2026-11-30T18:42:10Z", "auec": 1250000, "schiff": "DRAK_Cutlass_Black"}
{"t": "2026-11-30T18:48:31Z", "auec": 1170000, "schiff": "DRAK_Cutlass_Black"}
```

- `verbunden` markiert den Beginn eines Datenstroms, also meist einen Spielstart.
- Eine neue Zeile entsteht, wenn sich Kontostand **oder** Schiffsklasse ändern. Wechselst du nur das Schiff, steht dieselbe Zahl mit anderem Schiff da.
- Die Datei wächst langsam, um eine Zeile je Änderung. Du kannst sie jederzeit löschen. Dann beginnt der Verlauf neu, und ältere Sitzungen zeigen „Für diese Sitzung gibt es keine Kontostand-Aufzeichnung.“.

### Die Datei `zustand.json` (ab 1.46.0)

Neben `kontostand.jsonl` schreibt der Rekorder etwa alle 2 Sekunden `zustand.json`: den letzten Stand aus dem Datenstrom für die Bordanzeige des SC Cockpits. Die Datei wird jedes Mal ersetzt, sie wächst nicht.

- Enthalten sind nur diese Teile des Stroms, als Baum nach Feldnummern: Schiffsklasse, Flugwerte (Treibstoff, Kurs, Warnleuchten), Energiegruppen, Waffen, Täuschkörper, Vitalwerte, Haltung, Kontostand und Umgebung. Ab 3.0.0 dazu der Kopf jedes Abzugs (Zähler, Spielzeit) und der Spielzustand (Menü, Ladebildschirm, im Spiel, Pause).
- **Nicht** enthalten sind der Anzeigename des Schiffs, der Sitzname, der Spielername, die Passphrase und alles andere.
- Die Zuordnung der Feldnummern steckt im Cockpit. Sie stammt aus einem Probelauf am 29.11. und stimmt mit CIGs Beschreibung zu 5.0 überein. Verschiebt ein Patch ein Feld, zeigt die Bordanzeige dort nichts oder Unsinn, bis wir sie anpassen.
- `"verbunden": false` heißt: Das Spiel ist beendet oder der Strom abgerissen. Steht dabei `"grund": "passphrase"`, fehlt die Passphrase oder das Spiel lehnt sie ab. `"grund": "spiel_ohne_passphrase"` heißt: Das Spiel läuft, die Telemetrie ist darin aber noch nicht eingeschaltet. Ist `t` älter als ein paar Sekunden, läuft der Rekorder nicht.

### Im Reiter Sitzungen

| Knopf | Wirkung |
|---|---|
| **📁 Log-Ordner laden …** | Liest Game.log und die neuesten Logs aus `logbackups`, zusammen höchstens 25 Dateien. |
| **📌 Ordner merken …** | Merkt den Ordner dauerhaft (Chrome und Edge). Liegt Star Citizen unter `C:\Program Files`, lässt Chrome das nicht zu. Dann lädst du bei jedem Besuch neu. Ab 1.47.0 geht auch der Ordner `StarCitizen` darüber: Dann kommen Logs aus `LIVE` und die Kontostand-Datei aus `SC-Cockpit` von selbst, und beides wird alle 15 bis 30 Sekunden neu gelesen, wenn sich etwas geändert hat. Im SC Cockpit verwaltet das Feld **📡 Datenquellen** in der Übersicht dieselben Verbindungen. |
| **💰 Kontostand-Datei laden …** | Liest `kontostand.jsonl`. Chrome und Edge merken sich die Datei. |
| **Messung ab jetzt**, **ab hier messen**, **Messung beenden**, **Messung verwerfen** | Setzen Start und Ende einer Messung. Die Messung bleibt im Browser gespeichert, bis du sie verwirfst oder eine neue startest. |

### Im Fracht-Logbuch

| Knopf | Wirkung |
|---|---|
| **Abgleich einschalten** / **Abgleich ausschalten** | Startet oder beendet die Übernahme aus dem Log. Gezählt wird ab dem Einschalten. |
| **automatisch übernehmen** | Bucht beim Einlesen alles sofort, was keine Rückfrage hat. Handel mit offener Frage bleiben stehen. Standard: aus. |
| **Übernehmen**, **Alle übernehmen** | Bucht einzelne oder alle sofort übernehmbaren Handel. |
| **Verwerfen** | Nimmt einen Handel heraus, ohne zu buchen. |
| **Rückgängig** (oder Strg+Z) | Nimmt jede Übernahme zurück, auch die automatische. |

Das Logbuch merkt sich, was übernommen oder verworfen wurde. Liest du denselben Log erneut ein, bucht es nichts doppelt.

## Rekorder aktualisieren

Der Rekorder hat eine eigene Fassung, unabhängig von der Nummer des Handels-Planers. Ab 2.0.0 zeigt sein Fenster sie beim Start. Gibt es eine neuere, weist dich die Übersicht des SC Cockpits darauf hin, wenn dort der Live-Zustand oder der Ordner `StarCitizen` verbunden ist.

1. Lade das neue Paket und entpack es, egal wohin.
2. Doppelklick darin auf `Aktualisieren.bat`. Es sucht deinen bisherigen Rekorder. Findet es ihn nicht, wählst du seinen Ordner selbst.
3. Läuft der Rekorder, fragt das Fenster, ob es ihn schließen darf. Danach ersetzt es die Programmdateien und startet ihn wieder.
4. Den entpackten Ordner kannst du löschen.

Kontostand, gemerkter Speicherort, Python-Umgebung und die Antwort zum Autostart bleiben. `Aktualisieren.bat` lädt nichts aus dem Internet.

## Wenn etwas nicht klappt

| Meldung oder Zeichen | Bedeutung | Abhilfe |
|---|---|---|
| „Das Spiel läuft, hat aber noch keine Passphrase“ | Die Telemetrie ist im Spiel noch nicht eingeschaltet. | Im Spiel **Game Telemetry** auf **Yes** stellen (Tutorial Teil 1, Schritt 6). Der Rekorder verbindet sich dann von selbst. |
| „Das Spiel lehnt die Passphrase ab“ | Falsch kopiert, oder im Spiel wurde eine neue erzeugt. | Im Spiel die Passphrase neu kopieren und im Rekorder-Fenster einfügen. Läuft er minimiert, sein Fenster in der Taskleiste öffnen. |
| „Das Spiel lehnt die Passphrase aus user.cfg ab“ | In der `user.cfg` steht eine andere als im Spiel. | Die Zeile `server.game.telemetry.passphrase` in der `user.cfg` berichtigen oder löschen. |
| „Zu viele Versuche mit falscher Passphrase“ | Das Spiel sperrt nach mehreren falschen Versuchen kurz. | Abwarten, der Rekorder versucht es nach 10 Sekunden neu. |
| Der Rekorder zeigt dauerhaft „Warte auf das Spiel …“, obwohl das Spiel läuft | Der Datenstrom ist nicht an. | Im Spiel **Game Telemetry** prüfen (ab 5.0). Bis 4.10: Launcher über das Infobereich-Symbol beenden und neu starten (Tutorial Teil 1, Schritt 5) und prüfen, ob die Variable gesetzt ist: in PowerShell `[Environment]::GetEnvironmentVariable('GRPC_CLIENT_SERVER_ENABLED','User')` muss `true` zeigen. |
| „Kontostand nicht gefunden (seit 60 s)“ | Im Menü oder Ladebildschirm ist das normal. Im Universum heißt es: Ein Patch hat das Feld verschoben. | Im Menü abwarten. Bleibt es im Universum, schreibt das Programm absichtlich nichts. Dann muss die Feldnummer im Programm nachgezogen werden. |
| „Der Rekorder ist noch nicht eingerichtet“ | Das Programm läuft ohne die eingerichtete Umgebung: Python oder das Paket `grpcio` fehlt. | Nennt das Fenster Python, erst Python installieren (Teil 1, Schritt 1). Dann `Telemetrie_einrichten.bat` starten. |
| „Python fehlt“ beim Einrichten | Weder `py` noch `python` gefunden. | Python installieren (Teil 1, Schritt 1), danach `Telemetrie_einrichten.bat` erneut starten. Diesen Weg haben wir nicht selbst durchgespielt. |
| „Dieses Python ist zu alt“ beim Einrichten | Das gefundene Python ist älter als 3.10. | Ein neueres Python installieren, das alte darf bleiben. Danach `Telemetrie_einrichten.bat` erneut starten. |
| „Einrichtung abgebrochen“ | Ein Schritt ist fehlgeschlagen. Die Meldung darüber nennt den Grund. | Meist fehlt Internet für `grpcio`. |
| Kontoänderung ohne Beschriftung | Kein passender Kauf oder Verkauf im geladenen Log. | Log-Ordner nach der Fahrt neu laden. Versicherung, Tanken und Prämien bleiben immer ohne Beschriftung. |
| „Für diese Sitzung gibt es keine Kontostand-Aufzeichnung.“ | Der Rekorder lief in dieser Sitzung nicht, oder die geladene Datei ist eine andere. | Den Rekorder beim nächsten Mal mitlaufen lassen und die richtige Datei laden. |

## Datenschutz

- Der Datenstrom geht nur über `127.0.0.1`, also innerhalb deines Rechners.
- Der Rekorder schreibt in `kontostand.jsonl` nur **Uhrzeit, Kontostand und Schiffsklasse**, in `zustand.json` nur die oben genannten Teile. Den Spielernamen und die Kennungen, die der Strom auch enthält, schreibt er nicht. Er sendet nichts ins Internet. Nur beim Einrichten lädt `pip` das Paket `grpcio` herunter.
- Die **Passphrase** zeigt der Rekorder nie an und schreibt sie in keine Datendatei. Er merkt sie sich nur in `%APPDATA%\SC-Cockpit\rekorder.json` auf deinem Rechner. Gib diese Datei nicht weiter. Wer die Passphrase hat, kann auf deinem Rechner die Telemetrie lesen; mit **New Passphrase** im Spiel machst du sie ungültig.
- Die Webseite liest Game.log und `kontostand.jsonl` nur in deinem Browser. Gespeichert wird im Browser (Logbuch, Messung, Zwischenspeicher der Sitzungen), nicht auf einem Server.
- Teilst du Screenshots oder Dateien, denk daran: Das Game.log enthält Spielernamen, Account und Serveradressen.

## Ausschalten und entfernen

Diese Schritte haben wir nicht selbst durchgespielt. Sie kehren aber genau um, was die Einrichtung getan hat.

1. **Telemetrie aus:** ab 5.0 im Spiel **Game Telemetry** auf **No** stellen. Bis 4.10 in PowerShell
   ```
   reg delete "HKCU\Environment" /v GRPC_CLIENT_SERVER_ENABLED /f
   ```
   Danach den Launcher wieder über das Infobereich-Symbol beenden und neu starten. Die Variable nur auf `false` zu setzen, haben wir nicht geprüft.
2. **Python-Umgebung entfernen:** den Ordner `%USERPROFILE%\.venvs\sc-telemetrie` löschen.
3. **Autostart aus:** `Rekorder_Autostart.bat` und mit **n** antworten, oder `SC-Kontostand-Rekorder.bat` aus dem Autostart-Ordner löschen (Windows-Taste + R, `shell:startup`).
4. **Gemerkten Speicherort, Passphrase, Autostart- und Positionen-Antwort entfernen:** `%APPDATA%\SC-Cockpit\rekorder.json` löschen.
5. **Aufzeichnung entfernen:** `kontostand.jsonl`, `zustand.json` und `positionen_nyx1.json` löschen (Ort wie oben).
6. **Im Browser:** Im Fracht-Logbuch **Abgleich ausschalten**. Die Messung verwirfst du mit **Messung verwerfen**.

## Grenzen und Ausblick

- **Der Kontostand sagt nicht, wofür.** Warum Geld kam oder ging, wissen wir nur bei Warenhandel am Terminal, weil der im Log steht.
- **Feldnummern können sich ändern.** CIG behält sich vor, Felder zu ändern oder abzuschalten. Nach einem Patch kann der Kontostand an anderer Stelle stehen. Der Rekorder meldet das, statt falsche Zahlen zu schreiben.
- **Handel direkt am Schiff:** Kauf- und Verkaufszeilen haben ein Merkmal `autoLoading`. Dass `1` „direkt ins oder aus dem Schiff“ bedeutet, stützt bisher ein einzelner Verkauf. Deshalb fragt das Logbuch bei solchen Handeln immer nach.
- **Waren-Kennnummern:** Ob CIG die Kennnummern bei einem Patch ändert, wissen wir nicht. Die Tabelle nennt deshalb zu jedem Eintrag Datum und Spielversion. Nach einem großen Patch sollten wir sie stichprobenartig prüfen.
- **Kisten beim Verkauf:** Die Kistenliste in der Verkaufszeile ist nicht die verkaufte Menge. Wir nutzen sie nicht. Verkäufe buchen im Logbuch große Kisten zuerst aus.
- **Sammelbuchungen:** Reparatur, Munition, Quantum- und Wasserstofftreibstoff kamen im Probelauf als eine einzige Abbuchung. Dass das eine Summe ist, vermuten wir, belegt ist es nicht.
- **Ab 5.0** liefert der Strom laut CIG den Ort, den verfolgten Auftrag und CrimeStat. Nutzen wollen wir sie in späteren Fassungen, etwa um den Standort deines Schiffs von selbst einzutragen. Shard-Name und Universumszeit kommen nur, wenn im Spiel die Debug-Anzeige der Telemetrie an ist.
- Getestet haben wir unter Windows 11 mit einer Installation unter `C:\Program Files`.

## Mehr dazu

- [Kurzanleitung „Telemetrie & Fracht-Logbuch“](https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html) auf der Guides-Seite, mit Schema und den wichtigsten Schritten
- [Anleitung des Handels-Planers](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/ANLEITUNG.md) mit den Tutorials zum Fracht-Logbuch und zum Ruf
- [README der Werkzeuge](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/werkzeuge/README.md) (Kurzfassung, liegt auch im Paket)
- [Star Citizen SDK: Telemetry](https://developers.robertsspaceindustries.com/sc/sdk/5.0.0/telemetry/), die offizielle Beschreibung von CIG (ab 5.0)
- [GameGlass: Star Citizen data](https://gameglass.gg/games/star-citizen/data), die frühere Doku des Datenstroms
- [Quelltext des Rekorders](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/werkzeuge/kontostand_aufzeichnen.py)
