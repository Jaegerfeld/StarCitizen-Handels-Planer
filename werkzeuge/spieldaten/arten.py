# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       07.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Teilt jeden Eintrag des Gegenstands-Katalogs einer Art und Unterart zu
#   (19 Arten, mit Robert abgestimmt am 07.12.2026) und markiert die Zutaten
#   der Wikelo-Rezepte (Zusatzmerkmal, keine Art). Grundsatz: Ein Gegenstand
#   kommt in die Art, für die er gebraucht wird (z. B. Ace Interceptor Helmet
#   als Trophäe bei den Fundstücken, weil ihn nur Wikelo braucht; siehe ZWECK).
#   Genutzt von katalog_bauen.py; die Inventar-Auswahl „Was wird überwacht?“
#   im Fracht-Logbuch und die Excel-Übersicht in „Hilfe + Tipps“
#   (update_inventar.py) lesen die Zuordnung aus dem Katalog.
#   Konzept: Hilfe + Tipps/Fracht-Logbuch/Konzept_Inventar_Ueberwachung.md.
# =============================================================================
"""Kind (Art) and sub-kind of every catalogue entry, and the Wikelo mark."""
from __future__ import annotations

import re

#: Kinds of the inventory: code -> (German, English). Order = display order.
ARTEN = {
    "1": ("Handwaffen", "Personal weapons"),
    "2": ("Waffenzubehör & Munition", "Weapon attachments & ammunition"),
    "3": ("Rüstung", "Armour"),
    "4": ("Kleidung", "Clothing"),
    "5": ("Medizin & Überleben", "Medicine & survival"),
    "6": ("Essen & Trinken", "Food & drink"),
    "7": ("Werkzeuge & Geräte", "Tools & gadgets"),
    "8": ("Schiffskomponenten", "Ship components"),
    "9": ("Schiffswaffen & Raketen", "Ship weapons & missiles"),
    "10a": ("Erze & Rohgestein", "Ores & raw stone"),
    "10b": ("Raffinierte Stoffe, Minerale & Gase", "Refined materials, minerals & gases"),
    "10c": ("Kreatur- & Pflanzenteile", "Creature & plant parts"),
    "10d": ("Schiffsmunition & Täuschkörper", "Ship ammunition & countermeasures"),
    "10e": ("Drogen & Konterbande", "Drugs & contraband"),
    "10f": ("Frachtartige Waren", "Cargo-like goods"),
    "11": ("Ernte- & Fundstücke", "Harvestables & finds"),
    "12": ("Sammel- & Dekostücke", "Collectibles & decoration"),
    "13": ("Paints", "Paints"),
    "S": ("Sonstiges", "Other"),
}

