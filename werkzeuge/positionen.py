# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       24.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Positionen aus /showlocation für die Rohstoffkarte Nyx I (Rekorder ab 3.1.0).
#   Der Spielbefehl /showlocation legt die Systemkoordinaten in die
#   Zwischenablage („Coordinates: x:… y:… z:…“, Meter). Dieses Modul liest die
#   Zwischenablage nur, wenn Windows meldet, dass sich ihr Inhalt geändert hat,
#   und behält nur Text, der genau so aussieht; alles andere wird verworfen und
#   nirgends gespeichert. Es rechnet auf Breite/Länge/Höhe über Nyx I um und
#   schreibt positionen_nyx1.json neben kontostand.jsonl. Die Rohstoffkarte
#   (sc-guides, auch im SC Cockpit) liest die Datei und zeigt die Positionen.
#
#   Fund oder Weg: Auch andere Werkzeuge nutzen /showlocation. Eine Position
#   zählt als „fund“, wenn höchstens FUND_FENSTER Sekunden vorher die
#   Fund-Taste kam (Vorgabe Strg+Alt+Umschalt+F, z. B. als erster Schritt einer
#   Stream-Deck-Taste vor /showlocation); alle anderen als „weg“. Die Karte zeigt
#   Wegpunkte nur auf Wunsch. Einstellung „alle“: jede Position ist ein Fund.
#
#   Umrechnung (Messreihe 24.12.2026, Konzept_Fundmeldungen §11): Mitte von
#   Nyx I in Systemkoordinaten, Radius 1 000 km, z = Drehachse; Länge aus der
#   Drehung (0,040318 °/s, Spieldaten RotationSpeed 2,48 h) und der Phase zu
#   einem festen Zeitpunkt. Über einen Serverwechsel stabil (0,006°); ob über
#   Tage und Patches, ist offen – bei Abweichung NYX1_PHASE neu messen.
#
#   Datenschutz: geschrieben werden nur Zeit, Breite, Länge, Höhe und die Art
#   (fund/weg). Keine Zwischenablage-Inhalte, kein Spielername. Nichts wird
#   versendet. Eingeschaltet nur nach ausdrücklicher Zustimmung (Rekorder).
#
#   Nur Windows und nur Standardbibliothek (ctypes).
# =============================================================================
"""Capture /showlocation positions from the clipboard and convert them to latitude/longitude on Nyx I."""
from __future__ import annotations

import json
import math
import os
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

FILE_NAME = "positionen_nyx1.json"
#: Only clipboard text of this shape counts; the numbers are system coordinates in metres.
SHOWLOC = re.compile(r"(?i)\bcoordinates\s*:\s*x\s*:\s*(-?\d+(?:\.\d+)?)\s+y\s*:\s*(-?\d+(?:\.\d+)?)\s+z\s*:\s*(-?\d+(?:\.\d+)?)")
NYX1_MITTE = (6469339219.878634, -3794425468.8803163, 0.0)
NYX1_RADIUS = 1_000_000.0
NYX1_DREHUNG = 0.040318246218  # degrees per second
NYX1_PHASE = 132.9169  # degrees at NYX1_EPOCHE
NYX1_EPOCHE = datetime(2026, 12, 24, 10, 40, tzinfo=timezone.utc).timestamp()
#: Heights that still count as "at Nyx I" (m): below sea level in caves up to high orbit.
HOEHE = (-20_000, 200_000)
#: Seconds after the find key in which a /showlocation counts as a find.
FUND_FENSTER = 10.0
#: Positions kept in the file: the last hours, at most this many.
HALTEN_STUNDEN = 24
HALTEN_MAX = 500
#: Settings in rekorder.json ("positionen"): off, find key only marks finds, every position is a find.
MODI = ("aus", "taste", "alle")
STANDARD_TASTE = "Strg+Alt+Umschalt+F"
_MOD = {"strg": 2, "ctrl": 2, "alt": 1, "umschalt": 4, "shift": 4, "win": 8}
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
#: Language of the window messages (set by starten).
SPRACHE = "de"


def _t(de: str, en: str) -> str:
    return en if SPRACHE == "en" else de


def umrechnen(text: str, uhr: float) -> dict | None:
    """Latitude, longitude (degrees) and height (m) on Nyx I from a /showlocation text; None if it is not
    one or the place is not at Nyx I."""
    m = SHOWLOC.search(text or "")
    if not m:
        return None
    x, y, z = (float(v) for v in m.groups())
    dx, dy, dz = x - NYX1_MITTE[0], y - NYX1_MITTE[1], z - NYX1_MITTE[2]
    r = math.sqrt(dx * dx + dy * dy + dz * dz)
    hoehe = r - NYX1_RADIUS
    if not HOEHE[0] < hoehe < HOEHE[1]:
        return None
    breite = math.degrees(math.asin(dz / r))
    laenge = math.degrees(math.atan2(dy, dx)) - NYX1_PHASE - NYX1_DREHUNG * (uhr - NYX1_EPOCHE)
    laenge = (laenge + 180) % 360 - 180
    return {"lat": round(breite, 3), "lon": round(laenge, 3), "alt": round(hoehe)}


def taste_lesen(text: str) -> tuple[int, int] | None:
    """(modifiers, virtual key) of a key such as "Strg+Alt+Umschalt+F"; None if it cannot be used."""
    mods, key = 0, None
    for part in (text or "").replace(" ", "").split("+"):
        p = part.lower()
        if p in _MOD:
            mods |= _MOD[p]
        elif len(p) == 1 and p.isalnum():
            key = ord(p.upper())
        elif re.fullmatch(r"f([1-9]|1\d|2[0-4])", p):
            key = 0x6F + int(p[1:])
        else:
            return None
    return (mods, key) if key is not None and mods else None


