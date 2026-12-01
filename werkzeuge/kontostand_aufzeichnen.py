# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       29.11.2026
# Geändert:       01.12.2026 (1.46.0: zustand.json, Autostart)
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
#   Autostart (ab 1.46.0): Beim ersten Start fragt das Programm einmal, ob es
#   mit Windows starten soll. Bei Ja legt es im Autostart-Ordner des Benutzers
#   eine kleine .bat an, die Kontostand_aufzeichnen.bat minimiert startet; bei
#   jedem Start zeigt sie wieder auf den aktuellen Ordner (Umzug). Ändern mit
#   Rekorder_Autostart.bat (--autostart fragen|an|aus).
#
#   Datenschutz: geschrieben werden nur Uhrzeit, Kontostand, Schiffsklasse und
#   die Felder des Live-Zustands. Kein Spielername, keine Objekt-Kennungen,
#   kein Sitzname; das Programm sendet nichts nach außen.
#
#   Benötigt: Python 3.10+ und grpcio (py -m pip install grpcio).
# =============================================================================
"""Record the Star Citizen aUEC balance from the game's telemetry stream into a JSONL file."""
from __future__ import annotations

import argparse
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
#: Live snapshot for the SC Cockpit, next to the balance file, rewritten about every STATE_EVERY seconds.
STATE_NAME = "zustand.json"
STATE_EVERY = 2.0
#: Field paths (and everything below them) written to zustand.json. Left out on purpose: 3.2.1 (ship object
#: name with its id), 6.2.3 (seat name) and every part not listed. Meanings: see Telemetrie/Befund_2026-11-29.md.
STATE_KEEP = ((3, 2, 2), (3, 2, 4), (3, 2, 7), (3, 2, 8), (3, 2, 9), (4, 4), (4, 5),
              (6, 1), (6, 2, 1), (6, 2, 2), (6, 2, 4), (6, 3))
#: Windows autostart folder of the user and the name of the entry this program writes there.
STARTUP_DIR = Path(os.environ.get("APPDATA") or HOME) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
STARTUP_NAME = "SC-Kontostand-Rekorder.bat"
#: The batch file the autostart entry starts (it picks the right Python).
RECORDER_BAT = Path(__file__).resolve().with_name("Kontostand_aufzeichnen.bat")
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
    try:
        _save_config({"zuletzt": str(target)}, config)
    except OSError:
        pass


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
            return sc_dir / "SC-Cockpit" / FILE_NAME, "neben dem LIVE-Ordner von Star Citizen"
        return fallback / FILE_NAME, f"{sc_dir} ist nicht beschreibbar, deshalb der Ausweichordner"
    return fallback / FILE_NAME, "Star Citizen nicht gefunden, deshalb der Ausweichordner"


def resolve(explicit: Path | None, config: Path | None = None, sc_dir: Path | None = None,
            search: bool = True, fallback: Path = FALLBACK_DIR) -> tuple[Path, str]:
    """Pick the target file by the rules in the header. Returns (file, why)."""
    if explicit is not None:
        return explicit, "für diesen Lauf mit --datei angegeben"
    chosen = load_choice(config)
    if chosen is not None and chosen.is_dir() and writable(chosen):
        return chosen / FILE_NAME, "von dir gewählt"
    target, why = default_target(sc_dir if sc_dir is not None or not search else find_sc_dir(), fallback)
    if chosen is not None:
        why = (f"dein gewählter Ordner {chosen} fehlt oder ist nicht beschreibbar (Spiel umgezogen?), "
               f"deshalb automatisch: {why}; neu wählen mit Kontostand_Speicherort_waehlen.bat")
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
    n = carry_over(source, target)
    if n:
        print(f"Bisherige Einträge übernommen: {n} aus {source} → {target} (die alte Datei bleibt liegen).")
    save_last(target)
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
        tmp.write_text(json.dumps({"v": 1, "t": now(), **data}, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def startup_entry(folder: Path | None = None) -> Path:
    return (folder or STARTUP_DIR) / STARTUP_NAME


def autostart_on(folder: Path | None = None, bat: Path | None = None) -> Path:
    """Write the autostart entry: start Kontostand_aufzeichnen.bat minimised from where it lies now."""
    entry = startup_entry(folder)
    entry.parent.mkdir(parents=True, exist_ok=True)
    bat = bat or RECORDER_BAT
    entry.write_text("@echo off\r\nrem Angelegt von kontostand_aufzeichnen.py (SC Kontostand-Rekorder), "
                     "abschalten mit Rekorder_Autostart.bat\r\nchcp 65001 >nul\r\n"
                     f'start "SC Kontostand-Aufzeichnung" /min "{bat}"\r\n', encoding="utf-8")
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
        state = "an" if cur else "aus" if cur is False else "noch nicht festgelegt"
        try:
            reply = ask(f"Soll die Aufzeichnung künftig automatisch mit Windows starten (minimiert)? "
                        f"Derzeit: {state}. [j/N] ").strip().lower()
        except EOFError:
            return cur
        want = reply in ("j", "ja", "y", "yes")
    if want:
        entry = autostart_on(folder)
        print(f"Autostart an: {entry}")
    else:
        autostart_off(folder)
        print("Autostart aus." + (" Ändern jederzeit mit Rekorder_Autostart.bat." if mode != "aus" else ""))
    _save_config({"autostart": want}, config)
    return want


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_line(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def record(path: Path, grpc) -> None:
    """Read the stream until it ends; write a line whenever balance or ship class changes, and the live
    snapshot (zustand.json next to the file) about every STATE_EVERY seconds."""
    call = grpc.insecure_channel(HOST).unary_stream(
        METHOD, request_serializer=lambda x: x, response_deserializer=lambda b: b)
    last: tuple | None = None
    since = time.time()
    warned = connected = False
    state, state_at = path.with_name(STATE_NAME), 0.0
    for raw in call(b""):
        if time.time() - state_at >= STATE_EVERY:
            tree = decode(raw)
            if tree is not None:
                write_state(state, {"verbunden": True, "d": keep(tree)})
            state_at = time.time()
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
    ap.add_argument("--autostart", choices=("fragen", "an", "aus"), default=None,
                    help="Autostart mit Windows neu festlegen (fragen) oder direkt an/aus schalten")
    a = ap.parse_args(argv)
    if a.autostart:
        autostart(a.autostart)
        return 0
    target, why = resolve(a.datei)
    if a.waehlen:
        return choose_folder(target)
    if sys.stdin is not None and sys.stdin.isatty():
        autostart("erst")
    if a.datei is None and adopt_old(target):
        print(f"Bisherige Datei übernommen: {OLD_FILE} → {target} (die alte bleibt liegen).")
        print("Im Reiter „Sitzungen“ einmal die neue Datei laden.")
    if a.datei is None:
        last = load_last()
        n = carry_over(last, target) if last is not None else 0
        if n:
            print(f"Speicherort hat sich geändert: {n} Einträge aus {last} übernommen → {target} (die alte Datei bleibt liegen).")
            print("Im Reiter „Sitzungen“ einmal „Andere Kontostand-Datei …“ und die neue Datei wählen.")
        save_last(target)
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
            write_state(target.with_name(STATE_NAME), {"verbunden": False})
            print("\nBeendet.")
            return 0
        except grpc.RpcError as e:
            if e.code() != grpc.StatusCode.UNAVAILABLE:
                print(f"Telemetrie-Fehler: {e.code().name} – neuer Versuch in 10 s")
        write_state(target.with_name(STATE_NAME), {"verbunden": False})
        try:
            time.sleep(10)
        except KeyboardInterrupt:
            print("\nBeendet.")
            return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