#: Sub-kinds: German -> English ('' = no sub-kind).
UNTERARTEN = {
    "": "", "Pistole": "Pistol", "Maschinenpistole": "SMG", "Schrotflinte": "Shotgun",
    "Scharfschützengewehr": "Sniper rifle", "Maschinengewehr": "Machine gun", "Gewehr": "Rifle",
    "Werfer / Spezialwaffe": "Launcher / special", "Armbrust": "Crossbow", "Messer": "Knife",
    "Granate": "Grenade", "Schwere Waffe": "Heavy weapon", "Waffe": "Weapon",
    "Magazin": "Magazine", "Visier": "Sight", "Laufaufsatz": "Barrel attachment", "Unterlauf": "Underbarrel",
    "Munition": "Ammunition", "Multitool-Aufsatz": "Multi-tool attachment", "Multitool": "Multi-tool",
    "Traktorstrahl": "Tractor beam", "Bergungs-/Reparaturwerkzeug": "Salvage/repair tool",
    "Fernglas": "Binoculars", "Gerät": "Gadget", "Bergbau-Modul": "Mining module",
    "Bergbau-Gadget": "Mining gadget", "Hacking-/Zugangschip": "Hacking/access chip",
    "Sicherung": "Fuse", "Zugangskarte": "Access card", "Comp-Board": "Comp-board", "Datenträger": "Data drive",
    "Scrip": "Scrip",
    "Unteranzug": "Undersuit", "Anzug": "Suit", "Helm": "Helmet", "Rucksack": "Backpack",
    "Torso": "Core", "Arme": "Arms", "Beine": "Legs", "Rüstungsteil": "Armour piece",
    "Overall": "Jumpsuit", "Schürze": "Apron", "Anzug / Kleid": "Suit / dress", "Schuhe": "Shoes",
    "Hose / Rock": "Trousers / skirt", "Jacke / Weste": "Jacket / vest", "Oberteil": "Top",
    "Handschuhe": "Gloves", "Kopfbedeckung": "Headwear", "Brille": "Glasses", "Sonstige Kleidung": "Other clothing",
    "MedPen": "MedPen", "MedPack": "MedPack", "MedGel": "MedGel", "Sauerstoff": "Oxygen",
    "Essen": "Food", "Getränk / Gefäß": "Drink / vessel", "Essen / Getränk": "Food / drink",
    "Schild": "Shield", "Kühler": "Cooler", "Kraftwerk": "Power plant", "Quantenantrieb": "Quantum drive",
    "Sprungantrieb": "Jump drive", "Lebenserhaltung": "Life support",
    "Quanten-Störer": "Quantum interdiction", "Radar": "Radar", "EMP": "EMP",
    "Bergungskopf / -modul": "Salvage head / module", "Bergbau-Laser": "Mining laser", "Komponente": "Component",
    "Schiffswaffe": "Ship weapon", "Lauf": "Barrel",
    "Waffenhalterung / Turm": "Weapon mount / turret", "Bombe": "Bomb", "Bombenhalterung": "Bomb rack",
    "Flight Blade": "Flight blade", "Schiffsmodul": "Ship module", "Erzbehälter": "Ore pod",
    "Treibstofftank": "Fuel pod", "Betankungsdüse": "Fuel nozzle", "Rakete": "Missile", "Torpedo": "Torpedo", "Ungelenkte Rakete": "Rocket",
    "Rakete (Bodenfahrzeug)": "Missile (ground vehicle)", "Raketenhalterung": "Missile rack",
    "Gas / Treibstoff": "Gas / fuel", "Droge": "Drug", "Droge (Handstück)": "Drug (carried)",
    "Täuschkörper": "Countermeasure",
    "Kreatur": "Creature", "Kreatur-Trophäe": "Creature trophy", "Mineral (Handabbau)": "Mineral (hand-mined)",
    "Pflanze / Pilz": "Plant / fungus", "Fundstück": "Find",
    "Plüschtier": "Plushie", "Poster / Bild": "Poster / picture", "Münze": "Coin",
    "Medaille / Abzeichen": "Medal / badge", "Buch / Schrift": "Book / writing", "Spiel / Spielzeug": "Game / toy",
    "Trophäe": "Trophy", "Umschlag": "Envelope", "Deko": "Decoration", "Modell / Deko": "Model / decoration",
    "Wertgegenstand": "Valuable",
    "Körpermodell": "Body model", "Schrott": "Scrap", "Auftragsgegenstand": "Mission item",
    "Auftragsgegenstand / Lieferung": "Mission item / delivery", "Behälter": "Container",
    "Körperpflege": "Personal care", "Währung (Wikelo)": "Currency (Wikelo)",
}
# Armour pieces with their weight class ("Arme (schwer)").
for _de in ("Unteranzug", "Anzug", "Helm", "Rucksack", "Torso", "Arme", "Beine", "Rüstungsteil"):
    for _k, _e in (("leicht", "light"), ("mittel", "medium"), ("schwer", "heavy")):
        UNTERARTEN[f"{_de} ({_k})"] = f"{UNTERARTEN[_de]} ({_e})"
# Trade data ware types (UEX) of resources, kept as sub-kind with an English label.
for _t in ("Metal", "Alloy", "Mineral", "Gas", "Mixed Mining", "Natural", "Vice", "Scrap", "Waste", "Man-made",
           "Consumer Goods", "Agricultural Supply", "Food", "Medical Supply", "Red Festival Envelope"):
    UNTERARTEN.setdefault(_t, _t)
    UNTERARTEN.setdefault(_t + " (illegal)", _t + " (illegal)")