def schreiben(datei: Path, lage: dict, art: str, uhr: float) -> bool:
    """Append one position to the file, keep the last HALTEN_STUNDEN hours, replace the file in one step."""
    try:
        alt = json.loads(datei.read_text(encoding="utf-8")).get("p", [])
        alt = alt if isinstance(alt, list) else []
    except (OSError, ValueError, AttributeError):
        alt = []
    grenze = uhr - HALTEN_STUNDEN * 3600
    neu = [p for p in alt if isinstance(p, dict) and p.get("u", 0) >= grenze]
    neu.append({"u": round(uhr, 1), "t": datetime.fromtimestamp(uhr, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "lat": lage["lat"], "lon": lage["lon"], "alt": lage["alt"], "k": art})
    neu = neu[-HALTEN_MAX:]
    tmp = datei.with_suffix(".tmp")
    try:
        datei.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps({"format": "nyx1-positionen", "version": 2, "p": neu}, ensure_ascii=False),
                       encoding="utf-8")
        os.replace(tmp, datei)
        return True
    except OSError:  # file held by the browser for a moment: the next position writes again
        return False


class Erfassung:
    """Decides for each new clipboard text whether it is a position and whether it is a find."""

    def __init__(self, datei: Path, modus: str, melden=print, uhr=time.time):
        self.datei, self.modus, self.melden, self.uhr = datei, modus, melden, uhr
        self.taste_um = 0.0
        self.letzter = ""
        self.ausserhalb = False

    def taste(self) -> None:
        self.taste_um = self.uhr()

    def text(self, text: str) -> str | None:
        """Handle one new clipboard text. Returns "fund", "weg" or None (not a position, repeat, not Nyx I)."""
        t = " ".join((text or "").split())
        if not SHOWLOC.search(t):
            return None
        # Another program (e.g. VerseGuide) may put the same text into the clipboard once more.
        if t == self.letzter:
            return None
        self.letzter = t
        jetzt = self.uhr()
        lage = umrechnen(t, jetzt)
        if lage is None:
            if not self.ausserhalb:
                self.melden(_t("  /showlocation außerhalb von Nyx I – nicht gespeichert (die Karte kennt bisher nur Nyx I).",
                               "  /showlocation outside Nyx I – not saved (the map only knows Nyx I so far)."))
                self.ausserhalb = True
            return None
        self.ausserhalb = False
        fund = self.modus == "alle" or (self.taste_um and jetzt - self.taste_um <= FUND_FENSTER)
        self.taste_um = 0.0
        art = "fund" if fund else "weg"
        ok = schreiben(self.datei, lage, art, jetzt)
        self.melden(f"{time.strftime('%H:%M:%S')}  ⌖ {_t('Fund', 'Find') if fund else _t('Wegpunkt', 'Waypoint')} Nyx I  "
                    f"{lage['lat']:.2f}° / {lage['lon']:.2f}°  {lage['alt']} m" + ("" if ok else _t("  (Datei gesperrt)", "  (file locked)")))
        return art


def _clipboard_text() -> str:
    """Current text of the Windows clipboard, or "" (read only)."""
    import ctypes
    u, k = ctypes.windll.user32, ctypes.windll.kernel32
    u.GetClipboardData.restype = ctypes.c_void_p
    k.GlobalLock.restype = ctypes.c_void_p
    k.GlobalLock.argtypes = [ctypes.c_void_p]
    k.GlobalUnlock.argtypes = [ctypes.c_void_p]
    if not u.OpenClipboard(None):
        return ""
    try:
        h = u.GetClipboardData(13)  # CF_UNICODETEXT
        if not h:
            return ""
        ptr = k.GlobalLock(h)
        try:
            return ctypes.wstring_at(ptr)[:300] if ptr else ""
        finally:
            k.GlobalUnlock(h)
    finally:
        u.CloseClipboard()


def _laufen(erf: Erfassung, taste: tuple[int, int] | None, bereit: threading.Event, status: dict) -> None:
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    if taste is not None:
        status["taste"] = bool(u.RegisterHotKey(None, 1, taste[0] | MOD_NOREPEAT, taste[1]))
    bereit.set()
    msg = wintypes.MSG()
    seq = u.GetClipboardSequenceNumber()
    while True:
        while u.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1):  # PM_REMOVE
            if msg.message == WM_HOTKEY:
                erf.taste()
        n = u.GetClipboardSequenceNumber()
        if n != seq:
            seq = n
            time.sleep(0.05)  # let the writer close the clipboard
            try:
                erf.text(_clipboard_text())
            except OSError:
                pass
        time.sleep(0.1)


def starten(datei: Path, modus: str, taste_text: str = STANDARD_TASTE, melden=print, sprache: str = "de") -> dict:
    """Start the capture in a background thread. Returns {"taste": True/False/None} (None: no key needed)."""
    global SPRACHE
    SPRACHE = sprache
    status: dict = {"taste": None}
    if modus not in ("taste", "alle") or os.name != "nt":
        return status
    taste = taste_lesen(taste_text) if modus == "taste" else None
    if modus == "taste" and taste is None:
        status["taste"] = False
    erf = Erfassung(datei, modus, melden)
    bereit = threading.Event()
    threading.Thread(target=_laufen, args=(erf, taste, bereit, status), daemon=True, name="positionen").start()
    bereit.wait(2)
    return status
