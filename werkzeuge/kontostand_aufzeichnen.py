# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       29.11.2026
# Geändert:       28.12.2026 (Rekorder 3.1.1: Hinweistext Fund-Taste)
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Läuft neben Star Citizen und schreibt den aUEC-Kontostand mit, sobald er
#   sich ändert: eine Zeile je Änderung in kontostand.jsonl (Uhrzeit, Stand,
#   Schiffsklasse). Der Reiter „Sitzungen“ liest die Datei ein und zeigt daraus
#   den echten Kontoverlauf je Sitzung (Konzept B6 „Gewinn je Fahrt“).
#
#   Quelle ist der Telemetrie-Strom des Spiels (gRPC auf 127.0.0.1:2942).
#   Einschalten im Spiel: Options → Comms, FOIP, VR & Head Tracking →
#   Game Telemetry = Yes. Die Feldnummern stammen aus einem eigenen Probelauf
#   mit 4.10.3 und stimmen mit der Beschreibung überein, die CIG mit 5.0
#   veröffentlicht hat (sc.game.telemetry.v1, z. B. 6.2.4 = uec_balance).
#   Ändert ein Patch sie, meldet das Programm „Kontostand nicht gefunden“
#   statt falscher Zahlen.
#
#   Passphrase (ab 3.0.0, Star Citizen 5.0): Das Spiel gibt Daten nur mit
#   seiner Passphrase heraus (gRPC-Metadaten authorization: Bearer …).
#   Quelle, erste passende gilt: server.game.telemetry.passphrase in
#   <StarCitizen>\LIVE\user.cfg, sonst die gemerkte aus rekorder.json.
#   Fehlt sie oder lehnt das Spiel sie ab (UNAUTHENTICATED, auch nach
#   „New Passphrase“ im Spiel), fragt das Programm im Fenster danach
#   (verdeckte Eingabe) und merkt sie sich. Ohne Fenster wartet es, bis sich
#   die Passphrase ändert, und versucht eine abgelehnte nicht noch einmal.
#   In zustand.json steht dann "grund": "passphrase". Die Passphrase wird nie
#   angezeigt und nie in kontostand.jsonl oder zustand.json geschrieben.
#
#   Speicherort (erste passende Regel gilt):
#   1. --datei für diesen einen Lauf,
#   2. der mit Kontostand_Speicherort_waehlen.bat gewählte Ordner
#      (gemerkt in %APPDATA%\SC-Cockpit\rekorder.json), solange es ihn gibt;
#      fehlt er (z. B. nach einem Umzug des Spiels), gilt Regel 3 mit Hinweis,
#   3. neben dem LIVE-Ordner von Star Citizen: <StarCitizen>\SC-Cockpit\,
#      wenn der Ordner gefunden wird und beschreibbar ist,
#   4. sonst %LOCALAPPDATA%\SC-Cockpit\.
#   Bis 1.35.0 lag die Datei unter %USERPROFILE%\SC-Cockpit\. Unter Windows
#   ist das derselbe Ordner wie ein Klon des Repos sc-cockpit. Gibt es am neuen
#   Ort noch keine Datei, wird die alte einmal dorthin kopiert.
#   Umzug: rekorder.json merkt sich auch die zuletzt beschriebene Datei. Liegt
#   das Ziel woanders (Spiel umgezogen, anderer Ordner gewählt), übernimmt das
#   Programm deren Verlauf einmal ins neue Ziel (zusammengeführt nach Zeit);
#   die alte Datei bleibt liegen.
#
#   Live-Zustand (ab 1.46.0): Neben kontostand.jsonl schreibt das Programm
#   etwa alle 2 s zustand.json mit dem letzten Abzug des Stroms, für die
#   Bordanzeige des SC Cockpits: nur die Felder aus STATE_KEEP (Schiffsklasse,
#   Flugwerte, Waffen, Täuschkörper, Vitalwerte, Haltung, Kontostand, Umgebung)
#   als Baum nach Feldnummern. Was die Nummern bedeuten, legt das Cockpit fest;
#   verschiebt ein Patch ein Feld, reicht dort eine Korrektur. Endet der Strom,
#   steht in der Datei "verbunden": false.
#
#   Fassung (ab 2.0.0): Der Rekorder hat eine eigene Nummer, unabhängig vom
#   Handels-Planer (rekorder_version.json neben dem Programm). Sie steht als
#   "rekorder" in zustand.json; das SC Cockpit vergleicht sie mit der neuesten
#   und weist auf eine neue hin. Den eigenen Ordner merkt sich das Programm in
#   rekorder.json, damit Aktualisieren.bat ihn findet.
#
#   Autostart (ab 1.46.0): Beim ersten Start fragt das Programm einmal, ob es
#   mit Windows starten soll. Bei Ja legt es im Autostart-Ordner des Benutzers
#   eine kleine .bat an, die Kontostand_aufzeichnen.bat minimiert startet; bei
#   jedem Start zeigt sie wieder auf den aktuellen Ordner (Umzug). Ändern mit
#   Rekorder_Autostart.bat (--autostart fragen|an|aus).
#
#   Sprache (ab 1.78.0): --sprache de (Vorgabe) oder en für alle Meldungen im
#   Fenster. Die Startdateien des englischen Pakets (Record_balance.bat usw.)
#   setzen en. Dateinamen und Inhalt der beiden Datendateien sind in beiden
#   Sprachen gleich, damit Handels-Planer und Cockpit sie lesen.
#
#   Positionen (ab 3.1.0, nur mit Zustimmung): Mit „taste“ oder „alle“ liest ein
#   Hintergrund-Faden die Zwischenablage, sobald sie sich ändert, und behält nur
#   den Text von /showlocation. Er rechnet auf Nyx I um und schreibt
#   positionen_nyx1.json neben kontostand.jsonl (Modul positionen.py). Braucht
#   keine Telemetrie. Beim ersten Start fragt das Programm einmal; ändern mit
#   Positionen_erfassen.bat (--positionen fragen|aus|taste|alle). Fund-Taste in
#   rekorder.json „fund_taste“ (Vorgabe Strg+Alt+Umschalt+F).
#
#   Datenschutz: geschrieben werden nur Uhrzeit, Kontostand, Schiffsklasse und
#   die Felder des Live-Zustands. Kein Spielername, keine Objekt-Kennungen,
#   kein Sitzname; das Programm sendet nichts nach außen. Die Passphrase liegt
#   nur in rekorder.json auf diesem Rechner (wie im Spielprofil im Klartext).
#
#   Unabhängiges Fan-Werkzeug, nicht von Cloud Imperium Games oder Roberts
#   Space Industries unterstützt. Es liest nur und löst keine Spielaktion aus.
#
#   Benötigt: Python 3.10+ und grpcio (py -m pip install grpcio).
# =============================================================================
"""Record the Star Citizen aUEC balance from the game's telemetry stream into a JSONL file."""
from __future__ import annotations

