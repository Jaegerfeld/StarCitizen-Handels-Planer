# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       16.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Bringt eine neue Fassung des Kontostand-Rekorders in den Ordner, in dem der
#   bisherige liegt. Der Spieler entpackt das neue Paket irgendwo und startet
#   darin Aktualisieren.bat (englisch Update.bat). Das Programm
#   1. sucht den bisherigen Ordner: laufender Rekorder, gemerkter Ordner
#      (rekorder.json, ab Fassung 2.0.0), Autostart-Eintrag, sonst Ordnerwahl,
#   2. schließt einen laufenden Rekorder, aber nur nach Rückfrage (seine
#      Startdatei darf nicht ersetzt werden, solange cmd.exe sie ausführt),
#   3. ersetzt die Programmdateien: erst alle neuen daneben schreiben, dann
#      tauschen, damit ein voller Datenträger nichts Halbes hinterlässt,
#   4. lässt den Autostart auf die Startdatei dieses Pakets zeigen, falls er an
#      ist, und startet den Rekorder wieder, wenn er vorher lief.
#   kontostand.jsonl, zustand.json, rekorder.json und die Python-Umgebung
#   bleiben unberührt. Das Programm lädt nichts aus dem Internet.
# =============================================================================
"""Replace the installed balance recorder with the version in this folder."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import kontostand_aufzeichnen as rec

HERE = Path(__file__).resolve().parent
PROGRAM = "kontostand_aufzeichnen.py"
SUFFIXES = {".bat", ".py", ".md", ".txt", ".json"}
#: Data of the player that may lie in the same folder; never copied.
DATA = {rec.FILE_NAME, rec.STATE_NAME, "rekorder.json", "positionen_nyx1.json"}
#: Lists the running recorders: the program itself and the window (cmd.exe) of its start file.
PS_LIST = (
    "[Console]::OutputEncoding=[Text.Encoding]::UTF8; "
    "ConvertTo-Json -Compress @(Get-CimInstance Win32_Process -Filter "
    "\"Name='python.exe' OR Name='py.exe' OR Name='cmd.exe'\" | Select-Object ProcessId,Name,CommandLine)"
)
RE_PROGRAM = re.compile(r'"([^"]*kontostand_aufzeichnen\.py)"(?!.*--(?:waehlen|choose|autostart|positionen|positions))', re.I)
RE_WINDOW = re.compile(r'"*([^"]*(?:Kontostand_aufzeichnen|Record_balance)\.bat)"*', re.I)
RE_START = re.compile(r'/min "([^"]+)"', re.I)


def parse_processes(text: str) -> list[tuple[int, Path]]:
    """Pick the recorder processes from the JSON of PS_LIST: [(process id, folder)]."""
    try:
        rows = json.loads(text or "[]")
    except ValueError:
        return []
    out = []
    for r in rows if isinstance(rows, list) else [rows]:
        line = r.get("CommandLine") or ""
        if r.get("Name", "").lower() == "cmd.exe":
            m = RE_WINDOW.search(re.sub(r"^.*?/[ck]\s*", "", line, count=1, flags=re.I))
        else:
            m = RE_PROGRAM.search(line)
        if m:
            out.append((int(r["ProcessId"]), Path(m[1].strip()).parent))
    return out


def running() -> list[tuple[int, Path]]:
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", PS_LIST],
                           capture_output=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return []
    return parse_processes(r.stdout.decode("utf-8", "replace"))


def holds_recorder(folder: Path | None) -> bool:
    return folder is not None and folder.is_absolute() and (folder / PROGRAM).is_file()


def from_autostart(entry: Path | None = None) -> Path | None:
    """Folder the autostart entry points to."""
    try:
        m = RE_START.search((entry or rec.startup_entry()).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return None
    return Path(m[1]).parent if m else None


def pick_folder() -> Path | None:
    """Ask for the folder of the installed recorder."""
    print(rec.say("Den bisherigen Rekorder habe ich nicht gefunden. Wähl seinen Ordner im Fenster, das sich öffnet.",
                  "I did not find the installed recorder. Pick its folder in the window that opens."))
    try:
        import tkinter as tk
        from tkinter import filedialog
    except ImportError:
        return None
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    picked = filedialog.askdirectory(title=rec.say("Ordner des bisherigen Rekorders wählen",
                                                   "Choose the folder of the installed recorder"))
    root.destroy()
    return Path(picked) if picked else None


def find_installed(procs: list[tuple[int, Path]]) -> Path | None:
    """The folder to update; the folder of this package itself does not count."""
    programm = rec._load_config().get("programm")
    for folder in [p for _, p in procs] + [Path(programm) if isinstance(programm, str) else None, from_autostart()]:
        if holds_recorder(folder) and folder.resolve() != HERE:
            return folder
    return None


def number(version: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", version))


def copy_files(source: Path, target: Path) -> int:
    """Replace the program files: write all new ones next to the old first, then swap. Returns their number."""
    files = [p for p in sorted(source.iterdir())
             if p.is_file() and p.suffix.lower() in SUFFIXES and p.name.lower() not in DATA]
    fresh = [(target / (p.name + ".neu"), target / p.name) for p in files]
    try:
        for p, (new, _) in zip(files, fresh, strict=True):
            new.write_bytes(p.read_bytes())
        for new, old in fresh:
            os.replace(new, old)
    finally:
        for new, _ in fresh:
            new.unlink(missing_ok=True)
    return len(files)


def stop(procs: list[tuple[int, Path]]) -> bool:
    """Close the running recorder after asking. False: the player said no or it is still there."""
    print(rec.say("Der Rekorder läuft gerade und muss dafür kurz geschlossen werden.",
                  "The recorder is running and has to be closed for a moment."))
    try:
        reply = input(rec.say("Jetzt schließen? [J/n] ", "Close it now? [Y/n] ")).strip().lower()
    except EOFError:
        return False
    if reply not in ("", "j", "ja", "y", "yes"):
        return False
    for pid, _ in procs:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, check=False)
    return not running()


def update() -> int:
    procs = running()
    target = find_installed(procs) or pick_folder()
    if target is None:
        print(rec.say("Nichts geändert. Du kannst den Rekorder auch einfach aus diesem neuen Ordner starten.",
                      "Nothing changed. You can also simply start the recorder from this new folder."))
        return 1
    if not holds_recorder(target):
        print(rec.say(f"In {target} liegt kein Rekorder. Nichts geändert.", f"There is no recorder in {target}. Nothing changed."))
        return 1
    if target.resolve() == HERE:
        print(rec.say("Dieser Ordner ist schon der neue. Nichts zu tun.", "This folder is the new one already. Nothing to do."))
        return 0
    old, new = rec.recorder_version(target), rec.recorder_version(HERE)
    print(rec.say("Bisheriger Rekorder:", "Installed recorder:"), target)
    print(rec.say(f"Fassung: {old or 'älter als 2.0.0'} → {new}", f"Version: {old or 'older than 2.0.0'} → {new}"))
    if old and number(old) > number(new):
        print(rec.say("Dort liegt schon eine neuere Fassung. Nichts geändert.", "A newer version is there already. Nothing changed."))
        return 1
    if procs and not stop(procs):
        print(rec.say("Nichts geändert. Schließ das Fenster des Rekorders und starte diese Datei noch einmal.",
                      "Nothing changed. Close the window of the recorder and start this file again."))
        return 1
    try:
        n = copy_files(HERE, target)
    except OSError as e:
        print(rec.say(f"Das Ersetzen hat nicht geklappt: {e}\nEntpack das Paket von Hand über den bisherigen Ordner.",
                      f"Replacing the files did not work: {e}\nUnzip the package over the installed folder by hand."))
        before = next((target / b for b in rec.BAT_RECORD if (target / b).is_file()), None)
        if procs and before:
            os.startfile(before)
        return 1
    start = target / rec.say(*rec.BAT_RECORD)
    rec._save_config({"programm": str(target)})
    if rec._load_config().get("autostart"):
        rec.autostart_on(bat=start)
    print(rec.say(f"Fertig: {n} Dateien ersetzt. Kontostand und Einstellungen sind unverändert.",
                  f"Done: {n} files replaced. Balance history and settings are unchanged."))
    if sys.stdin is not None and sys.stdin.isatty():
        try:  # since 3.1.0: ask about the positions here, the recorder may run minimised by autostart
            rec.positions("erst")
        except (AttributeError, ImportError, OSError):
            pass
    if procs:
        os.startfile(start)
        print(rec.say("Der Rekorder läuft wieder.", "The recorder has been started again."))
    else:
        print(rec.say(f"Starte ihn wie gewohnt: {start.name}", f"Start it as usual: {start.name}"))
    print(rec.say("Den neu entpackten Ordner kannst du jetzt löschen.", "You can delete the newly unzipped folder now."))
    return 0


def main(argv: list[str]) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sprache", "--lang", choices=("de", "en"), default="de", help="Language of the window (de, en)")
    rec.LANG = ap.parse_args(argv).sprache
    return update()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
