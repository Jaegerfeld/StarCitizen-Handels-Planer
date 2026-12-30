# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       01.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Baut aus den Spieldaten von Star Citizen den Gegenstands-Katalog für das
#   Inventar (gegenstaende_katalog.json im Repo-Wurzelordner): alles, was ein
#   Spieler tragen oder einlagern kann, mit Anzeigenamen DE/EN, Gruppe,
#   Untertyp, Größe und Güteklasse, dazu die Ressourcen mit ihren
#   Qualitätsbändern (0–1000). Standardfracht ist nicht dabei.
#
#   Quelle: Data.p4k → Data\Game2.dcb (Datensätze EntityClassDefinition mit
#   SAttachableComponentParams.AttachDef, ResourceType,
#   CraftingQualityQuantizationRecord) und Data\Localization\*\global.ini.
#   Bei jedem neuen Patch einmal laufen lassen und die JSON committen.
#   Seit 1.61.0 bekommt jeder Eintrag Art, Unterart und das Merkmal Wikelo
#   (arten.py; Wikelo aus dem Klon des Wikelo-Planers). Für die Inventar-
#   Auswahl „Was wird überwacht?“. Nur neu einteilen, ohne Spieldaten:
#     py werkzeuge/spieldaten/katalog_bauen.py --nur-arten
#
#   Seit 1.91.0 dazu „merkmale“: Art, Klasse und Güte von Schiffskomponenten,
#   Schiffswaffen und Handwaffen aus ihrem Beschreibungstext (Item Type, Class,
#   Grade; deutsche Art aus „Gegenstand:“). Für die Unterzeile im Inventar.
#
#   Aufruf:
#     py werkzeuge/spieldaten/katalog_bauen.py --p4k "F:\...\StarCitizen\LIVE\Data.p4k"
#     py werkzeuge/spieldaten/katalog_bauen.py --ordner "E:\ssc data\_claude_extrakt"
#       (Ordner mit Game2.dcb, global_en.ini, global_de.ini)
#
#   Benötigt: Python 3.14+ (für die p4k).
# =============================================================================
"""Build the item catalogue (gegenstaende_katalog.json) from Star Citizen's game data."""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import arten  # noqa: E402
import dcb as dcbmod  # noqa: E402

OUT = ROOT / "gegenstaende_katalog.json"
#: Wikelo planner clone next to this repository (its data.json holds the recipes).
WIKELO = ROOT.parent / "StarCitizen-Wikelo-Planer" / "data.json"
INFO = ("Gegenstands-Katalog für das Inventar, aus den Spieldaten gelesen (werkzeuge/spieldaten/katalog_bauen.py). "
        "items: [Schlüssel, Name EN, Name DE (leer = wie EN), Gruppe, Untertyp, Größe, Güteklasse, Art, Unterart, "
        "Wikelo 0/1]; Schlüssel = Klassenname wie im Game.log, bei Ressourcen 'res:<ResourceType>'. "
        "arten: Art -> [DE, EN]; unterarten: Unterart DE -> EN (werkzeuge/spieldaten/arten.py). "
        "baender: Qualitätsbänder 0–1000 der Ressourcen in mit_band (Abweichungen in baender_abw). "
        "merkmale: Schlüssel (klein) -> [Art EN, Art DE (leer = wie EN), Klasse, Güte] aus dem Beschreibungstext "
        "(Schiffskomponenten, Schiffswaffen, Handwaffen; leere Felder = steht nicht im Text). "
        "Bei jedem neuen Patch neu bauen.")
