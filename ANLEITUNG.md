# SC Handels-Planer – Anleitung

## Kurzanleitung

Der Handels-Planer zeigt dir, welche Ware du wo kaufst und wo du sie mit Gewinn verkaufst. Dazu führst du Buch über deine Fracht, siehst nach einem Absturz, wo du zuletzt warst, und schätzt deinen Ruf je Organisation.

### Die Reiter

- **Routen:** drei Listen – Top legale Bulk-Routen (Kauf-Bestand ab 100 SCU), Höchste Margen insgesamt und Illegale Routen. Mit gewähltem Laderaum siehst du Einsatz und Gewinn pro Ladung.
- **Orte als Links** (ab 1.54.0): In Routen, „Alle Waren“ (auch in den aufgeklappten Kauf- und Verkaufsorten) und den Ortslisten ist ein Ort unterstrichen, wenn das Fracht-Logbuch ihn kennt. Ein Klick öffnet ihn im Logbuch, im Spieler-Cockpit unter Fracht → Logbuch. Orte ohne Frachtaufzug im Logbuch bleiben normaler Text.
- **Alle Waren:** jede Ware mit bestem Kauf, bestem Verkauf und Marge. Ein Klick auf eine Zeile zeigt alle Kauf- und Verkaufsorte mit Preis, Bestand und Stand.
- **Nach Verkaufsort** und **Nach Kaufort:** je Ort, was du dort mit Gewinn verkaufen oder einladen kannst.
- **Fracht-Logbuch:** welche Ware in welchen Containern an welcher Station oder auf welchem deiner Schiffe liegt, mit Lagerwert.
- **Sitzungen:** liest die Spiel-Logs und zeigt je Sitzung Server (Shard), letzten Ort, letztes Schiff und ob das Spiel abgestürzt ist.
  **Orte auf Nyx I:** Die 36 Basen mit Frachtaufzug auf Nyx I stehen ab 1.89.0 aus den Spieldaten im Fracht-Logbuch („aus den Spieldaten“). Bringt ein Patch neue Basen, die die Seite noch nicht kennt, und öffnest du dort einen Frachtaufzug, legt der Reiter den Ort nach dem Einlesen des Logs an („aus dem Game.log“, ab 1.88.0).
- **Game.log:** zeigt den Inhalt der Spiel-Logs zum Durchsehen: suchen, nach Fehlern und Kategorie filtern, live mitlesen. **🎥 Streamer-Modus** verbirgt hier und in den Sitzungen Server und Namen.
- **Ruf:** schätzt deinen Ruf je Organisation als Balken zum nächsten Rang, nach einem Abgleich mit deinem mobiGlas.

### Häufige Handgriffe

- Spaltenköpfe anklicken sortiert die Tabelle, ein zweiter Klick dreht die Richtung um.
- Passt nichts zu den Filtern, setzt **Filter zurücksetzen** sie zurück.
- **DE | EN** wechselt die Sprache, **Hell / Dunkel** das Farbschema. Solange du nichts gewählt hast, gilt die Sprache deines Browsers.
- **Was ist neu?** zeigt die Änderungen der letzten Versionen.
- Im Fracht-Logbuch macht **Rückgängig** (oder Strg+Z) die letzte Änderung rückgängig.

### Woher die Daten kommen

