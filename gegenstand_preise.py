# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       02.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Shop-Preise für den Lagerwert des Inventars (Stufe G5 des Konzepts
#   „Gegenstände“). Die Star-Citizen-Wiki-API führt je Gegenstand den
#   Klassennamen (= Schlüssel im Gegenstands-Katalog) und die Kaufangebote,
#   die UEX meldet. Je Gegenstand zählt das günstigste Angebot. Abgerufen wird
#   bei jedem Bau (rund 14 s, 64 Seiten); klappt das nicht, gilt der zuletzt
#   gespeicherte Stand in gegenstaende_preise.json. Die Preise wandern in die
#   Katalog-Datei, die Handels-Planer und Cockpit ohnehin laden.
# =============================================================================
"""Shop prices of items (Star Citizen Wiki API, UEX offers) for the inventory's stock value."""
from __future__ import annotations

import json
import pathlib
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
#: Last fetched prices, used when the API cannot be reached.
CACHE = HERE / "gegenstaende_preise.json"
#: Effect of material quality on crafted ship parts (copy from the Bauplan-Planer, rebuilt there on each patch).
QUALITY = HERE / "qualitaet_spiel.json"
API = "https://api.star-citizen.wiki/api/items"
UA = {"User-Agent": "sc-tools-handels-planer (github.com/Jaegerfeld)"}


def fetch(timeout: int = 120) -> dict[str, int]:
    """Fetch all items and keep the cheapest UEX purchase price per class name.

    Args:
        timeout: Seconds per request.

    Returns:
        ``{class name (lower case): price in aUEC}``, only items with a price above 0.

    Raises:
        OSError: If a page cannot be fetched.
    """
    out: dict[str, int] = {}
    page, last = 1, 1
    while page <= last:
        q = urllib.parse.urlencode({"limit": 200, "page": page})
        with urllib.request.urlopen(urllib.request.Request(f"{API}?{q}", headers=UA), timeout=timeout) as r:
            d = json.loads(r.read().decode("utf-8"))
        last = int((d.get("meta") or {}).get("last_page") or 1)
        for it in d.get("data") or []:
            cls = str(it.get("class_name") or "").lower()
            prices = [p.get("price_buy") or 0 for p in (it.get("uex_prices") or {}).get("purchase") or []]
            prices = [p for p in prices if p > 0]
            if cls and prices:
                best = round(min(prices))
                out[cls] = min(best, out.get(cls, best))
        page += 1
    return out


def load(use_cache: bool = False) -> tuple[dict[str, int], str]:
    """Prices for the build: fresh from the API, else the last saved state.

    Args:
        use_cache: Take the saved state without asking the API (development).

    Returns:
        ``(prices, date)``; empty and ``""`` if there is neither.
    """
    if not use_cache:
        try:
            prices = fetch()
            if prices:
                day = time.strftime("%Y-%m-%d")
                CACHE.write_text(json.dumps({"stand": day, "preise": dict(sorted(prices.items()))},
                                            ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
                return prices, day
        except OSError as e:
            print(f"  Hinweis: Shop-Preise (Wiki-API) nicht erreichbar, nehme den gespeicherten Stand: {e}")
    try:
        o = json.loads(CACHE.read_text(encoding="utf-8"))
        return dict(o.get("preise") or {}), str(o.get("stand") or "")
    except (OSError, ValueError):
        return {}, ""


def katalog_mit_preisen(kat_text: str, prices: dict[str, int], day: str) -> str:
    """The catalogue JSON with the shop prices of its items added (``preise``, ``preise_stand``), and with the quality
    data of craftable ship parts (``quali``: patch, muster, teile by class name); without the file the inventory
    offers no fields for crafted parts.

    Args:
        kat_text: Content of gegenstaende_katalog.json.
        prices: From :func:`load`.
        day: Date of the prices.

    Returns:
        Compact JSON text.
    """
    kat = json.loads(kat_text)
    keys = {str(x[0]).lower() for x in kat.get("items") or []}
    kat["preise"] = {k: v for k, v in prices.items() if k in keys}
    kat["preise_stand"] = day
    try:
        q = json.loads(QUALITY.read_text(encoding="utf-8"))
        kat["quali"] = {"patch": q["patch"], "muster": q["muster"],
                        "teile": {t[2].lower(): [t[0], t[1], t[3]] for t in q["teile"].values() if t[2].lower() in keys}}
    except (OSError, ValueError, IndexError) as e:
        print(f"  Hinweis: {QUALITY.name} fehlt oder ist unlesbar, das Inventar kennt keine gecrafteten Teile: {e}")
    return json.dumps(kat, ensure_ascii=False, separators=(",", ":"))
