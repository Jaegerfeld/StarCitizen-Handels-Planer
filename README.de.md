# StarCitizen Handels-Planer

Ein Standalone-HTML-Tool (offline lauffähig) für den Warenhandel in Star Citizen: **Top-Handelsrouten**, die **Handelsübersicht aller Waren** mit allen Kauf- und Verkaufsorten, Ansichten **nach Verkaufs- und Kaufort** und ein **Laderaum-Rechner** – Layout und Bedienung wie beim [Bauplan-Planer](https://github.com/Jaegerfeld/StarCitizen-Bauplan-Planer) und [Wikelo-Planer](https://github.com/Jaegerfeld/StarCitizen-Wikelo-Planer).

**🌐 Online-Version:** im SC Cockpit: https://jaegerfeld.github.io/sc-cockpit/#/fracht/handel · Einzelseite: https://jaegerfeld.github.io/StarCitizen-Handels-Planer/app.html

## Funktionen

- **Routen:** drei Tabellen – legale Bulk-Routen (Kauf-Bestand ≥ 100 SCU), höchste Margen insgesamt, illegale Routen – mit Kauf-/Verkaufsort, Preisen, Marge/SCU und, je nach gewähltem Laderaum, **Einsatz und Gewinn pro Ladung**. Warnung, wenn der Bestand am Kaufort kleiner als der Laderaum ist.
- **Alle Waren:** jede Ware mit bestem Kaufort (günstigster Ort mit Bestand), bestem Verkaufsort, Marge, Bestand; Suche, Filter (Typ, legal, System), sortierbare Spalten; Klick auf eine Zeile zeigt **alle** Kauf- und Verkaufsorte mit Preis, Bestand, Container und Stand.
- **Nach Verkaufsort / Nach Kaufort:** je Ort, was sich dort mit Gewinn verkaufen bzw. einladen lässt (Mehr-Waren-Ladung planen).
- **Fracht-Logbuch:** Buch führen, welche Ware in welchen Containern (1–32 SCU) an welcher Station oder auf welchem deiner Schiffe liegt. Schiffe mit Laderaum und Überladen (+1/3, schaltbar), Orte mit Frachtaufzug, Verschieben per Drag & Drop oder Klick, Journal mit Rückgängig, Suche über alle Orte, Lagerwert mit optionalem Einkaufspreis und bestem Verkaufsort, Umpacken in andere Containergrößen. Gespeichert im Browser und wahlweise in einer eigenen Datei (z. B. USB-Stick oder geteilter Ordner, Chrome/Edge), Export als JSON (wieder einlesbar) und XLSX.
- **Sitzungen:** liest die Spiel-Logs (`StarCitizen\LIVE` bzw. `PTU`) im Browser und zeigt je Sitzung Ende (normal/abgestürzt), letzten Server/Shard mit Region, letzten Ort und letztes Schiff – nach einem Absturz sieht man so, wo man war. Die Logs verlassen den Rechner nicht.
- **Game.log:** zeigt den Inhalt der Spiel-Logs zum Durchsehen: suchen, nach Fehlern und Kategorie filtern, live mitlesen.
- **Ruf:** schätzt aus denselben Logs den Ruf je Organisation als Balken zum nächsten Rang: einmal mit dem mobiGlas abgleichen (Rang + Balken in %), danach zählt der Reiter die abgeschlossenen Missionen mit ihrem Ruf-Wert aus den Spieldaten und einem je Organisation gelernten Faktor dazu. Geteilte Missionen als Spanne. Der Abgleich geht auch per Screenshot der mobiGlas-Seite „Ruf“: Die Seite misst die Balken selbst – oder mit vielen Screenshots auf einmal („Screenshots abgleichen …“, Dateien oder ein ganzer Ordner): Die Seite liest die Organisation aus der Überschrift (Texterkennung, tesseract.js beim ersten Mal geladen), nimmt je Organisation das neueste Bild und zeigt vor dem Übernehmen eine Prüfliste. Seit 1.59.0 nennt die aufgeklappte Karte den schnellsten Weg zum nächsten Rang: bis zu drei freigeschaltete Aufträge mit dem meisten Ruf und die ungefähre Zahl nötiger Abschlüsse. Je Organisation zeigt eine Übersicht alle bekannten Missionen nach der Rufstufe, ab der sie freigeschaltet sind; die Missionstexte lassen sich zuschalten (aus der Sprachdatei im geladenen Spielordner). Die Organisationen sind nach den Gilden ab Alpha 5.0 gruppiert; ohne Abgleich lassen sie sich ausblenden. „Aufs Handy …“ überträgt Rang und Balken per QR-Code aufs Handy (dort nur ansehen); das Fracht-Logbuch kann man genauso aufs Handy übernehmen. Die Ruf-Tabelle (`ruf_tabelle.json`) kommt seit 1.56.0 aus den Spieldaten selbst: `py werkzeuge/spieldaten/ruf_bauen.py --p4k "<…\StarCitizen\LIVE\Data.p4k>"` liest je Auftrag Organisation, Ruf-Betrag, Mindeststufe und Titel aus der `Data.p4k` (bei jedem Patch neu bauen und committen). Abgeschlossene Missionen ordnet der Reiter über die Auftrags-ID im Game.log exakt zu. Seit 1.57.0 kommen auch die Rangleitern aus den Spieldaten, und der Ruf zählt je Leiter. Seit 1.58.0 hat eine zweite Leiter der Organisation (Covalex: „Ansehen“, im mobiGlas weiter unten) einen eigenen Balken und einen eigenen Abgleich; der Abgleich mit vielen Screenshots erkennt die Leiter an der Überschrift über den Kacheln. Die deutschen Rangnamen kommen weiter aus `python ruf_daten.py <Pfad zu global.ini>` (Anmerkungen der deutschen Community-Übersetzung).
- **Laderaum-Rechner:** Cutlass Black (46), Freelancer (66), Mercury Star Runner (114) oder eigener SCU-Wert.
- Zweisprachig (DE/EN), Hell/Dunkel, Auswahl bleibt im Browser gespeichert.
- **Täglich frische Daten:** die Online-Version wird jeden Tag neu gebaut (GitHub Actions, 05:00 UTC). Der Knopf „Neuesten Stand laden (GitHub)“ holt die `data.json` dieses Builds von GitHub Pages – auch aus einer Offline-Kopie heraus – statt star-head direkt abzufragen. Rechtsklick auf den Knopf setzt auf die eingebauten Build-Daten zurück.
- **Downloads** (Online-Version): `SC_Waren_Handelsuebersicht.xlsx` (Übersicht · Nach Verkaufsort · Nach Kaufort · Alle Preise · Info), `SC_Waren_Top_Handelsrouten.md`, `data.json`.

## Nutzung

- **Einfach benutzen:** die Online-Version oben öffnen oder `SC_Handels_Planer.html` doppelklicken (läuft komplett offline).
- **Mit frischen Daten neu bauen:** `Handels_Planer_aktualisieren.bat` (Windows) / `.sh` (Linux) / `.command` (macOS) starten, oder:

  ```bash
  python handels_planer_bauen.py          # HTML + data.json + Routen-Markdown
  python handels_planer_bauen.py --xlsx   # zusätzlich die Excel-Datei (braucht openpyxl)
  python handels_planer_bauen.py --cache  # Rohdaten aus handel_cache.json (zum Entwickeln, schont star-head)
  ```

  Das zieht Waren, Shops und Preise von star-head.de (rund 280 Abfragen, 10–30 s) und backt sie in `SC_Handels_Planer.html`. Es wird nur die Python-Standardbibliothek benötigt; `openpyxl` nur für `--xlsx`.

## Eigene Daten aus Konsolen-Screenshots

Preise, die du selbst an der Handelskonsole abgelesen hast, kommen über den [SC Screenshot-Auswerter](https://github.com/Jaegerfeld/StarCitizen-Screenshot-Auswerter) herein: dessen `auswertung.json` (nach dem Prüfen heruntergeladen) in den Ordner `eigene_daten/` legen und neu bauen. Gleicher Shop + Ware + Art ersetzt die star-head-Zeile, Neues kommt dazu, Zeilen mit Status „zu prüfen“ bleiben draußen. Die Zeilen sind in der Warendetail-Tabelle als „eigene Daten“ markiert. Alternativ `python handels_planer_bauen.py --eigene <Datei|Ordner>`. Der Ordner bleibt lokal (gitignored); die Online-Version enthält nur star-head-Daten.

## Wie es funktioniert

- `handel_core.py` – die **einzige** Stelle mit der Fachlogik: Abruf (`fetch_all`), bester Kauf (günstigster Ort mit Bestand > 0, sonst günstigster) und bester Verkauf (teuerster Ort), Marge, Routen-Auswahl (`select_routes`), Ansichten nach Ort, Routen-Guide als Markdown.
- `handel_xlsx.py` – die Excel-Datei aus denselben Daten.
- `handels_planer_bauen.py` – baut die App; alle Auswertungen kommen aus `handel_core`, die App rendert nur.
- Die Daten sind **community-gepflegt** (star-head.de) und teils Tage alt („Stand“ je Preiszeile). Marge/SCU rechnet ohne Sprit, Zeit und Risiko. Vor dem Kauf im Spiel gegenprüfen.

## Quellen

- Waren, Shops, Preise: **star-head.de** (API `commodity`, `shop`, `shopitem/price`, `celestialobject`, `location`)
- Fracht-Logbuch (Orte mit Frachtaufzug, Waren, Schiffe mit Laderaum): **UEX** (API 2.0 `terminals`, `commodities`, `vehicles`)
- Lagerwert (Shop-Preise der Gegenstände): **Star Citizen Wiki API** (`items`, mit den UEX-Angeboten)
- Ruf, Waren-Kennungen, Gegenstandskatalog: **Spieldaten von Star Citizen** (`Data.p4k` → `Game2.dcb`, `global.ini`; Zahlen, Kennungen, Namen und die englischen Missionstexte)
- Deutsche Rangnamen und Zuordnung Organisation → Leiter: **deutsche Community-Übersetzung** der `global.ini` (SC-Deutsch), Ruf-Leitern ergänzend von **sc-market.space**
- Bibliotheken zur Laufzeit: **tesseract.js** (Texterkennung im Ruf-Abgleich) und **qrcode-generator** (Handy-QR) von jsDelivr, Schriften von Google Fonts
- Alles mit Bedingungen: [QUELLEN.md](QUELLEN.md)

## Lizenz

BSD-3-Clause, siehe `LICENSE`. This site is not endorsed by or affiliated with the Cloud Imperium or Roberts Space Industries group of companies. All game content and materials are copyright Cloud Imperium Rights LLC and Cloud Imperium Rights Ltd. Star Citizen®, Squadron 42®, Roberts Space Industries®, and Cloud Imperium® are registered trademarks of Cloud Imperium Rights LLC. All rights reserved.