#: Groups whose items get type, class and grade from their description (``merkmale``).
MERKMAL_GROUPS = {"komponente", "waffe"}
#: Groups of the inventory: key -> (German, English).
GROUPS = {
    "waffe": ("Waffen & Zubehör", "Weapons & attachments"),
    "ruestung": ("Rüstung & Kleidung", "Armour & clothing"),
    "essen": ("Essen, Trinken, Medizin", "Food, drink, medicine"),
    "werkzeug": ("Werkzeuge & Geräte", "Tools & gadgets"),
    "komponente": ("Schiffskomponenten", "Ship components"),
    "paint": ("Paints", "Paints"),
    "ressource": ("Ressourcen", "Resources"),
    "sonstiges": ("Sonstiges", "Other"),
}
#: Item type (AttachDef.Type) -> group. Types not listed (doors, seats, displays, thrusters …) stay out.
TYPES = {"WeaponPersonal": "waffe", "WeaponAttachment": "waffe",
         "Food": "essen", "Drink": "essen", "FPS_Consumable": "essen",
         "Gadget": "werkzeug", "MiningModifier": "werkzeug",
         "Shield": "komponente", "Cooler": "komponente", "PowerPlant": "komponente", "QuantumDrive": "komponente",
         "WeaponGun": "komponente", "MissileLauncher": "komponente", "Missile": "komponente", "Radar": "komponente",
         "TractorBeam": "komponente", "WeaponMining": "komponente", "SalvageModifier": "komponente",
         "SalvageHead": "komponente", "JumpDrive": "komponente", "LifeSupportGenerator": "komponente",
         "EMP": "komponente", "QuantumInterdictionGenerator": "komponente",
         "Paints": "paint"}
#: Types whose sub-type to show comes from the class name (arten.karten_typ): access cards, comp-boards, drives, scrips.
KARTEN_TYPES = {"RemovableChip", "Currency"}
#: Containers a player carries (type Container also covers ore pods of ships, cargo racks and turrets: those stay out).
#: Since 5.0 also the empty boxes of 1 to 8 SCU (Stor*All Self-Storage Container and the pirate "Salvaged Skull" ones).
BEHAELTER = {"carryable_2h_fl_05x05x05_inventory_argogeo", "carryable_2h_fl_05x05x05_destroyedinventory_boxextinventory",
             *(f"carryable_tbo_inventorycontainer_{n}scu{p}" for n in (1, 2, 4, 8) for p in ("", "_pirate"))}
#: Weapon mounts and exchangeable turrets (gimbals such as VariPuck, fixed mounts, nose and ball turrets): the game
#: files them under its turret types, next to turrets that are part of a ship. Those only carry a general name.
HALTER = {("Turret", "GunTurret"), ("Turret", "NoseMounted"), ("Turret", "BallTurret"), ("Turret", "CanardTurret"),
          ("UtilityTurret", "GunTurret")}
HALTER_NICHT = {"turret", "remote turret", "manned turret"}
#: Other exchangeable ship parts: item type -> sub-type shown. Flight blades are filed as flight controllers; those
#: with the plain name "Flight Blade" are the fixed controller of a ship and stay out (TEILE_NICHT).
TEILE = {"FlightController": "FlightBlade", "Bomb": "Bomb", "BombLauncher": "BombRack", "Module": "ShipModule"}
#: Also here: missile racks of ground vehicles, and the refuelling pods of the Starfarer and others (the plain name
#: "Fuel Tank" is a template or AI part).
TEILE |= {"GroundVehicleMissileLauncher": "GroundMissileRack", "ExternalFuelTank": "FuelPod"}
TEILE_NICHT = {"flight blade", "fuel tank"}
#: Parts whose item type alone is too wide: (type, sub-type) -> (pattern the name must match, sub-type shown).
TEILE_ENG = {("Container", "Cargo"): (r"ore pod$", "OrePod"), ("DockingCollar", "Fuel"): (r".", "FuelNozzle")}
TEILE_SUBS = {*TEILE.values(), *(s for _, s in TEILE_ENG.values())}
#: Hand weapons the game data give no name (their text key is missing in global.ini, 4.10.3): class name -> name.
#: "Verdict LMG" follows from the game's own "Verdict \"Derivation\" LMG" (same class) and the RSI roadmap. The others
#: have no known name, so they get a description marked "unnamed"; replace them once the game names them. A name
#: from the game data always wins.
OHNE_NAMEN = {
    "ksar_lmg_energy_01": "Verdict LMG", "ksar_lmg_energy_01_mag": "Verdict LMG Magazine",
    "ksar_pistol_energy_01": "Kastak Energy Pistol (unnamed)",
    "ksar_pistol_energy_01_mag": "Kastak Energy Pistol Magazine (unnamed)",
    "asad_rifle_energy_01": "ASAD Energy Rifle (unnamed)",
    "asad_rifle_energy_01_mag": "ASAD Energy Rifle Magazine (unnamed)",
    "asad_rifle_energy_01_store01": "ASAD Energy Rifle (unnamed, Store 1)",
    **{f"ksar_lmg_energy_01_tint0{i}": f"Verdict LMG (Tint {i})" for i in (1, 2, 3)},
    **{f"ksar_pistol_energy_01_tint0{i}": f"Kastak Energy Pistol (unnamed, Tint {i})" for i in (1, 2, 3)},
    **{f"asad_rifle_energy_01_tint0{i}": f"ASAD Energy Rifle (unnamed, Tint {i})" for i in (1, 2, 3, 4)},
}
#: Misc sub-types that are things a player carries (medals, coins, plushies, harvestables, trophies, junk …).
MISC = {"Harvestable", "Utility", "Personal", "Trophy", "Junk", "Consumable", "Mission", "Flair_Wall_Picture",
        "Flair_Static", "Magazine", "UNDEFINED"}