#: Catalogue keys (lower case) that share a name with a Wikelo ingredient but are not what Wikelo takes. Empty on
#: purpose (07.12.2026): which class Wikelo accepts is not checked in the game, and marking one too many only means
#: it is watched as well.
WIKELO_NICHT: set[str] = set()


def _tok(key: str, table, default: str = "") -> str:
    for pat, name in table:
        if re.search(pat, key):
            return name
    return default


HANDWAFFE = [(r"pistol", "Pistole"), (r"_smg_", "Maschinenpistole"), (r"shotgun", "Schrotflinte"),
             (r"sniper", "Scharfschützengewehr"), (r"_lmg_|_hmg_", "Maschinengewehr"), (r"rifle", "Gewehr"),
             (r"launcher|_special_|_glauncher", "Werfer / Spezialwaffe"), (r"crossbow", "Armbrust"),
             (r"knife|blade|melee", "Messer"), (r"grenade", "Granate")]
RUEST = [(r"undersuit", "Unteranzug"), (r"flightsuit|_suit_|_suit$", "Anzug"), (r"helmet", "Helm"),
         (r"backpack", "Rucksack"), (r"_core", "Torso"), (r"_arms", "Arme"), (r"_legs", "Beine")]
KLEID = [(r"jumpsuit|overall", "Overall"), (r"apron", "Schürze"), (r"suit|dress|gown|scrubs", "Anzug / Kleid"),
         (r"slippers|heels", "Schuhe"), (r"trouser", "Hose / Rock"),
         (r"jacket|coat|vest|hoodie|sweater", "Jacke / Weste"),
         (r"shirt|top|tshirt|blouse", "Oberteil"), (r"pants|shorts|trousers|skirt", "Hose / Rock"),
         (r"boots|shoes|sneaker|sandal", "Schuhe"), (r"gloves", "Handschuhe"),
         (r"hat|beanie|cap|helmet|bandana|hood|mask", "Kopfbedeckung"), (r"glasses|goggles|monocle", "Brille")]
KOMP = [(r"^shld", "Schild"), (r"^cool", "Kühler"), (r"^powr|^pwr", "Kraftwerk"), (r"^qdrv", "Quantenantrieb"),
        (r"^jdrv", "Sprungantrieb"), (r"^lfsp", "Lebenserhaltung"),
        (r"^qdmp|^qig|^qed_|interdiction", "Quanten-Störer"), (r"^radr|radar", "Radar"), (r"^emp|_emp_", "EMP"),
        (r"tractor", "Traktorstrahl"), (r"salvage", "Bergungskopf / -modul"),
        (r"mining|_mng_|laser_mining", "Bergbau-Laser")]
SAMMEL = [(r"plush", "Plüschtier"), (r"poster|picture|flair_wall|painting", "Poster / Bild"), (r"coin", "Münze"),
          (r"medal|marker|badge", "Medaille / Abzeichen"), (r"literature|book|tholo", "Buch / Schrift"),
          (r"chess|game|dice|toy|ball", "Spiel / Spielzeug"), (r"trophy", "Trophäe"), (r"envelope", "Umschlag"),
          (r"charm|incense|figure|statue|flair", "Deko")]
#: Decoration for ship and hangar (game types Flair_…, sub-type shown "Flair"), by class name; else "Deko".
FLAIR = [(r"plush", "Plüschtier"), (r"_model_", "Modell / Deko"), (r"medal|coin", "Medaille / Abzeichen"),
         (r"bond-|plaque", "Poster / Bild")]