import argparse
import getpass
import json
import os
import shutil
import struct
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HOST = "127.0.0.1:2942"
METHOD = "/sc.game.telemetry.v1.GameTelemetryService/TelemetryStream"
#: Field paths in the stream (sc.game.telemetry.v1): actor.state.uec_balance; vehicle.state.class_name.
F_AUEC = (6, 2, 4)
F_SHIP = (3, 2, 2)
#: Passphrase of the telemetry (Star Citizen 5.0): key in LIVE\user.cfg, longest value the game accepts.
CFG_KEY = "server.game.telemetry.passphrase"
PASS_MAX = 128
#: Value of "grund" in zustand.json while the game refuses the passphrase or none is known.
WHY_PASS = "passphrase"
#: Value of "grund" while the game runs but has no passphrase yet (telemetry not turned on in the game).
WHY_OFF = "spiel_ohne_passphrase"
#: Seconds of messages without a balance before the program warns (menus and loading screens).
WARN_AFTER = 60
FILE_NAME = "kontostand.jsonl"
HOME = Path(os.environ.get("USERPROFILE") or Path.home())
#: Location used up to 1.35.0; on Windows the same folder as a clone of the sc-cockpit repo.
OLD_FILE = HOME / "SC-Cockpit" / FILE_NAME
#: Remembered folder choice of Kontostand_Speicherort_waehlen.bat.
CONFIG = Path(os.environ.get("APPDATA") or HOME) / "SC-Cockpit" / "rekorder.json"
FALLBACK_DIR = Path(os.environ.get("LOCALAPPDATA") or HOME) / "SC-Cockpit"
#: Live snapshot for the SC Cockpit, next to the balance file, rewritten about every STATE_EVERY seconds.
STATE_NAME = "zustand.json"
STATE_EVERY = 2.0
#: Version of the recorder, next to the program and in the package.
VERSION_NAME = "rekorder_version.json"
#: Field paths (and everything below them) written to zustand.json. Left out on purpose: 3.2.1 (ship object
#: display name), 6.2.3 (seat name), 6.2.9 (player handle) and every part not listed. Since 3.0.0 also
#: 1 (frame header: sequence, game time) and 9.1/9.2 (game state, pause menu), so the cockpit can tell
#: menu, loading and a frozen stream apart. Meanings: proto sc.game.telemetry.v1 (Telemetrie/Befund_5.0).
STATE_KEEP = ((1,), (3, 2, 2), (3, 2, 4), (3, 2, 7), (3, 2, 8), (3, 2, 9), (4, 4), (4, 5),
              (6, 1), (6, 2, 1), (6, 2, 2), (6, 2, 4), (6, 3), (9, 1), (9, 2))
#: Windows autostart folder of the user and the name of the entry this program writes there.
STARTUP_DIR = Path(os.environ.get("APPDATA") or HOME) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
STARTUP_NAME = "SC-Kontostand-Rekorder.bat"
#: Start files per language: [German package, English package].
BAT_SETUP = ("Telemetrie_einrichten.bat", "Set_up_telemetry.bat")
BAT_RECORD = ("Kontostand_aufzeichnen.bat", "Record_balance.bat")
BAT_FOLDER = ("Kontostand_Speicherort_waehlen.bat", "Choose_folder.bat")
BAT_AUTOSTART = ("Rekorder_Autostart.bat", "Autostart.bat")
BAT_POSITIONS = ("Positionen_erfassen.bat", "Capture_positions.bat")
#: Language of the window, set by --sprache.
LANG = "de"
#: Usual install folders below a drive root; the one that contains LIVE wins.
SC_SUBDIRS = (
    r"Program Files\Roberts Space Industries\StarCitizen",
    r"Roberts Space Industries\StarCitizen",
    r"Games\Roberts Space Industries\StarCitizen",
    r"Program Files (x86)\Roberts Space Industries\StarCitizen",
    r"StarCitizen",
    r"Games\StarCitizen",
)