#: Class names that are test, template or AI items.
SKIP_CLASS = re.compile(r"(?i)(_test\b|test_|_template|_ai_|^ai_|_npc\b|_dummy|_unmanned|_fake|placeholder|_temp_)")
#: Resource types that are no goods (placeholders, ship-system resources).
SKIP_RES = {"EvidenceBox", "VIPCryopod", "Vlk_Limpet", "Electricity", "cold", "hot"}


def ini(text: str) -> dict[str, str]:
    out = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.lower().split(",")[0].lstrip("\ufeff")] = v
    return out


def ist_halter(t: str, sub: str, name: str) -> bool:
    """Is this a weapon mount or turret a player can take off and store? (type, sub-type, English name)"""
    n = name.strip().lower()
    return ((t, sub) in HALTER and n not in HALTER_NICHT) or (t == "TurretBase" and bool(re.search(r"mount|scanner", n)))


def teil_sub(t: str, sub: str, name: str) -> str:
    """Sub-type to show for a mount or another exchangeable ship part, '' if it is none. (type, sub-type, name)"""
    if ist_halter(t, sub, name):
        return "Mount"
    n = name.strip().lower()
    muster, eng = TEILE_ENG.get((t, sub), ("", ""))
    if eng:
        return eng if re.search(muster, n) else ""
    return "" if n in TEILE_NICHT else TEILE.get(t, "")


def _teile_sort(items: list) -> list:
    """Many ship parts share one name (VariPuck S3: 14 classes, mostly for one ship). The choice by hand takes the
    first one, so the general class (Mount_Gimbal_S3, the shortest name) comes first."""
    subs = {"Mount", *TEILE_SUBS}
    teile = sorted((x for x in items if x[4] in subs), key=lambda x: (x[5], len(x[0]), x[0].lower()))
    return [x for x in items if x[4] not in subs] + teile


def group_of(t: str, sub: str, cls: str = "") -> str | None:
    if t in TYPES:
        return TYPES[t]
    if t in KARTEN_TYPES or cls.lower() in BEHAELTER:
        return "sonstiges"
    if t.startswith("Flair_") and re.match(r"(?i)flair_(?!.*uncarryable)", cls):  # decoration, without fixed ship parts
        return "sonstiges"
    if t == "Container" and sub == "Medical":  # MedGel canisters
        return "essen"
    if t == "Char_Accessory_Eyes":  # glasses, goggles, monocles
        return "ruestung"
    if t.startswith(("Char_Armor_", "Char_Clothing_")):
        return "ruestung"
    if t == "Misc" and sub == "Fuse":  # spare fuses, stored by the dozen
        return "werkzeug"
    if t == "Misc" and sub in MISC:
        return "sonstiges"
    return None


def sub_of(t: str, sub: str, cls: str) -> str:
    """Sub-type to show: the game's own, or a telling one where the game has none or only a technical one."""
    if t in KARTEN_TYPES:
        return arten.karten_typ(t, cls)
    if cls.lower() in BEHAELTER:
        return "Container"
    if t.startswith("Flair_"):
        return "Flair"
    return {"Container": "MedGel", "Char_Accessory_Eyes": "Eyewear"}.get(t, sub)