#: Things from "sonstiges" told apart by their class name, checked before the sub-type (first match wins).
SONST_NAME = [
    (r"plush", "12", "Plüschtier"), (r"banu_favour", "S", "Währung (Wikelo)"), (r"_drug_", "10e", "Droge (Handstück)"),
    (r"missionitem|deliverybox|datapad|cryopod|classified|safe_locked|stash|mcguffin|microsatellite",
     "S", "Auftragsgegenstand / Lieferung"),
    (r"lootableitem|container_anim|guncase|patch_case", "S", "Behälter"), (r"cable_bundle|scrap", "S", "Schrott"),
    (r"^harvestable_base_", "11", "Pflanze / Pilz"),
    (r"fish|crab|turtle|tortoise|stonebug|kopion_horn|specimen", "11", "Kreatur"), (r"marok_gem", "11", "Fundstück"),
    (r"_model_|model_1|_box$|sextant|banu_cube|plant_pot|biscuit_jar|xian_stone|lamp|hologram|door_cap",
     "12", "Modell / Deko"),
    (r"glass|mug", "6", "Getränk / Gefäß"),
]
SONST_SPAET = [
    (r"artifact|hadesian|vanduul|collectormaterial|metamaterial", "11", "Fundstück"),
    (r"mre|food|condiment|_cup_|bottle", "6", "Essen / Getränk"), (r"currency|ingot|gold", "12", "Wertgegenstand"),
    (r"^comp_", "8", "Komponente"), (r"soap|shampoo|spa_|personal_|toothbrush|towel", "S", "Körperpflege"),
]
DROGEN = {"freeze", "glow", "thrust", "zip", "uncut slam"}
UNSICHER = {"dopple", "mala", "lycara", "sarilus"}
KREATUR_PFLANZE = {"bluemoon fungus", "decari pod", "desert quasi grazer egg", "fotia seedpod",
                   "lunes (spiral fruit)", "pingala seeds", "genmod seeds", "molina mold", "molina mold samples",
                   "organs", "biological samples", "virus cultures", "valakkar fang", "yormandi eye"}
GASE = {"co2", "oxygen", "eva fuel", "hydrogen fuel", "quantum fuel"}
MARKT_ART = {"Metal": "10b", "Alloy": "10b", "Mineral": "10b", "Gas": "10b", "Mixed Mining": "10a",
             "Natural": "10c", "Vice": "10e", "Scrap": "10f", "Waste": "10f", "Man-made": "10f",
             "Consumer Goods": "10f", "Agricultural Supply": "10f", "Food": "10f", "Medical Supply": "10f",
             "Red Festival Envelope": "10f"}


def _ressource(en: str, markt: dict) -> tuple[str, str]:
    n = en.lower()
    if n.startswith("ship ammunition") or "countermeasure" in n:
        return "10d", "Munition" if "ammunition" in n else "Täuschkörper"
    if (re.search(r"\((ore|raw|pure|r)\)$", n) or (n.startswith(("raw ", "uncut ")) and n != "uncut slam")
            or n in ("inert materials", "mixed mining")):
        return "10a", ""
    if n in GASE:
        return "10b", "Gas / Treibstoff"
    m = markt.get(n)
    if m:
        return MARKT_ART.get(m[0], "10f"), m[0] + (" (illegal)" if m[1] else "")
    if n in DROGEN:
        return "10e", "Droge"
    if n in KREATUR_PFLANZE:
        return "10c", ""
    return "10f", ""  # incl. UNSICHER (Dopple, Mala, Lycara, Sarilus: maybe drugs, not checked)


#: Things that are used for something else than their game type says (English name, lower case) -> (group, sub-type
#: shown, kind, sub-kind). The Ace Interceptor Helmet is a helmet only by type: nobody wears it, it is handed in to
#: Wikelo, so it stands with the artifact fragments (Robert, 13.12.2026). Applies to every class of that name.
ZWECK = {"ace interceptor helmet": ("sonstiges", "Trophy", "11", "Trophäe")}


def _waffe(k: str, u: str) -> tuple[str, str]:
    acc = {"Magazine": "Magazin", "IronSight": "Visier", "Barrel": "Laufaufsatz",
           "BottomAttachment": "Unterlauf", "Missile": "Munition"}
    if u in acc:
        return "2", acc[u]
    if u == "Utility":
        return "7", "Multitool-Aufsatz"
    if u == "Gadget":
        return "7", _tok(k, [(r"multitool", "Multitool"), (r"tractor", "Traktorstrahl"),
                             (r"salvage|repair", "Bergungs-/Reparaturwerkzeug"),
                             (r"binocular|monocular", "Fernglas")], "Gerät")
    if u in ("Knife", "Grenade"):
        return "1", {"Knife": "Messer", "Grenade": "Granate"}[u]
    return "1", _tok(k, HANDWAFFE, {"Small": "Pistole", "Large": "Schwere Waffe"}.get(u, "Waffe"))