- Preise, Bestände und Orte kommen von [star-head.de](https://star-head.de). Sie sind von der Community gepflegt und teils Tage alt (Spalte „Stand“). Prüf die Preise vor dem Kauf im Spiel.
- Marge/SCU rechnet ohne Sprit, Zeit und Risiko.
- Die Online-Version wird jeden Tag neu gebaut. **Neuesten Stand laden (GitHub)** holt diesen Stand, auch in einer Offline-Kopie. Ein Rechtsklick auf den Knopf geht zurück zu den eingebauten Daten.
- Die Orte, Waren und Schiffe im Fracht-Logbuch kommen von UEX. Steht beim Laderaum **(UEX: …)**, weicht UEX von den Spieldaten ab; das Logbuch rechnet mit dem Spielwert, den auch FleetYards bestätigt.

### Was im Browser bleibt

- Logbuch, Abgleiche, Favoriten, Schiffswahl, Sprache und Farbschema liegen nur in deinem Browser (localStorage). Nichts davon geht an einen Server.
- Die Spiel-Logs und Screenshots liest die Seite nur im Browser. Sie verlassen deinen Rechner nicht.
- Eine lokal geöffnete Kopie (`SC_Handels_Planer.html`) hat einen eigenen Speicher, getrennt von der Online-Version. Was du online eingetragen hast, siehst du dort nicht.
- Die Seite läuft auch offline. Nur der QR-Code bei **Aufs Handy …**, die Texterkennung bei **Screenshots abgleichen …** und **Neuesten Stand laden (GitHub)** brauchen Internet.

## Tutorial: Route planen

Ziel: Du findest eine lohnende Route für dein Schiff und weißt, was eine volle Ladung kostet und bringt.

1. Öffne den Reiter **Routen**.
2. Wähle unter **Laderaum** bei **Schiff** dein Schiff (Cutlass Black, Freelancer oder Mercury Star Runner). Für ein anderes Schiff trag die SCU direkt ins Feld **SCU** ein; die Auswahl springt dann auf „eigener Wert“.
3. Schränke bei Bedarf **Kauf in System** und **Verkauf in System** ein, z. B. auf das System, in dem du gerade bist.
4. Lies die Liste **Top legale Bulk-Routen**. Hier ist die Ware am Kaufort in Menge vorrätig.
5. Vergleiche die Spalten **Einsatz/Ladung** (so viel aUEC brauchst du) und **Gewinn/Ladung** (so viel bleibt ohne Kosten übrig).
6. Steht neben dem Gewinn ein ⚠ mit einer SCU-Zahl, ist der Bestand am Kaufort kleiner als dein Laderaum. Dann bekommst du dort keine volle Ladung.
7. Willst du eine bestimmte Ware oder einen Ort, tipp ihn in **Suche (Ware/Ort)**, z. B. „Gold“ oder „Levski“.
8. Für alle Alternativen wechsle zu **Alle Waren**, such die Ware und klick auf ihre Zeile. Links stehen die Kauforte (günstigster zuerst), rechts die Verkaufsorte (teuerster zuerst).
9. Prüf die Spalte **Stand**. Ist der Preis alt, prüf ihn im Spiel an der Konsole, bevor du kaufst.

### Tipps

- **Höchste Margen insgesamt** enthält auch Waren, die es nur in Kleinstmengen gibt. Achte auf den Bestand.
- **Illegale Routen** gehen nur an versteckten Konsolen. Bei einem Scan verlierst du die Ware und bekommst CrimeStat.
- Für eine Rückfracht öffne **Nach Kaufort** und wähle deinen Zielort unter **Kaufort**. Dann siehst du, was du dort mit Gewinn einladen kannst.
- Dein gewähltes Schiff und die SCU merkt sich der Browser.

## Tutorial: Fracht verbuchen

Ziel: Du trägst dein Frachtschiff ein, buchst gekaufte Ware ein und verschiebst sie an eine Station.

1. Öffne den Reiter **Fracht-Logbuch**.
2. Klick links unter **Meine Schiffe** auf **+ Schiff hinzufügen**.
3. Tipp bei **Schiffstyp** den Namen und wähle ihn aus der Liste. Die Liste enthält nur Schiffe mit Laderaum. Einen Namen kannst du unter **Eigener Name (optional)** vergeben. Das Schiff gehört zu deiner gemeinsamen Flotte: Online steht es mit demselben Namen auch im Reiter **Komponenten** des Schiffskauf-Planers, und Schiffe von dort (mit Laderaum) erscheinen hier.
4. Willst du Fracht außerhalb des Frachtgitters erfassen, setz den Haken bei **Überladen erlauben (Fracht außerhalb des Frachtgitters)**. Das Feld **Überladen bis (% über Laderaum)** steht auf 33. Klick dann **Hinzufügen**.
5. Das neue Schiff ist ausgewählt. Klick in der Mitte auf **+ Fracht einbuchen**.
6. Wähle die **Ware** aus der Liste, die **Containergröße** und die **Anzahl**. Die Knöpfe **+1**, **+5**, **+10** und **+50** neben der Anzahl zählen sie per Klick hoch; die Anzahl startet bei 0. Hältst du **Alt** gedrückt, ziehen die Knöpfe ab (−1, −5, −10, −50; ab 1.96.0). Den **Einkaufspreis je SCU** kannst du eintragen, dann schätzt das Logbuch deinen Gewinn. Klick **Einbuchen**.
7. Die Fracht erscheint als Posten (z. B. „32 SCU × 4“) mit Lagerwert und bestem Verkaufsort. Der Füllbalken des Schiffs zeigt, wie voll es ist.
8. Zum Verschieben zieh den Posten auf einen Ort rechts unter **Orte** oder auf ein anderes Schiff. Oder klick den Posten an und wähle das Ziel bei **Nach**.
9. Gib im Fenster die Menge an, als **Container** oder in **SCU**, und klick **Verschieben**. Verkaufte Ware entfernst du mit **Ausbuchen**.
10. Hat dein Schiff andere Containergrößen, nimm im selben Fenster **Umpacken …**, wähle die **Neue Containergröße** und klick **Umpacken**.
11. Klappe unten das **Journal** auf. Dort steht jede Buchung mit Uhrzeit.
12. Unten in der Mitte steht das Feld **Notizen**. Es gehört zum gewählten Ort oder Schiff, zum Beispiel „hier kaufen: 2 × Kühler“. Ist nichts gewählt, schreibst du **Allgemeine Notizen**. Der Text wird beim Tippen gespeichert; Orte und Schiffe mit Notiz tragen in den Listen das Zeichen „📝 Notiz“, und der Filter **nur mit Fracht oder Notiz** zeigt sie mit an. Die Notizen stehen auch in den Exporten und in der Speicherdatei.
13. Im [SC Cockpit](https://jaegerfeld.github.io/sc-cockpit/) läuft dasselbe Logbuch im Bereich **Fracht**. Dort zeigt es zusätzlich die **Merker** am Ort, zum Beispiel Kaufmerker aus dem Komponenten-Planer. Ist das Logbuch in zwei Tabs offen, übernimmt jeder den Stand des anderen, sobald der speichert.

### Käufe und Verkäufe aus dem Spiel übernehmen

Kurz und mit Schema: [Guide „Telemetrie & Fracht-Logbuch“](https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html).

1. Lade im Reiter **Sitzungen** einmal den Log-Ordner von Star Citizen.
2. Im **Fracht-Logbuch** steht oben eine Zeile mit **Abgleich einschalten**. Klick darauf. Ab jetzt zählen deine Käufe und Verkäufe, ältere bleiben außen vor.
3. Nach dem Handeln lies im Reiter **Sitzungen** den Log-Ordner neu ein (**⟳ Neu einlesen**).
4. Im Logbuch erscheint **📒 Aus dem Log erkannt** mit jedem Kauf und Verkauf: Ware, Menge, Ort, Kisten und Preis. Klick **Alle übernehmen** oder **Übernehmen** je Zeile. Was nicht passt, nimmst du mit **Verwerfen** heraus.
5. Fehlt eine Angabe, steht in der Zeile „⚠ Bitte wählen“, und daneben ist das Feld dafür: Ware, Ort, Kisten („3 × 8, 1 × 4“, nur mit „Kistengrößen abfragen“) oder, wenn direkt am Schiff gehandelt, ob die Ware auf ein Schiff ging oder aus einem kam. Das Log nennt die Ware nur als Kennnummer. Passt der Preis an diesem Ort zu genau einer Ware, steht dort „💡 Ware nach dem Preis erkannt“ und sie ist vorgewählt: Prüf sie und übernimm die Zeile einzeln. Jede Übernahme merkt sich die Ware zu ihrer Kennnummer, beim nächsten Mal erkennt das Logbuch sie selbst. **gemerkte Waren-Kennnummern kopieren** liefert die Einträge für die Tabelle `waren_kennnummern.json`, die jeder Bau mitbringt.
6. Gekaufte Ware liegt danach am Ort, also im Inventar der Station. Lädst du sie ins Schiff, verschiebst du sie wie gewohnt per Ziehen oder Klick.
7. Mit **automatisch übernehmen** bucht das Logbuch alles ohne offene Frage sofort beim Einlesen. Rückgängig geht mit Strg+Z oder dem Knopf oben.
8. **Kistengrößen** (ab 1.55.0): Nennt das Log die Kisten eines Kaufs nicht, verteilt das Logbuch die Menge auf die größten Kisten, die der Ort aufnimmt, und schreibt „Kisten geschätzt“ dazu. Meist zählt nur die Menge in SCU. Brauchst du die echten Größen, schalte **Kistengrößen abfragen** ein. Dann fragt das Logbuch nach, und die Zeile wartet auf deine Angabe.

### Tipps

- **Ware im Logbuch suchen** zeigt, wo eine Ware überall liegt. Ein Klick auf einen Treffer öffnet den Ort.
- **Inventar** (Umschalter über dem Logbuch, bis 1.47.0 „Gegenstände“) ist das Buch für alles, was keine Container-Fracht ist: Waffen, Rüstung, Essen und Medizin, Werkzeuge, Schiffskomponenten, Paints, Ressourcen mit Qualität, Medaillen und Scrips. Wähl wie bei der Fracht links ein Schiff oder rechts einen Ort und trag in der Mitte Gegenstand und Stückzahl ein. Beim Tippen schlägt der **Katalog aus dem Spiel** passende Gegenstände vor (rund 7.800, je Patch aus den Spieldaten gelesen), mit Gruppe, Größe und Güteklasse. Unter Schiffskomponenten und Waffen stehen in der Liste Art, Größe, Klasse und Güte (ab 1.93.0), etwa „Kraftwerk · S2 · Military · Güte B“. Leerzeichen und Bindestriche spielen keine Rolle. Bei Ressourcen wählst du das **Qualitätsband** (0–399 … 999–1000), sonst ist die Qualität frei. Jeder andere Name geht auch, etwa für Medaillen, die nicht im Katalog stehen. Ältere Einträge ordnet die Seite dem Katalog zu, wo der Name eindeutig passt. Die Gesamtliste und jeder Ort zeigen den **Lagerwert** (ab 1.53.0): eigener Kaufpreis aus dem Log, sonst günstigster Shop-Preis, bei Ressourcen bester Verkaufspreis je SCU. Einträge ohne Preis stehen eigens daneben. Paints und andere Echtgeld-Gegenstände ohne Spielpreis stehen als „Echtgeld, ohne Spielwert“ daneben und zählen nicht zur Summe. Über der Liste filterst du nach **Art** (ab 1.83.0), mit denselben Arten wie in der Auswahl, was aus dem Log übernommen wird. Wählst du eine Art, erscheinen darunter ihre **Unterarten**, zum Beispiel Kühler oder Schild. Du kannst mehrere zugleich wählen; gezeigt wird dann alles, was zu einer davon gehört. Dazu gibt es „Wikelo“ und „Ohne Katalog“; **Alle** hebt die Auswahl auf. Die Suche findet einen Gegenstand an allen Orten, **Gruppieren nach** ordnet die Liste nach Gegenstand oder Ort. Ein Klick auf einen Ort öffnet ihn in der Frachtansicht. **Sortieren** (ab 1.64.0): Klick auf die Spaltenköpfe Gegenstand bzw. Ort, Qualität oder Stück, ein zweiter Klick dreht die Reihenfolge um; die Seite merkt sich die Wahl. **Qualität ab …** zeigt nur Einträge ab einem Qualitätsband, etwa um zu sehen, was für einen Bauplan reicht. Auch die Ansicht eines einzelnen Orts oder Schiffs hat Suche, Art- und Qualitätsfilter; Suche und Filter gelten in beiden Ansichten gemeinsam.
- **Gecraftete Schiffsteile** (ab 1.82.0): Ein gecraftetes Teil hat andere Werte als ein gekauftes. Klick in der Zeile auf **🛠 Gecraftet** und tipp die grünen Zahlen ab, die das Spiel unten am Teil zeigt, zum Beispiel Integrität 159,80 und Max. Schildstärke 2259,56. Was dort nicht steht, lass leer. Darunter steht sofort, welche Materialqualität das ergibt. Liegt das Teil in einem Stapel, wird die eingetragene Stückzahl als eigener Eintrag abgetrennt. Unter **Lieber die Qualität je Materialplatz eintragen** geht es auch direkt. Heben zwei Plätze dieselben Werte, zeigt das Spiel nur ihre gemeinsame Wirkung; die Seite nimmt dann für beide dieselbe Qualität an, die Werte des Teils stimmen trotzdem. Holst du ein solches Stück aus dem Lager, bleibt es als **eingebaut oder dabei** stehen und zählt nicht mehr zum Lagerwert; verkaufte oder verlorene Stücke entfernst du von Hand. **Eingesetzt in** zeigt das Schiff, dem du es im Komponenten-Planer zugewiesen hast. Im Spiel nachgeprüft sind bisher Integrität und Schildstärke an einem Schild; die Anzeige der übrigen Werte haben wir aus den Spieldaten abgeleitet.
- **Große Teile ins Inventar bringen:** Passt ein Teil in keinen Rucksack, aber in einen 8-SCU-Container, leg es hinein und zieh es von dort **einzeln** ins Stationslager. Das erkennt der Log-Abgleich; „Alles übernehmen“ im Spiel erkennt er nicht. Nur was auch dafür zu groß ist (z. B. VariPuck S3, manche Schiffskomponenten ab S2), trägst du mit **Gegenstand**, **Stück** und Ort von Hand ein. Das Einlagern über den Frachtaufzug allein nennt den Gegenstand nicht im Log.
- **Inventar aus dem Game.log** (ab 1.49.0): Hast du den Abgleich eingeschaltet (derselbe Schalter wie für die Fracht), zeigt das Inventar oben, was der Reiter „Sitzungen“ im Log erkannt hat: 🛒 **Käufe** im Laden (mit Preis, an den Ort der Sitzung), ⬇ **Einlagern** und ⬆ **Auslagern** am Lagerterminal sowie ⬆ **Auslagern über den Frachtaufzug**. Das Spiel nennt das Stationslager nur als Nummer. Die Seite ordnet sie dem Ort deiner Sitzung zu (ab 1.52.0 ohne Nachfrage, jeder Ort hat genau eine Nummer). Nur wenn der Ort unbekannt ist, wählst du die Station und klickst „Merken“. Steht ein ausgelagerter Gegenstand nicht im Inventar, fragt die Seite nach, ob er schon vorher dort lag. Mit „Übernehmen“, „Alle übernehmen“ oder „automatisch übernehmen“ landet die Bewegung im Inventar, „Verwerfen“ blendet sie aus. Ganze Stapel zählen mit ihrer Menge, wenn du einen Gegenstand allein bewegst. Bewegst du mehrere auf einmal, zählt jeder einmal. Bei einem **Kauf** fragt das Inventar, wohin er ging: **Ins Lager** oder **Getragen** (Rucksack, Brust- oder Beinpanzerung). Das wählst du am Kiosk, das Log nennt es nicht. Getragenes zählt erst, wenn du es einlagerst. Beim **Auslagern über den Frachtaufzug** nennt das Spiel nur die Zahl der Stapel. Hebst du die Gegenstände danach aus dem Aufzug auf, erkennt die Seite sie mit Namen und Stückzahl. Sonst wählst du für jeden Stapel aus dem Bestand dieses Lagers, was es war und wie viele Stück, oder „steht nicht im Inventar“. **SCU-Boxen:** Was du in eine Box legst, merkt sich die Seite. Öffnest du die Box an einem Lagerterminal, bietet sie ihren Inhalt für dieses Lager an. Holst du sie per Frachtaufzug heraus, wählst du sie bei den Stapeln aus. Gezählt werden die Bewegungen der letzten 24 Stunden vor dem Einschalten bzw. dem Update. **Nicht erkannt** wird das **Einlagern über den Frachtaufzug**: Dafür schreibt das Spiel nur eine Anzahl ohne Gegenstände ins Log.
- **Was überwacht wird** (ab 1.61.0): Unter „Aus dem Log erkannt“ steht, was überwacht wird und wie viele Ereignisse ausgeblendet sind. Mit **Auswahl ändern** legst du fest, welche Gegenstände aus dem Log ins Inventar kommen: **Alles**, **Nur Wichtiges** (ohne Essen & Trinken, Medizin, Magazine, Granaten, Hacking-Chips und Sicherungen („Fuse“); Vorgabe, wie der frühere Schalter „nur Wichtiges“) oder eine **eigene Auswahl** nach 19 Arten. Bei jeder Art klappen die Unterarten auf, z. B. Waffenzubehör an, aber Magazine aus. **Wikelo-Gegenstände immer überwachen** nimmt alles dazu, was in einem Wikelo-Rezept vorkommt, auch wenn seine Art aus ist (z. B. nur Schiffskomponenten und Wikelo). Nicht Überwachtes bietet das Feld nicht an und übernimmt es nicht automatisch; es bleibt aber gespeichert und erscheint wieder, wenn du die Art später einschaltest. Zugangskarten, Comp-Boards, Datenträger und Scrips (ab 1.66.0 im Katalog) sind eigene Unterarten von „Sonstiges“; „Nur Wichtiges“ behält sie. Gegenstände, die der Katalog nicht kennt, gelten als überwacht, damit nichts verschwindet. Bei einem Kauf mit überwachten und nicht überwachten Gegenständen kommt nur der überwachte Teil ins Inventar, der Rest steht grau als „nicht überwacht“ dabei. **Auslagern** wird immer angeboten, solange der Gegenstand dort im Inventar steht, damit der Bestand stimmt. Von Hand eintragen kannst du alles. Bauplan- und Wikelo-Planer sehen nur, was im Inventar steht. Jede Änderung lässt sich rückgängig machen.
- Warnungen (Laderaum voll, Container zu groß, illegal, verdirbt) sperren nie. Sie weisen dich nur darauf hin.
- Der **Name der Ware** (gepunktet unterstrichen) und **alle Verkaufsorte ↗** springen zu **Alle Waren**: Suche auf diese Ware, ihre Zeile aufgeklappt mit allen Kauf- und Verkaufsorten. Waren ohne Handelspreise (z. B. Rohstoffe, die kein Terminal handelt) haben keinen Link.
- Sichere dein Logbuch mit **Export JSON** und lies es mit **JSON einlesen** wieder ein. **Export XLSX** erzeugt eine Excel-Datei.
- In Chrome und Edge legt **Speicherort …** das Logbuch zusätzlich in eine Datei, z. B. auf einem USB-Stick.
- **Nullpunkt im Inventar:** Im Feld „Aus dem Log erkannt“ setzt **⏱ Nullpunkt setzen …** einen Zeitpunkt (Vorgabe jetzt); ältere Log-Ereignisse werden nicht mehr angeboten, ohne dass du sie einzeln verwirfst. **Nullpunkt zurücknehmen** holt sie zurück. Beim Einschalten überspringt **Ab jetzt einschalten** die letzten 24 Stunden gleich.
- **Ein Schiff oder einen Ort leeren** (ab 1.95.0): Am gewählten Schiff bucht **🗑 Laderaum leeren …**, am gewählten Ort **🗑 Lager leeren …** alle Fracht dort aus; ein Dialog fragt vorher nach. Der Papierkorb **🗑** rechts an einer Ware bucht nur diese Sorte aus, ohne Rückfrage. Rückgängig geht, solange die Seite offen bleibt. Gedacht zum Aufräumen, wenn das Log einen Verkauf oder Schiffswechsel nicht erkannt hat.
- **🗑 Fracht: alles löschen …** bzw. **🗑 Inventar: alles löschen …** (je nach Modus) leert die ganze Fracht oder das ganze Inventar. Ein Dialog fragt vorher nach. Rückgängig geht, solange die Seite offen bleibt; sichere vorher mit **Export JSON**.
- **☆ Als Favorit merken** stellt einen Ort direkt nach der Homebase in alle Ortslisten.
- **🚀 Schiffe hier** am gewählten Ort: Mit **Schiff hier abstellen** merkst du dir, wo ein Schiff steht (jedes Schiff der Flotte); bei Frachtschiffen geht das auch in ihrer Ansicht unter **Steht an**.
- **🏠 Als Homebase merken** am gewählten Ort stellt diesen Ort in allen Ortslisten und Zielauswahlen an den Anfang. **Homebase aufheben** nimmt das zurück.
- **Aufs Handy …** zeigt einen QR-Code. Das Handy übernimmt damit Schiffe, Fracht und Gegenstände als sein Logbuch.

## Tutorial: Ruf abgleichen

Ziel: Du siehst je Organisation, wie weit du vom nächsten Rang entfernt bist.

1. Öffne den Reiter **Ruf** und klick **Log-Ordner laden …**. Wähle den Ordner `…\Roberts Space Industries\StarCitizen\LIVE` (oder `PTU`).
2. Mach im Spiel einen Screenshot (Taste **Druck**) der mobiGlas-Seite „Ruf“, je Organisation einen. Am besten vor dunklem Hintergrund, denn das mobiGlas ist durchscheinend.
3. Klick **Screenshots abgleichen …**. Wähle die Bilder mit **Screenshots wählen …** oder den ganzen Ordner mit **Ordner wählen …** (`StarCitizen\LIVE\screenshots`). Du kannst die Bilder auch ins Fenster ziehen.
4. Beim ersten Mal lädt die Seite die Texterkennung (einige MB). Danach erkennt sie je Bild Organisation, Rang und Balken.
5. Prüf die Liste. Je Zeile kannst du den Haken entfernen oder die Organisation ändern. Je Organisation zählt das neueste Bild.
6. Klick den Knopf unten, z. B. **5 Abgleiche übernehmen**. Die Organisationen erscheinen jetzt als Karten mit Rang und Balken.
7. Für eine einzelne Organisation klick auf die obere Hälfte ihrer Karte oder auf ▾. Organisationen ohne Abgleich stehen unter „Ohne Abgleich“ als Namen; ein Klick klappt die Karte auf. Dann klick **Stand aus dem mobiGlas abgleichen …**.
8. Lass dort per **Screenshot auswerten …** die Felder ausfüllen, oder trag sie selbst ein: **Rang (hervorgehobene Kachel)** ist dein aktueller Rang, **Balken dieser Kachel in %** der Weg zum nächsten Rang. Prüf **Zeitpunkt des Blicks** und klick **Übernehmen**.
9. Ab dem Abgleich zählt der Reiter jede Mission, die du danach abschließt, aus den Logs dazu. Lade dafür nach dem Spielen den Log-Ordner neu.
10. Aufgeklappt zeigt die Karte unter **Schnellster Weg zu …** die bis zu drei freigeschalteten Aufträge mit dem meisten Ruf je Auftrag und wie viele Abschlüsse ungefähr bis zum nächsten Rang nötig sind („≈ 5×“). Gerechnet wird mit dem niedrigsten Wert und dem Faktor der Karte; Aufträge, die du schon geflogen hast, tragen „schon n× geflogen“. Wie lange ein Auftrag dauert, weiß das Werkzeug nicht. Darunter zeigt **Missionen nach Rufstufe**, welche Missionen freigeschaltet sind und was als Nächstes kommt.

### Tipps

- Gleiche eine Organisation später ein zweites Mal ab. Dann lernt der Reiter, wie viel Ruf eine Mission dort wirklich bringt (Faktor), und die Schätzung wird genauer.
- Geteilte Missionen zählen als Spanne (halber bis voller Betrag). Fehlgeschlagene und abgebrochene Missionen zählen 0.
- Manche Organisationen haben im mobiGlas zwei Rangleitern untereinander, zum Beispiel Covalex „Hauling“ oben und „Standing“ darunter (Ruf-Seite nach unten scrollen). Ruf auf der zweiten Leiter zählt nicht im oberen Balken. Die Karte zeigt die zweite Leiter als eigenen Abschnitt mit eigenem Balken; gleiche sie mit **⇄ „Standing“ abgleichen …** ab, am besten mit einem Screenshot des unteren Abschnitts. „Screenshots abgleichen …“ erkennt die Leiter an der Überschrift über den Kacheln, auch wenn das Spiel mit deutscher Übersetzung läuft („ANSEHEN“). Foxwell Enforcement zeigt unter „Standing“ die Leiter „Security“, auf die laut Spieldaten kein Auftrag einzahlt: Die Karte zeigt sie immer, ihren Stand bringt nur ein Abgleich. In **Missionen nach Rufstufe** steht der Leitername an der Gruppe, zum Beispiel „Leiter Hauling“ bei Ling. Namen aus dem Spiel (Ränge, Leitern, Organisationen, Gegenstände) stehen immer im englischen Original.
- „⚠ kostet Ruf bei …“ heißt: Der Auftrag kostet beim Abschluss Ruf bei der genannten Organisation (laut Spieldaten).
- Mit dem Stern (☆) heftest du eine Organisation oben unter **Favoriten** an.
- **Karten | Liste** und **Ordnen:** „nächster Aufstieg zuerst“ zeigen dir schnell, wo der nächste Rang am nächsten ist.
- Ein falscher Abgleich? **Letzten Abgleich entfernen** in der aufgeklappten Karte.
- **Aufs Handy …** schickt Rang und Balken per QR-Code aufs Handy. Dort kannst du den Stand nur ansehen.

## Fragen

### Wo war ich vor dem Absturz?

1. Öffne den Reiter **Sitzungen** und klick **Log-Ordner laden …**.
2. Wähle den Ordner `…\StarCitizen\LIVE` (oder `PTU`). Chrome fragt „Dateien hochladen?“; die Dateien bleiben trotzdem auf deinem Rechner.
3. Oben steht die Karte **Zuletzt**, nach einem Absturz zusätzlich **Letzter Absturz**. Dort siehst du den Shard – mit dem Namen, den das Spiel beim Beitritt zeigt, falls er bekannt ist, darunter die ID –, Region, Server, **Letzter Ort** und **Letztes Schiff**.
4. Ist der letzte Ort ein unterstrichener Name, öffnet ein Klick diesen Ort im Fracht-Logbuch. **kopieren** kopiert die Shard-ID.

### Wie sehe ich selbst in das Game.log?

1. Öffne den Reiter **Game.log**. Hast du den Log-Ordner schon im Reiter **Sitzungen** geladen, steht das neueste Log gleich da; sonst klick auf **Log-Ordner laden …**.
2. Unter **Datei** wählst du das aktuelle Log oder eine Sicherung aus `logbackups`.
3. Grenz ein: **Suchen** (ein Wort oder eine Wortfolge, Groß und klein egal), **Stufe** (nur Fehler) und **Kategorie** (der Name in spitzen Klammern, mit Anzahl der Zeilen). Daneben steht, wie viele Zeilen passen.
4. Klick auf eine Zeile: Darunter steht sie in voller Länge. **Im Zusammenhang zeigen** hebt die Filter auf und zeigt die Zeilen davor und danach. **Zeile kopieren** legt sie in die Zwischenablage.
5. **Live mitlesen** holt neue Zeilen alle 3 Sekunden, während du spielst. Das geht nur beim aktuellen Log und nur mit gemerktem Ordner (**Ordner merken …** im Reiter Sitzungen, Chrome und Edge).

Die Uhrzeiten sind deine Ortszeit, im Log selbst steht Weltzeit (UTC). Das Log enthält deinen Spielernamen und Server-Adressen; denk daran, wenn du Zeilen weitergibst.

### Was verbirgt der Streamer-Modus?

Klick in **Sitzungen** oder **Game.log** auf **🎥 Streamer-Modus**; der Schalter gilt für beide Reiter. Er ersetzt Server-Adresse, Shard, Spielernamen, PC- und Windows-Namen sowie Kennungen durch „verborgen“ oder Platzhalter wie ‹Name›. Beim Kopieren einer Zeile aus dem Game.log gilt das auch.

- **Sichtbar bleiben** Region, letzter Ort, Schiff und Kontostand.
- **Namen anderer Spieler** erkennt der Modus nur dort, wo das Log sie als Spielernamen kennzeichnet. Sieh kurz nach, bevor du das Game.log auf Sendung zeigst.
- **Die Dateien bleiben unverändert.** Wer dein `Game.log` bekommt, sieht alles.
- Die Wahl gilt je Browser. Online teilen sich Handels-Planer und Cockpit den Schalter.

### Warum muss ich den Log-Ordner jedes Mal neu laden?

Liegt Star Citizen unter `C:\Programme` (Standard), erlaubt Chrome keinen dauerhaften Zugriff. Liegt es woanders, verknüpft **Ordner merken …** den Ordner dauerhaft (nur Chrome und Edge). Am besten wählst du dabei den Ordner `StarCitizen` (darin `LIVE` und `SC-Cockpit`): Dann findet der Reiter auch die Kontostand-Datei des Rekorders von selbst und liest Logs und Kontostand alle 15 bis 30 Sekunden neu, ohne **Neu einlesen**. Der Reiter liest die neuesten 25 Log-Dateien.

### Wie viel hat mir eine Sitzung wirklich gebracht?

1. Richte einmal die Kontostand-Aufzeichnung ein: Klick im Reiter **Sitzungen** auf **⬇ Kontostand-Rekorder (Windows)**, entpack den Ordner und starte darin einmal `Telemetrie_einrichten.bat`. Danach den RSI Launcher über das Symbol im Infobereich beenden und neu starten. Ab Star Citizen 5.0 im Spiel unter **Options → Comms, FOIP, VR & Head Tracking** **Game Telemetry** auf **Yes** stellen und die **Game Telemetry Passphrase** kopieren; der Rekorder fragt beim ersten Start danach. Python 3.10 oder neuer muss installiert sein. Alles Schritt für Schritt, mit Einstellungen und Fehlerhilfe, steht in [TELEMETRIE.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRIE.md), auch im Paket.
2. Starte vor dem Spielen `Kontostand_aufzeichnen.bat` aus dem Ordner und lass das Fenster offen.
3. Klick im Reiter **Sitzungen** auf **💰 Kontostand-Datei laden …** und wähle `kontostand.jsonl`. Wo sie liegt, zeigt das Fenster der Aufzeichnung beim Start, meist neben dem LIVE-Ordner unter `…\StarCitizen\SC-Cockpit\`. Einen anderen Ort legst du mit `Kontostand_Speicherort_waehlen.bat` aus dem Ordner fest. Chrome und Edge merken sich die Datei. **Spiel umgezogen?** Der Rekorder übernimmt den bisherigen Verlauf beim nächsten Start in die neue Datei und zeigt sie im Fenster; im Reiter wählst du sie mit **Andere Kontostand-Datei …** und den Log-Ordner mit **Anderen Ordner merken …** neu.
4. Die Karte **Zuletzt** zeigt dann zum Beispiel „Konto 10.302.000 → 10.350.221 aUEC (+48.221)“. Aufgeklappt stehen die größeren Änderungen mit Uhrzeit und Schiff. In der Tabelle steht der Betrag je Sitzung in der Spalte **Konto**.

Gezählt wird alles, was das Konto bewegt hat, also auch Auftragsprämien, Tanken, Reparatur und Käufe.

### Was hat eine Fahrt gebracht, und wofür ging das Geld?

1. Lade im Reiter **Sitzungen** die Kontostand-Datei und den Log-Ordner (siehe oben).
2. Klick vor der Fahrt im Feld **⏱ Messung** auf **Messung ab jetzt**. Willst du ab einer früheren Kontoänderung messen, klapp bei **Zuletzt** die Änderungen auf und klick dort **ab hier messen**.
3. Nach der Fahrt lade den Log-Ordner neu und klick auf **Messung beenden**. Im SC Cockpit geht Starten und Beenden auch in der Übersicht, in der Kachel „Kontobewegungen“; es ist dieselbe Messung.
4. Die Messung zeigt jede Kontoänderung mit neuem Stand und am Ende das **Delta**. Käufe und Verkäufe am Warenterminal sind beschriftet, zum Beispiel „🛒 Kauf 24 SCU Taranite · Samson & Son's Salvage Center“. Was ohne Beschriftung bleibt, war kein Warenhandel, zum Beispiel Versicherung, Tanken oder eine Prämie.

### Warum sind die Preise anders als im Spiel?

Die Preise sind von der Community gemeldet und teils Tage alt. Die Spalte **Stand** zeigt, wann. Prüf den Preis vor dem Kauf an der Konsole.

### Wo finde ich die Missionstexte im Ruf-Reiter?

Schalte **Missionstexte anzeigen** ein und klick in der Übersicht „Missionen nach Rufstufe“ auf einen Titel. Ab 1.77.0 ist das englische Original eingebaut, du brauchst dafür keine Datei. Für deutsche Texte wähl einmal über **Sprachdatei wählen …** die `global.ini` deiner Übersetzung (`LIVE\data\Localization\german_(germany)\global.ini`). Fehlt dort ein Text, erscheint das Original. Angaben, die das Spiel erst beim Auftrag einsetzt, stehen in eckigen Klammern, zum Beispiel `[Location]`.

### Wie bringe ich mein Logbuch auf einen anderen Rechner?

Mit **Export JSON** und **JSON einlesen**, mit **Speicherort …** (Chrome und Edge) über eine gemeinsame Datei oder mit **Aufs Handy …** aufs Handy.
