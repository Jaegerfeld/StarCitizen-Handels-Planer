# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       29.11.2026
# Geändert:       30.11.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Läuft neben Star Citizen und schreibt den aUEC-Kontostand mit, sobald er
#   sich ändert: eine Zeile je Änderung in kontostand.jsonl (Uhrzeit, Stand,
#   Schiffsklasse). Der Reiter „Sitzungen“ liest die Datei ein und zeigt daraus
#   den echten Kontoverlauf je Sitzung (Konzept B6 „Gewinn je Fahrt“).
#
#   Quelle ist der Telemetrie-Strom des Spiels (gRPC auf 127.0.0.1:2942,
#   einzuschalten mit GRPC_CLIENT_SERVER_ENABLED=true, Launcher neu starten).
#   CIG veröffentlicht kein Schema; die Feldnummern stammen aus einem eigenen
#   Probelauf mit 4.10.3 (Kontostand im Spiel abgeglichen). Ändert ein Patch
#   sie, meldet das Programm „Kontostand nicht gefunden“ statt falscher Zahlen.
#
#   Speicherort (erste passende Regel gilt):
#   1. --datei für diesen einen Lauf,
#   2. der mit Kontostand_Speicherort_waehlen.bat gewählte Ordner
#      (gemerkt in %APPDATA%\SC-Cockpit\rekorder.json),
#   3. neben dem LIVE-Ordner von Star Citizen: <StarCitizen>\SC-Cockpit\,
#      wenn der Ordner gefunden wird und beschreibbar ist,
#   4. sonst %LOCALAPPDATA%\SC-Cockpit\.
#   Bis 1.35.0 lag die Datei unter %USERPROFILE%\SC-Cockpit\. Unter Windows
#   ist das derselbe Ordner wie ein Klon des Repos sc-cockpit. Gibt es am neuen
#   Ort noch keine Datei, wird die alte einmal dorthin kopiert.
#
#   Datenschutz: geschrieben werden nur Uhrzeit, Kontostand und Schiffsklasse.
#   Kein Spielername, keine Kennungen; das Programm sendet nichts nach außen.
#
#   Benötigt: Python 3.10+ und grpcio (py -m pip install grpcio).
# =============================================================================
"""Record the Star Citizen aUEC balance from the game's telemetry stream into a JSONL file."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HOST = "127.0.0.1:2942"
METHOD = "/sc.game.telemetry.v1.GameTelemetryService/TelemetryStream"
#: Field paths in the stream (from the 4.10.3 probe): player status → aUEC; vehicle → class name.
F_AUEC = (6, 2, 4)
F_SHIP = (3, 2, 2)
#: Seconds of messages without a balance before the program warns (menus and loading screens).
WARN_AFTER = 60
FILE_NAME = "kontostand.jsonl"
HOME = Path(os.environ.get("USERPROFILE") or Path.home())
#: Location used up to 1.35.0; on Windows the same folder as a clone of the sc-cockpit repo.
OLD_FILE = HOME / "SC-Cockpit" / FILE_NAME
#: Remembered folder choice of Kontostand_Speicherort_waehlen.bat.
CONFIG = Path(os.environ.get("APPDATA") or HOME) / "SC-Cockpit" / "rekorder.json"
FALLBACK_DIR = Path(os.environ.get("LOCALAPPDATA") or HOME) / "SC-Cockpit"
#: Usual install folders below a drive root; the one that contains LIVE wins.
SC_SUBDIRS = (
    r"Program Files\Roberts Space Industries\StarCitizen",
    r"Roberts Space Industries\StarCitizen",
    r"Games\Roberts Space Industries\StarCitizen",
    r"Program Files (x86)\Roberts Space Industries\StarCitizen",
    r"StarCitizen",
    r"Games\StarCitizen",
)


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


def load_choice(config: Path | None = None) -> Path | None:
    config = config or CONFIG
    try:
        folder = json.loads(config.read_text(encoding="utf-8")).get("ordner")
        return Path(folder) if folder else None
    except (OSError, ValueError, AttributeError):
        return None


def save_choice(folder: Path, config: Path | None = None) -> None:
    config = config or CONFIG
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(json.dumps({"ordner": str(folder)}, ensure_ascii=False), encoding="utf-8")


def default_target(sc_dir: Path | None, fallback: Path = FALLBACK_DIR) -> tuple[Path, str]:
    """Automatic target: next to LIVE if writable, else the fallback folder. Returns (file, why)."""
    if sc_dir is not None:
        if writable(sc_dir / "SC-Cockpit"):
            return sc_dir / "SC-Cockpit" / FILE_NAME, "neben dem LIVE-Ordner von Star Citizen"
        return fallback / FILE_NAME, f"{sc_dir} ist nicht beschreibbar, deshalb der Ausweichordner"
    return fallback / FILE_NAME, "Star Citizen nicht gefunden, deshalb der Ausweichordner"


def resolve(explicit: Path | None, config: Path | None = None, sc_dir: Path | None = None,
            search: bool = True, fallback: Path = FALLBACK_DIR) -> tuple[Path, str]:
    """Pick the target file by the rules in the header. Returns (file, why)."""
    if explicit is not None:
        return explicit, "für diesen Lauf mit --datei angegeben"
    chosen = load_choice(config)
    if chosen is not None:
        return chosen / FILE_NAME, "von dir gewählt"
    return default_target(sc_dir if sc_dir is not None or not search else find_sc_dir(), fallback)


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
        print("Ordnerauswahl nicht verfügbar (tkinter fehlt). Nimm stattdessen --datei.")
        return 2
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    start = current.parent if current.parent.exists() else HOME
    picked = filedialog.askdirectory(title="Speicherort für kontostand.jsonl wählen", initialdir=str(start))
    root.destroy()
    if not picked:
        print(f"Abgebrochen. Der Speicherort bleibt: {current}")
        return 0
    folder = Path(picked)
    if not writable(folder):
        print(f"In {folder} kann ich nicht schreiben. Der Speicherort bleibt: {current}")
        return 1
    save_choice(folder)
    target = folder / FILE_NAME
    source = current if current.is_file() else OLD_FILE
    if adopt_old(target, source):
        print(f"Bisherige Datei kopiert: {source} → {target} (die alte bleibt liegen).")
    print(f"Gemerkt. Die Aufzeichnung schreibt ab jetzt nach: {target}")
    print("Im Reiter „Sitzungen“ einmal diese Datei laden.")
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


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_line(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def record(path: Path, grpc) -> None:
    """Read the stream until it ends; write a line whenever balance or ship class changes."""
    call = grpc.insecure_channel(HOST).unary_stream(
        METHOD, request_serializer=lambda x: x, response_deserializer=lambda b: b)
    last: tuple | None = None
    since = time.time()
    warned = connected = False
    for raw in call(b""):
        if not connected:  # mark the start only once data really arrives
            write_line(path, {"t": now(), "verbunden": True})
            print("Verbunden – warte auf den Kontostand …")
            connected = True
        f = read_fields(raw, (F_AUEC, F_SHIP))
        auec = f.get(F_AUEC)
        if not isinstance(auec, int):
            if not warned and time.time() - since > WARN_AFTER:
                print(f"Kontostand nicht gefunden (seit {WARN_AFTER} s). Im Menü oder Ladebildschirm "
                      "ist das normal; im Universum heißt es: Ein Patch hat das Feld verschoben.")
                warned = True
            continue
        since, warned = time.time(), False
        cur = (auec, f.get(F_SHIP, ""))
        if cur != last:
            row = {"t": now(), "auec": auec}
            if cur[1]:
                row["schiff"] = cur[1]
            write_line(path, row)
            diff = "" if last is None else f"  ({auec - last[0]:+,} aUEC)".replace(",", ".")
            print(f"{time.strftime('%H:%M:%S')}  {auec:,} aUEC{diff}".replace(",", "."))
            last = cur


def main(argv: list[str]) -> int:
    for s in (sys.stdout, sys.stderr):  # cp1252 consoles: replace instead of crashing
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--datei", type=Path, default=None, help="Ziel nur für diesen Lauf")
    ap.add_argument("--waehlen", action="store_true", help="Speicherort per Ordnerauswahl festlegen und merken")
    a = ap.parse_args(argv)
    target, why = resolve(a.datei)
    if a.waehlen:
        return choose_folder(target)
    if a.datei is None and adopt_old(target):
        print(f"Bisherige Datei übernommen: {OLD_FILE} → {target} (die alte bleibt liegen).")
        print("Im Reiter „Sitzungen“ einmal die neue Datei laden.")
    try:
        import grpc
    except ImportError:
        print("grpcio fehlt. Einmal installieren:  py -m pip install grpcio")
        return 2
    print(f"Kontostand-Aufzeichnung → {target}")
    print(f"  ({why}; ändern mit Kontostand_Speicherort_waehlen.bat)")
    print("Beenden mit Strg+C. Das Fenster darf offen bleiben, während du spielst.")
    print("Warte auf das Spiel … (Telemetrie eingeschaltet? Siehe README.md neben diesem Programm)")
    while True:
        try:
            record(target, grpc)
            print("Spiel beendet oder Strom abgerissen – warte auf das Spiel …")
        except KeyboardInterrupt:
            print("\nBeendet.")
            return 0
        except grpc.RpcError as e:
            if e.code() != grpc.StatusCode.UNAVAILABLE:
                print(f"Telemetrie-Fehler: {e.code().name} – neuer Versuch in 10 s")
        try:
            time.sleep(10)
        except KeyboardInterrupt:
            print("\nBeendet.")
            return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