def say(de: str, en: str) -> str:
    """The text in the language of the window."""
    return en if LANG == "en" else de


def recorder_bat() -> Path:
    """The batch file the autostart entry starts (it picks the right Python)."""
    return Path(__file__).resolve().with_name(say(*BAT_RECORD))


def recorder_version(folder: Path | None = None) -> str | None:
    """Version of the recorder in folder (default: this program); None before 2.0.0."""
    try:
        v = json.loads(((folder or Path(__file__).resolve().parent) / VERSION_NAME).read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return v if isinstance(v, str) else None


VERSION = recorder_version()


def money(n: int, sign: bool = False) -> str:
    """1250000 as 1.250.000 (German) or 1,250,000 (English)."""
    s = f"{n:+,}" if sign else f"{n:,}"
    return say(s.replace(",", "."), s)


def find_sc_dir(drives: list[str] | None = None) -> Path | None:
    """Return the Star Citizen folder that holds LIVE, searching the usual places on all drives."""
    if drives is None:
        drives = [f"{c}:\\" for c in "CDEFGHIJKLMNOPQRSTUVWXYZ" if os.path.exists(f"{c}:\\")]
    for d in drives:
        for sub in SC_SUBDIRS:
            sc = Path(d) / sub
            if (sc / "LIVE").is_dir():
                return sc
    return None


def writable(folder: Path) -> bool:
    """True if a file can be created in folder (created if missing)."""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / ".schreibtest.tmp"
        probe.write_text("x", encoding="utf-8")
        probe.unlink()
        return True
    except OSError:
        return False


def _load_config(config: Path | None = None) -> dict:
    try:
        d = json.loads((config or CONFIG).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_config(update: dict, config: Path | None = None) -> None:
    """Write keys into rekorder.json and keep the others."""
    config = config or CONFIG
    d = _load_config(config)
    d.update(update)
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def load_choice(config: Path | None = None) -> Path | None:
    folder = _load_config(config).get("ordner")
    return Path(folder) if isinstance(folder, str) and folder else None


def save_choice(folder: Path, config: Path | None = None) -> None:
    _save_config({"ordner": str(folder)}, config)


def load_last(config: Path | None = None) -> Path | None:
    """The file the recorder wrote to last time (to carry the history along after a move)."""
    f = _load_config(config).get("zuletzt")
    return Path(f) if isinstance(f, str) and f else None


def save_last(target: Path, config: Path | None = None) -> None:
    """Remember the file and the folder of this program (Aktualisieren.bat looks for it there)."""
    try:
        _save_config({"zuletzt": str(target), "programm": str(Path(__file__).resolve().parent)}, config)
    except OSError:
        pass


def clean_passphrase(text: str) -> str | None:
    """The passphrase as the game takes it: trimmed, at most 128 printable ASCII characters.

    Returns "" for an empty one and None for one the game would never accept."""
    p = (text or "").strip()
    if len(p) > PASS_MAX or any(not 0x20 <= ord(c) <= 0x7E for c in p):
        return None
    return p


def passphrase_in_cfg(sc_dir: Path | None) -> str:
    """The passphrase set in <StarCitizen>\\LIVE\\user.cfg, or "" (none set, file missing, unusable value)."""
    if sc_dir is None:
        return ""
    try:
        lines = (sc_dir / "LIVE" / "user.cfg").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    found = ""
    for line in lines:
        s = line.strip()
        if s.startswith(("--", ";", "//", "#")):
            continue
        key, eq, value = s.partition("=")
        if eq and key.strip().lower() == CFG_KEY:
            found = clean_passphrase(value.strip().strip('"')) or ""
    return found


def load_passphrase(config: Path | None = None, sc_dir: Path | None = None) -> tuple[str, str]:
    """(passphrase, source): user.cfg first (the game uses it then), else the remembered one; ("", "") if none."""
    p = passphrase_in_cfg(sc_dir)
    if p:
        return p, "user.cfg"
    p = _load_config(config).get("passphrase")
    p = clean_passphrase(p) if isinstance(p, str) else ""
    return (p, "rekorder.json") if p else ("", "")


def save_passphrase(p: str, config: Path | None = None) -> None:
    _save_config({"passphrase": p}, config)


def ask_passphrase(ask=getpass.getpass) -> str:
    """Ask in the window (hidden input) until a usable passphrase or an empty line comes. Returns it or ""."""
    print(say("Die Telemetrie braucht seit Star Citizen 5.0 eine Passphrase. Im Spiel: Options → "
              "Comms, FOIP, VR & Head Tracking → Game Telemetry auf Yes, dort die Game Telemetry Passphrase "
              "kopieren.",
              "Since Star Citizen 5.0 the telemetry needs a passphrase. In the game: Options → "
              "Comms, FOIP, VR & Head Tracking → set Game Telemetry to Yes, then copy the Game Telemetry "
              "Passphrase there."))
    while True:
        try:
            text = ask(say("Passphrase hier einfügen (Rechtsklick oder Strg+V, die Eingabe bleibt unsichtbar), "
                           "dann Enter; leer = später: ",
                           "Paste the passphrase here (right-click or Ctrl+V, the input stays hidden), "
                           "then Enter; empty = later: "))
        except EOFError:
            return ""
        p = clean_passphrase(text)
        if p is None:
            print(say(f"Das ist keine Passphrase des Spiels (höchstens {PASS_MAX} Zeichen, nur Buchstaben, Ziffern "
                      "und Satzzeichen ohne Umlaute). Bitte noch einmal kopieren.",
                      f"That is not a passphrase of the game (at most {PASS_MAX} characters, only letters, digits "
                      "and punctuation without accents). Please copy it again."))
            continue
        return p


def _rows(path: Path) -> list[str]:
    try:
        return [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    except (OSError, UnicodeDecodeError):
        return []


def _time_of(line: str) -> str:
    try:
        t = json.loads(line).get("t")
        return t if isinstance(t, str) else ""
    except (ValueError, AttributeError):
        return ""


def carry_over(source: Path, target: Path) -> int:
    """Merge the lines of source into target (by time, each line once). Returns the number of lines added.

    The source file stays as it is. Used when the target moved since the last run.
    """
    try:
        if not source.is_file() or (target.exists() and source.resolve() == target.resolve()):
            return 0
    except OSError:
        return 0
    old, cur = _rows(source), _rows(target)
    have = set(cur)
    new = [ln for ln in old if ln not in have]
    if not new:
        return 0
    merged = sorted(cur + new, key=_time_of)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".tmp")
        tmp.write_text("\n".join(merged) + "\n", encoding="utf-8")
        tmp.replace(target)
    except OSError:
        return 0
    return len(new)


def default_target(sc_dir: Path | None, fallback: Path = FALLBACK_DIR) -> tuple[Path, str]:
    """Automatic target: next to LIVE if writable, else the fallback folder. Returns (file, why)."""
    if sc_dir is not None:
        if writable(sc_dir / "SC-Cockpit"):
            return sc_dir / "SC-Cockpit" / FILE_NAME, say("neben dem LIVE-Ordner von Star Citizen", "next to the LIVE folder of Star Citizen")
        return fallback / FILE_NAME, say(
            f"{sc_dir} ist nicht beschreibbar, deshalb der Ausweichordner",
            f"{sc_dir} is not writable, so this is the fallback folder")
    return fallback / FILE_NAME, say("Star Citizen nicht gefunden, deshalb der Ausweichordner",
                                     "Star Citizen not found, so this is the fallback folder")


def resolve(explicit: Path | None, config: Path | None = None, sc_dir: Path | None = None,
            search: bool = True, fallback: Path = FALLBACK_DIR) -> tuple[Path, str]:
    """Pick the target file by the rules in the header. Returns (file, why)."""
    if explicit is not None:
        return explicit, say("für diesen Lauf mit --datei angegeben", "given for this run with --file")
    chosen = load_choice(config)
    if chosen is not None and chosen.is_dir() and writable(chosen):
        return chosen / FILE_NAME, say("von dir gewählt", "chosen by you")
    target, why = default_target(sc_dir if sc_dir is not None or not search else find_sc_dir(), fallback)
    if chosen is not None:
        why = say(f"dein gewählter Ordner {chosen} fehlt oder ist nicht beschreibbar (Spiel umgezogen?), "
                  f"deshalb automatisch: {why}; neu wählen mit {BAT_FOLDER[0]}",
                  f"your chosen folder {chosen} is missing or not writable (game moved?), "
                  f"so picked automatically: {why}; choose again with {BAT_FOLDER[1]}")
    return target, why


def adopt_old(target: Path, old: Path | None = None) -> bool:
    """Copy the pre-1.36 file to target once, so the history stays in one file. Old file stays."""
    old = old or OLD_FILE
    try:
        if target.exists() or not old.is_file() or old.resolve() == target.resolve():
            return False
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(old, target)
        return True
    except OSError:
        return False


def choose_folder(current: Path) -> int:
    """Open the Windows folder dialog, remember the choice and carry the existing file over."""
    try:
        import tkinter as tk
        from tkinter import filedialog
    except ImportError:
        print(say("Ordnerauswahl nicht verfügbar (tkinter fehlt). Nimm stattdessen --datei.",
                  "Folder picker not available (tkinter is missing). Use --file instead."))
        return 2
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    start = current.parent if current.parent.exists() else HOME
    picked = filedialog.askdirectory(
        title=say("Speicherort für kontostand.jsonl wählen", "Choose the folder for kontostand.jsonl"),
        initialdir=str(start))
    root.destroy()
    if not picked:
        print(say("Abgebrochen. Der Speicherort bleibt:", "Cancelled. The location stays:"), current)
        return 0
    folder = Path(picked)
    if not writable(folder):
        print(say(f"In {folder} kann ich nicht schreiben. Der Speicherort bleibt: {current}",
                  f"Cannot write to {folder}. The location stays: {current}"))
        return 1
    save_choice(folder)
    target = folder / FILE_NAME
    source = current if current.is_file() else OLD_FILE
    n = carry_over(source, target)
    if n:
        print(say(f"Bisherige Einträge übernommen: {n} aus {source} → {target} (die alte Datei bleibt liegen).",
                  f"Entries carried over: {n} from {source} → {target} (the old file stays)."))
    save_last(target)
    print(say("Gemerkt. Die Aufzeichnung schreibt ab jetzt nach:", "Saved. From now on the recorder writes to:"), target)
    print(say("Im Reiter „Sitzungen“ einmal diese Datei laden.", "Load this file once in the “Sessions” tab."))
    return 0


def _varint(buf: bytes, i: int) -> tuple[int, int]:
    n = shift = 0
    while True:
        b = buf[i]
        i += 1
        n |= (b & 0x7F) << shift
        if b < 0x80:
            return n, i
        shift += 7


def read_fields(buf: bytes, paths: tuple[tuple[int, ...], ...]) -> dict:
    """Return {path: value} for the wanted field paths of one protobuf message.

    Only descends into length-delimited fields that lie on a wanted path, so unknown parts of
    the message are skipped, never guessed. Integers come back as int, leaf bytes as str.
    """
    out: dict = {}
    _walk(buf, (), paths, out)
    return out


def _walk(buf: bytes, prefix: tuple[int, ...], paths, out: dict) -> None:
    i = 0
    try:
        while i < len(buf):
            key, i = _varint(buf, i)
            num, wire = key >> 3, key & 7
            here = prefix + (num,)
            if wire == 0:
                v, i = _varint(buf, i)
                if here in paths:
                    out[here] = v
            elif wire == 1:
                i += 8
            elif wire == 5:
                i += 4
            elif wire == 2:
                ln, i = _varint(buf, i)
                sub = buf[i:i + ln]
                i += ln
                if here in paths:
                    out[here] = sub.decode("utf-8", "replace")
                elif any(p[:len(here)] == here for p in paths):
                    _walk(sub, here, paths, out)
            else:
                return  # unknown wire type: stop rather than misread
    except IndexError:
        return


def decode(buf: bytes, depth: int = 0) -> dict | None:
    """Decode one protobuf message without a schema into {field number: value}; None if it is not one.

    Integers stay int, 8-byte fields are read as double, 4-byte fields as float (the stream's gauges are
    floats), length-delimited fields as a nested message when they parse as one and are not plain text,
    else as text. A field that occurs more than once becomes a list.
    """
    out: dict = {}
    i = 0
    try:
        while i < len(buf):
            key, i = _varint(buf, i)
            num, wire = key >> 3, key & 7
            if num == 0:
                return None
            if wire == 0:
                v, i = _varint(buf, i)
            elif wire == 1:
                v = round(struct.unpack_from("<d", buf, i)[0], 6)
                i += 8
            elif wire == 5:
                v = round(struct.unpack_from("<f", buf, i)[0], 4)
                i += 4
            elif wire == 2:
                ln, i = _varint(buf, i)
                sub = buf[i:i + ln]
                if len(sub) != ln:
                    return None
                i += ln
                # Plain text (names) has no control characters; a nested message nearly always has
                # (tags of the first fields, lengths, small numbers).
                text = None
                try:
                    s = sub.decode("utf-8")
                    if s and all(ord(ch) >= 32 for ch in s):
                        text = s
                except UnicodeDecodeError:
                    text = None
                inner = decode(sub, depth + 1) if text is None and depth < 8 else None
                v = inner if inner is not None else (text if text is not None else sub.decode("utf-8", "replace"))
            else:
                return None
            k = str(num)
            if k in out:
                out[k] = out[k] + [v] if isinstance(out[k], list) else [out[k], v]
            else:
                out[k] = v
    except (IndexError, struct.error):
        return None
    return out


def keep(tree: dict, paths=STATE_KEEP, prefix: tuple[int, ...] = ()) -> dict:
    """Only the parts of a decoded message that lie on (or below) the wanted paths."""
    out: dict = {}
    for k, v in tree.items():
        here = prefix + (int(k),)
        if any(here[:len(p)] == p for p in paths):
            out[k] = v
        elif any(p[:len(here)] == here for p in paths):
            subs = [x for x in (v if isinstance(v, list) else [v]) if isinstance(x, dict)]
            got = [s for s in (keep(x, paths, here) for x in subs) if s]
            if got:
                out[k] = got if isinstance(v, list) else got[0]
    return out


def write_state(path: Path, data: dict) -> bool:
    """Replace zustand.json in one step (temp file, then rename). A file the browser holds open is skipped."""
    tmp = path.with_suffix(".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps({"v": 1, "t": now(), "rekorder": VERSION, **data}, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def startup_entry(folder: Path | None = None) -> Path:
    return (folder or STARTUP_DIR) / STARTUP_NAME


def autostart_on(folder: Path | None = None, bat: Path | None = None) -> Path:
    """Write the autostart entry: start the recorder minimised from where it lies now."""
    entry = startup_entry(folder)
    entry.parent.mkdir(parents=True, exist_ok=True)
    bat = bat or recorder_bat()
    note = say(f"Angelegt von kontostand_aufzeichnen.py (SC Kontostand-Rekorder), abschalten mit {BAT_AUTOSTART[0]}",
               f"Created by kontostand_aufzeichnen.py (SC Balance Recorder), turn off with {BAT_AUTOSTART[1]}")
    title = say("SC Kontostand-Aufzeichnung", "SC Balance Recorder")
    entry.write_text(f'@echo off\r\nrem {note}\r\nchcp 65001 >nul\r\nstart "{title}" /min "{bat}"\r\n',
                     encoding="utf-8", newline="")
    return entry


def autostart_off(folder: Path | None = None) -> bool:
    entry = startup_entry(folder)
    try:
        entry.unlink()
        return True
    except FileNotFoundError:
        return False


def autostart(mode: str, config: Path | None = None, folder: Path | None = None, ask=input) -> bool | None:
    """Ask once (mode "erst"), ask again ("fragen") or set it ("an"/"aus"). Returns the new state.

    With a stored "yes" the entry is rewritten on every start, so it follows the program when it moves.
    """
    cur = _load_config(config).get("autostart")
    if mode == "erst" and cur is not None:
        if cur:
            autostart_on(folder)
        return cur
    if mode in ("an", "aus"):
        want = mode == "an"
    else:
        state = say("an", "on") if cur else say("aus", "off") if cur is False else say("noch nicht festgelegt", "not set")
        try:
            reply = ask(say(f"Soll die Aufzeichnung künftig automatisch mit Windows starten (minimiert)? "
                            f"Derzeit: {state}. [j/N] ",
                            f"Start the recorder with Windows from now on (minimised)? Currently: {state}. [y/N] ")).strip().lower()
        except EOFError:
            return cur
        want = reply in ("j", "ja", "y", "yes")
    if want:
        entry = autostart_on(folder)
        print(say("Autostart an:", "Autostart on:"), entry)
    else:
        autostart_off(folder)
        print(say("Autostart aus.", "Autostart off.") + (say(f" Ändern jederzeit mit {BAT_AUTOSTART[0]}.",
              f" Change it any time with {BAT_AUTOSTART[1]}.") if mode != "aus" else ""))
    _save_config({"autostart": want}, config)
    return want


def positions_setting(config: Path | None = None) -> tuple[str | None, str]:
    """(mode or None if never asked, find key) from rekorder.json."""
    import positionen
    d = _load_config(config)
    mode = d.get("positionen")
    key = d.get("fund_taste")
    return (mode if mode in positionen.MODI else None,
            key if isinstance(key, str) and key.strip() else positionen.STANDARD_TASTE)


def positions(mode: str, config: Path | None = None, ask=input) -> str:
    """Ask once (mode "erst"), ask again ("fragen") or set it ("aus"/"taste"/"alle"). Returns the new mode."""
    import positionen
    cur, key = positions_setting(config)
    key = key_name(key)
    if mode == "erst" and cur is not None:
        return cur
    if mode in positionen.MODI:
        want = mode
    else:
        print(say("Positionen für die Rohstoffkarte Nyx I: Der Rekorder kann den Text von /showlocation aus der "
                  "Zwischenablage lesen (sonst nichts), auf Breite/Länge umrechnen und neben kontostand.jsonl "
                  "speichern. Es wird nichts versendet.",
                  "Positions for the Nyx I resource map: the recorder can read the /showlocation text from the "
                  "clipboard (nothing else), convert it to latitude/longitude and save it next to kontostand.jsonl. "
                  "Nothing is sent anywhere."))
        print(say(f"  t = nur mit Fund-Taste ({key} kurz vor /showlocation) als Fund, sonst als Wegpunkt",
                  f"  k = finds only with the find key ({key} shortly before /showlocation), others as waypoints"))
        print(say("  a = jede /showlocation als Fund", "  a = every /showlocation as a find"))
        state = {"aus": say("aus", "off"), "taste": say("Fund-Taste", "find key"), "alle": say("alle", "all")}.get(cur or "", say("noch nicht festgelegt", "not set"))
        try:
            reply = ask(say(f"Positionen erfassen? Derzeit: {state}. [t/a/N] ",
                            f"Capture positions? Currently: {state}. [k/a/N] ")).strip().lower()
        except EOFError:
            return cur or "aus"
        want = {"t": "taste", "k": "taste", "j": "taste", "y": "taste", "a": "alle"}.get(reply[:1], "aus")
    _save_config({"positionen": want}, config)
    if want == "aus":
        print(say("Positionen aus.", "Positions off.") + (say(f" Ändern jederzeit mit {BAT_POSITIONS[0]}.",
              f" Change it any time with {BAT_POSITIONS[1]}.") if mode != "aus" else ""))
    else:
        print(say("Positionen an:", "Positions on:"), say("mit Fund-Taste", "with find key") if want == "taste" else say("alle als Fund", "all as finds"))
    return want


def key_name(key: str) -> str:
    """The find key as written in the window's language (Strg+Alt+Umschalt+F / Ctrl+Alt+Shift+F)."""
    names = {"strg": "Ctrl", "ctrl": "Ctrl", "umschalt": "Shift", "shift": "Shift", "alt": "Alt", "win": "Win"}
    if LANG != "en":
        names = {k: {"Ctrl": "Strg", "Shift": "Umschalt"}.get(v, v) for k, v in names.items()}
    return "+".join(names.get(p.strip().lower(), p.strip().upper()) for p in key.split("+"))


def start_positions(target: Path) -> None:
    """Start the /showlocation capture next to the balance file if it is turned on, and say so."""
    import positionen
    mode, key = positions_setting()
    if mode not in ("taste", "alle"):
        return
    st = positionen.starten(target.with_name(positionen.FILE_NAME), mode, key, sprache=LANG)
    key = key_name(key)
    print(say("Positionen →", "Positions →"), target.with_name(positionen.FILE_NAME))
    if mode == "taste" and st.get("taste") is False:
        print(say(f"  Fund-Taste {key} nicht verfügbar (ungültig, oder Windows lässt den Tastaturhook nicht zu) – "
                  "alle Positionen kommen als Wegpunkt. Andere Taste in rekorder.json unter \"fund_taste\" eintragen.",
                  f"  Find key {key} not available (invalid, or Windows refuses the keyboard hook) – "
                  "every position becomes a waypoint. Put another key into rekorder.json as \"fund_taste\"."))
    elif mode == "taste":
        print(say(f"  Fund-Taste: {key}, dann /showlocation (höchstens {positionen.FUND_FENSTER:.0f} s später)",
                  f"  Find key: {key}, then /showlocation (at most {positionen.FUND_FENSTER:.0f} s later)"))


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_line(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def record(path: Path, grpc, passphrase: str = "") -> None:
    """Read the stream until it ends; write a line whenever balance or ship class changes, and the live
    snapshot (zustand.json next to the file) about every STATE_EVERY seconds."""
    call = grpc.insecure_channel(HOST).unary_stream(
        METHOD, request_serializer=lambda x: x, response_deserializer=lambda b: b)
    auth = (("authorization", f"Bearer {passphrase}"),) if passphrase else None
    last: tuple | None = None
    since = time.time()
    warned = connected = False
    state, state_at = path.with_name(STATE_NAME), 0.0
    for raw in call(b"", metadata=auth):
        if time.time() - state_at >= STATE_EVERY:
            tree = decode(raw)
            if tree is not None:
                write_state(state, {"verbunden": True, "d": keep(tree)})
            state_at = time.time()
        if not connected:  # mark the start only once data really arrives
            write_line(path, {"t": now(), "verbunden": True})
            print(say("Verbunden – warte auf den Kontostand …", "Connected – waiting for the balance …"))
            connected = True
        f = read_fields(raw, (F_AUEC, F_SHIP))
        auec = f.get(F_AUEC)
        if not isinstance(auec, int):
            if not warned and time.time() - since > WARN_AFTER:
                print(say(f"Kontostand nicht gefunden (seit {WARN_AFTER} s). Im Menü oder Ladebildschirm "
                          "ist das normal; im Universum heißt es: Ein Patch hat das Feld verschoben.",
                          f"Balance not found (for {WARN_AFTER} s). That is normal in the menu or a loading "
                          "screen; in the universe it means that a patch moved the field."))
                warned = True
            continue
        since, warned = time.time(), False
        cur = (auec, f.get(F_SHIP, ""))
        if cur != last:
            row = {"t": now(), "auec": auec}
            if cur[1]:
                row["schiff"] = cur[1]
            write_line(path, row)
            diff = "" if last is None else f"  ({money(auec - last[0], sign=True)} aUEC)"
            print(f"{time.strftime('%H:%M:%S')}  {money(auec)} aUEC{diff}")
            last = cur


def parse(argv: list[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sprache", "--lang", choices=("de", "en"), default="de", help="Language of the window (de, en)")
    ap.add_argument("--datei", "--file", type=Path, default=None, help="Target for this run only")
    ap.add_argument("--waehlen", "--choose", action="store_true", help="Pick and remember the target folder")
    ap.add_argument("--autostart", choices=("fragen", "an", "aus", "ask", "on", "off"), default=None,
                    help="Start with Windows: ask again (fragen/ask) or set it (an/on, aus/off)")
    ap.add_argument("--positionen", "--positions", choices=("fragen", "aus", "taste", "alle", "ask", "off", "key", "all"),
                    default=None, help="Capture /showlocation positions: ask again or set it (off, key, all)")
    a = ap.parse_args(argv)
    a.autostart = {"ask": "fragen", "on": "an", "off": "aus"}.get(a.autostart, a.autostart)
    a.positionen = {"ask": "fragen", "off": "aus", "key": "taste", "all": "alle"}.get(a.positionen, a.positionen)
    return a


def carry_history(target: Path) -> None:
    """Bring the history to the target: the file from before 1.36 and the one written last, if it lies elsewhere."""
    if adopt_old(target):
        print(say(f"Bisherige Datei übernommen: {OLD_FILE} → {target} (die alte bleibt liegen).",
                  f"Existing file carried over: {OLD_FILE} → {target} (the old one stays)."))
        print(say("Im Reiter „Sitzungen“ einmal die neue Datei laden.", "Load the new file once in the “Sessions” tab."))
    last = load_last()
    n = carry_over(last, target) if last is not None else 0
    if n:
        print(say(f"Speicherort hat sich geändert: {n} Einträge aus {last} übernommen → {target} "
                  "(die alte Datei bleibt liegen).",
                  f"The location changed: {n} entries carried over from {last} → {target} (the old file stays)."))
        print(say("Im Reiter „Sitzungen“ einmal „Andere Kontostand-Datei …“ und die neue Datei wählen.",
                  "In the “Sessions” tab click “Other balance file …” once and pick the new file."))
    save_last(target)


def main(argv: list[str]) -> int:
    global LANG
    for s in (sys.stdout, sys.stderr):  # cp1252 consoles: replace instead of crashing
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    a = parse(argv)
    LANG = a.sprache
    if a.autostart:
        autostart(a.autostart)
        return 0
    if a.positionen:
        positions(a.positionen)
        return 0
    target, why = resolve(a.datei)
    if a.waehlen:
        return choose_folder(target)
    if sys.stdin is not None and sys.stdin.isatty():
        by_autostart = _load_config().get("autostart") is True
        autostart("erst")
        # With autostart the window is minimised: a question there would stop the recording until someone looks.
        # Those users are asked by the update; here only a hint.
        if by_autostart and positions_setting()[0] is None:
            print(say(f"Neu ab 3.1.0: Positionen für die Rohstoffkarte Nyx I – einschalten mit {BAT_POSITIONS[0]}.",
                      f"New in 3.1.0: positions for the Nyx I resource map – turn them on with {BAT_POSITIONS[1]}."))
        else:
            positions("erst")
    if a.datei is None:
        carry_history(target)
    try:
        import grpc
    except ImportError:
        print(say(f"Der Rekorder ist noch nicht eingerichtet (grpcio fehlt). Einmal {BAT_SETUP[0]} starten, danach diese Datei noch einmal.",
                  f"The recorder is not set up yet (grpcio is missing). Run {BAT_SETUP[1]} once, then start this file again."))
        return 2
    print(say("Kontostand-Aufzeichnung", "Balance recorder") + (f" {VERSION}" if VERSION else ""), "→", target)
    print(say(f"  ({why}; ändern mit {BAT_FOLDER[0]})", f"  ({why}; change it with {BAT_FOLDER[1]})"))
    print(say("Beenden mit Strg+C. Das Fenster darf offen bleiben, während du spielst.",
              "Stop with Ctrl+C. Keep this window open while you play."))
    start_positions(target)
    print(say("Warte auf das Spiel … (Telemetrie eingeschaltet? Siehe README.md neben diesem Programm)",
              "Waiting for the game … (Telemetry turned on? See README.md next to this program)"))
    return listen(target, grpc, sc_dir=find_sc_dir())


def explain(grpc, code, detail: str, src: str, interactive: bool, told_off: bool) -> tuple[str, bool]:
    """Say in the window what a telemetry error means. Returns ("grund" for zustand.json or "", told_off)."""
    if code == grpc.StatusCode.UNAUTHENTICATED:
        if src == "user.cfg":
            print(say(f"Das Spiel lehnt die Passphrase aus user.cfg ab ({CFG_KEY}). Bitte dort "
                      "berichtigen oder die Zeile löschen; ich warte.",
                      f"The game refuses the passphrase from user.cfg ({CFG_KEY}). Please correct it "
                      "there or delete the line; waiting."))
        else:
            print(say("Das Spiel lehnt die Passphrase ab (falsch oder im Spiel neu erzeugt).",
                      "The game refuses the passphrase (wrong, or newly made in the game)."))
            if not interactive:
                print(say("Bitte das Rekorder-Fenster öffnen oder den Rekorder neu starten und die Passphrase eingeben.",
                          "Please open the recorder window or start the recorder again and enter the passphrase."))
        return WHY_PASS, told_off
    if code == grpc.StatusCode.UNAVAILABLE and "passphrase" in detail:
        if not told_off:
            print(say("Das Spiel läuft, hat aber noch keine Passphrase: im Spiel Options → Comms, FOIP, VR & "
                      "Head Tracking → Game Telemetry auf Yes stellen. Ich warte.",
                      "The game runs but has no passphrase yet: in the game set Options → Comms, FOIP, VR & "
                      "Head Tracking → Game Telemetry to Yes. Waiting."))
        return WHY_OFF, True
    if code == grpc.StatusCode.RESOURCE_EXHAUSTED:
        print(say("Zu viele Versuche mit falscher Passphrase – das Spiel sperrt kurz. Neuer Versuch in 10 s.",
                  "Too many tries with a wrong passphrase – the game blocks for a moment. Trying again in 10 s."))
    elif code != grpc.StatusCode.UNAVAILABLE:
        print(say(f"Telemetrie-Fehler: {code.name} – neuer Versuch in 10 s",
                  f"Telemetry error: {code.name} – trying again in 10 s"))
    return "", False


def listen(target: Path, grpc, sc_dir: Path | None = None, interactive: bool | None = None,
           ask=getpass.getpass, sleep=time.sleep, rounds: int | None = None) -> int:
    """Record whenever the game runs, until Ctrl+C. rounds limits the loop (tests)."""
    if interactive is None:
        interactive = sys.stdin is not None and sys.stdin.isatty()
    state = target.with_name(STATE_NAME)
    refused = ""  # the passphrase the game refused last; not sent again until it changes
    told_off = False  # the hint "turn the telemetry on in the game" is shown once per wait
    try:
        while rounds is None or rounds > 0:
            if rounds is not None:
                rounds -= 1
            p, src = load_passphrase(sc_dir=sc_dir)
            if not p or p == refused:
                write_state(state, {"verbunden": False, "grund": WHY_PASS})
                got = ask_passphrase(ask) if interactive and src != "user.cfg" else ""
                if got:
                    save_passphrase(got)
                    print(say("Passphrase gemerkt (nur auf diesem Rechner, in %APPDATA%\\SC-Cockpit\\rekorder.json).",
                              "Passphrase saved (on this computer only, in %APPDATA%\\SC-Cockpit\\rekorder.json)."))
                    refused = ""
                else:
                    sleep(10)
                continue
            why = ""
            try:
                record(target, grpc, p)
                told_off = False
                print(say("Spiel beendet oder Strom abgerissen – warte auf das Spiel …",
                          "Game closed or stream lost – waiting for the game …"))
            except grpc.RpcError as e:
                detail = str(e.details() or "").lower() if hasattr(e, "details") else ""
                why, told_off = explain(grpc, e.code(), detail, src, interactive, told_off)
                if why == WHY_PASS:
                    refused = p
            write_state(state, {"verbunden": False, **({"grund": why} if why else {})})
            if why != WHY_PASS:
                sleep(10)
    except KeyboardInterrupt:
        write_state(state, {"verbunden": False})
        print(say("\nBeendet.", "\nStopped."))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
