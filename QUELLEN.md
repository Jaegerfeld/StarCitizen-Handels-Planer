# Quellen und Drittanbieter · Sources and third parties

Stand 30.12.2026. Der Handels-Planer holt fremde Daten **beim Bau** (Python-Skripte, `urllib`) und legt sie in die Seite; im Browser lädt er zur Laufzeit nur, was unter „Zur Laufzeit nachgeladen“ steht.

**Spalte „Bedingungen“:** „nicht geprüft“ = keine Nutzungsbedingungen gefunden oder nicht gelesen (Stand 06.12.2026).

## Daten

| Quelle | Was | Weg | Bedingungen |
|---|---|---|---|
| [star-head.de](https://star-head.de) (API `api.star-head.de`) | Waren, Shops, Preise, Orte | `handel_core.py` beim Bau | nicht geprüft |
| [UEX](https://uexcorp.space) (API 2.0) | Orte mit Frachtaufzug, Waren, Schiffe mit Laderaum; seit 1.94.0 Shop-Preise der Gegenstände (`items_prices_all`) für den Lagerwert | `logbuch_daten.py`, `gegenstand_preise.py` beim Bau | nicht geprüft |
| [Star Citizen Wiki API](https://api.star-citizen.wiki) (`items`) | Klassennamen der Gegenstände zu den UEX-Preisen; deren UEX-Angebote nur, wenn UEX nicht antwortet | `gegenstand_preise.py` beim Bau | nicht geprüft |
| [scunpacked-data](https://github.com/StarCitizenWiki/scunpacked-data) (Archiv der Wiki-API, `items.json`) | Klassennamen der Gegenstände, nur wenn die Wiki-API nicht antwortet | `gegenstand_preise.py` beim Bau | keine Lizenzangabe im Repo (geprüft 30.12.2026); Spieldaten © CIG |
| [FleetYards.net](https://fleetyards.net) (API v1) | Gegenprobe Laderaum; übernommen ist nur die Bestätigung in `laderaum_spiel.json` | einmalige Abfrage | keine Nutzungsbedingungen für Daten gefunden (gelesen 06.12.2026); Code GPL-3.0 |
| Spieldaten von Star Citizen (`Data.p4k` → `Game2.dcb`, `global.ini`) | Aufträge, Ruf-Beträge und -Leitern, Waren-Kennungen, Gegenstandskatalog, Laderaum-Berichtigung (`laderaum_spiel.json`, von Hand geprüft, gemeinsam mit dem Schiffskauf-Planer) | Skripte in `werkzeuge/spieldaten/`, vom eigenen Spielordner | © Cloud Imperium Games; übernommen sind Zahlen, Kennungen und Namen, dazu seit 1.77.0 die englischen Missionsbeschreibungen im Wortlaut (`missionstexte_en.json`, Text © CIG, unverändert; eine ausdrückliche Erlaubnis dafür ist uns nicht bekannt) |
| Spieldaten von Star Citizen (`Game2.dcb`, englische `global.ini`) | Wirkung der Materialqualität auf gecraftete Schiffsteile und deren Normalwerte (`qualitaet_spiel.json`) | `werkzeuge/spieldaten/qualitaet_bauen.py` im Bauplan-Planer, Kopie hier | © Cloud Imperium Games; nur Zahlen, Kennungen und Namen |
| Deutsche Community-Übersetzung der `global.ini` (SC-Deutsch, vom Spieler installiert) | Anmerkungen „# Ruf: … XP“, deutsche Rangnamen | `ruf_daten.py` | nicht geprüft |
| [sc-market.space](https://sc-market.space) (API `game-data`) | Ruf-Leitern (nur noch Ergänzung) | `ruf_daten.py --sc-market` | nicht geprüft |
| Eigene Bildschirmfotos | mobiGlas-Ruf, Handelskonsolen | Ruf-Abgleich, Preise über den Screenshot-Auswerter | eigene Aufnahmen; Spielinhalt © CIG |

## Zur Laufzeit nachgeladen

| Was | Von | Lizenz | Hinweis |
|---|---|---|---|
| Schriften Exo 2 und Rajdhani | Google Fonts (`fonts.googleapis.com`, `fonts.gstatic.com`) | SIL Open Font License | ohne Verbindung Systemschriften; Google sieht dabei deine IP-Adresse |
| tesseract.js 5.1.1 | cdn.jsdelivr.net (mit SRI-Prüfsumme) | Apache-2.0 | Texterkennung, erst beim ersten Gebrauch; Kern und Sprachdaten lädt die Bibliothek nach ihrer Voreinstellung selbst nach (vermutlich ebenfalls jsDelivr, nicht geprüft) |
| qrcode-generator 1.4.4 | cdn.jsdelivr.net (mit SRI-Prüfsumme) | MIT | QR-Code für die Handy-Ansicht, erst beim ersten Gebrauch |

## Marke und Fan-Hinweis

Hinweis im Wortlaut, den CIG für Fan-Werke vorgibt (Fankit Agreement, Ziff. 2.7):

> This site is not endorsed by or affiliated with the Cloud Imperium or Roberts Space Industries group of companies. All game content and materials are copyright Cloud Imperium Rights LLC and Cloud Imperium Rights Ltd. Star Citizen®, Squadron 42®, Roberts Space Industries®, and Cloud Imperium® are registered trademarks of Cloud Imperium Rights LLC. All rights reserved.

Kostenlos, ohne Werbung, ohne Gebühren. Die Tools nutzen kein Material aus dem Fankit; Spielbilder sind von CIG geduldet, eine ausdrückliche Erlaubnis gibt es dafür nicht (Einschätzung, siehe RSI-Nutzungsbedingungen Abschnitt XIII).

---

## English

Third-party data is fetched **at build time** and baked into the page: star-head.de, UEX (also the stock value), the Star Citizen Wiki API and, if it is down, its archive scunpacked-data (class names for the stock value), Star Citizen game data (since 1.77.0 including the English mission descriptions verbatim, text © CIG, we know of no explicit permission for this; also a small hand-checked cargo correction table, confirmed by FleetYards.net), the German community translation of `global.ini`, sc-market.space and own screenshots. Terms of use of these sources were not checked. Run-time downloads: Google Fonts (OFL), tesseract.js 5.1.1 (Apache-2.0), qrcode-generator 1.4.4 (MIT) from jsDelivr with SRI. This site is not endorsed by or affiliated with the Cloud Imperium or Roberts Space Industries group of companies. All game content and materials are copyright Cloud Imperium Rights LLC and Cloud Imperium Rights Ltd. Star Citizen®, Squadron 42®, Roberts Space Industries®, and Cloud Imperium® are registered trademarks of Cloud Imperium Rights LLC. All rights reserved. Free, no ads, no fees; no Fankit material is used.
