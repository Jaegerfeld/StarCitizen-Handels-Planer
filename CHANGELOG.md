# Changelog

Alle nennenswerten Änderungen an diesem Projekt. Format nach [Keep a Changelog](https://keepachangelog.com/de/1.0.0/), Versionierung nach [SemVer](https://semver.org/lang/de/).

## [1.96.0] – 2027-01-02

### Geändert
- **Fracht einbuchen: Die Anzahl startet bei 0 statt 1.** So ergibt **+5** genau 5 und **+10** genau 10. „Anzahl mindestens 1.“ erscheint erst, wenn du mit 0 einbuchen willst.

### Hinzugefügt
- **Fracht einbuchen: mit der Alt-Taste abziehen.** Solange du **Alt** gedrückt hältst, heißen die Knöpfe **−1**, **−5**, **−10** und **−50** und ziehen vom Feld ab, nie unter 0. Ein Hinweis unter den Knöpfen nennt das.

## [1.95.0] – 2027-01-02

### Hinzugefügt
- **Fracht-Logbuch: Fracht an einem Schiff oder Ort per Knopf leeren.** Am gewählten Schiff bucht **🗑 Laderaum leeren …**, am gewählten Ort **🗑 Lager leeren …** alle Fracht dort aus; ein Dialog nennt vorher Menge, Posten und Sorten. Der Papierkorb **🗑** rechts an einer Ware bucht nur diese Sorte aus, ohne Rückfrage. Beides lässt sich zurücknehmen, solange die Seite offen bleibt (↶ Rückgängig oder Strg+Z), und steht im Journal. Gedacht zum schnellen Aufräumen, wenn das Log einen Verkauf oder einen Schiffswechsel nicht erkannt hat. Schiff, Ort, Notizen und Inventar bleiben.
- **Fracht einbuchen: Anzahl per Klick hochzählen.** Neben dem Feld **Anzahl** stehen die Knöpfe **+1**, **+5**, **+10** und **+50**. Jeder Klick zählt die Zahl im Feld um diesen Schritt hoch; Wert und Warnungen im Dialog rechnen sofort mit. Tippen geht weiter.

## [1.94.0] – 2026-12-30

### Hinzugefügt
- **Shop-Preise für den Lagerwert direkt von UEX.** Der Bau holt die Kaufpreise der Gegenstände jetzt direkt bei UEX (`items_prices_all`) statt über die Kopie in der Star Citizen Wiki API; je Gegenstand zählt weiter das günstigste Angebot. Die Wiki-API liefert nur noch, welcher Klassenname zu welchem UEX-Eintrag gehört; antwortet sie nicht, kommt das aus ihrem Archiv [scunpacked-data](https://github.com/StarCitizenWiki/scunpacked-data). Antwortet UEX nicht, gelten wie bisher die Angebote aus der Wiki-API, klappt beides nicht, der gespeicherte Stand. Stand 30.12.: 2.755 Gegenstände mit Preis; 3 Preise sind jetzt niedriger (neuere Meldungen), 35 Gegenstände ohne aktuelle Meldung bei UEX verlieren ihren Preis, 16 bekommen einen. Das Bau-Protokoll nennt die Quelle.

## [1.93.2] – 2026-12-30

### Behoben
- **Screenshot-Abgleich im Reiter „Ruf“ erkennt übersetzte Fraktionsnamen.** Mit deutscher Übersetzung steht im mobiGlas „VEREINTEN RESSOURCENARBEITER“ statt „United Resource Workers“; solche Bilder blieben bisher „nicht erkannt“. Der Abgleich vergleicht jetzt auch mit dem Namen aus der Sprachdatei, die du unter „Missionstexte anzeigen“ gewählt hast oder die im geladenen Log-Ordner liegt. Die Textschlüssel der Namen stehen neu in `ruf_tabelle.json` (`okeys`, gebaut von `ruf_bauen.py`). Ohne Sprachdatei nennt die Zeile „nicht erkannt“ diesen Weg. Eine früher gewählte Sprachdatei einmal neu wählen.

## [1.93.1] – 2026-12-29

### Behoben
- **Inventar-Einträge mit Spiel-Klassennamen finden ihren Katalogeintrag.** Ein Eintrag wie „Carryable 1H SQ Pyro Serverblade 7“ steht jetzt als „DCHS-07 Engineering Maintenance Comp-Board“ unter Sonstiges. Ebenso Einträge, deren Klasse aus dem Game.log eine angehängte Objektnummer trägt (`…_Serverblade_7_981730389886`). Die Seite ordnet solche Einträge beim Laden einmal zu; eigene Namen ohne Katalogeintrag bleiben unverändert.

## [1.93.0] – 2026-12-29

### Neu
- **Inventar zeigt, was ein Teil ist.** Unter Schiffskomponenten und Waffen stehen jetzt Art, Größe, Klasse und Güte, zum Beispiel „Bolide – Kraftwerk · S2 · Military · Güte B“, „GVSR Repeater – Laser-Repetierer · S2“ oder bei Handwaffen „Sniper Rifle · Energy (Laser)“. Die Angaben stammen aus den Beschreibungstexten der Spieldaten (neuer Katalogteil `merkmale`, gebaut von `katalog_bauen.py`); fehlt eine Angabe im Spiel, entfällt sie. Die Güte steht als Buchstabe wie im Spiel statt der Rohzahl, Klassen stehen englisch. Die Suche im Inventar findet auch diese Angaben (z. B. „Military“).

## [1.92.0] – 2026-12-28

### Neu
- **Stream-Deck-Taste FUND zum Herunterladen.** Im Rekorder-Paket liegt jetzt der Ordner `StreamDeck`: je ein importierbares Profil „SC Nyx I – FUND“ für Stream Deck MK.2, XL, +, + XL, Mini, Neo, Mobile und das virtuelle Stream Deck, das Symbol und eine Anleitung (DE/EN) mit Import und Nachbau von Hand. Die Taste sendet die Fund-Taste und `/showlocation`, der Rekorder (ab 3.1.1) speichert die Position als Fund. Gebaut von `werkzeuge/streamdeck_fund.py`.

## [1.91.1] – 2026-12-28

### Behoben
- **Rekorder 3.1.1: Die Fund-Taste kam im Spiel nicht an.** Strg+Alt+Umschalt+F (z. B. als erster Schritt einer Stream-Deck-Taste vor /showlocation) wurde über `RegisterHotKey` registriert. Solange Star Citizen im Vordergrund war, löste Windows sie nicht aus, und alle Positionen landeten als Wegpunkt. Der Rekorder erkennt die Kombination jetzt über einen Tastaturhook, der nur auf sie achtet. Das F der Kombination bekommt das Spiel nicht mehr, sonst öffnete Alt+F das Kreismenü statt des Chats; alle anderen Tasten gehen unverändert weiter. Aktualisieren mit `Aktualisieren.bat`.

## [1.91.0] – 2026-12-28

### Neu
- **Server-Ereignisse für die automatische Sicherung des SC Cockpits.** Der Reiter **Sitzungen** erkennt im Game.log jetzt auch, wann du einen Server verlässt (zurück ins Hauptmenü) und wann du das Spiel beendest, neben dem Beitritt. Für dich sichtbar ändert sich hier nichts; das SC Cockpit nutzt die Ereignisse, um beim Beitritt die letzte Sicherung zu laden und am Sitzungsende zu sichern.

## [1.90.1] – 2026-12-28

### Geändert
- **Sechs weitere Shard-Namen unter 5.0** aus Roberts Login-Screenshots (23.–28.12.), die Tabelle kennt jetzt 62 Shards. `pub_apse2a_13459838_020` heißt `organized_geocentric` (dreimal so gesehen, einmal anders).

## [1.90.0] – 2026-12-24

### Neu
- **Rekorder 3.1.0: Positionen für die Rohstoffkarte Nyx I.** Freiwillig, der Rekorder fragt einmal. Er liest den Text von `/showlocation` aus der Zwischenablage (sonst nichts), rechnet auf Breite, Länge und Höhe über Nyx I um und schreibt `positionen_nyx1.json` neben `kontostand.jsonl`. Die Rohstoffkarte zeigt die Positionen live. Mit der Fund-Taste (Strg+Alt+Umschalt+F höchstens 10 s vor `/showlocation`) wird eine Position zum Fund, sonst zum Wegpunkt, damit `/showlocation` für andere Werkzeuge nicht als Fund zählt. Braucht keine Telemetrie. Neu im Paket: `positionen.py`, `Positionen_erfassen.bat` (englisch `Capture_positions.bat`). Die Umrechnung stammt aus einer eigenen Messreihe (Abweichung zu VerseGuide unter 0,05°); ob sie über Patches hält, ist offen.

## [1.89.1] – 2026-12-23

### Geändert
- **Shard-Namen für 5.0.** Der Reiter **Sitzungen** zeigt jetzt auch für Shards des neuen Builds (5.0) den Namen, den das Spiel beim Beitritt anzeigt, etwa „gracious_transport“. Das sind 6 Shards aus Screenshots vom 19. bis 23.12. Dazu kommen 2 Shards aus dem alten Build (15. und 16.12.). Ein Shard (`pub_apse2a_13459838_020`) zeigte am 21.12. innerhalb von zwei Stunden zwei verschiedene Namen. Er bleibt ohne Namen, bis klar ist, woran das liegt.

## [1.89.0] – 2026-12-21

### Neu
- **Alle 36 Basen mit Frachtaufzug auf Nyx I von Anfang an.** Die Namen stehen fest in den Spieldaten (`nyx1.socpak`), mit demselben Rohnamen wie im Game.log. Das Fracht-Logbuch kennt sie jetzt ohne Besuch, mit Planet Nyx I und dem Zusatz „aus den Spieldaten“. Darunter sind 8 Covalex-Logistikstandorte und 3 feindliche Orte (Bloodthirst Storage, Shortspear Depot, Moraine Depot of Strength-IX). Die größte Kiste je Aufzug steht nicht in den Daten; es gilt bis auf Weiteres 32 SCU. Neues Bauskript `werkzeuge/spieldaten/orte_bauen.py` schreibt `orte_spiel.json` und erfasst künftige Starchitect-Planeten ohne Codeänderung. Basen, die ein Patch neu bringt, lernt das Logbuch weiter aus dem Game.log.

## [1.88.0] – 2026-12-21

### Neu
- **Orte auf Nyx I aus dem Game.log.** Nyx I baut seine Basen beim Spielen selbst („Starchitect“) und gibt ihnen Namen wie „Shubin Center FTK-723“. Keine Datenquelle kennt sie vorher. Öffnest du dort einen Frachtaufzug, schreibt das Spiel den Namen ins Log. Der Reiter **Sitzungen** legt den Ort dann im **Fracht-Logbuch** an, mit Planet aus dem Log (z. B. Nyx I), meldet das und vermerkt es im Journal. Der Ort steht danach in allen Ortslisten wie eine Station, mit dem Zusatz „aus dem Game.log“, und wandert mit Speicherdatei und Handy-Abgleich mit. Einlagern, Fracht und Inventar an diesem Ort ordnet die Seite ihm zu. Künftige Planeten werden genauso gebaut; sie kommen auf demselben Weg ins Logbuch.

## [1.87.3] – 2026-12-20

### Behoben
- **Leere SCU-Kisten im Inventar.** Die Kisten von 1 bis 8 SCU fehlten im Katalog und ließen sich nicht zubuchen. Jetzt stehen sie unter **Sonstiges › Behälter**: „Stor*All 1/2/4/8 SCU Self-Storage Container“ und die Piratenfassung „Salvaged Skull 1/2/4/8 SCU Container“.

## [1.87.2] – 2026-12-20

### Geändert
- **Sitzungen: Messung auch aus dem Cockpit.** Die Übersicht des SC Cockpits kann die Messung jetzt starten und beenden. Der Kasten „⏱ Messung“ unter Sitzungen zeigt sofort denselben Stand, auch in einem anderen Tab.

## [1.87.1] – 2026-12-19

### Behoben
- **Ruf: Balken bei leicht verschobenem mobiGlas.** Begann der Balken einige Pixel weiter rechts als üblich, galt er als leer (0 %), obwohl er gefüllt war, zum Beispiel bei Adagio (≈ 80 %), Eckhart Security und Northrock. Jetzt wird er gefunden.
- **Ruf: Kacheln höher als üblich.** Steht die Überschrift der Leiter dichter unter dem Titel (Red Wind), sitzen die Kacheln höher; der Screenshot wurde abgelehnt („keine hervorgehobene Rang-Kachel“). Jetzt sucht der Abgleich in dem Fall auch weiter oben und unten und weist auf die Abweichung hin.

## [1.87.0] – 2026-12-19

### Hinzugefügt
- **Ruf: die Gilden von Star Citizen 5.0.** Mercenary Guild, Interstellar Transport Guild, United Resource Workers und Academy of Science haben jetzt eine Karte mit ihrer Leiter „Standing“: sechs Ränge von Applicant bis Head Contractor (650, 1.550, 2.600, 3.750, 5.050 XP), ohne Elite. Ihre Aufträge zählen (Mercenary Guild 109, United Resource Workers 113, Interstellar Transport Guild 76, Academy of Science 6), und der Screenshot-Abgleich erkennt sie. Die Mercenary Guild ist mit einem mobiGlas-Screenshot belegt; die drei anderen zahlen laut Spieldaten auf dieselbe Leiter, im mobiGlas waren sie noch nicht zu sehen.

## [1.86.1] – 2026-12-19

### Behoben
- **Ruf: Screenshot der falschen Leiter.** Bei Organisationen mit zwei Leitern (etwa Foxwell: „Standing“ und „Security“) liest „Screenshot auswerten …“ im Abgleich jetzt die Überschrift über den Kacheln. Zeigt das Bild die andere Leiter, trägt es nichts ein und sagt, wo es hingehört. Bisher ergab der Security-Screenshot im Formular für „Standing“ einen viel zu niedrigen Rang (Sr. Contractor statt Head Contractor). Ist die Überschrift nicht lesbar, weist es darauf hin.

## [1.86.0] – 2026-12-19

### Hinzugefügt
- **Ruf: Security-Leiter bei Foxwell Enforcement.** Das mobiGlas zeigt bei Foxwell unter „Standing“ eine zweite Leiter „Security“ (Ränge wie bei Eckhart, von Applicant bis Elite Security Contractor). Die Karte zeigt sie jetzt als eigenen Abschnitt, auch ohne Logs. Kein Auftrag der Spieldaten zahlt darauf ein, deshalb zählen die Logs hier nichts; den Stand bringt ein Abgleich, von Hand oder per Screenshot („SECURITY“ über den Kacheln wird erkannt).

## [1.85.0] – 2026-12-19

### Geändert
- **Spieldaten von Star Citizen 5.0.** Spielstand ist jetzt 5.0.0 (Build 5.0.205.33738).
  - **Inventar und Fracht-Logbuch:** Der Gegenstands-Katalog kennt 8.828 Gegenstände, bisher 8.400.
  - **Ruf:** Aufträge, Leitern und Ränge kommen aus 5.0, jetzt 899 Aufträge mit Ruf statt 771. Neu ist die Leiter **Courier**; auf sie zahlt der Auftrag „Ling Shipment Delivery“ von Ling Family Hauling ein.
  - **Hydrogen Fuel:** Das Spiel führt die Ressource seit 5.0 unter neuem Schlüssel (`HydrogenFuel` statt `PlasmaFuel`). Vorhandene Einträge im Inventar ziehen beim Laden von selbst um.
  - **Laderaum:** Die Berichtigung für Starlifter A2 und MULE gilt weiter; die Frachtgitter sind in 5.0 unverändert.
  - **Crafting-Qualität:** Grundwerte aus 5.0. Geändert haben sich die Schildstärke von 62 Schilden und die Zielhilfe-Reichweite von 11 Radaren.

## [1.84.0] – 2026-12-19

### Geändert
- **Kontostand-Rekorder 3.0.0 für Star Citizen 5.0 (Pflicht-Update).** Seit 5.0 gibt die Telemetrie Daten nur noch mit einer Passphrase heraus; der Rekorder 2.0.0 bekommt deshalb nichts mehr. Der neue fragt beim ersten Start einmal nach der Passphrase (verdeckte Eingabe) und merkt sie sich auf deinem Rechner. Eine Passphrase aus der `user.cfg` nimmt er von selbst. Lehnt das Spiel sie ab, etwa nach **New Passphrase**, fragt er wieder; eine abgelehnte schickt er nicht noch einmal.
- **Klare Meldungen statt „Warte auf das Spiel“:** Der Rekorder sagt, wenn die Telemetrie im Spiel noch nicht eingeschaltet ist, wenn die Passphrase falsch ist oder wenn das Spiel nach falschen Versuchen kurz sperrt. In `zustand.json` steht der Grund, damit das SC Cockpit ihn anzeigen kann. Dazu schreibt er den Spielzustand (Menü, Ladebildschirm, im Spiel) und den Zähler je Abzug mit.
- **Einrichtung und Anleitungen** nennen den neuen Schritt im Spiel: **Options → Comms, FOIP, VR & Head Tracking → Game Telemetry** auf **Yes**, Passphrase kopieren. TELEMETRIE.md verweist auf CIGs offizielle Beschreibung der Telemetrie; unsere Feldnummern stimmen damit überein.

## [1.83.0] – 2026-12-16

### Geändert
- **Inventar: Filter so fein wie die Übernahme-Auswahl.** Statt acht Gruppen filterst du nach denselben Arten wie bei der Überwachung, zum Beispiel Handwaffen, Rüstung oder Schiffskomponenten. Zu einer gewählten Art erscheinen ihre Unterarten (Kühler, Schild, Helm …), dazu gibt es „Wikelo“. Mehrere Filter gelten zugleich. Gezeigt wird nur, was im Bestand vorkommt.

### Behoben
- **Sprung zu einem Gegenstand** setzt die Filter zurück, damit er nicht verborgen bleibt.
- **Handy:** Die Zeile mit dem Lagerwert bricht um und verbreitert die Seite nicht mehr.

## [1.82.0] – 2026-12-16

### Hinzugefügt
- **Inventar: gecraftete Schiffsteile mit ihren Werten.** Das Spiel zeigt am fertigen Teil nur grüne Endwerte. Klick beim Teil auf „🛠 Gecraftet“ und tipp sie ab; das Inventar rechnet daraus die Materialqualität je Platz. Aus einem Stapel wird dabei ein einzelnes Stück herausgelöst. Wahlweise trägst du die Qualität selbst ein.
- **Nicht im Lager, aber nicht weg:** Holst du ein gecraftetes Stück laut Log heraus, bleibt es als „eingebaut oder dabei“ im Inventar. Liegen dort verschiedene, fragt die Seite, welches es war, und beim Einlagern, welches zurückkommt.
- **Eingesetzt in:** Weist du ein Stück im Komponenten-Planer einem Schiff zu, steht das Schiff mit Platz im Inventar.

### Behoben
- **Mehrfach vergebene Namen:** Tippst du ein Teil ein, das es auch fest eingebaut in anderen Schiffen gibt (zum Beispiel Revenant Gatling), wählt das Inventar jetzt das normale Teil.

## [1.81.0] – 2026-12-16

### Hinzugefügt
- **Kontostand-Rekorder 2.0.0 mit eigener Fassung.** Der Rekorder zeigt seine Nummer beim Start und schreibt sie in `zustand.json`. So kann das SC Cockpit auf eine neue Fassung hinweisen.
- **Rekorder aktualisieren.** Neues Paket entpacken und `Aktualisieren.bat` starten: Sie findet den bisherigen Rekorder, fragt vor dem Schließen und ersetzt nur die Programmdateien. Kontostand, Einstellungen und Autostart bleiben.

## [1.80.2] – 2026-12-16

### Behoben
- **Kontostand-Rekorder ohne Python.** Fehlt Python oder ist es älter als 3.10, sagen alle Startdateien jetzt, was zu tun ist. Bisher kam beim Aufzeichnen nur eine unverständliche Windows-Meldung.
- **Einrichtung prüft die Python-Version.** Ein zu altes Python wird genannt. Eine defekte oder zu alte Umgebung des Rekorders legt die Einrichtung neu an.

## [1.80.1] – 2026-12-15

### Geändert
- **Startsprache nach Browser.** Beim ersten Besuch erscheint die Seite jetzt in der Sprache deines Browsers: Deutsch bei einem deutschen Browser, sonst Englisch. Eine Wahl über **DE | EN** gilt weiter und bleibt gespeichert.

## [1.80.0] – 2026-12-15

### Hinzugefügt
- **„Was ist neu?“ auf Englisch.** In der englischen Ansicht steht das Changelog jetzt auf Englisch, alle Versionen bis zurück zu 1.0.0. Der Link unten führt dort auf die englische Datei auf GitHub.

## [1.79.0] – 2026-12-15

### Hinzugefügt
- **Streamer-Modus.** Der Knopf **🎥 Streamer-Modus** in **Sitzungen** und **Game.log** verbirgt Server-Adresse, Shard, Spielernamen und Kennungen. Im Game.log gilt das auch für die Suche und für „Zeile kopieren“. Region, Ort und Schiff bleiben sichtbar. Die Wahl bleibt gemerkt.

## [1.78.0] – 2026-12-15

### Hinzugefügt
- **Kontostand-Rekorder auf Englisch.** In der englischen Ansicht lädt der Knopf jetzt ein eigenes Paket, `SC_Balance_Recorder.zip`: englische Startdateien (`Set_up_telemetry.bat`, `Record_balance.bat` …), englische Meldungen im Fenster und eine englische Anleitung. Es schreibt in dieselben Dateien wie das deutsche Paket. Wer schon aufzeichnet, muss nichts umstellen.

### Geändert
- Die englische Anleitung `TELEMETRY.md` nennt die englischen Dateinamen und Meldungen.

## [1.77.1] – 2026-12-15

### Geändert
- **Ruf auf Englisch:** Gilde „Local / personal boards“, Quellenzeile und einige Hinweise an Knöpfen waren in der englischen Ansicht noch deutsch.

### Behoben
- **Ruf: Gilden zählen richtig.** Eine Organisation galt schon als abgeglichen, wenn du sie nur aufgeklappt hast.
- **Ruf: „Aufträge nach Rang“ ohne Doppelte.** 20 alte oder übersetzte Titel, etwa „Mining und MOLE“, standen neben dem aktuellen englischen. In deinen Logs erkennt der Planer sie weiter.

## [1.77.0] – 2026-12-15

### Hinzugefügt
- **Missionstexte auf Englisch, ohne eigene Datei.** Im Reiter **Ruf** stehen die Beschreibungen aller Missionen der Tabelle jetzt im englischen Original bereit. Schalte **Missionstexte anzeigen** ein und klick auf einen Titel. Eine installierte Übersetzung ist dafür nicht mehr nötig.

### Geändert
- Auf der deutschen Seite erscheinen weiter die Texte deiner Übersetzung, wenn du die Sprachdatei gewählt hast. Fehlt sie oder ein einzelner Text, siehst du das englische Original.

## [1.76.0] – 2026-12-15

### Hinzugefügt
- **Flotte: sechs weitere Teach's Specials** lassen sich als Schiff wählen: Aegis Reclaimer, C.O. Nomad, Drake Golem, Drake Vulture, MISC Fortune und MISC Starfarer. Der Laderaum ist der des jeweiligen Grundschiffs.

## [1.75.0] – 2026-12-15

### Hinzugefügt
- **Flotte: Argo MOLE Teach's Special** lässt sich als Schiff wählen, mit 32 SCU wie die MOLE. UEX führt sie nicht als eigenes Schiff, deshalb fehlte sie bisher.

### Behoben
- **Sitzungen:** Geht eine MOLE Teach's Special verloren, findet die Meldung jetzt ihre Fracht im Logbuch.
- **Anleitung:** VariPuck S3 sind auch für einen 8-SCU-Container zu groß und werden von Hand eingetragen. Bisher standen VariPucks dort als Beispiel für den Umweg über den Container.

## [1.74.0] – 2026-12-15

### Hinzugefügt
- **Katalog: Erzbehälter, Treibstofftanks, Betankungsdüsen und Raketenhalterungen für Bodenfahrzeuge** (49 Einträge).
  - **Erzbehälter** (9), z. B. für Prospector, MOLE, Golem und ROC.
  - **Treibstofftanks** (26) zum Betanken anderer Schiffe, z. B. CR-60, Gargant und GSX-HP, auch die vorgefüllten.
  - **Betankungsdüsen** (8), z. B. RN-7s, Marlin und Lindstrom.
  - **Raketenhalterungen** (6) für Ballista, Cyclone und Nova.
- Tanks, die im Spiel nur „Fuel Tank“ heißen, bleiben draußen.

## [1.73.0] – 2026-12-15

### Hinzugefügt
- **Katalog: Sprungantriebe und Lebenserhaltung** (12 Einträge, „Schiffskomponenten“). Sprungantriebe: Explorer, Excelsior, Exodus, Exfiltrate und das 890 Jump Module. Lebenserhaltung: ComfortAir (Lite, normal, Plus, Max) und Safehab.

## [1.72.0] – 2026-12-15

### Hinzugefügt
- **Katalog: Flight Blades, Bomben und Schiffsmodule** (163 Einträge). Sie lassen sich von Hand auswählen, und der Log-Abgleich kennt ihre Namen.
  - **Flight Blades** (113): PHB, TSB und Standard je Schiff, unter „Schiffskomponenten“.
  - **Bomben** (3: Thunderball, Stormburst, Colossus) und **Bombenhalterungen** (11), unter „Schiffswaffen & Raketen“.
  - **Schiffsmodule** (36), z. B. für Retaliator, Apollo, Aurora Mk II und Hornet (Stor*All), dazu die Bodykits des Shiv.
- Flight Blades ohne eigenen Namen (im Spiel nur „Flight Blade“) bleiben draußen: Daran ist nicht zu erkennen, zu welchem Schiff sie gehören.
- Die Module der Galaxy stehen schon in den Spieldaten und sind deshalb dabei.

## [1.71.0] – 2026-12-15

### Hinzugefügt
- **Katalog: Waffenhalterungen und tauschbare Türme** (93 Einträge, „Schiffswaffen & Raketen“, Unterart „Waffenhalterung / Turm“), z. B. VariPuck S1 bis S7, feste Halterungen, PC2-Doppelhalterungen sowie Bug- und Kugeltürme der Hornet. Das Spiel führt sie als Türme, deshalb fehlten sie bisher. Sie lassen sich jetzt von Hand auswählen, und Käufe im Laden erkennt der Log-Abgleich. Das Einlagern über den Frachtaufzug schreibt das Spiel nicht mit Namen ins Log; der Umweg über einen Container steht in der Anleitung.
- Türme ohne eigenen Namen („Remote Turret“, „Manned Turret“) bleiben draußen: Sie gehören fest zum Schiff.
- Die Vorschläge beim Eintippen zählen jeden Namen nur einmal; bisher konnten viele gleichnamige Einträge andere verdrängen.
- Die Halterungen der Größen 8 und 9 heißen im Spiel selbst „VariPuck S6“; der Katalog übernimmt das.

## [1.70.0] – 2026-12-15

### Hinzugefügt
- **Reiter „Game.log“**: zeigt den Inhalt der Spiel-Logs, das aktuelle Game.log und alle Sicherungen aus `logbackups`. Er nutzt den Ordner, den du unter „Sitzungen“ gewählt hast.
- Suche, Filter „Nur Fehler“ und nach Kategorie mit Zeilenzahl. Ein Klick zeigt die Zeile in voller Länge, **Im Zusammenhang zeigen** die Zeilen davor und danach.
- **Live mitlesen** holt neue Zeilen alle 3 Sekunden (mit gemerktem Ordner, Chrome und Edge).
- Die Logs bleiben auf deinem Rechner; die Seite sendet nichts.

## [1.69.0] – 2026-12-13

### Hinzugefügt
- **Katalog: Läufe von Schiffswaffen** (73 Einträge, „Schiffswaffen & Raketen“, Unterart „Lauf“). Das Spiel gibt ihnen keinen Namen; sie heißen hier nach der Waffe, zu der sie laut Klassenname gehören, z. B. „SW16BR3 “Shredder” Repeater Barrel“.
- **Katalog: Dekostücke für Schiff und Hangar** (90 Einträge, „Sammel- & Dekostücke“), z. B. Schiffsmodelle, Wackelköpfe, Pflanzen und die Münze „One Empire 200th Anniversary Coin“.
- „Nur Wichtiges“ behält beide; in der eigenen Auswahl lassen sie sich abwählen.

## [1.68.0] – 2026-12-13

### Hinzugefügt
- **Katalog: GEO Resource Pod und Stor*All 1/8 SCU Storage Box.** Beide stehen unter „Sonstiges“, Unterart „Behälter“, und lassen sich damit in der Auswahl „Was wird überwacht?“ ausschließen. „Nur Wichtiges“ behält sie.

## [1.67.0] – 2026-12-13

### Hinzugefügt
- **Katalog: MedGel-Kanister, Brillen und Energiewaffen ohne Spielnamen** (34 Einträge). Damit lassen auch sie sich in der Auswahl „Was wird überwacht?“ ausschließen; bisher galten sie als unbekannt und wurden immer übernommen. Der MedGel-Kanister zählt zu „Medizin & Überleben“, die Brillen, Goggles und das Monokel zu „Kleidung“, die Waffen und ihre Magazine zu Handwaffen bzw. Magazinen. „Nur Wichtiges“ lässt den MedGel-Kanister und die Magazine weg.
- Für einige Waffen nennt das Spiel (4.10.3) keinen Namen. „Verdict LMG“ ist aus der benannten Variante „Verdict "Derivation" LMG“ abgeleitet; die Energiepistole von Kastak und das Energiegewehr von ASAD tragen eine Beschreibung mit dem Zusatz „unnamed“, bis das Spiel sie benennt.

## [1.66.0] – 2026-12-13

### Hinzugefügt
- **Katalog: Zugangskarten, Comp-Boards, Datenträger und Scrips** (43 Einträge aus den Spieldaten, z. B. PYAM Security Keycard, DCHS-07 Engineering Maintenance Comp-Board, ASD Secure Drive, Council Scrip, MG Scrip). Sie stehen mit ihrem Spielnamen im Inventar statt mit dem Rohnamen aus dem Log und lassen sich unter „Sonstiges“ einzeln aus- und einschalten. „Nur Wichtiges“ behält sie. Wer in der eigenen Auswahl „Sonstiges“ ausgeschaltet hat, bekommt sie nicht mehr angeboten (außer Wikelo-Gegenstände, wenn diese immer überwacht werden).

## [1.65.3] – 2026-12-13

### Behoben
- **Inventar: Die Auswahl „Was wird überwacht?“ greift jetzt auch bei der automatischen Übernahme zuverlässig.** Kam ein Ereignis aus dem Log an, bevor der Gegenstands-Katalog geladen war (z. B. solange das Inventar noch nicht geöffnet war), übernahm die Seite alles, auch Ausgeschlossenes wie Magazine. Sie lädt den Katalog jetzt zuerst. Lässt er sich nicht laden, wird nichts automatisch übernommen (außer bei „Alles“), und das Inventar sagt es.
- **Sicherungen („Fuse“) stehen jetzt im Katalog** (Werkzeuge & Geräte, Unterart „Sicherung“) und lassen sich ausschließen; „Nur Wichtiges“ lässt sie weg. Bisher kannte der Katalog sie nicht, und Unbekanntes gilt als überwacht.

### Geändert
- **Ace Interceptor Helmet steht bei den Ernte- & Fundstücken** (Unterart „Trophäe“) wie die Artefakt-Fragmente, nicht mehr bei der Rüstung: Er ist ein Tauschgegenstand für Wikelo. Bestehende Einträge zeigen die neue Einordnung von selbst.

## [1.65.2] – 2026-12-13

### Geändert
- **Shard-Namen: 17 weitere Shards erkannt**, z. B. `euw1b_450` capable_ions, `ape1a_100` delightful_force_field, `use1b_320` magical_wavelength. Sie stammen aus Anmelde-Screenshots vom 03. bis 13.12.2026. Die Tabelle kennt jetzt 48 Shards für Build 13165946. Kein Paar widerspricht einem anderen; `euw1b_500` (admiring_rendezvous) und `euw1b_520` (elated_comet) trugen nach sechs bzw. sieben Tagen noch denselben Namen.

## [1.65.1] – 2026-12-10

### Behoben
- **Sitzungen: Warennamen englisch.** Die Beschriftung von Käufen und Verkäufen in der Messung zeigte für elf Waren noch eigene deutsche Namen (z. B. „Taranit“, „Ranta-Dung“, „Quantentreibstoff“). Sie steht jetzt in beiden Sprachen mit dem englischen Namen des Spiels (Taranite, Ranta Dung, Quantum Fuel, Organics …), wie im übrigen Planer seit 1.65.0.

## [1.65.0] – 2026-12-10

### Geändert
- **Eigennamen immer im englischen Original.** Ränge, Rangleitern und Gegenstände stehen jetzt auch in der deutschen Ansicht englisch, wie im Spiel und auf star-head/UEX – keine Mischung aus deutschen und englischen Namen mehr. Ruf: die Rangnamen kommen aus den englischen Spieldaten (z. B. „Jr. Contractor“ statt „Auftragnehmer Junior“, „Standing“ statt „Ansehen“); die Ruf-Tabelle ist neu gebaut, an Schwellen und Aufträgen hat sich nichts geändert. Inventar: angezeigt wird der englische Name; wer den deutschen tippt, findet den Gegenstand weiter. „Screenshots abgleichen …“ erkennt die Leiter auch an der deutschen Überschrift („ANSEHEN“).

## [1.64.0] – 2026-12-10

### Hinzugefügt
- **Inventar: suchen, sortieren, filtern – auch im einzelnen Lager.** Ein Klick auf die Spaltenköpfe Gegenstand (bzw. Ort), Qualität und Stück sortiert die Liste, ein zweiter Klick dreht die Reihenfolge um (▲/▼); die Wahl merkt sich die Seite. Einträge ohne Qualität stehen beim Sortieren nach Qualität immer am Ende. Neu ist der Filter **„Qualität ab …“** (Stufen nach den Qualitätsbändern des Katalogs); er erscheint nur, wo Einträge eine Qualität haben. Die Ansicht eines Orts oder Schiffs hat jetzt dieselben Werkzeuge wie die Gesamtliste: Suche über Name, Qualität und Notiz, Gruppenfilter mit Anzahl je Gruppe und den Qualitätsfilter (ab zwei Einträgen oder solange ein Filter aktiv ist). Suche und Filter gelten in beiden Ansichten gemeinsam.

## [1.63.0] – 2026-12-07

### Hinzugefügt
- **Inventar: Nullpunkt für den Log-Abgleich.** Statt beim ersten Abgleich jede Zeile der letzten 24 Stunden abzuhaken, setzt du im Feld „Aus dem Log erkannt“ mit „⏱ Nullpunkt setzen …“ einen Zeitpunkt (Vorgabe: jetzt). Ältere Ereignisse bietet das Inventar nicht mehr an; sie werden weder übernommen noch als erledigt markiert. Die Zeile nennt den Nullpunkt und wie viele Ereignisse übersprungen sind; „Verschieben …“ ändert ihn, „Nullpunkt zurücknehmen“ hebt ihn auf, auch nach dem Neuladen, und die übersprungenen Ereignisse erscheinen wieder. Ist der Abgleich aus, gibt es neben „Abgleich einschalten“ den Knopf „Ab jetzt einschalten (Älteres überspringen)“. Die Fracht ist nicht betroffen; ihr Abgleich beginnt ohnehin beim Einschalten.

## [1.62.0] – 2026-12-07

### Hinzugefügt
- **Fracht-Logbuch: „alles löschen“.** Neuer Knopf in der Leiste oben. Im Modus Fracht heißt er „Fracht: alles löschen …“ und löscht alle Frachtposten an Stationen und auf Schiffen; im Modus Inventar heißt er „Inventar: alles löschen …“ und leert das ganze Inventar. Vorher fragt ein Dialog nach und nennt, wie viele Einträge an wie vielen Orten wegfallen und was bleibt (Schiffe, Notizen, Homebase, Favoriten, beim Inventar auch die Auswahl, was überwacht wird). „Abbrechen“ hat den Fokus. Rückgängig geht, solange die Seite offen bleibt. Ist das jeweilige Feld leer, ist der Knopf gesperrt.

## [1.61.0] – 2026-12-07

### Hinzugefügt
- **Inventar: Was soll überwacht werden?** Im Feld „Aus dem Log erkannt“ wählst du, welche Gegenstände aus dem Game.log ins Inventar kommen. Vorgaben „Alles“, „Nur Wichtiges“ (wie der bisherige Schalter) oder eine eigene Auswahl nach 19 Arten und ihren Unterarten (z. B. nur Schiffskomponenten, ohne Magazine). Dazu „Wikelo-Gegenstände immer überwachen“: Was in einem Wikelo-Rezept vorkommt, wird auch dann angeboten, wenn seine Art aus ist. Nicht Überwachtes blendet das Feld aus und zählt es; ein Kauf mit überwachten und nicht überwachten Gegenständen übernimmt nur den überwachten Teil. Auslagern wird angeboten, solange der Gegenstand dort im Inventar steht, damit der Bestand stimmt. Jede Änderung lässt sich rückgängig machen.
- **Katalog mit Art, Unterart und Wikelo-Merkmal.** `katalog_bauen.py` teilt jeden Eintrag einer Art zu (neues Modul `werkzeuge/spieldaten/arten.py`) und markiert die Zutaten der Wikelo-Rezepte aus dem Klon des Wikelo-Planers; `--nur-arten` teilt einen vorhandenen Katalog neu ein, ohne Spieldaten.

### Entfernt
- Schalter „nur Wichtiges (ohne Munition, Essen, Medizin)“: aufgegangen in der Vorgabe „Nur Wichtiges“. Wer ihn an hatte, bekommt diese Vorgabe, wer ihn aus hatte, „Alles“. Abweichung: Flaschen, Gewürze, Rationen und Becher aus der Gruppe „Sonstiges“ gelten jetzt als Essen & Trinken und sind bei „Nur Wichtiges“ aus; die Vent Slug zählt zu den Ernte- & Fundstücken und ist an.

## [1.60.0] – 2026-12-06

### Hinzugefügt
- **Fracht-Logbuch: Laderaum aus den Spieldaten berichtigt.** Wo die Spieldaten (Frachtgitter der Standardausstattung in `Game2.dcb`) und FleetYards.net denselben Laderaum nennen und UEX abweicht, rechnet das Logbuch mit dem Spielwert; in der Schiffsauswahl und unter dem Füllstand steht der UEX-Wert als Hinweis. Das betrifft zurzeit Crusader A2 Hercules Starlifter (216 statt 234 SCU) und Drake MULE (1 statt 2 SCU). Gleiche Tabelle `laderaum_spiel.json` wie im Schiffskauf-Planer 1.17.0; sie gilt nur für Patch 4.10.3.

## [1.59.2] – 2026-12-06

### Geändert
- Fan-Hinweis jetzt im Wortlaut, den CIG für Fan-Werke vorgibt (Fankit Agreement, Ziff. 2.7: „This site is not endorsed by or affiliated with …“), statt des eigenen Satzes; nennt die Rechteinhaber Cloud Imperium Rights LLC und Ltd.

## [1.59.1] – 2026-12-06

### Geändert
- **Quellenangaben nachgezogen:** neue Datei `QUELLEN.md` mit allen Drittquellen und Bedingungen; README nennt jetzt auch Wiki-API (Lagerwert), Spieldaten, Community-Übersetzung, sc-market.space, tesseract.js, qrcode-generator und Google Fonts. Der Fuß der Seite nennt star-head, UEX, Wiki-API und Spieldaten und verlinkt die Liste.
- Fan-Hinweis im Wortlaut der RSI-Nutzungsbedingungen („Inoffizielle Fan-Seite … Spielinhalte © CIG“).

### Behoben
- Tooltip zum Lagerwert nannte „UEX“ als Preisquelle; die Preise kommen als UEX-Angebote über die Star Citizen Wiki API.

## [1.59.0] – 2026-12-06

### Neu
- **Ruf-Reiter: „Schnellster Weg zu …“ (V2 aus dem Konzept Ruf v2).** Die aufgeklappte Karte einer abgeglichenen Organisation nennt bis zu drei freigeschaltete Aufträge mit dem meisten Ruf auf ihrer Leiter und wie viele Abschlüsse ungefähr bis zum nächsten Rang nötig sind („≈ 5×“). Gerechnet wird mit dem niedrigsten Wert der Spanne (Werte unterscheiden sich je System) und dem Faktor der Karte; geteilte Aufträge zählen dabei voll. Aufträge aus den geladenen Logs tragen „schon n× geflogen“, Abzüge bei anderen Organisationen die bekannte ⚠-Warnung. Aufträge ohne Mindeststufe in den Spieldaten sind mit ✱ markiert; darunter sind auch Ereignis-Aufträge, die es nur zeitweise gibt (z. B. XenoThreat bei den Headhunters). Ohne Abgleich steht dort ein Hinweis, beim höchsten Rang nichts.

### Bekannt
- Wie lange ein Auftrag dauert, weiß das Werkzeug nicht; „schnell“ heißt hier: wenige Abschlüsse.
- Ob ein Auftrag gerade im Spiel angeboten wird, steht nicht in den Daten. Geprüft mit Kopien von Roberts letzten 25 Logs und Probe-Abgleichen im Browser (DE, EN, Handybreite), nicht im Spiel.

## [1.58.0] – 2026-12-05

### Geändert
- **Ruf-Reiter: Die zweite Rangleiter einer Organisation hat jetzt einen eigenen Balken mit eigenem Abgleich.** Roberts Spielprobe vom 05.12.2026 zeigt: Das mobiGlas zeigt diese Leiter auf der Ruf-Seite der Organisation weiter unten, unter der Überschrift „Ansehen“. Eine Covalex-Mission mit 100 EP auf diese Leiter bewegte nur diesen Balken, um etwa 108 XP (aus dem Screenshot gemessen). Der Hinweis aus 1.57.0 „im mobiGlas nicht abgleichbar“ war also falsch. Die Karte zeigt die zweite Leiter jetzt als eigenen Abschnitt mit Rangstreifen, Balken, „⇄ „Ansehen“ abgleichen …“ und eigenem Screenshot-Abgleich. Der Abschnitt erscheint, sobald es einen Abgleich oder eine abgeschlossene Mission auf dieser Leiter gibt. Das passt zum Spiel: Bei Eckhart und Red Wind ohne solchen Ruf zeigt das mobiGlas keinen zweiten Abschnitt.
- **„Screenshots abgleichen …“ erkennt die Leiter an der Überschrift über den Kacheln**, zum Beispiel „FRACHTTRANSPORT“ oder „ANSEHEN“. Ist sie nicht lesbar, steht in der Zeile eine Auswahl „Leiter“, und die Zeile wird nicht von selbst übernommen. Mit Roberts sechs Screenshots vom 05.12.2026 wurden alle sechs richtig zugeordnet.
- **Leiternamen wie im Spiel:** Ansehen, Frachttransport, Kopfgeldjagd, Security. Die Namen stammen aus der Sprachdatei des Spiels. Die Karte nennt die obere Leiter, wenn es eine zweite gibt. „Missionen nach Rufstufe“ vergleicht Stufen der zweiten Leiter mit deren Abgleich („✓ freigeschaltet“), ohne Abgleich wie bisher mit den Logs.
- **Northrock Service Group: Die obere Leiter ist jetzt Kopfgeldjagd** (Bewerber bis Verfolger Meister), wie im mobiGlas. „Ansehen“ ist die zweite Leiter. Bisherige Northrock-Abgleiche wurden gegen „Ansehen“ gelesen und ziehen deshalb einmalig dorthin um; die Statuszeile meldet das.
- „Aufs Handy …“ überträgt abgeglichene zweite Leitern als eigene Karte („Covalex · Ansehen“).

### Bekannt
- Die Logs ergeben für ältere Missionen mehr Ruf, als das mobiGlas zeigt: bei Covalex-Ansehen etwa 250 statt 208 XP, bei Northrock-Kopfgeldjagd 16.000 statt etwa 12.100 XP. Mögliche Ursachen sind andere Beträge in älteren Patches oder Verfall; geprüft ist keine davon. Ein Abgleich ersetzt die Log-Summe.
- Der englische Name „Standing“ ist aus der Sprachdatei gelesen, nicht im Spiel gesehen.
- „Raumkampf“ (Headhunters) und „Kopfgeldjäger-Gilde“ sind eigene Namen: Für die Gilde gibt es keinen Schlüssel, und der deutsche Name der Raumkampf-Leiter lautet ebenfalls „Ansehen“, wäre also nicht von der oberen Leiter der Headhunters zu unterscheiden.

## [1.57.0] – 2026-12-05

### Geändert
- **Ruf-Reiter: Ruf zählt je Rangleiter getrennt.** Viele Aufträge zahlen laut Spieldaten auf eine andere Leiter als die, die das mobiGlas für die Organisation zeigt, zum Beispiel 226 Covalex-Aufträge auf die Auftragnehmer-Leiter. Der Balken einer Organisation zählt jetzt nur noch Ruf auf ihrer eigenen Leiter. Ruf auf einer anderen Leiter steht als eigene Zeile auf der Karte, zum Beispiel „Außerdem auf der Leiter „Auftragnehmer“: ≈ 250 XP aus 1 Mission der geladenen Logs – im mobiGlas nicht abgleichbar, nicht im Balken“. In Roberts Logs seit Mai betrifft das 3 abgeschlossene Missionen (2 × Northrock, 1 × Covalex), gezählt über die Auftrags-ID.
- **Rangleitern aus den Spieldaten.** Die Schwellen aller 23 Organisationen stimmen mit den Spieldaten überein; geprüft wurde das gegen `Data.p4k` 4.10.3. Die Werte aus sc-market.space werden für die Leitern nicht mehr gebraucht. Rangnamen und die Ausnahmen aus Roberts mobiGlas-Screenshots bleiben, darunter Shubin ohne Elite-Stufe.
- **„Missionen nach Rufstufe“ nach Leiter getrennt.** Wird eine Mindeststufe auf einer anderen Leiter geprüft, steht der Leitername an der Gruppe, zum Beispiel „Neuling (50) · Leiter Transport“ bei Ling oder „Auftragnehmer Junior (800) · Leiter Auftragnehmer“ bei Eckhart. Den Rangnamen nimmt die Gruppe dann von dieser Leiter. Als erreicht gilt eine solche Stufe nur, wenn die geladenen Logs allein schon so viel Ruf auf dieser Leiter zeigen; sonst steht dort kein Status. Zahlt ein Titel nur auf eine andere Leiter, steht deren Name hinter dem Betrag.
- **Warnung bei Ruf-Verlust.** Die Versorgungsaufträge von CFP und Headhunters kosten laut Spieldaten beim Abschluss 190.500 Ruf beim jeweiligen Rivalen (24 Aufträge je Seite). Sie tragen in der Übersicht die Marke „⚠ kostet Ruf bei …“.
- **Verfall angezeigt, nicht eingerechnet.** Von den Leitern der Tabelle verfällt laut Spieldaten nur die der Civilian Defense Force (−50, −200 und −800 XP je 24 h, je nach Rang). Die Karte nennt das, im Spiel ist es nicht geprüft.

### Bekannt
- Nicht im Spiel geprüft: ob Ruf auf der Auftragnehmer-Leiter für Covalex wirklich nicht im Covalex-Balken des mobiGlas erscheint. Prüfweg: Balken vor und nach einer Covalex-Lieferung vergleichen.
- Persönlicher Ruf („affinity“) und Abzüge beim Scheitern bleiben weg. Ruto und Tar Pits fehlen weiter, bis eine Mission für sie im Log auftaucht.

## [1.56.0] – 2026-12-05

### Geändert
- **Ruf-Reiter: Missionen und Ruf-Beträge kommen jetzt aus den Spieldaten statt aus den Anmerkungen der Community-Übersetzung.** Neues Werkzeug `werkzeuge/spieldaten/ruf_bauen.py` liest die Auftragsgeneratoren aus der `Data.p4k` (4.10.3): Organisation, Ruf bei Abschluss, Mindeststufe mit Rangname, Titel und Textschlüssel. Die Tabelle kennt damit 771 statt 510 Missionstitel. Ling Family Hauling zeigt in „Missionen nach Rufstufe“ 8 Titel statt 1.
- **Abgeschlossene Missionen werden über die Auftrags-ID zugeordnet.** Der Reiter „Sitzungen“ liest die Marker-Zeilen des Logs mit (`contractDefinitionId`, Auftragsname). Der Ruf-Reiter nimmt zuerst die ID, dann den Auftragsnamen (Logs älterer Patches), erst dann den Titel. Mit Roberts Logs seit Mai (580 abgeschlossene Missionen) bekommen 404 statt 328 einen Ruf-Wert. Gleiche Titel mit verschiedener Schwierigkeit ergeben jetzt den genauen Betrag statt einer Spanne (Vaughn: 100 statt 100–250).
- „Missionen nach Rufstufe“ nennt den Rangnamen aus den Spieldaten. Gehört die Mindeststufe zu einer anderen Leiter als der geschätzten (Ling: Transport-Leiter), steht dort kein „freigeschaltet / als Nächstes“ – der Vergleich wäre falsch.
- Der Sitzungs-Zwischenspeicher wird einmal neu aufgebaut (die Marker-Zeilen fehlen in den alten Einträgen).
- **Gespeicherte Missionstexte:** Die neuen Titel haben eigene Texte. Wer die Sprachdatei über „📄 Sprachdatei wählen …“ gespeichert hat, wählt sie einmal neu; fehlt ein Text, sagt das Fenster das jetzt.

### Bekannt
- Bei Covalex, Eckhart Security, Red Wind Linehaul und Northrock Service Group zahlen viele Aufträge laut Spieldaten auf eine andere Rufleiter als die, die die Tabelle für die Organisation führt. Sie zählen vorerst mit (wie bisher); die Trennung je Leiter ist offen.
- Bei CFP und Headhunters nannten die Anmerkungen teils höhere Werte (z. B. 75 statt 25). Annahme: Die Übersetzer haben den verborgenen persönlichen Ruf („affinity“) mitgezählt. Gelernte Faktoren aus früheren Abgleichen können sich deshalb verschieben.

## [1.55.5] – 2026-12-05

### Behoben
- **Missionstexte im Ruf-Reiter blieben aus, obwohl die Sprachdatei im verbundenen Ordner lag (Fortsetzung von 1.55.4).** Die eigentliche Ursache: Chrome gibt Dateien mit der Endung `.ini` aus einem über „Ordner merken“ verbundenen Ordner nicht heraus. Der Zugriff auf `global.ini` scheitert mit „Name is not allowed“, und beim Auflisten fehlt die Datei. Geprüft am 05.12.2026 in Chrome 158 mit dem echten Ordner; die `.json`-Dateien daneben ließen sich lesen. 1.55.4 hat daran nichts geändert.
- Jetzt erkennt die Seite diesen Fall und sagt ihn. Neu ist **„📄 Sprachdatei wählen …“**: Einmal die `global.ini` wählen, dann speichert der Browser die Missionstexte daraus (nur die Texte der Ruf-Tabelle) und zeigt sie auch nach einem Neustart. Unter dem Schalter steht, aus welcher Datei und von wann die Texte sind; nach einem Update der Übersetzung neu wählen. Wer den Ordner über „Log-Ordner laden …“ lädt, bekommt die Datei wie bisher direkt, und ihre Texte werden ebenfalls gespeichert.

## [1.55.4] – 2026-12-05

### Behoben
- **Missionstexte im Ruf-Reiter: „Sprachdatei fehlt“, obwohl sie da ist.** Die Seite suchte die Sprachdatei (`LIVE\data\Localization\…\global.ini`) nur einmal, beim Einlesen des Ordners. Die Datei kann sich aber während einer Sitzung ändern: Beobachtet wurde am 05.12., dass der Ordner `Localization` neu angelegt und die Datei später ersetzt wurde, vermutlich durch Launcher oder Übersetzungswerkzeug. Fehlte sie in diesem Moment, blieb sie für die ganze Sitzung „fehlend“. Wurde sie ersetzt, ließ Chrome die alte Fassung nicht mehr lesen. Jetzt sucht die Seite die Datei bei jedem automatischen Einlesen (alle 30 s) neu und zeichnet den Ruf-Reiter neu, wenn sie kommt, geht oder sich ändert. Vor der Meldung „fehlt“ und nach einem Lesefehler sucht sie sie noch einmal. Ein Klick auf den grauen Schalter „Missionstexte anzeigen“ sucht ebenfalls neu.
- **Klarere Meldung, wenn wirklich keine Sprachdatei da ist:** Ist der Ordner verbunden, sagt die Meldung jetzt, dass es die Datei nur mit installierter Übersetzung gibt, statt zu raten, der Ordner sei falsch geladen.
- Für das Spieler-Cockpit meldet die Seite, ob und in welcher Sprache die Sprachdatei gefunden wurde.

## [1.55.3] – 2026-12-03

### Geändert
- **Shard-Namen: 2 weitere Shards erkannt** (`use1b_300` stoic_exposure, `use1b_330` brilliant_size). Sie stammen aus 11 Anmelde-Screenshots vom 02. und 03.12.2026. Die Tabelle kennt jetzt 31 Shards für Build 13165946. Die acht übrigen Bilder zeigten bekannte Shards, und alle acht passten zur Tabelle: Kein Paar widerspricht einem anderen.

## [1.55.2] – 2026-12-02

### Behoben
- **Sitzungen blieben leer, während das Spiel lief.** Das Lesen des gemerkten Log-Ordners (auch im Spieler-Cockpit) konnte an einer einzelnen Datei scheitern. Chrome lehnt das Lesen einer Datei ab, die sich nach dem Öffnen geändert hat, und Game.log ändert sich beim Spielen ständig. Danach blieb die Liste leer, und das Einlesen galt als „beschäftigt“: Auch spätere Versuche liefen nicht mehr. Die Kontobewegungen kamen aus einer anderen Datei und erschienen weiter. Jetzt liest die Seite eine solche Datei bis zu dreimal neu. Gelingt das nicht, lässt sie nur diese Datei aus, nennt sie in der Statuszeile und versucht es beim nächsten Einlesen wieder. Die bisherige Liste bleibt stehen, und das Einlesen hängt nicht mehr fest.

## [1.55.1] – 2026-12-02

### Geändert
- **Shard-Namen: 11 weitere Shards erkannt.** Neue Paare aus 19 Anmelde-Screenshots vom 25.11. bis 02.12.2026, darunter erstmals die Region `ape1a` (Asien). Die Tabelle kennt jetzt 29 Shards für Build 13165946. Zwei bekannte Einträge bestätigten sich nach elf Tagen unverändert (`euw1b_030` knowledgeable_solar_system, `use1b_240` spirited_hypothesis). Kein Paar widerspricht einem anderen.

## [1.55.0] – 2026-12-02

### Geändert
- **Kistengrößen nur noch auf Wunsch abfragen:** Nennt das Game.log die Kisten eines Kaufs nicht, fragte das Fracht-Logbuch bisher nach („3 × 8, 1 × 4“). Diese Zeile konnte auch „automatisch übernehmen“ nicht buchen. Jetzt verteilt das Logbuch die gekaufte Menge selbst auf die größten Kisten, die der Ort aufnimmt. Zeile und Journal zeigen das mit „Kisten geschätzt“. Wer die echten Größen führen will, schaltet neben „automatisch übernehmen“ **Kistengrößen abfragen** ein, dann fragt das Logbuch wie bisher. Nennt das Log die Kisten, gelten sie in beiden Fällen.
- Bei geschätzten Kisten scheitert ein Verkauf aus dem Log nicht mehr an der Kistengröße. Reicht keine passende Kiste am Ort, öffnet das Logbuch die kleinste größere. Was nicht verkauft wurde, bleibt in kleineren Kisten dort.

## [1.54.0] – 2026-12-02

### Hinzugefügt
- **Orte führen ins Fracht-Logbuch:** Kauf- und Verkaufsorte in Routen, „Alle Waren“ (samt Detailzeilen) und den beiden Ortslisten sind Links, wenn das Logbuch den Ort kennt. Die Zuordnung ist dieselbe wie bei den Kaufmerkern (Name des Orts im Ladentext, im selben System). Eine Abweichung um einen Buchstaben wird toleriert, etwa „Sheperd´s Rest“ in den Preisdaten für „Shepherd's Rest“. Ein Klick öffnet den Ort im Logbuch, im Spieler-Cockpit unter Fracht → Logbuch. Stand der Daten: Routen 74 von 74, nach Kaufort 471 von 472 und nach Verkaufsort 1.367 von 1.433 Ortszellen verlinkt. Die übrigen Orte führt das Logbuch nicht, etwa Grim HEX.
- In der Warentabelle klappt ein Klick auf einen Ort die Zeile nicht mehr zusätzlich auf.

## [1.53.1] – 2026-12-02

### Geändert
- **Echtgeld-Gegenstände im Lagerwert:** Paints gibt es fast nur gegen Echtgeld (im Spiel kaufbar sind 19 von 1.042). Ohne Spielpreis zählen sie deshalb nicht mehr als „ohne Preis“. Sie stehen getrennt als „N Echtgeld, ohne Spielwert“ und gehen nicht in die Summe ein. Paints mit Shop-Preis zählen weiter. Die Regel steht an einer Stelle (`ECHTGELD`: Katalog-Gruppen und einzelne Schlüssel) und lässt sich für weitere Echtgeld-Gegenstände erweitern.

## [1.53.0] – 2026-12-02

### Hinzugefügt
- **Lagerwert im Inventar (Stufe G5 des Konzepts „Gegenstände“).** Die Gesamtliste und jeder Ort zeigen „≈ … aUEC“. Je Eintrag zählt:
  1. der eigene Kaufpreis aus dem Log, wenn der Gegenstand so gekauft wurde,
  2. sonst der günstigste Shop-Preis des Gegenstands. Der Bau holt die Kaufangebote, die UEX meldet, über die Star-Citizen-Wiki-API (Klassenname = Katalogschlüssel). Heute haben 2.685 Katalog-Einträge einen Preis, darunter 431 von 807 Schiffskomponenten, 1.895 von 4.396 Rüstungsteilen und 161 von 620 Waffen. Paints und Ressourcen haben keinen.
  3. bei Ressourcen der beste Verkaufspreis je SCU aus den Handelsdaten (Menge in cSCU).
  Einträge ohne jeden Preis stehen als „N Einträge ohne Preis“ daneben, die Summe gibt also nicht vor, vollständig zu sein. Der Tooltip nennt Quelle und Stand.
- `gegenstand_preise.py` holt die Shop-Preise bei jedem Bau (rund 14 s). Klappt das nicht, gilt der zuletzt gespeicherte Stand in `gegenstaende_preise.json`. Die Preise stehen in der Katalog-Datei, die das Inventar ohnehin lädt.

## [1.52.0] – 2026-12-02

### Geändert
- **Weniger Rückfragen (Stufe G4): Lagernummer automatisch.** In 534 Logs hatte jeder der 76 Orte genau eine Lagernummer. Ist der Ort der Sitzung bekannt, ordnet das Inventar die Nummer deshalb ohne „Lager Nr. … – welche Station?“ diesem Ort zu und merkt sie sich beim Übernehmen. Gefragt wird nur noch, wenn der Ort der Sitzung unbekannt ist. Das gilt auch für SCU-Boxen, die im Lager geöffnet werden.

## [1.51.0] – 2026-12-01

### Hinzugefügt
- **Inventar für die anderen Planer (Stufe G3):** Nach jedem Speichern legt das Inventar seinen Bestand zusätzlich als `sc_inventar_v1` ab: englischer Katalogname, Menge (bei Ressourcen in cSCU), Qualitätsband und Ort. Bauplan-Planer (ab 1.11.0) und Wikelo-Planer (ab 1.9.0) lesen ihn und rechnen ihn als Bestand mit. Auf jaegerfeld.github.io und im Cockpit teilen sich die Seiten denselben Speicher. Hat das Inventar Katalog-Einträge, lädt die Seite den Katalog dafür kurz nach dem Start, damit die Namen englisch ankommen.

## [1.50.0] – 2026-12-01

Grundlage sind drei Probeläufe von Robert am 01.12.2026 (MIC-L1, Port Tressler, Levski).

### Hinzugefügt
- **Frachtaufzug mit Namen:** Der Aufzug legt entnommene Stapel einzeln aus. Jedes Stück, das man aufhebt, steht mit Klasse im Log (`Type[Store]` ohne Quelle). Diese Aufheben-Zeilen nach einem Aufzug-Auftrag gelten jetzt als dessen Gegenstände, bis zum nächsten Auftrag, einem Ortswechsel oder nach 10 Minuten. Im Probelauf ergab das genau 5× Godmother Sandwich und 9× Scalpel-Magazin. Über alle 534 Logs hat sich die Zahl der benannten Aufzug-Aufträge von 13 auf 26 verdoppelt. Meldet das Spiel ein Aufheben als fehlgeschlagen, fällt es heraus.
- **Kaufziel wählen:** Ein Kauf geht dorthin, wohin man es am Kiosk wählt: ins Lager der Station oder getragen (Rucksack, Brust-, Beinpanzerung). Das Log nennt das Ziel nicht. Eine Abfrage des Rucksacks nach dem Kauf passte in zwei Fällen, im dritten nicht. Deshalb fragt das Inventar bei jedem Kauf „Ins Lager“ oder „Getragen“. Getragenes ändert den Lagerbestand nicht, es zählt erst beim Einlagern. Automatisch übernommen werden Käufe nicht mehr.

- **SCU-Boxen merken:** Was man in eine Box legt oder herausnimmt, steht mit Box-Nummer, Gegenstand und Menge im Log. Das Inventar merkt sich daraus den Inhalt jeder Box, ohne Rückfrage. Öffnet man die Box später an einem Lagerterminal, steht sie dort zur Übernahme bereit („📦 Box 1 SCU im Lager geöffnet: …“). Ihr Inhalt zählt dann in diesem Lager. Lag sie vorher in einem anderen Lager, wird er dort abgezogen. Räumt man am Terminal zwischen der gezählten Box und demselben Lager um, ändert sich der Bestand nicht. Holt man die Box per Frachtaufzug wieder heraus, steht sie bei den unbenannten Stapeln zur Auswahl und nimmt ihren Inhalt mit.
- **Nur Wichtiges:** Ein Schalter im Abgleich (vorgegeben: an) blendet Bewegungen aus, die nur Verbrauchsgüter betreffen: Munition und Granaten, Essen, Trinken, Medizin. Komponenten, Ressourcen, Waffen, Rüstung und Wikelo- oder Bauplan-Gegenstände bleiben. „Alle übernehmen“ und „automatisch“ gelten nur für das Angezeigte.

### Behoben
- **„Entities“ zählt Stapel, nicht Stücke:** Ein Aufzug-Auftrag mit „Entities: 3“ hieß bisher „3 Gegenstände ohne Namen“, im Probelauf waren es 14 Stück in 3 Stapeln. Jetzt heißt es „3 Stapel ohne Namen“, und zu jedem Stapel trägt man neben dem Gegenstand die Stückzahl ein.
- **Doppelt gezählte Käufe:** Ein Kauf in den Rucksack wurde bisher ins Lager gebucht und beim Einlagern ein zweites Mal.

### Bekannte Grenzen
- **Einlagern über den Frachtaufzug** schreibt keine einzige Zeile ins Log, weder für lose Gegenstände noch für eine Box noch für Komponenten. Belegt in zwei Probeläufen in Levski. Im zweiten wurden 20 Kühler hochgeholt („Entities: 6“, keine Namen) und gleich wieder hinuntergeschickt, ohne eine Zeile. Ein solcher Auftrag erscheint deshalb als Auslagern. Die Zeile weist darauf hin, ihn zu verwerfen, wenn die Gegenstände wieder eingelagert wurden.
- Wie eine Box ins Lager kommt, steht nicht im Log. Erst beim Öffnen am Lagerterminal sieht die Seite, wo sie liegt. Was vor dem Einschalten des Abgleichs in eine Box kam, kennt die Seite nicht.
- Gegenstände, die man am Terminal direkt aus dem Lager an die Ausrüstung nimmt (`Type[Interaction]`), zählen noch nicht als Auslagern.

## [1.49.2] – 2026-12-01

### Behoben
- **Stapel am Lagerterminal** zählten als 1, egal wie viele drin lagen (etwa 2 ParaMed Refill auf einmal ausgelagert). Die Menge steht im Log in der Zeile „Inventory Mgmt Request Queued“ derselben Anfrage (`amount[N]`). Sie gilt jetzt, wenn genau ein Gegenstand bewegt wird. Werden mehrere auf einmal bewegt, nennt das Spiel dort keine Menge, dann zählt jeder Eintrag einmal.
- **Fehlgeschlagene Lagerbewegungen** (das Spiel meldet `Result[Failed]`, in den geprüften Logs 83 von über 10.000) fallen heraus.

## [1.49.1] – 2026-12-01

### Behoben
- **Käufe aus neueren Logs** wurden nicht erkannt: Das Spiel schreibt Ladenkäufe je nach Laden als `ShopUIProvider::SendShopBuyRequest` oder als `ShoppingProvider::SendStandardItemBuyRequest` (beides seit Mai 2026 in denselben Logs, ohne Doppelungen). Bisher zählte nur das zweite, jetzt zählen beide. Lehnt der Laden einen Kauf ab (Antwort nicht „Success“), fällt er wieder heraus.
- **Auslagern über den Frachtaufzug** kam fast nie an: Nur bei 13 von 670 Aufzug-Aufträgen in den geprüften Logs nennt das Spiel die Gegenstände. Jetzt erscheint jeder Auftrag mit seiner Anzahl. Fehlende Namen wählt man aus dem Bestand dieses Lagers, oder man wählt „steht nicht im Inventar“.
- **Bewegungen kurz vor dem Update** blieben unsichtbar, weil das Inventar erst ab dem Öffnen der neuen Version zählte. Jetzt zählt es ab 24 Stunden vor dem Update bzw. dem Einschalten (aber nicht vor dem früheren Einschalten des Abgleichs).

## [1.49.0] – 2026-12-01

### Hinzugefügt
- **Inventar aus dem Game.log (Stufe G2 des Konzepts „Gegenstände“).** Der Reiter „Sitzungen“ erkennt jetzt im Log:
  - **Käufe im Laden** (`SendStandardItemBuyRequest`): Gegenstand, Anzahl, Preis. Ort ist der Ort der Sitzung zur Zeit des Kaufs.
  - **Einlagern und Auslagern am Lagerterminal** (`Inventory Management Move` zwischen Rucksack/Körper und Stationslager), mit allen bewegten Gegenständen.
  - **Auslagern über den Frachtaufzug**: nur die Gegenstände, die der Aufzug direkt nach einem Auftrag ausgibt (so viele, wie der Auftrag nennt, innerhalb von 60 s). Andere Spawns, etwa die Ausrüstung beim Einloggen, bleiben außen vor.
- Das **Inventar** zeigt diese Bewegungen oben zum Übernehmen, mit demselben Schalter wie der Fracht-Abgleich (G-D4): einzeln, alle (in zeitlicher Reihenfolge) oder automatisch. Verwerfen blendet eine Bewegung aus, Rückgängig nimmt eine Übernahme zurück.
  - Das Spiel nennt das Stationslager nur als Nummer. Die Station dazu wählt man einmal (vorgeschlagen: Ort der Sitzung) und die Seite merkt sie sich (G-D6). Gemerkte Nummern stehen im Logbuch-Zustand und wandern mit in die Datei.
  - Fehlt ein ausgelagerter Gegenstand im Inventar, fragt die Seite, ob er schon vorher dort lag (G-D7).
  - Käufe merken den Stückpreis.
  - Gezählt wird ab dem Einschalten des Abgleichs. Wer ihn schon an hat, bekommt Bewegungen ab diesem Update, damit nicht alle alten Ein- und Auslagerungen auf einmal auftauchen.
  - Im Inventar ist der Fracht-Kasten ausgeblendet.

### Bekannte Grenzen
- **Einlagern über den Frachtaufzug** wird nicht erkannt: Das Spiel schreibt dafür nur eine Anzahl, keine Gegenstände (Probelauf G-D5 offen).
- Eine Anfrage, die das Spiel ablehnt, erscheint trotzdem als Bewegung. Bei Stapeln zählt die Seite die Einträge, nicht den Inhalt.
- Gegenstände außerhalb des Katalogs (z. B. Keycards, Compboards, Scrips) erscheinen mit lesbar gemachtem Klassennamen. Gegenprobe über 534 Logs: 95 % der Klassennamen stehen im Katalog.

## [1.48.0] – 2026-12-01

### Hinzugefügt
- **Inventar mit Katalog aus dem Spiel (Stufe G1 des Konzepts „Gegenstände“).** Der Umschalter „Gegenstände“ im Fracht-Logbuch heißt jetzt **Inventar**.
  - Beim Eintragen schlägt ein Katalog aus den Spieldaten passende Gegenstände vor: 7.839 Einträge aus Patch 4.10.3, gruppiert in Waffen & Zubehör, Rüstung & Kleidung, Essen/Trinken/Medizin, Werkzeuge & Geräte, Schiffskomponenten, Paints, Ressourcen und Sonstiges. Jeder Vorschlag zeigt Gruppe, Untertyp oder Größe und Güteklasse. Die besten 40 Treffer stehen vorn, ein exakter Name zuerst. Leerzeichen und Bindestriche spielen keine Rolle.
  - **Ressourcen mit Qualitätsband:** Ist der Gegenstand eine Ressource mit Bändern (56 Ressourcen), wählt man das Band (0–399, 400–599 … 999–1000), sonst bleibt die Qualität freier Text.
  - Einträge merken sich ihren Katalogschlüssel (Klassenname wie im Game.log) und zeigen Namen und Gruppe in der gewählten Sprache. Paints zeigen ihren englischen Namen, denn nur der nennt das Schiff.
  - Bestehende Einträge werden dem Katalog zugeordnet, wo der Name eindeutig passt. Freitext bleibt möglich und steht im Filter unter „Ohne Katalog“.
  - Über der Gesamtliste filtern Gruppen-Knöpfe nach Gruppe.
- **Spieldaten-Werkzeuge** in `werkzeuge/spieldaten/`: `p4k.py` (liest einzelne Dateien aus der Data.p4k), `dcb.py` (Spieldatenbank Game2.dcb) und `katalog_bauen.py` (baut `gegenstaende_katalog.json`, bei jedem Patch neu). Der Bau legt den Katalog als `gegenstaende_katalog.js` neben die Seite, sie lädt ihn erst beim ersten Öffnen des Inventars.

## [1.47.0] – 2026-12-01

### Hinzugefügt
- **Sitzungen: Ordner „StarCitizen“ statt LIVE.** „Ordner merken …“ nimmt jetzt auch den Ordner `StarCitizen` (darüber). Die Seite liest dann die Logs aus `LIVE` (sonst `PTU`) und findet die Kontostand-Datei des Rekorders in `SC-Cockpit\kontostand.jsonl` von selbst. Eine einzeln gewählte Kontostand-Datei geht weiter vor.
- **Automatisch neu lesen.** Mit gemerktem Ordner und Erlaubnis liest der Reiter die Kontostand-Datei alle 15 Sekunden und die Logs alle 30 Sekunden neu, jeweils nur, wenn sich eine Datei geändert hat und die Seite sichtbar ist. „Neu einlesen“ braucht es dafür nicht mehr.
- TELEMETRIE.md/TELEMETRY.md, ANLEITUNG und MANUAL beschreiben den Ordner `StarCitizen` und das automatische Lesen.
- Schnittstelle für die Datenquellen des SC Cockpits (ab 0.25.0): Zustand der Quellen, Ordner setzen, alle Erlaubnisse in einem Klick, Kontostand aus dem Ordner oder als eigene Datei, Dateien aus `SC-Cockpit\` (für `zustand.json`).

### Behoben
- Im SC Cockpit suchten die Reiter Sitzungen und Ruf ihre Elemente im ganzen Dokument. Lief das Einlesen noch, während schon ein anderer Bereich offen war, gab es Fehler in der Konsole („Cannot read properties of null“). Beide suchen jetzt in ihrer eigenen Ansicht.

## [1.46.0] – 2026-12-01

### Hinzugefügt
- **Kontostand-Rekorder: Live-Zustand für die Bordanzeige.** Neben `kontostand.jsonl` schreibt der Rekorder etwa alle 2 Sekunden `zustand.json`, den letzten Stand aus dem Telemetrie-Strom: Schiffsklasse, Treibstoff und Flugwerte, Waffen, Täuschkörper, Vitalwerte, Haltung, Kontostand und Umgebung. Die Feldbedeutungen legt das SC Cockpit fest (ab 0.24.0). Objektname mit Kennung und Sitzname werden nicht geschrieben. Endet der Strom, steht `"verbunden": false` in der Datei.
- **Autostart mit Windows.** Beim ersten Start fragt der Rekorder einmal, ob er automatisch mit Windows starten soll. Bei Ja legt er einen Eintrag im Autostart-Ordner an, der die Aufzeichnung minimiert startet und bei jedem Start auf den aktuellen Ordner zeigt. Neu im Paket: `Rekorder_Autostart.bat` zum Ändern, dazu `--autostart fragen|an|aus`.

### Geändert
- Der Decoder des Rekorders liest jetzt auch Gleitkommazahlen und wiederholte Felder (vorher nur Ganzzahlen und Texte).
- TELEMETRIE.md/TELEMETRY.md und `werkzeuge/README.md` beschreiben `zustand.json`, den Autostart und wie man beides wieder entfernt.

## [1.45.0] – 2026-12-01

### Hinzugefügt
- **Kurzfassung der letzten Sitzung fürs SC Cockpit.** Der Reiter **Sitzungen** legt bei jedem Einlesen eine kleine Zusammenfassung der neuesten Sitzung im Browser ab (`sc_bord_v1`): Shard, Ort, Schiff, Rechtsgebiet, Verluste, die Käufe und Verkäufe mit Ware und Ort und, wenn die Kontostand-Datei geladen ist, Kontostand, Gewinn der Sitzung, Gewinn heute und die letzten Kontobewegungen mit Grund. Die Bordanzeige des SC Cockpits (ab 0.23.0) zeigt daraus Kontobewegungen, Fahrten und Sitzung. Die Daten bleiben im Browser, nichts wird gesendet.

## [1.44.0] – 2026-12-01

### Hinzugefügt
- **Alle Waren aus dem Log von Anfang an mit Namen.** Die Tabelle `waren_kennnummern.json` kennt jetzt die Kennnummern (`resourceGUID`) aller 201 Waren des Spiels statt drei. Gelesen aus den Spieldaten von Patch 4.10.3 (`Data.p4k` → `Game2.dcb`, Datensätze `ResourceType`), mit dem Namen aus der Übersetzung des Spiels; wo es ihn gibt, steht der UEX-Name des Logbuchs, damit die Übernahme die Ware findet. Käufe und Verkäufe im Fracht-Logbuch und die Beschriftung des Kontoverlaufs brauchen damit keine Auswahl und keinen Preisvorschlag mehr, um die Ware zu kennen. Das SC Cockpit nimmt die Tabelle mit seinem nächsten Bau mit.

## [1.43.0] – 2026-12-01

### Hinzugefügt
- **Fracht-Logbuch: Warennamen führen zu allen Kauf- und Verkaufsorten.** Ein Klick auf den Namen einer Ware am Ort oder auf dem Schiff (z. B. „Beryl“) öffnet **Alle Waren**: Filter zurückgesetzt, Suche auf diese Ware, ihre Zeile aufgeklappt mit allen Kauforten (günstigster zuerst) und Verkaufsorten (teuerster zuerst). Bisher gab es dafür nur „alle Verkaufsorte ↗“, und nur wenn der Verkaufspreis von star-head kam. Im SC Cockpit öffnet der Name den Reiter **Routen & Waren** (ab Cockpit 0.22.0). Ein Link erscheint nur bei Waren, für die es Handelspreise gibt; die anderen (z. B. Rohstoffe, die man nicht am Terminal handelt) bleiben normaler Text.

## [1.42.0] – 2026-12-01

### Hinzugefügt
- **Kontostand-Rekorder zieht mit dem Spiel um.** Das Spiel kann jederzeit auf ein anderes Laufwerk oder an einen anderen Ort umziehen. Bisher begann die Aufzeichnung dann am neuen Ort mit einer leeren Datei, der Verlauf blieb am alten Ort liegen.
  - Der Rekorder merkt sich die zuletzt beschriebene Datei (in `%APPDATA%\SC-Cockpit\rekorder.json`). Liegt das Ziel beim Start woanders, übernimmt er deren Einträge einmal in die neue Datei, nach Zeit sortiert, jede Zeile einmal, und sagt es im Fenster. Die alte Datei bleibt liegen.
  - Fehlt der mit `Kontostand_Speicherort_waehlen.bat` gewählte Ordner, schreibt er neben den gefundenen LIVE-Ordner und nennt den Grund, statt ins Leere zu schreiben.
  - Ein neu gewählter Ordner übernimmt die bisherigen Einträge auch dann, wenn dort schon eine Datei liegt (zusammengeführt statt übersprungen).
- **Reiter Sitzungen: Hinweis bei veralteter Kontostand-Datei.** Endet die geladene Datei mehr als 10 Minuten vor dem Beginn der neuesten Sitzung, sagt die Seite das und wie du die richtige Datei findest (das Fenster des Rekorders zeigt sie).

## [1.41.3] – 2026-12-01

### Behoben
- **Käufe und Verkäufe der laufenden Sitzung fehlten, wenn das Spiel nach `Game(1).log` schreibt.** Kann Star Citizen beim Start das alte `Game.log` nicht beiseite legen, schreibt es die neue Sitzung nach `Game(1).log`. Der Reiter **Sitzungen** und damit der Abgleich im Fracht-Logbuch lasen nur `Game.log` und `logbackups`. Jetzt lesen sie auch `Game(1).log`, `Game(2).log` usw.; die Ladezeile nennt die gelesenen Dateien. Taucht dieselbe Sitzung später auch in `logbackups` auf, zählt sie einmal.
- **Ordner neu merken.** War ein Ordner gemerkt, verschwand „Ordner merken …“. Nach einem Umzug des Spiels oder bei einem falsch gemerkten Ordner ging es nicht mehr anders. Jetzt heißt der Knopf dann „Anderen Ordner merken …“.

## [1.41.2] – 2026-12-01

### Behoben
- **„🔓 Zugriff erlauben“ gab keine Rückmeldung.** Nach dem Neuladen fragt der Browser bei gemerkten Dateien und Ordnern einmal nach. Lehnte er ab, war die Abfrage geschlossen oder ließ der Browser sie gar nicht zu, blieb die Seite unverändert: Schloss weiter offen, kein Wort. Jetzt steht sofort neben dem Knopf „Frage den Browser um Erlaubnis …“ und danach das Ergebnis mit dem nächsten Schritt, z. B. „Kein Zugriff … Klick noch einmal auf 🔓, oder nimm „Log-Ordner laden …““. Gilt für den Log-Ordner und die Kontostand-Datei im Reiter **Sitzungen** und für die Speicherdatei im **Fracht-Logbuch**.
  - Kontostand-Datei: Gibt der Browser keinen Zugriff, öffnet sich nicht mehr ungefragt die Dateiauswahl; die Meldung sagt, wie du sie neu wählst.
  - Log-Ordner: Nach einer Ablehnung ist „Log-Ordner laden …“ wieder der hervorgehobene Knopf.
- **Hinweisfeld zur Speicherdatei im Fracht-Logbuch brach nicht um.** Eine allgemeine Regel für Warnungen hielt den Text in einer Zeile; lange Hinweise liefen rechts aus dem Bild, der Knopf daneben war nicht zu sehen. Jetzt bricht der Text um.

## [1.41.1] – 2026-11-30

### Hinzugefügt
- **Links zur Kurzanleitung** „Telemetrie & Fracht-Logbuch“ auf der [Guides-Seite](https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html): im Reiter **Sitzungen** neben „ausführliche Anleitung“, im **Fracht-Logbuch** im Feld zum Abgleich (bei ausgeschaltetem Abgleich, „So geht’s ↗“), in TELEMETRIE.md/TELEMETRY.md unter „Mehr dazu“ und in der Anleitung beim Abschnitt „Käufe und Verkäufe aus dem Spiel übernehmen“. Englische Links öffnen die englische Ansicht (`?lang=en`).

## [1.41.0] – 2026-11-30

### Hinzugefügt
- **Ware aus dem Log: nach dem Preis erkannt und gemerkt.** Das Game.log nennt beim Kauf und Verkauf nur eine Kennnummer der Ware (`resourceGUID`), keinen Namen. Bisher kannte das Logbuch drei Waren fest und den Rest nur, wenn der Laden wenige Waren anbot.
  - **Preis:** Passt der Preis je SCU an diesem Ort zu genau einer Ware in den Preisdaten (erst genau auf ±1 aUEC, sonst ±0,5 %), wählt die Zeile sie vor und sagt „Ware nach dem Preis erkannt: … (Preisdaten vom …)“. Solche Zeilen übernimmst du einzeln; **Alle übernehmen** und die Automatik lassen sie stehen, weil Community-Preise Tage alt sein können.
  - **Merken:** Jede Übernahme merkt sich, welche Ware zu welcher Kennnummer gehört (im Browser, `scha_guidmap_v1`). Ab dann erkennt das Logbuch diese Ware sofort, und der Reiter **Sitzungen** beschriftet Kontoänderungen damit. Die Ware bleibt in der Zeile änderbar.
  - **Feste Tabelle `waren_kennnummern.json`:** Jeder Bau (Handels-Planer und SC Cockpit) nimmt sie mit, so kennen Käufe und Verkäufe diese Waren von Anfang an. Bisher standen die drei geprüften Kennnummern (Taranit, Gold, Ranta-Dung) im Code; jetzt stehen sie dort, mit Quelle, Datum und Spielversion.
  - **gemerkte Waren-Kennnummern kopieren** unten im Feld kopiert die gemerkten Einträge genau im Format dieser Datei. Direkt unter `"kennnummern": {` eingefügt, gelten sie ab dem nächsten Bau für alle; ein Komma am Ende stört nicht, bei doppelten gilt der untere Eintrag. So füllt sich die Tabelle nach und nach.
- Die Preisdaten je Ort kommen in die Logbuch-Daten (`px`), damit das auch im SC Cockpit geht.

## [1.40.0] – 2026-11-30

### Geändert
- **Nach dem Laden steht da, was geladen wurde.** Jede Stelle, an der du eine Datei oder einen Ordner lädst, zeigt direkt daneben eine bleibende Zeile mit ✓, Name und Inhalt (bei Fehlern ⚠ mit dem Namen):
  - **Sitzungen**, Log-Ordner: „✓ Geladen: Ordner „LIVE“ – Game.log + 12 Dateien aus logbackups · 13 Sitzungen · 20:18“; sind es mehr als 25, steht „die neuesten 25 von …“ dabei.
  - **Sitzungen**, Kontostand-Datei: „✓ Geladen: 💰 kontostand.jsonl · … Einträge · letzter …“.
  - **Fracht-Logbuch**, JSON einlesen: unter den Knöpfen „Zuletzt eingelesen: „Datei“ am … (… Schiffe, … Posten)“, auch nach dem Neuladen der Seite. Die verknüpfte Speicherdatei stand dort schon.
  - **Ruf**, Screenshots abgleichen: Quelle (Ordner oder Datei) in der Meldung, Dateiname je Zeile; Einzel-Screenshot nennt das Bild.
- Einen vollständigen Pfad zeigt kein Browser an (Schutzregel der Browser); sichtbar sind Datei- und Ordnername.

## [1.39.0] – 2026-11-30

### Hinzugefügt
- **Ausführliche Beschreibung der Telemetrie:** [TELEMETRIE.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRIE.md), englisch [TELEMETRY.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRY.md). Sie trennt die beiden Quellen (Live-Datenstrom des Spiels und Game.log) und sagt, welche Funktion welche braucht. Dazu kommen ein Tutorial in fünf Teilen (einrichten, aufzeichnen, Kontoverlauf, Fahrt messen, Handel ins Logbuch), alle Einstellungen mit ihrer Wirkung, eine Fehlerhilfe nach den Meldungen des Rekorders, Datenschutz, Ausschalten und Entfernen sowie die bekannten Grenzen. Gemessenes, Dokumentiertes und Vermutetes ist jeweils gekennzeichnet.
- Beide Dateien liegen im Download-Paket `SC_Kontostand_Rekorder.zip`. Der Reiter **Sitzungen**, `werkzeuge/README.md` und die Anleitung verlinken darauf.

### Behoben
- Anleitung: `Kontostand_Speicherort_waehlen.bat` liegt im Paket direkt im Ordner, nicht unter `werkzeuge\`.

## [1.38.1] – 2026-11-30

### Behoben
- **Fracht-Logbuch: „Schiff hier abstellen“ ließ sich nicht wählen.** Die Liste klappte auf, aber jeder Klick zeichnete die Ansicht des Orts neu und schloss sie wieder, ohne Auswahl. Dasselbe traf das Eingabefeld für Merker an einem Ort. Jetzt öffnen nur noch die Knöpfe einen Ort, die Felder darin bleiben bedienbar. Gilt auch im SC Cockpit (Fracht → Logbuch).

## [1.38.0] – 2026-11-30

### Hinzugefügt
- **Kontostand-Rekorder als Download.** [SC_Kontostand_Rekorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Kontostand_Rekorder.zip) enthält alles, um die Telemetrie mitzuschreiben, ohne das Repo zu kennen: das neue `Telemetrie_einrichten.bat`, `Kontostand_aufzeichnen.bat`, `Kontostand_Speicherort_waehlen.bat`, das Programm, die Anleitung und die Lizenz. Der Reiter **Sitzungen** hat dafür den Knopf **⬇ Kontostand-Rekorder (Windows)**, im SC Cockpit unter Pilot → Sitzungen ebenso. Das Paket entsteht bei jedem Bau neu.
- **`Telemetrie_einrichten.bat`** richtet einmal alles ein: eigene Python-Umgebung unter `%USERPROFILE%\.venvs\sc-telemetrie`, darin `grpcio`, und die Telemetrie des Spiels (`GRPC_CLIENT_SERVER_ENABLED=true`). Fehlt Python, sagt es, wo es das gibt. Den RSI Launcher musst du danach selbst über das Infobereich-Symbol neu starten; das Fenster erinnert daran.

## [1.37.0] – 2026-11-30

### Hinzugefügt
- **Fracht-Logbuch: Käufe und Verkäufe aus dem Game.log übernehmen.** Liest der Reiter „Sitzungen“ den Log-Ordner, landen die erkannten Käufe und Verkäufe am Warenterminal im Logbuch im Feld **📒 Aus dem Log erkannt**. Dort übernimmst du sie einzeln oder mit **Alle übernehmen**, jede Übernahme steht im Journal und lässt sich rückgängig machen.
  - **Konvention:** Gekaufte Ware liegt im Inventar der Station, verkaufte kommt von dort. Das Umladen zwischen Station und Schiff machst du weiter selbst.
  - **Gezählt ab dem Einschalten** (**Abgleich einschalten**). Ältere Handel aus den Logs werden nicht nachgebucht, und kein Handel wird doppelt gebucht.
  - **Kisten** liest das Logbuch aus dem Log ab: aus der Differenz des Kistenstands vor und nach dem Kauf. Ist das nicht eindeutig, fragt die Zeile nach („Anzahl × Größe“, z. B. „3 × 8“).
  - Der **Einkaufspreis je SCU** wird mitgebucht, die Gewinn-Schätzung stimmt damit ohne Tipparbeit.
  - **Direkt am Schiff gehandelt** (im Log `autoLoading`) fragt immer, ob Schiff oder Station gemeint ist. Ebenso fragt die Zeile nach, wenn Ware oder Ort unklar sind.
  - Liegt bei einem Verkauf laut Logbuch weniger am Ort, bucht es aus, was da ist, und schreibt einen Hinweis ins Journal. Einen Minusbestand gibt es nicht.
  - **automatisch übernehmen** bucht alles, was keine Angabe braucht, sofort beim Einlesen des Log-Ordners. Rückgängig geht auch hier.

## [1.36.0] – 2026-11-30

### Geändert
- **Kontostand-Aufzeichnung: Speicherort.** Die Datei `kontostand.jsonl` liegt jetzt neben dem LIVE-Ordner von Star Citizen, also unter `…\StarCitizen\SC-Cockpit\`. Das Programm sucht den Ordner an den üblichen Orten auf allen Laufwerken. Findet es ihn nicht oder darf es dort nicht schreiben, nimmt es `%LOCALAPPDATA%\SC-Cockpit\`. Einen eigenen Ort legst du mit dem neuen `werkzeuge\Kontostand_Speicherort_waehlen.bat` fest: Ordner auswählen, fertig, das Programm merkt sich die Wahl. Beim Start zeigt das Fenster, wohin geschrieben wird und warum.
- Bisher lag die Datei unter `%USERPROFILE%\SC-Cockpit\`. Unter Windows ist das derselbe Ordner wie ein Klon des Repos `sc-cockpit`, die Datei konnte dort versehentlich mit committet werden. Gibt es am neuen Ort noch keine Datei, kopiert das Programm die alte einmal dorthin. Die alte bleibt liegen. Im Reiter „Sitzungen“ einmal die neue Datei laden.

## [1.35.0] – 2026-11-30

### Hinzugefügt
- **Sitzungen: Käufe und Verkäufe beschriftet.** Ist neben der Kontostand-Datei auch der Log-Ordner geladen, steht an jeder Kontoänderung, die zu einem Kauf oder Verkauf am Warenterminal passt, was es war: „🛒 Kauf 28 SCU Ranta-Dung · HDMS-Norgaard“. Zugeordnet wird über den Betrag (±1 aUEC) und die Uhrzeit (höchstens 90 s Abstand). Die Kaufzeile im Log nennt die Ware nur als Kennung. Den Namen nimmt der Reiter aus der Warenliste des Terminals direkt vor dem Kauf. Stehen dort mehrere Waren, hilft eine kleine, von Hand geprüfte Tabelle (Taranit, Ranta-Dung, Gold). Bleibt die Ware unklar, steht „Ware“.
- **Sitzungen: Messung.** Neues Feld **⏱ Messung** über den Sitzungen. Du startest mit **Messung ab jetzt** oder an einer Kontoänderung mit **ab hier messen** und beendest selbst. Angezeigt werden alle Änderungen dazwischen mit Beschriftung und neuem Stand, am Ende das Delta. Chrome und Edge lesen die gemerkte Kontostand-Datei während der Messung alle 15 Sekunden nach. Die Messung bleibt über einen Neustart der Seite erhalten.

## [1.34.0] – 2026-11-29

### Hinzugefügt
- **Sitzungen: Kontoverlauf.** Mit **💰 Kontostand-Datei laden …** liest der Reiter die `kontostand.jsonl` der Kontostand-Aufzeichnung (1.33.0). Die Karten „Zuletzt“ und „Letzter Absturz“ zeigen dann den Stand am Anfang und am Ende der Sitzung mit der Differenz, also den tatsächlichen Gewinn oder Verlust einschließlich Tanken, Reparatur und Prämien. Darunter stehen aufklappbar die größeren Änderungen mit Uhrzeit und Schiff. Änderungen unter 1.000 aUEC sind zu einer Zeile zusammengefasst. Die Tabelle der Sitzungen bekommt dazu die Spalte „Konto“. Chrome und Edge merken sich die Datei, „Neu einlesen“ liest sie mit ein.

## [1.33.0] – 2026-11-29

### Hinzugefügt
- **Kontostand-Aufzeichnung** (`werkzeuge/Kontostand_aufzeichnen.bat`, Schritt 1 von „Gewinn je Fahrt“). Das kleine Python-Programm läuft neben dem Spiel und liest den Telemetrie-Strom von Star Citizen. Bei jeder Änderung schreibt es den aUEC-Kontostand mit Uhrzeit und Schiffsklasse nach `%USERPROFILE%\SC-Cockpit\kontostand.jsonl`. Spielername und Kennungen schreibt es nicht, und es sendet nichts nach außen. Einrichtung und Grenzen stehen in `werkzeuge/README.md`. Die Anzeige im Reiter „Sitzungen“ folgt als Schritt 2; an der Seite selbst ändert sich noch nichts.

## [1.32.0] – 2026-11-29

### Hinzugefügt
- **Sitzungen: verlorene Schiffe.** Wird in einer Sitzung ein eigenes Schiff zerstört oder außer Gefecht gesetzt, steht es mit Grund (Kollision, Kampf, Selbstzerstörung …) und Uhrzeit bei „Zuletzt“ bzw. „Letzter Absturz“; die Liste der Sitzungen zählt die Verluste. Hat das Logbuch auf einem Schiff dieses Modells Fracht eingetragen, führt ein Knopf direkt dorthin („96 SCU laut Logbuch an Bord – prüfen“). Eigene Schiffe erkennt der Reiter an der Charakter-Kennung im Log; fremde Schiffe bleiben außen vor.

## [1.31.1] – 2026-11-27

### Behoben
- **Orte im Fracht-Logbuch.** „UEX Station“ ist kein Ort im Spiel, sondern ein Eintrag von UEX selbst (nicht im Live-Spiel), und fehlt jetzt in der Ortsliste. Covalex Distribution Centre S4DC05 liegt auf microTech; UEX nennt dafür keinen Planeten, das Logbuch trägt ihn jetzt selbst ein.

## [1.31.0] – 2026-11-27

### Hinzugefügt
- **Lage der Orte.** Die Orte des Fracht-Logbuchs tragen jetzt Planet, Mond und Orbit, wie UEX sie nennt. Am Logbuch selbst ändert sich nichts; das SC Cockpit zeichnet daraus seine Systemkarte.

## [1.30.0] – 2026-11-27

### Hinzugefügt
- **Favoriten.** Neben der Homebase lassen sich beliebig viele Orte als Favorit merken (**☆ Als Favorit merken** am gewählten Ort). Sie stehen in der Ortsliste direkt nach der Homebase unter „★ Favoriten“, unabhängig von Suche und Filter, und ebenso in jeder Ortsauswahl.
- **Wo steht welches Schiff?** Am Ort zeigt der Block **🚀 Schiffe hier**, welche Schiffe dort abgestellt sind; mit **Schiff hier abstellen** kommt eines dazu, **Steht nicht mehr hier** löscht den Standort. Abstellen lässt sich jedes Schiff der Flotte, auch eines ohne Laderaum. Bei einem Frachtschiff steht der Standort zusätzlich in seiner Ansicht (**Steht an**). Ein Schiff steht an genau einem Ort; das Datum zeigt, seit wann.
- Die Ortsliste zeigt „🚀 n Schiffe“ an Orten mit abgestellten Schiffen. Der Filter heißt jetzt „nur mit Fracht, Schiff oder Notiz“.
- Favoriten und Standorte gehen mit Rückgängig, Speicherdatei, Export JSON und „Aufs Handy“ mit.

## [1.29.0] – 2026-11-27

### Hinzugefügt
- **Homebase.** Ein Ort lässt sich als Homebase merken (Knopf **🏠 Als Homebase merken** am gewählten Ort, in der Fracht wie bei den Gegenständen). Die Homebase steht danach in der Ortsliste ganz oben, unabhängig von Suche und Filter, und in jeder Zielauswahl beim Verschieben direkt nach deinen Schiffen. Sie ist mit 🏠 markiert. Es gibt genau eine; **Homebase aufheben** nimmt die Markierung zurück. Rückgängig, Speicherdatei, Export und „Aufs Handy“ nehmen sie mit.

### Geändert
- **Gegenstände: Ortsauswahl wie beim Fracht-Logbuch.** Das Auswahlfeld „Ort oder Schiff“ ist weg. Stattdessen wählst du wie bei der Fracht links ein Schiff oder rechts einen Ort (mit Suche, Systemfilter und „nur mit Gegenständen“); die Mitte zeigt die Gegenstände dort und das Formular zum Eintragen. Ohne gewählten Ort zeigt die Mitte alle Gegenstände mit Suche und Gruppierung.
  - Der gewählte Ort gilt für Fracht und Gegenstände. Ein Knopf am Ort wechselt zwischen beiden Ansichten.
  - Die Ortsliste zeigt bei den Gegenständen die Zahl der Einträge je Ort, bei der Fracht einen Hinweis „🎖 n Gegenstände“.
  - Verschieben geht über **Ändern**: Dort lässt sich der Ort des Eintrags umstellen.

## [1.28.0] – 2026-11-27

### Hinzugefügt
- **Gegenstände: Vorschlagsliste aus dem Wikelo-Planer.** Beim Eintragen schlägt das Buch jetzt die Zutaten aller Tauschangebote von Wikelo vor, so wie sie der [Wikelo-Planer](https://jaegerfeld.github.io/StarCitizen-Wikelo-Planer/app.html) führt; in der Liste steht „Wikelo-Zutat“ daneben. Die Namen kommen beim täglichen Bau aus dessen veröffentlichten Daten und ändern sich mit ihnen. Ist die Datei beim Bau nicht erreichbar, entsteht die Seite ohne diese Vorschläge; die feste Liste und die Warennamen bleiben. Jeder andere Name lässt sich weiter eintragen.

## [1.27.0] – 2026-11-27

### Hinzugefügt
- **Fracht-Logbuch: Buch für wichtige Gegenstände.** Über dem Logbuch steht jetzt der Umschalter **Fracht | Gegenstände**. Unter „Gegenstände“ hältst du fest, was wo liegt, wenn es keine Fracht in Containern ist: Medaillen, MG Scrip, Tauschware für Wikelo, Ressourcen in ihren Qualitätsstufen.
  - Ein Eintrag hat Gegenstand, Stückzahl, Qualität (frei: Zahl oder Stufe wie „Pristine“ oder „Grade AAA“), Ort oder Schiff und eine Notiz. Pflicht sind nur Gegenstand und Ort. Derselbe Gegenstand in gleicher Qualität am selben Ort wird zusammengezählt; verschiedene Qualitäten bleiben getrennte Einträge.
  - Die Orte und Schiffe sind die des Logbuchs. Am gewählten Ort zeigt die Frachtansicht, wie viele Gegenstände dort liegen, und springt hin.
  - Suche über Name, Qualität, Ort und Notiz; die Liste lässt sich nach Gegenstand (mit Summe und Zahl der Orte) oder nach Ort gruppieren.
  - Rückgängig, Journal, Speicherdatei, Export JSON, Export XLSX (eigenes Blatt „Gegenstände“) und „Aufs Handy“ nehmen die Gegenstände mit.
- Die Vorschlagsliste beim Eintragen ist eine feste Liste gängiger Gegenstände plus die Warennamen. Sie ist nicht an den Wikelo-Planer angebunden; jeder andere Name lässt sich eintragen.

## [1.26.2] – 2026-11-26

### Behoben
- **Spielstand 4.10.3.** Kopfzeile, `data.json` und die Routen-Übersicht nannten noch „4.10.2-LIVE“, obwohl 4.10.3 seit dem 12.11.2026 live ist. Die Preise selbst waren aktuell (sie kommen täglich von star-head); falsch war nur die Angabe des Spielstands. Der Screenshot-Auswerter und das SC Cockpit übernehmen die Angabe mit ihrem nächsten Bau.

## [1.26.1] – 2026-11-26

### Geändert
- **Die Adresse dieses Tools leitet ins SC Cockpit weiter.** Der Handels-Planer ist ins [SC Cockpit](https://jaegerfeld.github.io/sc-cockpit/) eingezogen: Fracht (Routen & Waren, Logbuch) und Pilot (Ruf, Sitzungen). Wer https://jaegerfeld.github.io/StarCitizen-Handels-Planer/ öffnet, landet dort im passenden Bereich; online sind deine Daten dieselben, weil Cockpit und Tool denselben Browser-Speicher nutzen. Links von „Aufs Handy“ (`#lb=…`, `#ruf=…`) kommen im Cockpit an.
- Diese Seite selbst bleibt erreichbar: https://jaegerfeld.github.io/StarCitizen-Handels-Planer/app.html. Am Tool hat sich nichts geändert.

## [1.26.0] – 2026-11-26

### Hinzugefügt
- **Fracht-Logbuch: Anschluss ans Cockpit.** Das Logbuch läuft jetzt auch im Bereich „Fracht“ des [SC Cockpits](https://jaegerfeld.github.io/sc-cockpit/). Dort zeigt es die **Merker am Ort**: Ein gewählter Ort listet unter „Hier zu erledigen“ die offenen Merker, die dorthin gehören, zum Beispiel Kaufmerker aus dem Komponenten-Planer mit Händler, Schiff und Preis; ein Schiff listet seine eigenen. Merker lassen sich dort abhaken und für den Ort oder das Schiff neu anlegen. Orte und Schiffe mit Merkern tragen in den Listen „☑ n Merker“, der Filter „nur mit Fracht oder Notiz“ zeigt sie mit an. Im Handels-Planer selbst gibt es keine Merker; hier ändert sich dadurch nichts.

### Geändert
- **Zwei Tabs, ein Logbuch:** Speichert ein anderer Tab (Handels-Planer oder Cockpit) das Logbuch, übernimmt das offene Logbuch diesen Stand, statt ihn beim nächsten Speichern mit dem älteren zu überschreiben. Die Auswahl des Tabs bleibt; „Rückgängig“ beginnt danach neu.

## [1.25.0] – 2026-11-26

### Hinzugefügt
- **Fracht-Logbuch: Notizen.** Unten in der Mitte steht ein Freitextfeld für den gewählten Ort oder das gewählte Schiff (z. B. „hier kaufen: 2 × Kühler“); ohne Auswahl sind es allgemeine Notizen. Der Text wird beim Tippen gespeichert. Orte und Schiffe mit Notiz tragen in den Listen „📝 Notiz“, der Filter heißt jetzt „nur mit Fracht oder Notiz“.
  - Die Notizen stehen in Export JSON, in der Speicherdatei, im XLSX (neues Blatt „Notizen“) und im Paket „Aufs Handy“. Dateien aus älteren Versionen ohne Notizen lassen die Notizen im Browser unberührt.
  - „Rückgängig“ lässt getippte Notizen in Ruhe; nur Einlesen, Datei laden, Übernahme vom PC und das Entfernen eines Schiffs nehmen den Notizstand mit zurück.

## [1.24.0] – 2026-11-25

### Hinzugefügt
- **Sitzungen: Shard-Namen.** Neben der Shard-ID steht jetzt der Name, den das Spiel beim Beitritt zeigt (z. B. `focused_launch` für `pub_euw1b_13165946_180`) – in „Zuletzt“, „Letzter Absturz“ und der Sitzungsliste. Der Name steht nicht im Log und folgt nicht aus der ID; die Zuordnung ist eine Tabelle aus 23 Screenshots (19.–25.11.2026, 18 Shards, ohne Widerspruch). Sie gilt für den Spielstand 4.10.3 (Build 13165946); nach einem Patch zeigen unbekannte Shards wie bisher nur die ID.

## [1.23.0] – 2026-11-24

### Hinzugefügt
- **Gemeinsame Flotte mit dem Komponenten-Planer** (Reiter „Komponenten“ im Schiffskauf-Planer; neu `flotte.py`, byte-gleich in beiden Repos): Die Schiffe im Fracht-Logbuch sind jetzt dieselben wie dort. Legst du ein Schiff in einem Tool an, benennst es um oder entfernst es, ist es im anderen genauso – online, weil beide Seiten auf jaegerfeld.github.io liegen; per Doppelklick geöffnete Offline-Kopien haben je einen eigenen Speicher.
- Ins Logbuch kommen nur Typen mit Laderaum; ein Schiff mit Fracht an Bord wird nie von außen entfernt. Deine bisherigen Logbuch-Schiffe werden beim ersten Start in die gemeinsame Flotte übernommen, Ladung und Journal bleiben unverändert.

## [1.22.0] – 2026-11-21

### Hinzugefügt
- **Knopf „Anleitung + How-To“ in der Kopfzeile** (vor „Was ist neu?“): öffnet einen Dialog mit Reitern – Kurzanleitung, Tutorials Schritt für Schritt und Fragen –, auf Deutsch und Englisch; er folgt der Sprachwahl, auch wenn er offen ist. Die Texte stehen in `ANLEITUNG.md` und `MANUAL.md` und werden wie das Changelog in die Seite eingebacken, gehen also auch in der Offline-Kopie.
- Gemeinsame Kopfzeile Kit 4 (`kopfzeile.py`, byte-gleich in allen fünf Tools); der kleine Markdown-Leser kennt jetzt auch nummerierte Listen.

## [1.21.0] – 2026-11-21

### Hinzugefügt
- **Ruf: Gildenfarben.** Jede Gilde hat eine eigene Farbe (Transport Blau, Resources Bernstein, Mercenary Rot, Bounty Violett, Academy Grün, lokale Boards Magenta, ohne Gilde Grau): als Streifen links an Karten und Zeilen, leichte Tönung oben in der Karte, Linie und Überschrift der Gilde. Im hellen Modus dunklere Töne derselben Farben (Kontrast 5,3 bis 6,9 : 1). Türkis bleibt dem Fortschritt vorbehalten; die Gilde steht weiter auch als Text.
- **Umschalter „Karten | Liste“.** Die Liste zeigt je Organisation eine Zeile mit Abzeichen, Name, Rang, Balken und „≈ XP · noch ≈ … bis …“ – etwa 44 statt 125 px. Ein Klick auf die Zeile klappt die volle Karte auf.
- **Ordnung „nächster Aufstieg zuerst“** (neben „nach Gilde“): alle Organisationen nach dem Anteil am aktuellen Band, ohne Gildengruppen – oben steht, wo der nächste Aufstieg am nächsten ist.
- **Favoriten oben:** Mit Stern markierte Organisationen stehen in einem eigenen Abschnitt vor allen Gilden.
- Gildenfarbe auch in der Prüfliste von „Screenshots abgleichen …“ (Farbpunkt vor der Organisation).
- Ansicht und Ordnung merkt sich der Browser.

### Geändert
- **Kleine Gilden teilen sich eine Zeile:** Jede Gilde ist so breit wie ihre Karten (bis vier), mehrere kleine stehen nebeneinander.
- **Gildenkopf einzeilig:** Name und Anzahl; die Beschreibung steht im Tooltip.
- **Organisationen ohne Abgleich** erscheinen je Gilde als eine Namenszeile statt als leere Karten; ein Klick auf den Namen öffnet die Karte zum Abgleichen.

### Behoben
- Kurznamen werden nie zur bloßen Zahl („Prestige 1“ blieb bisher als „1“ stehen).

## [1.20.1] – 2026-11-21

### Geändert
- **Ruf, „Aufs Handy“: kompakte Karten auch auf dem Handy.** Die übertragene Ansicht zeigt je Organisation dieselbe kompakte Karte wie die obere Hälfte am PC: Abzeichen und Name, Rang, kleine Abzeichen-Leiter, Balken und „≈ XP · noch ≈ … bis …“.

## [1.20.0] – 2026-11-21

### Geändert
- **Ruf: kompakte Karten für den schnellen Überblick.** Jede Karte zeigt oben nur noch, was für den Überblick zählt: Abzeichen und Name, aktuellen Rang, die Leiter als kleine Abzeichen-Reihe, den Balken und eine Zahlenzeile („≈ 15.529 XP · noch ≈ 22.471 bis Leitend“). Ein Klick auf die obere Hälfte oder auf ▾ klappt den Rest auf: beschriftete Leiter, Abgleich-Infos und Faktor, die Knöpfe zum Abgleichen, Missionen seit dem Abgleich und Missionen nach Rufstufe. ▴ klappt wieder zu; beim Abgleichen klappt die Karte von selbst auf.
- Die Karten sind schmaler (ab 300 px statt 440 px): auf breiten Bildschirmen drei oder mehr nebeneinander, auf dem Handy eine Spalte.
- Ohne Abgleich zeigt die Karte „Noch kein Abgleich“, die Zahl der Missionen in den Logs und die graue Leiter.

## [1.19.1] – 2026-11-21

### Behoben
- **Ruf: doppelte Karten aus alten Namen der Gildenliste.** 1.13.0–1.15.0 zeigten zusätzlich die Namen aus der fremden Gildenliste („Covalex Independent Haulers“, „Rayari Inc.“, „Wikelo“). Seit 1.15.1 gibt es sie nicht mehr, aber Abgleiche oder Sterne unter diesen Namen blieben im Browser gespeichert und erschienen als eigene Karte. Jetzt werden sie beim Laden der Organisation der Ruf-Tabelle zugeschlagen (Covalex, Rayari Incorporated, Wikelo Emporium); das Spiel kennt nur eine Covalex (Log: CovalexIndependentContractors, mobiGlas: COVALEX).
- Die einmaligen Hinweise zum gespeicherten Stand (zusammengeführte Namen, umgerechnete Abgleiche) erscheinen jetzt gleich beim ersten Öffnen und zusammen in der Statuszeile.

## [1.19.0] – 2026-11-21

### Behoben
- **Ruf: Lesart der mobiGlas-Kacheln korrigiert – die hervorgehobene Kachel ist der aktuelle Rang**, ihr Balken der Weg zum nächsten; volle Balken sind durchlaufene Ränge. Bisher galt sie als nächster Rang, alle Stände lagen damit eine Stufe zu niedrig. Im Spiel bestätigt (21.11.2026): Bei Foxwell ist „Erfahren“ hervorgehoben, und der Auftrag „Fuel Container Demolition“ (Mindeststufe Erfahren) wird angeboten. Die neue Lesart erklärt auch, warum bei Organisationen mit erledigten Missionen „Neutral“ mit Teilbalken hervorgehoben ist, und den halb vollen Balken bei Eckhart.
- **Bisherige Abgleiche werden einmal automatisch umgerechnet**: eine Stufe höher, mit demselben Anteil im Band. Ein Wert genau auf der ersten Schwelle bleibt (nicht eindeutig). Genauer ist ein neuer Abgleich über „Screenshots abgleichen …“.
- **Startfaktor 1,0 statt 0,55** (Ruf wie in der Missionsbeschreibung angegeben). Die 0,55 kamen aus der falschen Lesart; nach der richtigen ergeben die beiden Foxwell-Messungen 1,2 und 1,7 (auf 1–2 Pixel genau). Der je Organisation gelernte Faktor löst den Startwert ab.
- Abgleich-Formular: „Rang (hervorgehobene Kachel)“ und „Balken dieser Kachel in %“ statt „Erreichter Rang“ / „Balken der nächsten Stufe“.

## [1.18.0] – 2026-11-21

### Hinzugefügt
- **Ruf: Rang-Abzeichen.** Jede Karte zeigt die Rangleiter als Reihe von Abzeichen wie die Kacheln im mobiGlas: erreichte Stufen gefüllt, die aktuelle umrandet, die nächste gestrichelt, spätere blass. Neben dem Rangnamen steht das Abzeichen der aktuellen Stufe. Ohne Abgleich ist die Reihe grau und zeigt die Leiter. Auch die Handy-Ansicht zeigt die Abzeichen.
  - Eigene Zeichnung für dieses Werkzeug, keine Grafiken aus dem Spiel: Schild mit 1–3 Sternen, ab der vierten Stufe mit Flügeln, darüber ein oder zwei Winkel, ab der siebten eine Krone. Die Form zeigt die Position in der Leiter, gleich für alle Organisationen.
  - In der Reihe entfällt das Wort, das die meisten Stufen teilen („Senior“ statt „Auftragnehmer Senior“); der volle Name steht im Tooltip und beim aktuellen Rang.

### Behoben
- **Ruf: Klick auf einen Missionstitel tat still nichts**, wenn die Missionstexte ausgeschaltet sind oder die Sprachdatei des Spiels fehlt (z. B. in einer lokal geöffneten Kopie des Planers, die einen eigenen Speicher hat). Jetzt sagt ein Fenster, was fehlt: Schalter „Missionstexte anzeigen“ einschalten bzw. den ganzen Ordner LIVE laden.
- **Grauer Schalter „Missionstexte anzeigen“ ohne Begründung:** Ohne Sprachdatei ist er gesperrt; die Erklärung erschien bisher nur, wenn er vorher an war. Jetzt zeigt ein Klick auf den grauen Schalter den Grund (und ein Tooltip nennt ihn).

## [1.17.0] – 2026-11-21

### Hinzugefügt
- **Ruf: „Screenshots abgleichen …“ – viele Screenshots auf einmal.** Statt jede Organisation einzeln anzuklicken: Screenshots wählen (Mehrfachauswahl), einen ganzen Ordner wählen oder Bilder in das Fenster ziehen. Die Seite erkennt je Bild die Organisation aus der Überschrift, den erreichten Rang und den Balken. Je Organisation zählt das neueste Bild; ältere und schon übernommene Bilder werden nicht übernommen, andere Bilder übersprungen.
  - Vor dem Übernehmen steht alles in einer Prüfliste: je Zeile ein Haken, die erkannte Organisation (änderbar), Rang → nächste Stufe mit Prozent und XP, Zeitpunkt. Der Knopf nennt, wie viele Abgleiche übernommen werden.
  - Texterkennung: tesseract.js 5.1.1 (Apache-2.0), wird erst beim ersten Mehrfach-Abgleich von jsDelivr geladen (feste Version mit Prüfsumme). Ohne Internet wählt man die Organisation je Zeile von Hand. Die Bilder verlassen den Rechner nicht.
  - Der Einzel-Abgleich je Organisation bleibt für die Feinjustierung.
  - Geprüft an 20 Screenshots aus Roberts mobiGlas: alle Organisationen und Ränge richtig erkannt.

### Geändert
- **Screenshot-Messung robuster.** Die hervorgehobene Kachel wird an den festen Kachelplätzen gesucht, als die Kachel, die klar grüner ist als alle anderen. Das mobiGlas ist durchscheinend; ein heller Hintergrund färbt alle Kacheln, ein fester Schwellwert fand die Kachel deshalb bisher nur in 9 von 20 Testbildern. Ist die Kachel nur knapp zu erkennen, weist die Seite darauf hin.
- Leitern, die im mobiGlas mit der Kachel „Nicht berechtigt“ beginnen (Fracht, Sicherheit, Kopfgeld, Notfall), werden beim Zählen der Kacheln berücksichtigt.
- Ist im mobiGlas noch die erste Stufe hervorgehoben (z. B. „Neutral“ mit Teilbalken), zählt der Abgleich den Startwert der Leiter und sagt das.

### Behoben
- **Rangleitern nach Roberts mobiGlas (21.11.2026):** Ling Family Hauling und Northrock Service Group haben die Auftragnehmer-Leiter, Eckhart Security die Sicherheitsleiter (Sicherheitsagent …), Shubin Interstellar endet bei „Auftragnehmer Leitend“. Neu: Civilian Defense Force mit der Ersthelfer-Leiter. Die Mehrheitsregel aus 1.16.0 gilt nur noch für Organisationen ohne Screenshot.
- Rangnamen mit Bindestrich und kleinen Wörtern richtig geschrieben („Senior-Gildenmitglied“, „Ersthelfer in Ausbildung“).

## [1.16.0] – 2026-11-20

### Hinzugefügt
- **Ruf: Rangleitern von sc-market.space.** Bisher kannte der Reiter nur die Stufen, die in Missionsbeschreibungen als Mindest- oder Höchststufe vorkommen; viele Organisationen bekamen deshalb die Auftragnehmer-Stufen nur angenommen. Jetzt ergänzt `ruf_daten.py --sc-market` die Leitern aus der öffentlichen Spieldaten-Schnittstelle von sc-market.space (Stand 4.10-LIVE, Spieldaten vom 14.11.2026). 21 von 22 Organisationen der Ruf-Tabelle haben damit eine belegte Leiter:
  - **Auftragnehmer-Leiter bestätigt** für Adagio, InterSec, FTL Courier, Dead Saints, Highpoint, United Wayfarers Club, neu belegt für Vaughn, Hockrow Agency und Rayari.
  - **Frachtleiter** (Anwärter 0 · Neuling 50 · Junior 250 · Mitglied 5.250 · Erfahren 27.750 · Senior 77.750 · Meister 237.750) für Covalex, Red Wind Linehaul und Ling Family Hauling.
  - **Recco Battaglia** vollständig bis Prestige 3 (neu: Prestige 1 bei 10.800, Prestige 2 bei 30.000).
  - **Bounty Hunters Guild** (Bewerber bis Gildenverwalter, 480.000) und **Wikelo** (Neuer Kunde · Sehr guter Kunde 340 · Bester Kunde 999).
  - Deutsche Rangnamen aus der Sprachdatei des Spiels; Northrock Service Group bleibt ohne Leiter (ihre Missionen verteilen sich ohne klare Mehrheit auf mehrere Laufbahnen).
- Je Organisation zeigt das mobiGlas eine Leiter (von Robert geprüft); bei Organisationen mit Missionen in mehreren Laufbahnen (z. B. Covalex: Fracht und Auftragnehmer) gilt die Leiter, auf die die meisten Missionen gehen.

### Geändert
- Die Ruf-Tabelle wird reproduzierbar gebaut (feste Reihenfolge bei gleichen Missionstiteln).

## [1.15.1] – 2026-11-20

### Behoben
- **Ruf: keine doppelten Organisationen mehr.** Covalex, Rayari und Wikelo hießen in der Gildenliste anders als in der Ruf-Tabelle und konnten doppelt erscheinen; es gelten jetzt die Namen der Tabelle.
- **Alle Organisationen der Ruf-Tabelle werden gezeigt**, auch ohne Rangleiter und ohne Mission im Log (neu sichtbar z. B. Vaughn, Red Wind Linehaul) – jetzt 23.
- **Missionen mit zwei Auftraggebern** („Headhunters, Citizens For Prosperity“) werden in der Ruf-Tabelle getrennt und zählen für beide Organisationen.

## [1.15.0] – 2026-11-20

### Hinzugefügt
- **„Aufs Handy …“ in den Reitern „Ruf“ und „Fracht-Logbuch“.** Auf dem Handy läuft kein Star Citizen, es gibt dort weder Logs noch Screenshots. Der PC zeigt deshalb einen QR-Code (und den Link zum Kopieren) mit dem aktuellen Stand; mit der Handy-Kamera scannen öffnet die Online-Seite mit diesem Stand.
  - **Ruf:** Rang und Balken der abgeglichenen Organisationen, nach Gilden; das Handy zeigt den Stand nur an („Stand vom PC · Zeitpunkt · nur ansehen“), bis man die Ansicht beendet.
  - **Fracht-Logbuch:** Schiffe und Frachtposten; das Handy übernimmt sie als sein Logbuch (fragt vorher, wenn dort schon etwas steht; Rückgängig möglich).
  - Der Stand steckt komprimiert hinter dem „#“ des Links; dieser Teil wird nie an einen Server geschickt und nach dem Öffnen aus der Adresszeile entfernt. Ist er für einen QR-Code zu groß, bleibt der Link zum Selbstschicken.
  - QR-Code: qrcode-generator 1.4.4 (Kazuhiko Arase, MIT), erst beim Öffnen des Dialogs von jsDelivr geladen (feste Version mit Prüfsumme); offline gibt es nur den Link.

## [1.14.0] – 2026-11-20

### Geändert
- **Ruf: kompakter.** Die Karten der Organisationen stehen auf breiten Bildschirmen nebeneinander (zwei je Reihe, bei sehr breiten auch mehr), auf schmalen untereinander.
- **Gilden einklappbar:** Ein Klick auf die Gilden-Überschrift klappt sie ein oder aus; der Zustand bleibt im Browser. Die Überschrift zeigt, wie viele Organisationen abgeglichen sind.
- Der Abgleich-Knopf ist auf allen Karten gleich gewichtet (vorher war er bei jeder Karte ohne Abgleich hervorgehoben).

## [1.13.0] – 2026-11-20

### Geändert
- **Ruf: nach Gilden sortiert, alle Organisationen von Anfang an.** Ab Alpha 5.0 sind die Auftraggeber in Gilden organisiert. Der Reiter gruppiert sie danach: Transport Guild, Resources Guild, Mercenary Guild, Bounty Hunter Guild, Academy of Science, lokale/persönliche Boards (Aufteilung laut Gildenliste, Stand 5.0 PTU). Wer im Testserver 5.0 noch keiner Gilde zugeordnet ist (z. B. Foxwell Enforcement, von Robert am 20.11. im PTU geprüft), erscheint unter „Keiner Gilde zugeordnet“.
- Alle bekannten Organisationen sind sofort sichtbar, auch ohne geladene Logs; abgleichen geht auch ohne Logs. Neuer Schalter „Ohne Abgleich ausblenden“ (Favoriten bleiben sichtbar).
- Organisationen ohne bekannte Rangleiter bekommen die Auftragnehmer-Stufen, deutlich als „angenommen“ markiert.

## [1.12.0] – 2026-11-20

### Hinzugefügt
- **Ruf: Missionen nach Rufstufe.** Je Organisation eine aufklappbare Übersicht aller bekannten Missionen, geordnet nach der Stufe, ab der sie freigeschaltet sind, mit Ruf-Wert. Nach dem Abgleich ist markiert, was freigeschaltet ist, was als Nächstes kommt (mit verbleibenden XP) und was später kommt. Missionen ohne Stufenangabe stehen gesammelt am Ende.
- **Missionstexte, zuschaltbar** (Schalter „Missionstexte anzeigen“, aus = Standard): Ein Klick auf eine Mission öffnet ihren Beschreibungstext in einem Fenster. Der Text kommt zur Laufzeit aus der Sprachdatei des Spiels (`data\Localization\…\global.ini`) im geladenen Ordner `LIVE`; die Seite selbst enthält keine Missionstexte. Ohne Sprachdatei bleibt der Schalter grau, mit Hinweis.

### Behoben
- Missionen mit Namen im Titel (z. B. „Orange Level Contract: MISC Freelancer MAX Needs Assistance“, in der Tabelle „~mission(Ship) Needs Assistance“) werden jetzt erkannt und mitgezählt. Platzhalter erscheinen als [Ship].

## [1.11.0] – 2026-11-20

### Hinzugefügt
- **Ruf: Abgleich per Screenshot.** Im Abgleich-Formular „Screenshot auswerten …“ wählen oder einen Screenshot der mobiGlas-Seite „Ruf“ hineinziehen. Die Seite zählt die vollen Balken (= erreichte Ränge), findet die hervorgehobene Kachel (= nächster Rang) und misst deren Balken auf Teilpixel genau; den Zeitpunkt nimmt sie aus dem Dateinamen. Rang, Prozent und Zeitpunkt werden ausgefüllt, eine Vorschau zeigt den gemessenen Balken rot umrahmt – prüfen und übernehmen. An sechs Screenshots geprüft: höchstens 2 Prozentpunkte Abweichung zur Handmessung, die hervorgehobene Kachel passte jedes Mal. Das Bild wird nur im Browser gelesen.

## [1.10.0] – 2026-11-20

### Hinzugefügt
- **Reiter „Ruf“:** schätzt den Ruf je Organisation als Balken zum nächsten Rang. Das Spiel schreibt keine Ruf-Punkte ins Log; der Reiter rechnet deshalb: Stand aus dem mobiGlas (einmal abgleichen: erreichter Rang + wie weit der Balken der nächsten Stufe gefüllt ist) + Ruf der danach abgeschlossenen Missionen laut Missionsbeschreibung × Faktor.
  - Missionen, Ergebnis (abgeschlossen, fehlgeschlagen, abgebrochen), Organisation und „geteilt“ kommen aus denselben Logs wie im Reiter „Sitzungen“.
  - Angegebene Ruf-Punkte und Rangschwellen stammen aus einer Tabelle, die `ruf_daten.py` aus den Anmerkungen der deutschen Community-Übersetzung baut (nur Zahlen, Titel, Rangnamen; Stand 4.10.3: 510 Missionstitel, 14 Organisationen). Titel und Beschreibung werden exakt gepaart.
  - Der Faktor wird je Organisation aus zwei Abgleichen gelernt; bis dahin gilt 0,55 (Messung an Foxwell, 19./20.11.: es kam etwa die Hälfte der angegebenen Punkte an).
  - Geteilte Missionen zählen als Spanne (halb bis voll, schraffiert im Balken), Missionen ohne Wert und Fehlschläge mit 0, werden aber angezeigt. Favoriten mit Stern oben.
  - Abgleiche und Favoriten bleiben im Browser.

### Geändert
- Sitzungen: Die Log-Auswertung liest zusätzlich die Missionen; der Zwischenspeicher wird deshalb einmal neu aufgebaut.

## [1.9.2] – 2026-11-19

### Behoben
- **Sitzungen: GrimHEX und die Sprungtore Stanton–Nyx werden erkannt.** Das Spiel-Log nennt GrimHEX so statt „Green Imperial Housing Exchange“ und die beiden Tore nach den künftigen Systemen: `RR_JP_NyxCastra` = Stanton Gateway (Nyx), `RR_JP_StantonMagnus` = Nyx Gateway (Stanton), im Spiel geprüft. Das gilt nur, solange Castra und Magnus nicht im Spiel sind, und wird mit jedem Patch neu geprüft.

## [1.9.1] – 2026-11-19

### Behoben
- **Sitzungen: Log-Ordner unter `C:\Programme` ließ sich nicht öffnen.** Chrome sperrt Systemordner für das Merken eines Ordners. „Log-Ordner laden …“ nutzt jetzt das normale Ordner-Auswahlfeld, das dort funktioniert (Chrome fragt „Dateien hochladen?“; die Dateien bleiben auf dem Rechner). „Ordner merken …“ bleibt als Zusatz für Installationen außerhalb von `C:\Programme`. Auch der Ordner `logbackups` allein wird angenommen. Ein Hinweiskasten sagt deutlich, dass der Ordner dann bei jedem Besuch neu geladen werden muss; nach dem Laden steht es auch in der Statuszeile.
- Ausgeblendete Knöpfe im Reiter „Sitzungen“ (z. B. „Neu einlesen“ ohne gemerkten Ordner) erscheinen nicht mehr.

## [1.9.0] – 2026-11-19

### Hinzugefügt
- **Neuer Reiter „Sitzungen“:** liest die Spiel-Logs von Star Citizen (Ordner `StarCitizen\LIVE` oder `PTU`: `Game.log` und `logbackups`) direkt im Browser und zeigt die letzten 25 Sitzungen mit Beginn, Dauer, Ende (normal oder **abgestürzt**), letztem Server/Shard samt Region und IP, letztem Ort, letztem Schiff und Rechtsgebiet.
- Oben stehen **„Letzter Absturz“** und **„Zuletzt“** als eigene Karten, der Shard-Name lässt sich kopieren. Gedacht für die Frage nach einem Absturz: Wo war ich, auf welchem Shard, liegt die Fracht vielleicht noch da?
- Der letzte Ort wird, wo möglich, einem Ort des Fracht-Logbuchs zugeordnet (Raststationen, Sprungtore, Städte, Außenposten); ein Klick öffnet ihn dort.
- Den Ordner merkt sich Chrome/Edge (nach dem Neuladen einmal „Zugriff erlauben“); andere Browser wählen ihn über ein Ordner-Auswahlfeld. Die Logs verlassen den Rechner nicht.

## [1.8.0] – 2026-11-19

### Hinzugefügt
- **Fracht-Logbuch, Umpacken:** Ein Posten lässt sich ganz oder teilweise in eine andere Containergröße umpacken, z. B. 20 × 1 SCU in 1 × 16 + 1 × 4 SCU. Es gibt nur die echten Größen 1, 2, 4, 8, 16, 24 und 32 SCU; was nicht aufgeht, kommt in kleinere Container. Vorschau vor dem Umpacken, Rückgängig möglich.
- **Speicherort frei wählbar:** Unter „Speicherort …“ lässt sich das Logbuch mit einer JSON-Datei verknüpfen, z. B. auf einem USB-Stick oder in einem geteilten Ordner; jede Änderung wird dorthin geschrieben, eine Kopie bleibt im Browser. Wurde die Datei inzwischen woanders geändert, fragt das Logbuch statt zu überschreiben. Funktioniert in Chrome und Edge; in anderen Browsern bleiben Export und Import JSON.
- **Suchergebnisse mit Wert** und Gewinn je Ware und je Ort.

### Behoben
- **Nyx fehlte im Fracht-Logbuch.** UEX kennzeichnet Frachtaufzüge in Nyx nur an alten, stillgelegten Terminals. Jetzt zählen auch Orte mit Waren-Terminal oder Frachtzentrum: Levski, Pyro Gateway, Stanton Gateway und die vier People's Service Stations sind dabei, dazu einige Handelsplätze in Stanton und Pyro (116 statt 102 Orte).

## [1.7.0] – 2026-11-19

### Hinzugefügt
- **Fracht-Logbuch, Suche:** „Ware im Logbuch suchen“ zeigt jede Station und jedes Schiff mit dieser Ware samt Containern; ein Klick springt dorthin.
- **Lagerwert:** Wert je Posten, je Ort, je Schiff und gesamt, nach dem besten Verkaufspreis aus den Daten dieser Seite (star-head), sonst dem UEX-Durchschnitt. Posten ohne bekannten Verkaufspreis (z. B. Erze vor dem Raffinieren) werden genannt statt still weggelassen.
- **Einkaufspreis (optional)** beim Einbuchen, mit Gewinn-Schätzung; Posten mit verschiedenen Einkaufspreisen bleiben getrennt.
- **Bester Verkaufsort** je Ware, mit Sprung zu „Alle Waren“ für alle Verkaufsorte.
- **XLSX-Export** um Einkaufs- und Verkaufspreis, besten Verkaufsort, Wert und Gewinn erweitert.

## [1.6.0] – 2026-11-18

### Hinzugefügt
- **Neuer Reiter „Fracht-Logbuch“:** führt Buch, welche Ware in welchen Containern an welcher Station oder auf welchem deiner Schiffe liegt. Links deine Schiffe mit Füllbalken, rechts alle Orte mit Frachtaufzug nach System und Planet, in der Mitte der gewählte Ort mit seinen Posten.
- **Verschieben** per Drag & Drop oder per Klick/Antippen, mit Mengenabfrage als Container-Anzahl oder SCU; **Einbuchen** und **Ausbuchen**.
- **Überladen** je Schiff schaltbar (Standard +1/3 Laderaum). Warnungen bei vollem Schiff, zu großem Container, illegaler oder flüchtiger Ware; sie sperren nie.
- **Journal** jeder Buchung mit **Rückgängig** (Knopf oder Strg+Z).
- **Speichern** im Browser, **Export JSON** (wieder einlesbar) und **Export XLSX** (Bestand, Schiffe, Journal).
- Stammdaten (Orte, Waren, Schiffe mit Laderaum und Containergrößen) aus der UEX-API, beim täglichen Bau eingebettet.

## [1.5.2] – 2026-11-10

### Geändert
- **„Weitere Tools“ nennt jetzt auch den neuen Schiffskauf-Planer.** Die gemeinsamen Dateien `kopfzeile.py` und `sc_design.py` gelten nun für fünf Tools.

## [1.5.1] – 2026-11-01

### Geändert
- **Kommentare und Docstrings** nach dem Standard von [situation-report](https://github.com/Jaegerfeld/situation-report): Kopfblock mit Autor, Lizenz und fachlicher Funktion in jeder Quelldatei, englische Docstrings im Google-Stil mit `Args`/`Returns`/`Raises`, `#:`-Kommentare an Konstanten, ein Satz über jeder JavaScript-Funktion der Seite. Am Verhalten ändert sich nichts.
- Neue Datei `CONTRIBUTING.md` mit den gemeinsamen Regeln aller vier SC-Tools (Prüfungen, Kommentare, Versionen, gemeinsame Dateien).

## [1.5.0] – 2026-11-01

### Hinzugefügt
- **Gemeinsames Design** aller vier SC-Tools in `sc_design.py` (in allen vier Repos identisch, wie `kopfzeile.py`): Farben für Hell und Dunkel, Schriften (Rajdhani für Überschriften, Exo 2 für Text), Knöpfe, Eingabefelder, Fokusrahmen, Lösch-Knopf-Stil.
- **Handy und Tablet:** Auf schmalen Bildschirmen (unter 920 px) zeigen Tools mit mehreren Bereichen oben Reiter statt nebeneinanderliegender Spalten; der Hauptinhalt kommt zuerst. Auf Touch-Geräten sind Knöpfe, Felder und Häkchen mindestens 44 px groß. Kein seitliches Scrollen mehr bei 390 px Breite; breite Tabellen scrollen nur in ihrem Rahmen.
- Kopfzeile am Handy kompakter: Einzeiler auf zwei Zeilen gekürzt, „Weitere Tools“ klappt auf.

### Behoben
- Die Laderaum-Gruppe (Schiff, SCU) bricht auf schmalen Bildschirmen um; vorher scrollte die Seite bei Handybreite seitlich.

## [1.4.0] – 2026-11-01

### Hinzugefügt
- **„Was ist neu?“** in der Kopfzeile: zeigt dieses Changelog in einem Dialog, mit der aktuellen Version im Titel und einem Link auf die Datei auf GitHub. Der Text wird beim Bauen aus `CHANGELOG.md` übernommen und funktioniert auch in der Offline-Kopie. Schließen per Esc, Klick daneben oder ✕.

### Geändert
- **Einheitliche Kopfzeile** in allen vier SC-Tools (Bauplan-, Wikelo-, Handels-Planer, Screenshot-Auswerter): Kicker, Titel mit Version, Einzeiler, Aktionszeile (Sprache DE | EN mit sichtbarer aktiver Sprache, Hell/Dunkel, „Was ist neu?“, Tool-Aktionen, „Neuesten Stand laden“), eigene Zeile „Weitere Tools“ mit denselben Zielen in derselben Reihenfolge, Datenzeile. Quelle ist `kopfzeile.py`, in allen vier Repos identisch.

## [1.3.0] – 2026-10-28

### Hinzugefügt
- **Eigene Daten:** Exporte des [SC Screenshot-Auswerters](https://github.com/Jaegerfeld/StarCitizen-Screenshot-Auswerter) (`auswertung.json`) im Ordner `eigene_daten/` – oder per `--eigene <Datei|Ordner>` – werden beim Bauen in die star-head-Daten eingemischt: gleicher Shop + Ware + Art wird ersetzt, Neues kommt dazu, Zeilen „zu prüfen“ bleiben draußen. Routen, Warenübersicht und Orts-Ansichten rechnen damit; in der Warendetail-Tabelle und der Statuszeile sind diese Zeilen als „eigene Daten“ markiert.

## [1.2.0] – 2026-10-25

### Geändert
- **Nach Verkaufsort / Nach Kaufort:** Systeme als **Mehrfachauswahl** (Kästchen Stanton · Pyro · Nyx) statt Dropdown – z. B. Pyro und Stanton zusammen. Nichts angehakt = alle Systeme.

## [1.1.0] – 2026-10-25

### Geändert
- **Nach Verkaufsort / Nach Kaufort** sind flache, sortierbare Tabellen (eine Zeile je Ort und Ware, Ort als erste Spalte) statt aufklappbarer Gruppen – damit lässt sich nach Marge, Stand und Ort sortieren.
- Neuer Filter **Verkaufsort / Kaufort** (Dropdown) neben Suche und System; Zeilenzähler.

## [1.0.0] – 2026-10-25

### Hinzugefügt
- Erste Version des **SC Handels-Planers** (Standalone-HTML, offline lauffähig), gebaut aus den star-head-Daten.
- **Routen:** legale Bulk-Routen (Kauf-Bestand ≥ 100 SCU), höchste Margen insgesamt, illegale Routen – mit Einsatz und Gewinn pro Ladung für den gewählten Laderaum (Cutlass Black 46, Freelancer 66, Mercury Star Runner 114 SCU oder eigener Wert) und Warnung bei Bestand < Laderaum.
- **Alle Waren:** bester Kauf-/Verkaufsort, Marge, Bestand; Suche, Filter, Sortierung; Detail je Ware mit allen Kauf- und Verkaufsorten.
- **Nach Verkaufsort / Nach Kaufort:** gruppierte Ansichten wie in der Excel-Datei.
- **Täglicher Build** per GitHub Actions (05:00 UTC); Knopf „Neuesten Stand laden (GitHub)“ lädt die `data.json` des letzten Builds von Pages statt star-head direkt.
- **Downloads** in der Online-Version: Excel (`SC_Waren_Handelsuebersicht.xlsx`), Routen-Markdown, `data.json`.
- `handel_core.py` als einzige Stelle der Fachlogik; die lokale Pipeline `update_starhead.py` nutzt dieselben Funktionen (Vergleichslauf 25.10.2026: Routen-Tabellen und Orts-Ansichten identisch).
