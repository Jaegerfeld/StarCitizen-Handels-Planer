# Quellen und Drittanbieter · Sources and third parties

Stand 06.12.2026. Der Handels-Planer holt fremde Daten **beim Bau** (Python-Skripte, `urllib`) und legt sie in die Seite; im Browser lädt er zur Laufzeit nur, was unter „Zur Laufzeit nachgeladen“ steht.

**Spalte „Bedingungen“:** „nicht geprüft“ = keine Nutzungsbedingungen gefunden oder nicht gelesen (Stand 06.12.2026).

## Daten

| Quelle | Was | Weg | Bedingungen |
|---|---|---|---|
| [star-head.de](https://star-head.de) (API `api.star-head.de`) | Waren, Shops, Preise, Orte | `handel_core.py` beim Bau | nicht geprüft |
| [UEX](https://uexcorp.space) (API 2.0) | Orte mit Frachtaufzug, Waren, Schiffe mit Laderaum | `logbuch_daten.py` beim Bau | nicht geprüft |
| [Star Citizen Wiki API](https://api.star-citizen.wiki) (`items`) | Shop-Preise der Gegenstände (UEX-Angebote) für den Lagerwert | `gegenstand_preise.py` beim Bau | nicht geprüft |
| Spieldaten von Star Citizen (`Data.p4k` → `Game2.dcb`, `global.ini`) | Aufträge, Ruf-Beträge und -Leitern, Waren-Kennungen, Gegenstandskatalog | Skripte in `werkzeuge/spieldaten/`, vom eigenen Spielordner | © Cloud Imperium Games; übernommen sind nur Zahlen, Kennungen und Namen, keine Texte |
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

Inoffizielle Fan-Seite, nicht mit Cloud Imperium Games verbunden (Hinweis nach Abschnitt XIII der [RSI-Nutzungsbedingungen](https://robertsspaceindustries.com/en/tos), Stand 30.10.2026). Star Citizen® ist eine Marke von Cloud Imperium Games. Kostenlos, ohne Werbung, ohne Gebühren.

---

## English

Third-party data is fetched **at build time** and baked into the page: star-head.de, UEX, the Star Citizen Wiki API (stock value), Star Citizen game data, the German community translation of `global.ini`, sc-market.space and own screenshots. Terms of use of these sources were not checked. Run-time downloads: Google Fonts (OFL), tesseract.js 5.1.1 (Apache-2.0), qrcode-generator 1.4.4 (MIT) from jsDelivr with SRI. This is an unofficial Fansite, not affiliated with Cloud Imperium Games; Star Citizen® is a trademark of CIG; game content © CIG. Free, no ads, no fees.