def _ruestung(k: str, u: str) -> tuple[str, str]:
    if u == "Medical":
        return "S", "Körpermodell"
    klasse = {"Light": "leicht", "LightArmor": "leicht", "Medium": "mittel", "Heavy": "schwer"}.get(u, "")
    if u in ("Light", "LightArmor", "Medium", "Heavy", "Helmet", "Personal") or re.search(r"undersuit|flightsuit", k):
        teil = _tok(k, RUEST, "Rucksack" if u == "Personal" else "Rüstungsteil")
        return "3", teil + (f" ({klasse})" if klasse else "")
    return "4", _tok(k, KLEID, "Sonstige Kleidung")


def _essen(k: str, u: str) -> tuple[str, str]:
    if u in ("Medical", "MedPack", "OxygenCap"):
        return "5", {"Medical": "MedPen", "MedPack": "MedPack", "OxygenCap": "Sauerstoff"}[u]
    if u == "MedGel":
        return "5", "MedGel"
    if u == "Hacking":
        return "7", "Hacking-/Zugangschip"
    if u == "Harvestable":
        return "11", "Kreatur"
    return "6", "Getränk / Gefäß" if k.startswith(("drink", "un_mug")) or u == "" else "Essen"


def _werkzeug(k: str, u: str) -> tuple[str, str]:
    if u == "Gun":
        return "7", "Bergbau-Modul"
    if u == "Gadget":
        return "7", "Bergbau-Gadget"
    if u == "Fuse":
        return "7", "Sicherung"
    if "chess" in k:
        return "12", "Spiel / Spielzeug"
    return "7", "Gerät"


def _komponente(k: str, u: str) -> tuple[str, str]:
    rak = {"Missile": "Rakete", "Torpedo": "Torpedo", "Rocket": "Ungelenkte Rakete",
           "GroundVehicleMissile": "Rakete (Bodenfahrzeug)", "MissileRack": "Raketenhalterung"}
    if u in rak:
        return "9", rak[u]
    teil = {"Barrel": ("9", "Lauf"), "Mount": ("9", "Waffenhalterung / Turm"), "Bomb": ("9", "Bombe"),
            "BombRack": ("9", "Bombenhalterung"), "FlightBlade": ("8", "Flight Blade"),
            "ShipModule": ("8", "Schiffsmodul"), "GroundMissileRack": ("9", "Raketenhalterung"),
            "OrePod": ("8", "Erzbehälter"), "FuelPod": ("8", "Treibstofftank"), "FuelNozzle": ("8", "Betankungsdüse")}
    if u in teil:
        return teil[u]
    if u == "Gun":
        sub = _tok(k, KOMP)
        if sub in ("Traktorstrahl", "Bergungskopf / -modul", "Bergbau-Laser"):
            return "8", sub
        return "9", "Schiffswaffe"
    if u in ("Power", "MidRangeRadar"):
        return "8", {"Power": "Kraftwerk", "MidRangeRadar": "Radar"}[u]
    return "8", _tok(k, KOMP, "Komponente")


def _sonstiges(k: str, u: str) -> tuple[str, str]:
    if u in KARTEN:
        return "S", KARTEN[u]
    if u == "Container":
        return "S", "Behälter"
    if u == "Flair":
        return "12", _tok(k, FLAIR, "Deko")
    for pat, art, sub in SONST_NAME:
        if re.search(pat, k):
            return art, sub
    if u in ("Harvestable", "Trophy"):
        return "11", _tok(k, [(r"trophy|fang|horn|egg|pearl|tongue|eye", "Kreatur-Trophäe"),
                              (r"mineral|ore", "Mineral (Handabbau)")], "Pflanze / Pilz")
    if u in ("Flair_Wall_Picture", "Flair_Static", "Utility", "Personal", "Magazine"):
        return "12", _tok(k, SAMMEL, "Deko")
    fest = {"Consumable": ("6", "Essen"), "Junk": ("S", "Schrott"), "Mission": ("S", "Auftragsgegenstand")}
    if u in fest:
        return fest[u]
    for pat, art, sub in SONST_SPAET:
        if re.search(pat, k):
            return art, sub
    sub = _tok(k, SAMMEL)
    return ("12", sub) if sub else ("S", "")


