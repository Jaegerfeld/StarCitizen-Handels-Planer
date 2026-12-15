# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       30.11.2026
# Geändert:       15.12.2026 (1.78.0: eigenes englisches Paket)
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
# =============================================================================
"""Build the download packages of the balance recorder: SC_Kontostand_Rekorder.zip (German), SC_Balance_Recorder.zip (English)."""
from __future__ import annotations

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
    "kontostand_aufzeichnen.py": HERE / "kontostand_aufzeichnen.py",
    "README.md": HERE / "README.md",
    "TELEMETRIE.md": ROOT / "TELEMETRIE.md",
    "LICENSE.txt": ROOT / "LICENSE",
}
FILES_EN = {
    "Set_up_telemetry.bat": HERE / "Set_up_telemetry.bat",
    "Record_balance.bat": HERE / "Record_balance.bat",
    "Choose_folder.bat": HERE / "Choose_folder.bat",
    "Autostart.bat": HERE / "Autostart.bat",
    "kontostand_aufzeichnen.py": HERE / "kontostand_aufzeichnen.py",
    "README.md": HERE / "README_recorder.en.md",
    "TELEMETRY.md": ROOT / "TELEMETRY.md",
    "LICENSE.txt": ROOT / "LICENSE",
}
#: Zip name, folder in the zip, files, name of the project in VERSION.txt.
PACKAGES = (
    ("SC_Kontostand_Rekorder.zip", "SC-Kontostand-Rekorder", FILES_DE, "Handels-Planer"),
    ("SC_Balance_Recorder.zip", "SC-Balance-Recorder", FILES_EN, "Trade Planner"),
)


def _version() -> str:
    sys.path.insert(0, str(ROOT))
    from version import VERSION  # noqa: PLC0415  (repo root, only when building)
    return VERSION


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
    out = Path(argv[0]) if argv else ROOT
    for pack in PACKAGES:
        path = build(out, *pack)
        print(f"Geschrieben: {path} ({path.stat().st_size // 1024} KB, {len(pack[2]) + 1} Dateien)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