def _attach(db, r) -> dict | None:
    """AttachDef of an item record (type, sub-type, size, grade, localisation), or None."""
    d = db.d
    soff, _ = db.arr["st"]
    v = db.read(r["struct"], r["inst"])
    comps = v.get("Components")
    if not (isinstance(comps, tuple) and comps[0] == "arr"):
        return None
    _, _t, cnt, first, _psi = comps
    for i in range(cnt):
        si, ii = struct.unpack_from("<II", d, soff + (first + i) * 8)
        if si != 0xFFFFFFFF and db.bstr(db.structs[si][0]) == "SAttachableComponentParams":
            return db.read(si, ii, 3).get("AttachDef")
    return None


#: Classes of ship components in the game; personal weapons name their damage type as class instead.
SCHIFF_KLASSEN = {"Military", "Civilian", "Industrial", "Stealth", "Competition"}


def _feld(text: str, keys: str) -> str:
    """Value of a line ``Key: value`` in a description of global.ini (lines are separated by a literal \\n)."""
    m = re.search(r"(?:^|\\n)\s*(?:" + keys + r")\s*:\s*([^\\]+?)\s*(?:\\n|$)", text)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m and m.group(1) else ""


def merkmal(en_desc: str, de_desc: str, grade: int) -> list | None:
    """[type EN, type DE, class, grade] of an item from its descriptions, or None if none is known.

    The grade letter comes from the text (A–D, sometimes "Bespoke"); without it from AttachDef.Grade (1 = A …
    4 = D) only for ship-part classes (Military …), so that items the game shows without grade (weapons) get none.
    """
    typ, typ_de, kl = _feld(en_desc, "Item Type"), _feld(de_desc, "Gegenstand|Gegenstandstyp|Typ"), _feld(en_desc, "Class")
    gr = _feld(en_desc, "Grade")
    if not gr and kl in SCHIFF_KLASSEN and 1 <= grade <= 4:
        gr = "ABCD"[grade - 1]
    if not (typ or kl or gr):
        return None
    return [typ, "" if typ_de == typ else typ_de, kl, gr]


def _laeufe(recs, items: list) -> list:
    """Barrels of ship weapons. The game gives them no name, but the class name tells the weapon they belong to
    (BEHR_BallisticRepeater_Barrel_S3 -> BEHR_BallisticRepeater_S3): they are called "<weapon> Barrel". Barrels whose
    weapon is not in the catalogue stay out."""
    weapon = {x[0].lower(): x for x in items if x[3] == "komponente" and x[4] == "Gun"}
    have, out = {x[0].lower() for x in items}, []
    for r in recs:
        m = re.fullmatch(r"EntityClassDefinition\.((\w+)_Barrel(_S(\d+)\w*))", r["name"])
        w = weapon.get((m[2] + m[3]).lower()) if m else None
        if w and m[1].lower() not in have and not SKIP_CLASS.search(m[1]):
            out.append([m[1], w[1].strip() + " Barrel", "", "komponente", "Barrel", int(m[4]), 0])
    return out