#: Access cards, comp-boards, data drives and scrips: sub-type shown (set by katalog_bauen.py) -> sub-kind of "S".
#: Own sub-kinds, not "Hacking-/Zugangschip": players collect them, so the preset "Nur Wichtiges" keeps them.
KARTEN = {"Keycard": "Zugangskarte", "Comp-Board": "Comp-Board", "Data Drive": "Datenträger", "Scrip": "Scrip"}


def karten_typ(t: str, cls: str) -> str:
    """Sub-type to show for the game types RemovableChip and Currency, from the class name."""
    if t == "Currency":
        return "Scrip"
    if re.search(r"(?i)harddrive|_chip_", cls):
        return "Data Drive"
    if re.search(r"(?i)serverblade|compboard_(?!criptokey)", cls):
        return "Comp-Board"
    return "Keycard"


GRUPPE = {"waffe": _waffe, "ruestung": _ruestung, "essen": _essen, "werkzeug": _werkzeug,
          "komponente": _komponente, "sonstiges": _sonstiges}


def art_of(item: list, markt: dict) -> tuple[str, str]:
    """Kind and sub-kind (German) of a catalogue entry.

    Args:
        item: Catalogue entry [key, name EN, name DE, group, sub-type, size, grade, …].
        markt: Ware name (lower case) -> (ware type, illegal 0/1) from the trade data (data.json).

    Returns:
        (kind code from ARTEN, sub-kind from UNTERARTEN; '' = none).
    """
    key, en, g, u = item[0], item[1], item[3], item[4]
    if g == "paint":
        return "13", ""
    if g == "ressource":
        return _ressource(en, markt)
    return GRUPPE.get(g, _sonstiges)(key.lower(), u)


def markt_aus(data: dict) -> dict:
    """Ware types from the trade planner's data.json: name (lower case) -> (type, illegal)."""
    return {str(x["w"]).lower(): (x.get("t", ""), x.get("il", 0)) for x in data.get("wares") or []}


def wikelo_zutaten(wdata: dict) -> dict[str, int]:
    """Ingredient names of all Wikelo recipes (Wikelo planner data.json) -> number of recipes using them."""
    w = wdata.get("wikelo") or {}
    recipes = [e.get("recipe", "") for s in ("ships", "items", "currency_exchanges") for e in w.get(s) or []]
    recipes.append((w.get("intro_mission") or {}).get("recipe", ""))
    out: dict[str, int] = {}
    for r in recipes:
        for part in str(r).split(";"):
            m = re.match(r"\s*(\d+)x\s+(.+?)\s*$", part)
            if m:
                out[m.group(2)] = out.get(m.group(2), 0) + 1
    return out


def wikelo_keys(items: list, zutaten) -> set[str]:
    """Catalogue keys (lower case) whose English name is a Wikelo ingredient, without WIKELO_NICHT."""
    names = {str(n).lower() for n in zutaten}
    return {str(x[0]).lower() for x in items
            if str(x[1]).lower() in names and str(x[0]).lower() not in WIKELO_NICHT}


def annotate(items: list, markt: dict, wikelo: set[str]) -> None:
    """Set kind, sub-kind and Wikelo mark (positions 7, 8, 9) on every catalogue entry, in place."""
    for x in items:
        zweck = ZWECK.get(str(x[1]).lower())
        if zweck:
            x[3:5] = zweck[:2]
        art, sub = zweck[2:] if zweck else art_of(x, markt)
        del x[7:]
        x.extend([art, sub, 1 if str(x[0]).lower() in wikelo else 0])
    # The group may have changed; with equal names the class the game log names comes before the resource.
    items.sort(key=lambda x: (x[3], x[1].lower(), x[3] != "ressource" and str(x[0]).startswith("res:")))
