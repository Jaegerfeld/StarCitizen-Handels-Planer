# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       02.12.2026
# Geändert:       30.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Shop-Preise für den Lagerwert des Inventars (Stufe G5 des Konzepts
#   „Gegenstände“). Die Kaufangebote kommen direkt von UEX (items_prices_all),
#   je Gegenstand zählt das günstigste. UEX kennt den Gegenstand nur über UUID
#   und Namen; den Klassennamen (= Schlüssel im Gegenstands-Katalog) liefert die
#   Star-Citizen-Wiki-API (rund 14 s, 64 Seiten), fällt sie aus, deren Archiv
#   scunpacked-data (items.json). Antwortet UEX nicht, gelten die UEX-Angebote,
#   die die Wiki-API mitführt. Klappt beides nicht, gilt der zuletzt
#   gespeicherte Stand in gegenstaende_preise.json. Abgerufen wird bei jedem
#   Bau. Die Preise wandern in die Katalog-Datei, die Handels-Planer und
#   Cockpit ohnehin laden.
# =============================================================================
"""Shop prices of items (UEX, class names from the Star Citizen Wiki API or its archive) for the stock value."""
from __future__ import annotations

import json
import os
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
#: UEX price reports of all items (``item_uuid``, ``item_name``, ``price_buy``).
UEX = "https://api.uexcorp.space/2.0/items_prices_all"
#: Archive of the Wiki API's game data (used only when the Wiki API is down).
ARCHIV = "StarCitizenWiki/scunpacked-data"
UA = {"User-Agent": "sc-tools-handels-planer (github.com/Jaegerfeld)"}


def _get(url: str, timeout: int):
    """JSON from a URL (GitHub API with ``GITHUB_TOKEN`` if set, as the CI has one)."""
    h = dict(UA)
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and url.startswith("https://api.github.com/"):
        h["Authorization"] = f"Bearer {tok}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _add(out: dict[str, int], cls: str, price) -> None:
    """Keep the cheapest price above 0 per class name."""
    if cls and (price or 0) > 0:
        best = round(price)
        out[cls] = min(best, out.get(cls, best))


def wiki(timeout: int = 120) -> tuple[list[tuple[str, str, str]], dict[str, int]]:
    """All items of the Wiki API: who is who, and the UEX offers it attaches.

    Args:
        timeout: Seconds per request.

    Returns:
        ``([(uuid, name, class name), ...], {class name: cheapest price})``, class names in lower case.

    Raises:
        OSError: If a page cannot be fetched.
    """
    ids, out = [], {}
    page, last = 1, 1
    while page <= last:
        d = _get(f"{API}?{urllib.parse.urlencode({'limit': 200, 'page': page})}", timeout)
        last = int((d.get("meta") or {}).get("last_page") or 1)
        for it in d.get("data") or []:
            cls = str(it.get("class_name") or "").lower()
            ids.append((str(it.get("uuid") or "").lower(), str(it.get("name") or ""), cls))
            for p in (it.get("uex_prices") or {}).get("purchase") or []:
                _add(out, cls, p.get("price_buy"))
        page += 1
    return ids, out


def archiv(timeout: int = 300) -> list[tuple[str, str, str]]:
    """Who is who from the archive scunpacked-data (newest commit, ``items.json``, 73 MB).

    Returns:
        ``[(uuid, name, class name), ...]`` like :func:`wiki`.

    Raises:
        OSError, ValueError: If the archive cannot be read or looks wrong.
    """
    sha = _get(f"https://api.github.com/repos/{ARCHIV}/commits/master", 60)["sha"]
    raw = _get(f"https://raw.githubusercontent.com/{ARCHIV}/{sha}/items.json", timeout)
    ids = [(str(s.get("UUID") or "").lower(), str(s.get("Name") or ""), str(x.get("className") or "").lower())
           for x in raw if isinstance(x, dict) for s in [x.get("stdItem") or {}]]
    if len(ids) < 1000:
        raise ValueError(f"Archiv: nur {len(ids)} Gegenstände")
    return ids


def uex(ids: list[tuple[str, str, str]], timeout: int = 120) -> dict[str, int]:
    """Cheapest UEX purchase price per class name, straight from UEX.

    A report counts for the item with its UUID; reports without UUID count for every item of that
    name (as the Wiki API matches them).

    Args:
        ids: From :func:`wiki` or :func:`archiv`.
        timeout: Seconds for the request.

    Raises:
        OSError, ValueError: If UEX cannot be reached or answers with too few rows.
    """
    rows = _get(UEX, timeout).get("data") or []
    if len(rows) < 1000:
        raise ValueError(f"UEX: nur {len(rows)} Preise")
    by_uuid, by_name = {}, {}
    for u, n, c in ids:
        if c:
            if u:
                by_uuid[u] = c
            by_name.setdefault(n, set()).add(c)
    out: dict[str, int] = {}
    for r in rows:
        u = str(r.get("item_uuid") or "").lower()
        for c in [by_uuid[u]] if u in by_uuid else ([] if u else sorted(by_name.get(r.get("item_name") or "", ()))):
            _add(out, c, r.get("price_buy"))
    return out


#: Source of the prices of this build, for the build log: ``uex``, ``wiki`` or ``gespeichert``.
QUELLE = {"preise": "", "namen": ""}


def fetch(timeout: int = 120) -> dict[str, int]:
    """Prices from UEX with class names from the Wiki API, else its archive; without UEX the Wiki API's offers.

    Returns:
        ``{class name (lower case): price in aUEC}``, only items with a price above 0.

    Raises:
        OSError, ValueError: If neither way works.
    """
    try:
        ids, from_wiki = wiki(timeout)
        QUELLE["namen"] = "wiki"
    except (OSError, ValueError) as e:
        print(f"  Hinweis: Wiki-API nicht erreichbar ({e}), nehme die Klassennamen aus dem Archiv scunpacked-data.")
        ids, from_wiki = archiv(), None
        QUELLE["namen"] = "archiv"
    try:
        out = uex(ids, timeout)
        QUELLE["preise"] = "uex"
        return out
    except (OSError, ValueError) as e:
        if from_wiki is None:
            raise
        print(f"  Hinweis: UEX nicht erreichbar ({e}), nehme die UEX-Angebote aus der Wiki-API.")
        QUELLE["preise"] = "wiki"
        return from_wiki


def load(use_cache: bool = False) -> tuple[dict[str, int], str]:
    """Prices for the build: fresh (:func:`fetch`), else the last saved state.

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
        except (OSError, ValueError) as e:
            print(f"  Hinweis: Shop-Preise (UEX, Wiki-API, Archiv) nicht erreichbar, nehme den gespeicherten Stand: {e}")
    QUELLE["preise"] = "gespeichert"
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
