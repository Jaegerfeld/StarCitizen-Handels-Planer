# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       28.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Baut die Stream-Deck-Taste FUND als importierbares Profil
#   (.streamDeckProfile) je Stream-Deck-Modell, für das Rekorder-Paket
#   (Ordner StreamDeck/). Die Taste ist eine Multi-Aktion nur aus Bordmitteln
#   des Stream Deck (kein Plugin):
#     Strg+Alt+Umschalt+F → 200 ms → Enter → 1000 ms → Text „/showlocation“
#     → 300 ms → Enter
#   Die Fund-Taste sagt dem Rekorder (ab 3.1.1), dass die folgende
#   /showlocation ein Fund ist (positionen.py).
#
#   Die Schritte sind Roberts erprobter Taste (Stream Deck + XL, 24.12.2026)
#   nachgebaut; Geräte-Seriennummern und eigene Kennungen sind nicht enthalten.
#   Format: Profil-Paket Fassung 3.0 wie die Profile, die Elgato selbst
#   mitliefert (StreamDeck/DefaultProfiles, Plugin-Profile ab 7.3):
#   package.json + Profiles/<UUID>.sdProfile/…
#
#   Aufruf:  python werkzeuge/streamdeck_fund.py   (schreibt werkzeuge/streamdeck/)
# =============================================================================
"""Build the Stream Deck key FUND as an importable profile per Stream Deck model."""
from __future__ import annotations

import io
import json
import uuid
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "streamdeck"
ICON = OUT / "FUND_Taste.png"
NAME = "SC Nyx I – FUND"
#: File suffix -> device model id as Stream Deck writes it (ids from the profiles of the StarDeck plugin).
MODELLE = {
    "Stream_Deck_MK2": "20GBA9901",
    "Stream_Deck_XL": "20GAT9901",
    "Stream_Deck_Plus": "20GBD9901",
    "Stream_Deck_Plus_XL": "20GBX9901",
    "Stream_Deck_Mini": "20GAI9901",
    "Stream_Deck_Neo": "20GBJ9901",
    "Stream_Deck_Mobile": "VSD/WiFi",
    "Stream_Deck_Virtual": "UI Stream Deck",
}
#: Models with dials (Encoder controller) or an info bar (Neo controller).
ENCODER = {"20GBD9901", "20GBX9901"}
NEO = {"20GBJ9901"}
#: package.json: app version the package claims to come from (as in Elgato's own packages from 7.3 on;
#: tested here with Stream Deck 8.0) and the built-in plugins the key uses.
APP_VERSION = "7.3.0.22513"
PLUGINS = ["com.elgato.streamdeck.multiactions", "com.elgato.streamdeck.system.hotkey",
           "com.elgato.streamdeck.system.text"]
#: Fixed namespace, so every build gives the same ids (reproducible files).
NS = uuid.UUID("6f1d3c52-9a7e-4b0e-8f61-2b4f0c9a1d11")

_LEER = {"KeyModifiers": 0, "QTKeyCode": 33554431, "VKeyCode": -1}


def _id(*teile: str) -> str:
    return str(uuid.uuid5(NS, "/".join(teile)))


def _hotkey(aid: str, mods: int, qt: int, vk: int) -> dict:
    return {"ActionID": aid, "LinkedTitle": True, "Name": "Hotkey",
            "Plugin": {"Name": "Activate a Key Command", "UUID": "com.elgato.streamdeck.system.hotkey", "Version": "1.0"},
            "Resources": None, "Settings": {"Coalesce": True, "Hotkeys": [{"KeyModifiers": mods, "QTKeyCode": qt, "VKeyCode": vk}] + [dict(_LEER)] * 3},
            "State": 0, "States": [{}], "UUID": "com.elgato.streamdeck.system.hotkey"}


def _pause(aid: str, ms: int) -> dict:
    return {"ActionID": aid, "LinkedTitle": True, "Name": "Delay",
            "Plugin": {"Name": "Multi Action", "UUID": "com.elgato.streamdeck.multiactions", "Version": "1.0"},
            "Resources": None, "Settings": {"delay": ms}, "State": 0, "States": [{}],
            "UUID": "com.elgato.streamdeck.multiactions.delay"}


