# Stream-Deck-Taste FUND einrichten

Mit der Taste **FUND** markierst du auf Nyx I einen Rohstoff-Fund mit einem Tastendruck. Die Taste sendet zuerst die Fund-Taste des Rekorders (Strg+Alt+Umschalt+F) und gibt dann im Chat `/showlocation` ein. Der Rekorder speichert die Position als **Fund**, die Rohstoffkarte zeigt sie an.

## Voraussetzungen

- Kontostand-Rekorder **ab 3.1.1** mit eingeschalteten Positionen, Einstellung **Fund-Taste** (`Positionen_erfassen.bat`, Antwort `t`).
- Stream-Deck-Software in aktueller Fassung (die Profile haben das Profilformat 3.0 der heutigen Software; ältere Fassungen lesen es womöglich nicht, dann Weg 2).
- Star Citizen **nicht** als Administrator starten, sonst sieht der Rekorder die Taste nicht.

## Weg 1: Profil importieren (am schnellsten)

1. Lade die Datei für dein Gerät herunter (Klick auf den Link; die Datei landet in deinem Download-Ordner). Hast du das Rekorder-Zip, liegen dieselben Dateien dort im Ordner `StreamDeck`:

| Gerät | Herunterladen |
|---|---|
| Stream Deck MK.2 (15 Tasten) | [SC_FUND_Stream_Deck_MK2.streamDeckProfile](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/streamdeck/SC_FUND_Stream_Deck_MK2.streamDeckProfile) |
| Stream Deck XL (32 Tasten) | [SC_FUND_Stream_Deck_XL.streamDeckProfile](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/streamdeck/SC_FUND_Stream_Deck_XL.streamDeckProfile) |
| Stream Deck + (8 Tasten, 4 Drehregler) | [SC_FUND_Stream_Deck_Plus.streamDeckProfile](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/streamdeck/SC_FUND_Stream_Deck_Plus.streamDeckProfile) |
| Stream Deck + XL | [SC_FUND_Stream_Deck_Plus_XL.streamDeckProfile](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/streamdeck/SC_FUND_Stream_Deck_Plus_XL.streamDeckProfile) |
| Stream Deck Mini | [SC_FUND_Stream_Deck_Mini.streamDeckProfile](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/streamdeck/SC_FUND_Stream_Deck_Mini.streamDeckProfile) |
| Stream Deck Neo | [SC_FUND_Stream_Deck_Neo.streamDeckProfile](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/streamdeck/SC_FUND_Stream_Deck_Neo.streamDeckProfile) |
| Stream Deck Mobile | [SC_FUND_Stream_Deck_Mobile.streamDeckProfile](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/streamdeck/SC_FUND_Stream_Deck_Mobile.streamDeckProfile) |
| Virtuelles Stream Deck | [SC_FUND_Stream_Deck_Virtual.streamDeckProfile](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/streamdeck/SC_FUND_Stream_Deck_Virtual.streamDeckProfile) |

2. Doppelklick auf die Datei. Die Stream-Deck-Software fragt, ob sie das Profil **„SC Nyx I – FUND“** importieren soll → **Importieren**.
3. Das Profil hat eine Seite mit der Taste FUND oben links. Willst du die Taste lieber in deinem eigenen Profil haben: Profil „SC Nyx I – FUND“ öffnen, Taste mit **Strg+C** kopieren, in dein Profil wechseln, freies Feld anklicken, **Strg+V**. Danach kannst du das Profil „SC Nyx I – FUND“ wieder löschen.

## Weg 2: Taste von Hand anlegen (jedes Gerät)

1. In der Stream-Deck-Software die Aktion **Multi-Aktion** (Gruppe „Multi-Aktion“) auf ein freies Feld ziehen.
2. In die Multi-Aktion nacheinander einfügen (Hotkey und Text stehen in der Gruppe „System“, Verzögerung bietet die Multi-Aktion selbst an):

| Nr. | Aktion | Einstellung |
|---|---|---|
| 1 | **Hotkey** | Strg+Alt+Umschalt+F |
| 2 | **Verzögerung** | 200 ms |
| 3 | **Hotkey** | Enter (Haupttastatur) |
| 4 | **Verzögerung** | 1000 ms |
| 5 | **Text** | `/showlocation`, ohne Enter danach |
| 6 | **Verzögerung** | 300 ms |
| 7 | **Hotkey** | Enter (Haupttastatur) |

3. Als Symbol [FUND_Taste.png](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/streamdeck/FUND_Taste.png) wählen (herunterladen, dann Klick auf das Bild der Taste → **Vom Datenträger auswählen**).

## Ausprobieren

1. Rekorder starten. Im Fenster steht: `Fund-Taste: Strg+Alt+Umschalt+F, dann /showlocation …`
2. Im Spiel auf Nyx I **FUND** drücken. Der Chat öffnet sich, `/showlocation` wird gesendet.
3. Im Rekorder-Fenster erscheint: `⌖ Fund Nyx I <Breite>° / <Länge>° <Höhe> m`.
4. Die Rohstoffkarte Nyx I zeigt den Fund, sobald dort die Datei `positionen_nyx1.json` verbunden ist (liegt neben `kontostand.jsonl`).

## Wenn etwas nicht klappt

- **Kreismenü statt Chat:** Das Spiel bekommt Alt+F zu sehen. Das passiert, wenn der Rekorder nicht läuft, älter als 3.1.1 ist oder die Positionen nicht auf `t` (Fund-Taste) stehen; nur dann hält der Rekorder das F zurück. Rekorder mit `Aktualisieren.bat` auf den neuesten Stand bringen, `Positionen_erfassen.bat` starten, `t` antworten, Rekorder starten.
- **Im Rekorder steht „Wegpunkt“ statt „Fund“:** Der Rekorder hat die Kombination nicht gesehen oder zu früh. Prüfen: In `rekorder.json` steht unter `fund_taste` eine andere Kombination; Star Citizen läuft als Administrator; zwischen Kombination und `/showlocation` lagen mehr als 10 Sekunden.
- **Chat öffnet sich nicht:** Die Verzögerungen etwas verlängern (z. B. Schritt 4 auf 1500 ms).
- **Import geht nicht:** Stream-Deck-Software aktualisieren oder Weg 2 nehmen.

**Rekorder schon installiert?** `Aktualisieren.bat` holt nur die Programmdateien, nicht diesen Ordner. Hol dir den Ordner `StreamDeck` dann aus dem aktuellen Paket: [SC_Kontostand_Rekorder.zip](https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Kontostand_Rekorder.zip).

Die Taste enthält nur Bordmittel der Stream-Deck-Software (kein Plugin) und keine Daten von dir.