def _bands(db, recs) -> dict[str, list]:
    """Quality bands per resource (normalised name -> [[start, end], …])."""
    out = {}
    for r in recs:
        if r["sname"] != "CraftingQualityQuantizationRecord" or r["name"].endswith("TEMPLATE"):
            continue
        p = db.read(r["struct"], r["inst"]).get("qualityQuantization")
        if not (isinstance(p, tuple) and p[0] == "ptr") or p[1] == 0xFFFFFFFF:
            continue
        arr = db.read(p[1], p[2], 3).get("bands")
        if isinstance(arr, tuple) and arr[0] == "arr":
            _, _t, cnt, first, psi = arr
            out[_norm(r["name"].split("Quantization_", 1)[-1])] = [
                [b["start"], b["end"]] for b in (db.read(psi, first + i, 2) for i in range(cnt))]
    return out


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def build(db, en: dict, de: dict) -> dict:  # noqa: C901 - ein Durchlauf je Katalogteil, linear
    """Return the catalogue as a dict ready for JSON."""
    def attach(r):
        return _attach(db, r)

    def names(key: str) -> tuple[str, str]:
        k = key.lstrip("@").lower()
        e, g = en.get(k, ""), de.get(k, "")
        # The German file marks missing translations with "! … TRANSLATION NOT FOUND … !": use the English name.
        if g.startswith("!") or "TRANSLATION NOT FOUND" in g.upper():
            g = ""
        return e, (g if g and g != e else "")

    recs = list(db.records())
    items, seen, merk = [], set(), {}
    for r in recs:
        if r["sname"] != "EntityClassDefinition" or not r["file"].startswith("libs/foundry/records/entities/scitem"):
            continue
        a = attach(r)
        if not a:
            continue
        t, sub = a.get("Type") or "", a.get("SubType") or ""
        cls = r["name"].split(".", 1)[1]
        e, gde = names((a.get("Localization") or {}).get("Name", ""))
        teil = teil_sub(t, sub, e)
        g = "komponente" if teil else group_of(t, sub, cls)
        if not g or SKIP_CLASS.search(cls):
            continue
        e = e or OHNE_NAMEN.get(cls.lower(), "")
        if not e or "PLACEHOLDER" in e.upper() or e.startswith("@") or cls.lower() in seen:
            continue
        seen.add(cls.lower())
        if t in KARTEN_TYPES or teil in TEILE_SUBS:
            e = e.strip()
        sub = teil or sub_of(t, sub, cls)
        if g in MERKMAL_GROUPS:
            dk = (a.get("Localization") or {}).get("Description", "").lstrip("@").lower()
            mk = merkmal(en.get(dk, ""), de.get(dk, ""), a.get("Grade") or 0)
            if mk:
                merk[cls.lower()] = mk
        items.append([cls, e, gde, g, "" if sub == "UNDEFINED" else sub, a.get("Size") or 0, a.get("Grade") or 0])
    items = _teile_sort(items + _laeufe(recs, items))
    bands = _bands(db, recs)
    default = max(bands.values(), key=lambda b: sum(1 for x in bands.values() if x == b)) if bands else []
    other, with_band = {}, []
    for r in recs:
        if r["sname"] != "ResourceType":
            continue
        rid = r["name"].split(".", 1)[1]
        v = db.read(r["struct"], r["inst"])
        e, gde = names(v.get("displayName") or "")
        if rid in SKIP_RES or not e or "PLACEHOLDER" in e.upper() or e.endswith(":"):
            continue
        e = re.sub(r"<[^>]*>", "", e).strip()
        key = "res:" + rid
        items.append([key, e, gde, "ressource", "", 0, 0])
        b = bands.get(_norm(rid))
        if b:
            with_band.append(key)
            if b != default:
                other[key] = b
    items.sort(key=lambda x: (x[3], x[1].lower()))
    return {"gruppen": {k: list(v) for k, v in GROUPS.items()}, "baender": default, "baender_abw": other,
            "mit_band": sorted(with_band), "items": items,
            "merkmale": {k: v for k, v in sorted(merk.items()) if k in {str(x[0]).lower() for x in items}}}


def zuordnen(cat: dict, wikelo_file: Path = WIKELO, alt: dict | None = None) -> str:
    """Give every entry its kind, sub-kind and Wikelo mark; add the kind and sub-kind names.

    Args:
        cat: Catalogue dict (items, …), changed in place.
        wikelo_file: data.json of the Wikelo planer.
        alt: Previous catalogue: its Wikelo marks are kept when the Wikelo planer is missing.

    Returns:
        Date of the Wikelo data used ('' if none).
    """
    data = ROOT / "data.json"
    markt = arten.markt_aus(json.loads(data.read_text(encoding="utf-8"))) if data.exists() else {}
    stand = ""
    if wikelo_file.exists():
        wd = json.loads(wikelo_file.read_text(encoding="utf-8"))
        keys = arten.wikelo_keys(cat["items"], arten.wikelo_zutaten(wd))
        stand = ((wd.get("wikelo") or {}).get("meta") or {}).get("data_updated", "")
    else:
        print(f"  WARNUNG: {wikelo_file} fehlt; Wikelo-Merkmal aus dem bisherigen Katalog.", file=sys.stderr)
        keys = {str(x[0]).lower() for x in (alt or {}).get("items") or [] if len(x) > 9 and x[9]}
        stand = (alt or {}).get("wikelo_stand", "")
    arten.annotate(cat["items"], markt, keys)
    cat["arten"] = {k: list(v) for k, v in arten.ARTEN.items()}
    cat["unterarten"] = dict(arten.UNTERARTEN)
    cat["wikelo_stand"] = stand
    return stand


