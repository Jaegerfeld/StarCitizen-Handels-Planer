# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       21.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Baut orte_spiel.json: Orte mit Frachtaufzug auf Planeten, die mit
#   „Starchitect“ gebaut sind (ab 5.0: Nyx I; künftige Planeten ebenso).
#   Diese Basen fehlen in der Sternenkarte der Spieldaten und bei UEX.
#
#   Vorgehen (Befund 21.12.2026):
#     1. Kacheln unter Data\ObjectContainers\PU\starchitect\, deren Inhalt einen
#        Frachtaufzug einbindet (Verweis auf *freight_elevator*.socpak).
#     2. Je Planet (Data\ObjectContainers\PU\system\<System>\<Planet>.socpak)
#        die Stellen, an denen eine solche Kachel steht, und die benannten Orte
#        „location_… (Anzeigename)“ der Klasse MissionLocationTemplate mit Lage.
#     3. Jede Frachtaufzug-Kachel gehört zum nächsten benannten Ort (höchstens
#        MAX_DIST Meter entfernt). Auf Nyx I: 74 Kacheln -> 36 Orte, alle
#        höchstens 290 m entfernt.
#   Der Rohname (raw) ist derselbe, den das Game.log beim Frachtaufzug nennt.
#   Den Planeten leitet NAMES bzw. „<system><n>“ -> „<System> <römisch n>“ ab.
#
#   Ergebnis: {"stand", "quelle", "quelle_en", "places": [{"n", "sys", "body",
#   "raw"}, …]}, sortiert nach System, Planet, Name. logbuch_daten.places()
#   nimmt diese Orte zu denen von UEX dazu.
#
#   Aufruf (bei jedem neuen Patch einmal, dann die JSON committen):
#     py werkzeuge/spieldaten/orte_bauen.py --p4k "F:\...\StarCitizen\LIVE\Data.p4k"
#
#   Benötigt: Python 3.14+ (für die p4k).
# =============================================================================
"""Build orte_spiel.json: freight-elevator places on Starchitect planets, from Star Citizen's game data."""
from __future__ import annotations

import argparse
import io
import json
import math
import re
import struct
import sys
import zipfile
import zlib
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

OUT = ROOT / "orte_spiel.json"
#: Farthest a freight-elevator tile may lie from the named place it belongs to (metres).
MAX_DIST = 600.0
#: Planet socpaks whose name does not follow "<system><n>" (none so far): socpak stem -> planet.
NAMES: dict[str, str] = {}
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]

TILE_ROOT = "data\\objectcontainers\\pu\\starchitect\\"
PLANET = re.compile(r"^data\\objectcontainers\\pu\\system\\([a-z]+)\\([a-z]+\d{1,2})\.socpak$")
ELEVATOR = re.compile(rb"(?i)freight_elevator[a-z0-9_]*\.socpak")
TILE_REF = re.compile(rb"(?i)([a-z0-9_]+)\.socpak")
POS = re.compile(rb"Pos\x00([-0-9.]+),([-0-9.]+),([-0-9.]+)\x00")
PLACE = re.compile(rb"Name\x00((?:location|cluster)_[a-z_0-9]+) \(([^()\x00]+)\)\x00Radius\x00[0-9.]+\x00"
                   rb"Pos\x00([-0-9.]+),([-0-9.]+),([-0-9.]+)\x00(?:[^\x00]*\x00){2}EntityClass\x00MissionLocationTemplate\x00")


def members(b: bytes):
    """Yield (name, content) of a socpak (ZIP). Read by hand: the names use backslashes and zstd."""
    from compression import zstd
    for zi in zipfile.ZipFile(io.BytesIO(b)).infolist():
        h = zi.header_offset
        nl, el = struct.unpack_from("<HH", b, h + 26)
        s = h + 30 + nl + el
        raw = b[s:s + zi.compress_size]
        if zi.compress_type == 0:
            yield zi.filename, raw
        elif zi.compress_type == 8:
            yield zi.filename, zlib.decompress(raw, -15)
        elif zi.compress_type in (93, 100):
            yield zi.filename, zstd.decompress(raw)


