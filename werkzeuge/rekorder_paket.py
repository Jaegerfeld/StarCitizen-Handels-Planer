# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       30.11.2026
# Geändert:       30.11.2026 (1.39.0: TELEMETRIE.md/TELEMETRY.md)
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Baut das Download-Paket der Kontostand-Aufzeichnung (SC_Kontostand_Rekorder.zip):
#   alles, was ein Spieler ohne Repo braucht, um den Telemetrie-Strom von Star
#   Citizen mitzuschreiben – Einrichtung, Aufzeichnung, Speicherort-Wahl,
#   Programm, Anleitung, ausführliche Beschreibung (DE/EN) und Lizenz in einem Ordner. Die Build-&-Deploy-Pipeline
#   legt das Paket auf GitHub Pages; die Reiter „Sitzungen“ im Handels-Planer
#   und im SC Cockpit verlinken es.
# =============================================================================
"""Build SC_Kontostand_Rekorder.zip, the download package of the balance recorder."""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAME = "SC_Kontostand_Rekorder.zip"
FOLDER = "SC-Kontostand-Rekorder"
#: Package path -> source file. Batch files keep CRLF line ends for cmd.exe.
FILES = {
    "Telemetrie_einrichten.bat": HERE / "Telemetrie_einrichten.bat",
    "Kontostand_aufzeichnen.bat": HERE / "Kontostand_aufzeichnen.bat",
    "Kontostand_Speicherort_waehlen.bat": HERE / "Kontostand_Speicherort_waehlen.bat",
    "Rekorder_Autostart.bat": HERE / "Rekorder_Autostart.bat",
    "kontostand_aufzeichnen.py": HERE / "kontostand_aufzeichnen.py",
    "README.md": HERE / "README.md",
    "TELEMETRIE.md": ROOT / "TELEMETRIE.md",
    "TELEMETRY.md": ROOT / "TELEMETRY.md",
    "LICENSE.txt": ROOT / "LICENSE",
}


def _version() -> str:
    sys.path.insert(0, str(ROOT))
    from version import VERSION  # noqa: PLC0415  (repo root, only when building)
    return VERSION


def build(out: Path) -> Path:
    """Write the package to out (a folder or a .zip path) and return the zip path."""
    target = out / NAME if out.suffix != ".zip" else out
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for name, src in FILES.items():
            data = src.read_bytes()
            if name.endswith(".bat"):
                data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            z.writestr(f"{FOLDER}/{name}", data)
        z.writestr(f"{FOLDER}/VERSION.txt", f"Handels-Planer {_version()}\r\n")
    return target


def main(argv: list[str]) -> int:
    out = Path(argv[0]) if argv else ROOT
    path = build(out)
    print(f"Geschrieben: {path} ({path.stat().st_size // 1024} KB, {len(FILES) + 1} Dateien)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