def nur_arten(aus: Path, wikelo_file: Path) -> int:
    """Re-annotate an existing catalogue (no game data needed)."""
    cat = json.loads(aus.read_text(encoding="utf-8"))
    alt = json.loads(json.dumps(cat))
    zuordnen(cat, wikelo_file, alt)
    cat["_info"] = INFO
    aus.write_text(json.dumps(cat, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    _report(aus, cat)
    return 0


def _report(aus: Path, cat: dict) -> None:
    by, art = {}, {}
    for it in cat["items"]:
        by[it[3]] = by.get(it[3], 0) + 1
        art[it[7]] = art.get(it[7], 0) + 1
    print(f"Geschrieben: {aus} ({aus.stat().st_size // 1024} KB, {len(cat['items'])} Einträge)")
    print("  " + ", ".join(f"{GROUPS[k][0]} {v}" for k, v in by.items()))
    print("  Arten: " + ", ".join(f"{k} {art.get(k, 0)}" for k in arten.ARTEN))
    print(f"  Wikelo: {sum(1 for it in cat['items'] if it[9])} (Stand {cat.get('wikelo_stand') or '–'})")
    print(f"  Ressourcen mit Qualitätsbändern: {len(cat['mit_band'])}")


def main(argv: list[str]) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--p4k", type=Path, help="Data.p4k von Star Citizen (LIVE)")
    ap.add_argument("--ordner", type=Path, help="Ordner mit Game2.dcb, global_en.ini, global_de.ini")
    ap.add_argument("--aus", type=Path, default=OUT, help="Zieldatei (Standard: gegenstaende_katalog.json)")
    ap.add_argument("--wikelo", type=Path, default=WIKELO, help="data.json des Wikelo-Planers (für das Merkmal Wikelo)")
    ap.add_argument("--nur-arten", action="store_true", help="nur Art/Unterart/Wikelo im vorhandenen Katalog neu setzen")
    a = ap.parse_args(argv)
    if a.nur_arten:
        return nur_arten(a.aus, a.wikelo)
    build_info = ""
    if a.ordner:
        dcb_bytes = (a.ordner / "Game2.dcb").read_bytes()
        en_t = (a.ordner / "global_en.ini").read_text(encoding="utf-8-sig", errors="replace")
        de_t = (a.ordner / "global_de.ini").read_text(encoding="utf-8-sig", errors="replace")
    elif a.p4k:
        import p4k
        got = p4k.get(a.p4k, ["Data\\Game2.dcb", "Data\\Localization\\english\\global.ini",
                              "Data\\Localization\\german_(germany)\\global.ini"])
        dcb_bytes = got["Data\\Game2.dcb"]
        en_t = got["Data\\Localization\\english\\global.ini"].decode("utf-8-sig", "replace")
        de_t = got["Data\\Localization\\german_(germany)\\global.ini"].decode("utf-8-sig", "replace")
        man = a.p4k.parent / "build_manifest.id"
        if man.exists():
            try:
                m = json.loads(man.read_text(encoding="utf-8"))["Data"]
                build_info = f'{m.get("Branch", "")} {m.get("Version", "")} ({m.get("BuildDateStamp", "")})'.strip()
            except (ValueError, KeyError):
                pass
    else:
        ap.error("--p4k oder --ordner angeben")
    sys.path.insert(0, str(ROOT))
    from version import PATCH
    cat = build(dcbmod.DCB(dcb_bytes), ini(en_t), ini(de_t))
    alt = json.loads(a.aus.read_text(encoding="utf-8")) if a.aus.exists() else None
    zuordnen(cat, a.wikelo, alt)
    out = {"_info": INFO, "patch": PATCH, "build": build_info, "erstellt": date.today().isoformat(), **cat}
    a.aus.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    _report(a.aus, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