def body_name(system: str, stem: str) -> str:
    """Planet name for a planet socpak, e.g. ("nyx", "nyx1") -> "Nyx I"."""
    if stem in NAMES:
        return NAMES[stem]
    n = int(re.sub(r"^[a-z]+", "", stem))
    return f"{system.capitalize()} {ROMAN[n] if n < len(ROMAN) else n}"


def build(p4k_path: Path) -> tuple[list[dict], list[str]]:
    """Read the p4k and return (places, notes for the console)."""
    import p4k
    notes: list[str] = []
    with open(p4k_path, "rb") as f:
        ents = list(p4k.entries(f))
        tiles = set()
        for e in ents:
            low = e[0].lower()
            if low.startswith(TILE_ROOT) and low.endswith(".socpak"):
                if any(ELEVATOR.search(d) for _, d in members(p4k.read(f, e))):
                    tiles.add(low.rsplit("\\", 1)[1][:-7])
        notes.append(f"Kacheln mit Frachtaufzug: {len(tiles)} ({', '.join(sorted(tiles))})")
        places: dict[tuple[str, str], dict] = {}
        for e in ents:
            m = PLANET.match(e[0].lower())
            if not m:
                continue
            system, stem = m.groups()
            found, named = [], []
            for _, d in members(p4k.read(f, e)):
                if b".socpak" in d:
                    refs = {r.group(1).decode().lower() for r in TILE_REF.finditer(d)}
                    if refs & tiles:
                        p = POS.search(d)
                        if p:
                            found.append(tuple(map(float, p.groups())))
                for p in PLACE.finditer(d):
                    named.append((p.group(1).decode(), p.group(2).decode("utf-8", "replace").strip(),
                                  tuple(map(float, p.group(3, 4, 5)))))
            if not found:
                continue
            body = body_name(system, stem)
            far = 0
            for pos in found:
                best = min(named, key=lambda q: math.dist(pos, q[2]), default=None)
                if not best or math.dist(pos, best[2]) > MAX_DIST:
                    far += 1
                    continue
                key = (system.capitalize(), best[1])
                places.setdefault(key, {"n": best[1], "sys": key[0], "body": body, "raw": best[0]})
            got = sum(1 for p in places.values() if p["body"] == body)
            notes.append(f"{body}: {len(found)} Frachtaufzug-Kacheln -> {got} Orte"
                         + (f", {far} ohne Ort in {MAX_DIST:.0f} m" if far else ""))
    out = sorted(places.values(), key=lambda p: (p["sys"] != "Stanton", p["sys"], p["body"], p["n"]))
    return out, notes


def manifest_info(man: Path) -> str:
    """Branch, version and date of the game build from its build_manifest.id, or "" if it cannot be read."""
    if not man.exists():
        return ""
    try:
        m = json.loads(man.read_text(encoding="utf-8"))["Data"]
        return f'{m.get("Branch", "")} {m.get("Version", "")} ({m.get("BuildDateStamp", "")})'.strip()
    except (ValueError, KeyError):
        return ""


def main(argv: list[str]) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--p4k", type=Path, required=True, help="Data.p4k von Star Citizen (LIVE)")
    ap.add_argument("--aus", type=Path, default=OUT, help="Zieldatei (Standard: orte_spiel.json)")
    a = ap.parse_args(argv)
    sys.path.insert(0, str(ROOT))
    from version import PATCH
    places, notes = build(a.p4k)
    info = manifest_info(a.p4k.parent / "build_manifest.id")
    out = {
        "stand": date.today().isoformat(),
        "quelle": f"Spieldaten {PATCH}{' ' + info if info else ''} (Starchitect-Kacheln mit Frachtaufzug und "
                  f"benannte Orte der Planeten-socpaks)",
        "quelle_en": f"game data {PATCH}{' ' + info if info else ''} (Starchitect tiles with a freight elevator and "
                     f"named places of the planet socpaks)",
        "places": places,
    }
    a.aus.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8", newline="\n")
    for n in notes:
        print(n)
    print(f"Geschrieben: {a.aus.name} ({len(places)} Orte)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
