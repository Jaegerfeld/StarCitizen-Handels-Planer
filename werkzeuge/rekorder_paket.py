# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       30.11.2026
# Geändert:       24.12.2026 (positionen.py und Positionen_erfassen.bat im Paket, Rekorder 3.1.0)
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Baut das Download-Paket der Kontostand-Aufzeichnung (SC_Kontostand_Rekorder.zip):
#   alles, was ein Spieler ohne Repo braucht, um den Telemetrie-Strom von Star
#   Citizen mitzuschreiben – Einrichtung, Aufzeichnung, Speicherort-Wahl,
#   Programm, Anleitung, ausführliche Beschreibung und Lizenz in einem Ordner.
#   Dasselbe Programm gibt es als englisches Paket SC_Balance_Recorder.zip mit
#   englischen Startdateien und Anleitungen. Die Build-&-Deploy-Pipeline legt
#   beide Pakete auf GitHub Pages; die Reiter „Sitzungen“ im Handels-Planer
#   und im SC Cockpit verlinken das Paket ihrer Sprache.
#   Der Rekorder hat eine eigene Fassung (rekorder_version.json). "stand" darin
#   ist die Prüfsumme seiner Programm- und Startdateien: Ändert sich eine, bricht
#   der Bau (und --pruefen in der CI) ab, bis jemand über die Nummer entschieden
#   und den neuen Stand eingetragen hat. Sonst erführe kein Spieler davon.
# =============================================================================
"""Build the download packages of the balance recorder: SC_Kontostand_Rekorder.zip (German), SC_Balance_Recorder.zip (English)."""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
#: Package path -> source file. Batch files keep CRLF line ends for cmd.exe.
FILES_DE = {
    "Telemetrie_einrichten.bat": HERE / "Telemetrie_einrichten.bat",
    "Kontostand_aufzeichnen.bat": HERE / "Kontostand_aufzeichnen.bat",
    "Kontostand_Speicherort_waehlen.bat": HERE / "Kontostand_Speicherort_waehlen.bat",
    "Rekorder_Autostart.bat": HERE / "Rekorder_Autostart.bat",
    "Positionen_erfassen.bat": HERE / "Positionen_erfassen.bat",
    "Aktualisieren.bat": HERE / "Aktualisieren.bat",
    "kontostand_aufzeichnen.py": HERE / "kontostand_aufzeichnen.py",
    "positionen.py": HERE / "positionen.py",
    "rekorder_aktualisieren.py": HERE / "rekorder_aktualisieren.py",
    "rekorder_version.json": HERE / "rekorder_version.json",
    "README.md": HERE / "README.md",
    "TELEMETRIE.md": ROOT / "TELEMETRIE.md",
    "LICENSE.txt": ROOT / "LICENSE",
    "StreamDeck/ANLEITUNG_FUND_Taste.md": HERE / "streamdeck" / "ANLEITUNG_FUND_Taste.md",
}
FILES_EN = {
    "Set_up_telemetry.bat": HERE / "Set_up_telemetry.bat",
    "Record_balance.bat": HERE / "Record_balance.bat",
    "Choose_folder.bat": HERE / "Choose_folder.bat",
    "Autostart.bat": HERE / "Autostart.bat",
    "Capture_positions.bat": HERE / "Capture_positions.bat",
    "Update.bat": HERE / "Update.bat",
    "kontostand_aufzeichnen.py": HERE / "kontostand_aufzeichnen.py",
    "positionen.py": HERE / "positionen.py",
    "rekorder_aktualisieren.py": HERE / "rekorder_aktualisieren.py",
    "rekorder_version.json": HERE / "rekorder_version.json",
    "README.md": HERE / "README_recorder.en.md",
    "TELEMETRY.md": ROOT / "TELEMETRY.md",
    "LICENSE.txt": ROOT / "LICENSE",
    "StreamDeck/GUIDE_FIND_key.en.md": HERE / "streamdeck" / "GUIDE_FIND_key.en.md",
}
#: Stream Deck key FUND (streamdeck_fund.py): the same profiles and icon in both packages.
for _f in sorted((HERE / "streamdeck").glob("*")):
    if _f.suffix in (".streamDeckProfile", ".png"):
        FILES_DE[f"StreamDeck/{_f.name}"] = FILES_EN[f"StreamDeck/{_f.name}"] = _f
#: Zip name, folder in the zip, files, name of the project in VERSION.txt.
PACKAGES = (
    ("SC_Kontostand_Rekorder.zip", "SC-Kontostand-Rekorder", FILES_DE, "Handels-Planer"),
    ("SC_Balance_Recorder.zip", "SC-Balance-Recorder", FILES_EN, "Trade Planner"),
)


def _version() -> str:
    sys.path.insert(0, str(ROOT))
    from version import VERSION  # noqa: PLC0415  (repo root, only when building)
    return VERSION


def state() -> str:
    """Checksum of the program and start files of both packages (line ends do not count)."""
    files = {n: p for n, p in (FILES_DE | FILES_EN).items() if p.suffix in (".bat", ".py")}
    h = hashlib.sha256()
    for name in sorted(files):
        h.update(name.encode() + b"\0" + files[name].read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()[:16]


def check() -> str | None:
    """Message if the recorder changed without a decision about its version, else None."""
    have = json.loads((HERE / "rekorder_version.json").read_text(encoding="utf-8"))
    if have["stand"] == state():
        return None
    return (f"Der Rekorder wurde geändert (Fassung {have['version']}). In werkzeuge/rekorder_version.json die "
            f"Version hochzählen und „neu“ (de, en) anpassen, wenn Spieler aktualisieren sollen. "
            f"In jedem Fall eintragen: \"stand\": \"{state()}\"")


def build(out: Path, name: str, folder: str, files: dict[str, Path], project: str) -> Path:
    """Write one package into the folder out and return the zip path."""
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for file, src in files.items():
            data = src.read_bytes()
            if file.endswith(".bat"):
                data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            z.writestr(f"{folder}/{file}", data)
        z.writestr(f"{folder}/VERSION.txt", f"{project} {_version()}\r\n")
    return target


def main(argv: list[str]) -> int:
    problem = check()
    if problem:
        print(problem, file=sys.stderr)
        return 1
    if argv == ["--pruefen"]:
        print("Rekorder-Fassung passt zu den Dateien.")
        return 0
    out = Path(argv[0]) if argv else ROOT
    for pack in PACKAGES:
        path = build(out, *pack)
        print(f"Geschrieben: {path} ({path.stat().st_size // 1024} KB, {len(pack[2]) + 1} Dateien)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