def _text(aid: str, text: str) -> dict:
    return {"ActionID": aid, "LinkedTitle": True, "Name": "Text",
            "Plugin": {"Name": "Text", "UUID": "com.elgato.streamdeck.system.text", "Version": "1.0"},
            "Resources": None, "Settings": {"Hotkey": dict(_LEER), "isSendingEnter": False, "isTypingMode": False, "pastedText": text},
            "State": 0, "States": [{}], "UUID": "com.elgato.streamdeck.system.text"}


def taste(modell: str, bild: str) -> dict:
    """The multi action FUND (same steps and timing as the tested key)."""
    i = lambda n: _id(modell, "schritt", str(n))  # noqa: E731
    enter = (262144, 16777220, 13)
    schritte = [_hotkey(i(1), 7, 70, 70), _pause(i(2), 200), _hotkey(i(3), *enter), _pause(i(4), 1000),
                _text(i(5), "/showlocation"), _pause(i(6), 300), _hotkey(i(7), *enter)]
    return {"ActionID": _id(modell, "taste"), "Actions": [{"Actions": schritte}], "LinkedTitle": True, "Name": "Multi Action",
            "Plugin": {"Name": "Multi Action", "UUID": "com.elgato.streamdeck.multiactions", "Version": "1.0"},
            "Resources": None, "Settings": {}, "State": 0,
            "States": [{"Image": bild, "ShowTitle": False}],  # "FUND" is part of the picture
            "UUID": "com.elgato.streamdeck.multiactions.routine"}


def profil(modell: str) -> bytes:
    """One .streamDeckProfile (zip) for a device model."""
    pid, seite, start = _id(modell, "profil"), _id(modell, "seite"), _id(modell, "start")
    root = f"{pid.upper()}.sdProfile"
    bild = "Images/FUND.png"

    def ctrl(actions):
        c = [{"Actions": actions, "Type": "Keypad"}]
        if modell in ENCODER:
            c.append({"Actions": None, "Type": "Encoder"})
        if modell in NEO:
            c.append({"Actions": None, "Type": "Neo"})
        return c

    manifest = {"Device": {"Model": modell, "UUID": ""}, "Name": NAME,
                "Pages": {"Current": "00000000-0000-0000-0000-000000000000", "Default": start, "Pages": [seite]},
                "Version": "3.0"}
    seite_m = {"Controllers": ctrl({"0,0": taste(modell, bild)}), "Icon": "", "Name": "FUND"}
    start_m = {"Controllers": ctrl(None), "Icon": "", "Name": ""}
    paket = {"AppVersion": APP_VERSION, "DeviceModel": modell, "DeviceSettings": None, "FormatVersion": 1,
             "OSType": "Windows", "OSVersion": "10.0.26200", "RequiredPlugins": PLUGINS}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        def put(name: str, data: bytes | None = None) -> None:
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 28, 0, 0, 0))
            if data is None:  # folder entry, as in the packages Stream Deck writes
                z.writestr(info, b"")
                return
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
        dump = lambda d: json.dumps(d, ensure_ascii=False, indent=2).encode()  # noqa: E731
        put("package.json", dump(paket))
        put("Profiles/")
        put(f"Profiles/{root}/")
        put(f"Profiles/{root}/manifest.json", dump(manifest))
        put(f"Profiles/{root}/Profiles/")
        for pg, m in ((start, start_m), (seite, seite_m)):
            put(f"Profiles/{root}/Profiles/{pg.upper()}/")
            put(f"Profiles/{root}/Profiles/{pg.upper()}/Images/")
            put(f"Profiles/{root}/Profiles/{pg.upper()}/manifest.json", dump(m))
        put(f"Profiles/{root}/Profiles/{seite.upper()}/{bild}", ICON.read_bytes())
    return buf.getvalue()


def main() -> int:
    OUT.mkdir(exist_ok=True)
    for name, modell in MODELLE.items():
        ziel = OUT / f"SC_FUND_{name}.streamDeckProfile"
        ziel.write_bytes(profil(modell))
        print(ziel.relative_to(HERE.parent))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
