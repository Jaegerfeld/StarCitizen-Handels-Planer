# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       25.10.2026
# Geändert:       30.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Baut den SC Handels-Planer: eine einzelne, offline lauffähige HTML-Seite mit
#   Routen, allen Waren und den Ansichten je Verkaufs- und Kaufort, die Daten
#   eingebettet. Quelle sind die star-head.de-Community-Daten über
#   handel_core.fetch_all(); eigene Konsolen-Exporte des SC Screenshot-Auswerters
#   aus eigene_daten/ (und per --eigene) werden vorher eingearbeitet.
#   Erzeugt im Skript-Ordner:
#     SC_Handels_Planer.html          die App mit eingebetteten Daten
#     data.json                       derselbe Datenstand; der Knopf „Neuesten Stand
#                                     laden“ holt ihn zur Laufzeit von GitHub Pages
#     SC_Waren_Top_Handelsrouten.md   der Routen-Guide als Markdown
#     SC_Waren_Handelsuebersicht.xlsx nur mit --xlsx (braucht openpyxl)
#   Kopfzeile, Design und „Was ist neu?“-Dialog kommen aus kopfzeile.py und
#   sc_design.py (gemeinsam mit den anderen SC-Planern). Reiter „Fracht-Logbuch“:
#   Stammdaten aus UEX (logbuch_daten.py), Oberfläche in logbuch_seite.py; ist UEX
#   beim Bau nicht erreichbar, entsteht die Seite trotzdem. Reiter „Sitzungen“
#   (sitzungen_seite.py) liest die Spiel-Logs im Browser; Reiter „Ruf“
#   (ruf_seite.py) schätzt daraus den Ruf je Organisation mit der eingebetteten
#   Ruf-Tabelle ruf_tabelle.json (aus werkzeuge/spieldaten/ruf_bauen.py). „Aufs Handy“ (handy_seite.py)
#   überträgt Ruf und Logbuch per Link/QR-Code. Die Seite ruft star-head
#   nie selbst auf; aktuelle Daten kommen nur aus dem täglichen Build.
# =============================================================================
"""Build the trade planner page, data.json, the route guide and optionally the Excel file.

Usage:
  py handels_planer_bauen.py                 fetch from star-head and build
  py handels_planer_bauen.py --cache         use handel_cache.json / logbuch_cache.json (dev)
  py handels_planer_bauen.py --xlsx          also write the Excel overview
  py handels_planer_bauen.py --eigene <p>    merge an extra export file or folder
"""
import json
import pathlib
import sys
from datetime import datetime, timezone

import changelog_en as ce
import gegenstand_preise as gp
import handel_core as hc
import kopfzeile as kz
import logbuch_daten as lb
import sc_design as sd
from flotte import FLOTTE_JS
from gamelog_seite import GL_CSS, GL_HTML, GL_JS, GL_TAB
from handy_seite import HY_CSS, HY_HTML, HY_JS
from logbuch_seite import LB_CSS, LB_HTML, LB_JS, LB_TAB
from ruf_seite import RF_CSS, RF_HTML, RF_JS, RF_TAB
from sitzungen_seite import SZ_CSS, SZ_HTML, SZ_JS, SZ_TAB
from version import PATCH, VERSION

#: Script folder; all outputs are written here.
HERE = pathlib.Path(__file__).resolve().parent
#: The generated app with embedded data.
OUT_HTML = HERE / "SC_Handels_Planer.html"
#: Same data as the page; fetched by the in-app refresh button.
OUT_JSON = HERE / "data.json"
#: Item catalogue of the inventory (from gegenstaende_katalog.json), loaded by the page on first use.
KATALOG_JSON = HERE / "gegenstaende_katalog.json"
OUT_KATALOG = HERE / "gegenstaende_katalog.js"
#: Route guide as Markdown.
OUT_MD = HERE / "SC_Waren_Top_Handelsrouten.md"
#: Excel overview (only with --xlsx).
OUT_XLSX = HERE / "SC_Waren_Handelsuebersicht.xlsx"
#: Raw star-head data for offline development (--cache).
CACHE = HERE / "handel_cache.json"
#: Published data.json the page loads on "Load latest build".
DATA_URL = "https://jaegerfeld.github.io/StarCitizen-Handels-Planer/data.json"


def load_rows(use_cache):
    """Load price rows and summary from star-head or from the local cache.

    Args:
        use_cache: If True, read handel_cache.json when it exists; otherwise fetch from
            star-head and write the cache for the next run.

    Returns:
        Tuple (rows, summary) as from handel_core.fetch_all().

    Raises:
        urllib.error.URLError: If star-head is unreachable.
    """
    if use_cache and CACHE.exists():
        d = json.loads(CACHE.read_text(encoding="utf-8"))
        print(f"Rohdaten aus {CACHE.name} ({len(d['rows'])} Zeilen).")
        return d["rows"], d["summary"]
    rows, summary = hc.fetch_all()
    if use_cache:
        CACHE.write_text(json.dumps({"rows": rows, "summary": summary}, ensure_ascii=False), encoding="utf-8")
    return rows, summary


def num(v):
    """Return v if it is a number, else None (so JSON gets null instead of "")."""
    return v if isinstance(v, (int, float)) else None


#: Folder with private screenshot-evaluator exports (never part of the tracked page).
EIGENE_DIR = HERE / "eigene_daten"


def load_eigene(argv):
    """Collect entries from SC screenshot evaluator exports.

    Reads every *.json in eigene_daten/ plus any file or folder given with --eigene.
    Only files whose schema starts with "sc-konsole-export/" are used; unreadable
    files are reported on stderr and skipped.

    Args:
        argv: Command-line arguments.

    Returns:
        List of all export entries ("eintraege").
    """
    paths = []
    if EIGENE_DIR.is_dir():
        paths += sorted(EIGENE_DIR.glob("*.json"))
    for i, a in enumerate(argv):
        if a == "--eigene" and i + 1 < len(argv):
            p = pathlib.Path(argv[i + 1])
            paths += sorted(p.glob("*.json")) if p.is_dir() else [p]
    eintraege = []
    for p in paths:
        try:
            d = json.loads(p.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            print(f"  eigene Daten übersprungen ({p.name}): {e}", file=sys.stderr)
            continue
        if str(d.get("schema", "")).startswith("sc-konsole-export/"):
            eintraege += d.get("eintraege", [])
            print(f"  eigene Daten: {p.name} ({len(d.get('eintraege', []))} Einträge)")
    return eintraege


def build_data(rows, summary):
    """Build the compact data object embedded in the page and written to data.json.

    Commodities are stored once; price rows, routes and location records refer to them
    by index and use short keys to keep the page small. All evaluation comes from
    handel_core.

    Args:
        rows: Price rows (own data marked with quelle="eigene").
        summary: Per-commodity summary.

    Returns:
        Dict with schema, version, patch, build time, wares, rows, routes, bysell, bybuy,
        ships, bulk_min and routes_n.
    """
    idx = {s["ware"]: i for i, s in enumerate(summary)}
    wares = [{"w": s["ware"], "t": s["typ"], "il": 1 if s["illegal"] else 0, "bp": num(s.get("basePrice")),
              "kp": num(s.get("kaufPreis")), "ko": s.get("kaufOrt", ""), "ks": s.get("kaufSys", ""),
              "ki": num(s.get("kaufInv")), "vp": num(s.get("verkaufPreis")), "vo": s.get("verkaufOrt", ""),
              "vs": s.get("verkaufSys", ""), "m": num(s.get("marge")), "nk": s["nKauf"], "nv": s["nVerkauf"]}
             for s in summary]
    rws = [[idx[r["ware"]], 0 if r["art"] == "Kauf" else 1, r["preis"], r["shop"], r["ort"], r["system"],
            num(r.get("invScu")), r.get("container", ""), r.get("stand", ""), 1 if r.get("quelle") == "eigene" else 0]
           for r in rows]
    routes = {k: [idx[s["ware"]] for s in v] for k, v in hc.select_routes(summary).items()}
    bysell = [[x["vort"], x["sys"], idx[x["ware"]], x["vpreis"], x["kpreis"], x["kort"], x["ksys"], x["marge"], x["stand"]]
              for x in hc.by_sell_location(rows, summary)]
    bybuy = [[x["kort"], x["sys"], idx[x["ware"]], x["kpreis"], x["vpreis"], x["vort"], x["vsys"], x["marge"],
              num(x.get("inv")), x["stand"]] for x in hc.by_buy_location(rows, summary)]
    return {"schema": 1, "version": VERSION, "patch": PATCH, "source": "build",
            "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "wares": wares, "rows": rws, "routes": routes, "bysell": bysell, "bybuy": bybuy,
            "ships": hc.SHIPS, "bulk_min": hc.BULK_MIN_SCU, "routes_n": list(hc.ROUTES_N)}


def fill_header(html):
    """Insert the shared header, design CSS/JS, fonts, "What's new?" dialog and changelog.

    Args:
        html: The page template with its placeholders.

    Returns:
        The template with all kopfzeile.py / sc_design.py placeholders replaced.
    """
    b = kz.bi
    refresh = ('<button class="btn fh-btn" id="refreshBtn" type="button" title="Neuesten täglich gebauten Datenstand von GitHub laden / Load the latest daily data build from GitHub">'
               f'🔄 {b("Neuesten Stand laden (GitHub)", "Load latest build (GitHub)")}</button>')
    head = kz.header_html(
        "handel",
        eyebrow=("Handel · Waren · Routen", "Trade · Commodities · Routes"),
        title=("SC Handels-Planer", "SC Trade Planner"),
        lede=("Was kaufen, wo verkaufen, was bringt eine volle Ladung. Community-Daten von "
              "star-head.de – vor dem Kauf im Spiel gegenprüfen.",
              "What to buy, where to sell, what a full load earns. Community data from "
              "star-head.de – verify in game before buying."),
        version=VERSION, refresh=refresh, data='<span id="buildStat"></span>')
    html = html.replace("<!--FH_HEADER-->", head)
    html = html.replace("/*FH_CSS*/", kz.CSS + sd.CSS).replace("/*FH_JS*/", kz.JS + sd.JS)
    html = html.replace("<!--SD_FONTS-->", sd.FONTS)
    return html.replace("<!--FH_DIALOG-->", ce.whats_new("handel", VERSION, HERE))


def write_katalog(src: pathlib.Path = KATALOG_JSON, out: pathlib.Path = OUT_KATALOG, use_cache: bool = False) -> bool:
    """Write the item catalogue with the shop prices (G5) as a script next to the page (window.SC_KATALOG).

    Args:
        src: gegenstaende_katalog.json.
        out: The script to write.
        use_cache: Take the saved prices instead of asking UEX and the Wiki API.

    Returns:
        False if there is no catalogue.
    """
    if not src.exists():
        print(f"  WARNUNG: {src.name} fehlt, das Inventar arbeitet ohne Katalog.")
        return False
    prices, day = gp.load(use_cache)
    text = gp.katalog_mit_preisen(src.read_text(encoding="utf-8"), prices, day)
    q = {"uex": "UEX", "wiki": "UEX über die Wiki-API", "gespeichert": "gespeicherter Stand"}.get(gp.QUELLE["preise"], "?")
    if gp.QUELLE["namen"] == "archiv":
        q += ", Klassennamen aus dem Archiv scunpacked-data"
    print(f"  Katalog: {len(json.loads(text).get('preise') or {})} Gegenstände mit Shop-Preis (Stand {day or '–'}; {q}).")
    out.write_text("window.SC_KATALOG=" + text + ";\n", encoding="utf-8", newline="\n")
    return True


def main(argv):
    """Fetch, merge own data and write the page, data.json, Markdown and optional Excel.

    Args:
        argv: Command-line arguments (--cache, --xlsx, --eigene <path>).

    Returns:
        Exit code: 0 on success, 1 if star-head is unreachable.
    """
    use_cache = "--cache" in argv
    want_xlsx = "--xlsx" in argv
    try:
        rows, summary = load_rows(use_cache)
    except Exception as e:  # noqa: BLE001
        print(f"FEHLER: star-head nicht erreichbar: {e}", file=sys.stderr)
        return 1
    eigene = load_eigene(argv)
    if eigene:
        rows, summary = hc.merge_eigene(rows, summary, eigene)
    data = build_data(rows, summary)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    try:
        lb_data = lb.build(use_cache)
        lb_data["px"] = lb.price_index(lb_data["places"], data)
    except Exception as e:  # noqa: BLE001 - the page must still build without the ledger data
        print(f"WARNUNG: Logbuch-Stammdaten (UEX) nicht verfügbar: {e}", file=sys.stderr)
        lb_data = None
    lb_json = json.dumps(lb_data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = fill_header(HTML_TEMPLATE)
    ruf_path = HERE / "ruf_tabelle.json"
    ruf_json = ruf_path.read_text(encoding="utf-8").replace("</", "<\\/") if ruf_path.exists() else "null"
    html = (html.replace("/*LB_CSS*/", LB_CSS).replace("<!--LB_TAB-->\n", LB_TAB)
                .replace("<!--LB_HTML-->", LB_HTML + SZ_HTML + GL_HTML + RF_HTML + HY_HTML)
                .replace("/*LB_JS*/", FLOTTE_JS + LB_JS.replace("/*__LB__*/null", lb_json) + SZ_JS + GL_JS
                         + RF_JS.replace("/*__RUF__*/null", ruf_json)
                         + HY_JS.replace("__ONLINE__", DATA_URL.rsplit("/", 1)[0] + "/")))
    html = html.replace("/*SZ_CSS*/", SZ_CSS + GL_CSS + RF_CSS + HY_CSS).replace("<!--SZ_TAB-->\n", SZ_TAB + GL_TAB + RF_TAB)
    html = html.replace("/*__DATA__*/{}", payload).replace("__DATA_URL__", DATA_URL)
    OUT_HTML.write_text(html, encoding="utf-8")
    OUT_JSON.write_text(payload, encoding="utf-8")
    write_katalog(use_cache=use_cache)
    stamp = data["generated"][:10]
    OUT_MD.write_text(hc.routes_md(summary, stamp, PATCH), encoding="utf-8")
    print(f"Geschrieben: {OUT_HTML.name} ({OUT_HTML.stat().st_size // 1024} KB), {OUT_JSON.name}, {OUT_MD.name}")
    if want_xlsx:
        from handel_xlsx import build_xlsx
        build_xlsx(rows, summary, stamp, PATCH, OUT_XLSX)
        print(f"Geschrieben: {OUT_XLSX.name}")
    r = data["routes"]
    print(f"  {len(summary)} Waren, {len(rows)} Preiszeilen, Routen: {len(r['bulk'])} Bulk / "
          f"{len(r['legal'])} legal / {len(r['illegal'])} illegal.")
    if lb_data:
        print(f"  Logbuch: {len(lb_data['places'])} Orte, {len(lb_data['wares'])} Waren, "
              f"{len(lb_data['ships'])} Schiffe mit Laderaum.")
    return 0


# ============================================================ HTML template
#: Page template; placeholders are filled by fill_header() and main().
HTML_TEMPLATE = r"""<!DOCTYPE html>
<!-- SC Handels-Planer (SC Trade Planner) - generated by handels_planer_bauen.py, do not edit this file by hand -->
<html lang="de" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SC Handels-Planer</title>
<meta name="description" content="Star Citizen Handels-Planer: Top-Handelsrouten, Handelsübersicht aller Waren, Kauf-/Verkaufsorte, Laderaum-Rechner. Daten: star-head.de, täglich neu gebaut.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<!--SD_FONTS-->
<style>
  :root{
    --bg:#f4f6f8; --panel:#ffffff; --panel2:#eef1f5; --ink:#141922; --muted:#5a6472;
    --line:#d5dbe3; --accent:#0e7c86; --accent2:#c9822a; --ok:#2e8b57; --bad:#b3452f;
    --glow:rgba(14,124,134,.12); --shadow:0 2px 12px rgba(20,30,40,.08);
    --disp:'Rajdhani',system-ui,sans-serif; --body:'Exo 2',system-ui,sans-serif;
  }
  :root[data-theme="dark"]{
    --bg:#0a0e14; --panel:#121822; --panel2:#0e131c; --ink:#e8edf4; --muted:#8b97a8;
    --line:#243040; --accent:#3fd0dd; --accent2:#f0a94a; --ok:#57c98a; --bad:#e8785c;
    --glow:rgba(63,208,221,.12); --shadow:0 4px 22px rgba(0,0,0,.5);
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--body);font-size:15px;line-height:1.45;-webkit-font-smoothing:antialiased}
  .hazard{height:5px;background:repeating-linear-gradient(45deg,var(--accent2) 0 14px,transparent 14px 28px);opacity:.9}
  .wrap{max-width:1280px;margin:0 auto;padding:0 16px 60px}
  header{padding:22px 0 10px}
  .eyebrow{font-family:var(--disp);font-weight:600;letter-spacing:.24em;text-transform:uppercase;color:var(--accent);font-size:11px;margin:0 0 4px}
  h1{font-family:var(--disp);font-weight:800;font-size:clamp(22px,3.5vw,32px);margin:0;letter-spacing:.01em}
  .lede{color:var(--muted);margin:6px 0 0;font-size:14px}
  .toolbar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:14px 0 4px}
  .btn{font-family:var(--disp);font-weight:600;font-size:14px;letter-spacing:.04em;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:8px 14px;min-height:36px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:6px}
  .btn:hover{border-color:var(--accent);color:var(--accent)} .btn:disabled{opacity:.6;cursor:wait}
  .btn.swap{border-style:dashed}
  .stat{font-size:12.5px;color:var(--muted);margin-left:auto}
  .tabs{display:flex;gap:6px;flex-wrap:wrap;margin:14px 0 0;border-bottom:1px solid var(--line)}
  .tab{font-family:var(--disp);font-weight:700;font-size:15px;letter-spacing:.03em;padding:10px 16px;min-height:40px;border:1px solid transparent;border-bottom:none;border-radius:8px 8px 0 0;background:transparent;color:var(--muted);cursor:pointer}
  .tab[aria-selected="true"]{background:var(--panel);color:var(--accent);border-color:var(--line)}
  .panel{background:var(--panel);border:1px solid var(--line);border-top:none;border-radius:0 0 12px 12px;box-shadow:var(--shadow);padding:16px}
  .filters{display:flex;gap:10px;flex-wrap:wrap;align-items:end;margin:0 0 12px}
  .filters label{display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--muted)}
  .chk{display:flex;gap:4px;align-items:center;margin:0;padding:0 10px;min-height:36px;border:1px solid var(--line);border-radius:8px;background:var(--panel2)}
  .chk legend{float:left;font-size:12px;color:var(--muted);padding:0;margin-right:6px}
  .chk label{flex-direction:row;align-items:center;gap:5px;font-size:14px;color:var(--ink);padding:6px 6px;cursor:pointer;min-height:36px}
  .chk input{width:16px;height:16px;margin:0;accent-color:var(--accent)}
  .filters input,.filters select{font-family:var(--body);font-size:14px;background:var(--panel2);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:7px 10px;min-height:36px}
  .filters input[type=search]{min-width:220px}
  .filters input[type=number]{width:90px}
  .grp{display:flex;gap:10px;align-items:end;padding:8px 10px;border:1px solid var(--line);border-radius:10px;background:var(--panel2)}
  .grp .ttl{font-family:var(--disp);font-weight:700;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);align-self:center}
  h2{font-family:var(--disp);font-weight:700;font-size:18px;margin:18px 0 2px}
  .sub{color:var(--muted);font-size:13px;margin:0 0 8px}
  .tablewrap{overflow-x:auto;border:1px solid var(--line);border-radius:10px;margin:0 0 6px}
  table{width:100%;border-collapse:collapse;font-size:13.5px;min-width:700px}
  th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}
  th{font-family:var(--disp);font-weight:700;font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);background:var(--panel2);white-space:nowrap;position:sticky;top:0}
  th.sortable{cursor:pointer} th.sortable:hover{color:var(--accent)} th .arr{font-size:10px;margin-left:3px}
  td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
  td.m{font-weight:700;color:var(--ok)}
  .own{display:inline-block;font-family:var(--disp);font-size:11px;font-weight:700;letter-spacing:.06em;color:var(--accent2);border:1px solid var(--accent2);border-radius:20px;padding:0 7px;margin-left:4px;vertical-align:middle}
  tr:last-child td{border-bottom:none}
  tr.row{cursor:pointer} tr.row:hover td{background:var(--glow)} tr.row[aria-expanded="true"] td{background:var(--glow)}
  .ill{display:inline-block;font-size:11px;font-weight:700;border-radius:20px;padding:0 8px;border:1px solid var(--bad);color:var(--bad);margin-left:6px;vertical-align:middle}
  a.plk{color:inherit;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;text-decoration-color:color-mix(in srgb,var(--accent) 60%,transparent);display:inline-block;padding:3px 0;min-height:24px}
  a.plk:hover{color:var(--accent);text-decoration-thickness:2px} a.plk:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:3px}
  .sys{display:inline-block;font-size:11px;color:var(--muted);border:1px solid var(--line);border-radius:6px;padding:0 6px;margin-left:5px;vertical-align:middle}
  .warn{color:var(--accent2);font-size:11.5px;white-space:nowrap}
  .detail td{background:var(--panel2)} .detail .inner{display:grid;grid-template-columns:1fr 1fr;gap:14px} .detail h4{margin:0 0 6px;font-family:var(--disp);font-size:14px;color:var(--accent)}
  .detail table{min-width:0;font-size:12.5px} .detail th{position:static}
  @media (max-width:800px){.detail .inner{grid-template-columns:1fr}}
  .empty{padding:18px;color:var(--muted);text-align:center}
  .empty button{margin-left:8px}
  .toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:var(--ink);color:var(--bg);padding:10px 16px;border-radius:10px;font-size:14px;opacity:0;transition:.2s;pointer-events:none;z-index:9}
  .toast.show{opacity:1}
  footer{margin-top:28px;color:var(--muted);font-size:12.5px;border-top:1px solid var(--line);padding-top:14px}
  footer a{color:var(--accent)}
  .en{display:none} [data-lang="en"] .de{display:none} [data-lang="en"] .en{display:revert}
  .hide{display:none!important}
  .grp{flex-wrap:wrap}
  @media(max-width:600px){.grp{width:100%}.grp label,.grp select,.grp input{min-width:0}.tabs{gap:2px}.tab{padding:8px 10px;font-size:14px}.tablewrap table{font-size:13px}.tablewrap td,.tablewrap th{padding:6px 7px}}
/*LB_CSS*/
/*SZ_CSS*/
/*FH_CSS*/
</style>
</head>
<body>
<div class="hazard"></div>
<div class="wrap">
<!--FH_HEADER-->

  <div class="tabs" role="tablist">
    <button class="tab" role="tab" data-view="routes" aria-selected="true"><span class="de">Routen</span><span class="en">Routes</span></button>
    <button class="tab" role="tab" data-view="wares" aria-selected="false"><span class="de">Alle Waren</span><span class="en">All commodities</span></button>
    <button class="tab" role="tab" data-view="sell" aria-selected="false"><span class="de">Nach Verkaufsort</span><span class="en">By sell location</span></button>
    <button class="tab" role="tab" data-view="buy" aria-selected="false"><span class="de">Nach Kaufort</span><span class="en">By buy location</span></button>
<!--LB_TAB-->
<!--SZ_TAB-->
  </div>

  <!-- Routes -->
  <section class="panel" id="view-routes">
    <div class="filters">
      <div class="grp">
        <span class="ttl"><span class="de">Laderaum</span><span class="en">Cargo</span></span>
        <label><span class="de">Schiff</span><span class="en">Ship</span><select id="ship"></select></label>
        <label>SCU<input type="number" id="scu" min="1" max="100000" step="1"></label>
      </div>
      <label><span class="de">Kauf in System</span><span class="en">Buy in system</span><select id="rKs"></select></label>
      <label><span class="de">Verkauf in System</span><span class="en">Sell in system</span><select id="rVs"></select></label>
      <label><span class="de">Suche (Ware/Ort)</span><span class="en">Search (commodity/place)</span><input type="search" id="rQ" placeholder="z. B. Gold, Levski"></label>
    </div>
    <div id="routes"></div>
  </section>

  <!-- All commodities -->
  <section class="panel hide" id="view-wares">
    <div class="filters">
      <label><span class="de">Suche</span><span class="en">Search</span><input type="search" id="wQ" placeholder="Ware, Ort …"></label>
      <label><span class="de">Typ</span><span class="en">Type</span><select id="wTyp"></select></label>
      <label><span class="de">Legal</span><span class="en">Legal</span><select id="wLeg"><option value="all" data-i18n="all">alle</option><option value="legal" data-i18n="legalOnly">nur legal</option><option value="illegal" data-i18n="illegalOnly">nur illegal</option></select></label>
      <label><span class="de">Kauf in System</span><span class="en">Buy in system</span><select id="wKs"></select></label>
      <label><span class="de">Verkauf in System</span><span class="en">Sell in system</span><select id="wVs"></select></label>
    </div>
    <p class="sub"><span class="de">Zeile anklicken: alle Kauf- und Verkaufsorte der Ware. Bester Kauf = günstigster Ort mit Bestand; bester Verkauf = teuerster Ort.</span><span class="en">Click a row: all buy and sell locations. Best buy = cheapest place with stock; best sell = highest-paying place.</span></p>
    <div id="wares"></div>
  </section>

  <!-- By sell location -->
  <section class="panel hide" id="view-sell">
    <div class="filters">
      <label><span class="de">Suche (Ort/Ware)</span><span class="en">Search (place/commodity)</span><input type="search" id="sQ"></label>
      <label><span class="de">Verkaufsort</span><span class="en">Sell location</span><select id="sOrt"></select></label>
      <fieldset class="chk" id="sSys"><legend><span class="de">Systeme</span><span class="en">Systems</span></legend></fieldset>
    </div>
    <p class="sub"><span class="de">Eine Zeile je Verkaufsort und Ware: Verkaufspreis dort gegen den besten Kaufort der Ware. Spaltenköpfe anklicken zum Sortieren (z. B. Marge, Stand, Ort).</span><span class="en">One row per sell location and commodity: sell price there vs. the commodity's best buy place. Click column headers to sort (e.g. margin, date, place).</span></p>
    <div id="sell"></div>
  </section>

  <!-- By buy location -->
  <section class="panel hide" id="view-buy">
    <div class="filters">
      <label><span class="de">Suche (Ort/Ware)</span><span class="en">Search (place/commodity)</span><input type="search" id="bQ"></label>
      <label><span class="de">Kaufort</span><span class="en">Buy location</span><select id="bOrt"></select></label>
      <fieldset class="chk" id="bSys"><legend><span class="de">Systeme</span><span class="en">Systems</span></legend></fieldset>
    </div>
    <p class="sub"><span class="de">Eine Zeile je Kaufort und Ware: Kaufpreis und Bestand dort gegen den besten Verkaufsort der Ware. Spaltenköpfe anklicken zum Sortieren (z. B. Marge, Stand, Ort).</span><span class="en">One row per buy location and commodity: buy price and stock there vs. the commodity's best sell place. Click column headers to sort (e.g. margin, date, place).</span></p>
    <div id="buy"></div>
  </section>

<!--LB_HTML-->
  <footer>
    <p><span class="de">Downloads: </span><span class="en">Downloads: </span><a href="SC_Waren_Handelsuebersicht.xlsx">Excel</a> · <a href="SC_Waren_Top_Handelsrouten.md"><span class="de">Routen</span><span class="en">Routes</span> (Markdown)</a> · <a href="data.json">data.json</a> <span class="de">(nur in der Online-Version)</span><span class="en">(online version only)</span></p>
    <p><span class="de">Marge/SCU = bester Verkaufs- − bester Kaufpreis, ohne Sprit, Zeit und Risiko. Preise sind community-gepflegt und teils Tage alt („Stand"). Illegale Waren nur an versteckten Konsolen; Scan = Verlust + CrimeStat.</span><span class="en">Margin/SCU = best sell − best buy price, excluding fuel, time and risk. Prices are community-maintained and may be days old ("as of"). Illegal goods only at hidden terminals; a scan means loss + CrimeStat.</span></p>
    <p><span class="de">Quellen: </span><span class="en">Sources: </span><a href="https://star-head.de" target="_blank" rel="noopener">star-head.de</a> · <a href="https://uexcorp.space" target="_blank" rel="noopener">UEX</a> · <a href="https://api.star-citizen.wiki" target="_blank" rel="noopener">Star Citizen Wiki API</a> <span class="de">(fällt sie aus, aus deren Archiv</span><span class="en">(if it is down, from its archive)</span> <a href="https://github.com/StarCitizenWiki/scunpacked-data" target="_blank" rel="noopener">scunpacked-data</a><span class="de">)</span> · <span class="de">Spieldaten von Star Citizen</span><span class="en">Star Citizen game data</span> · <a href="https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/QUELLEN.md" target="_blank" rel="noopener"><span class="de">alle Quellen</span><span class="en">all sources</span></a> · <a href="https://github.com/Jaegerfeld/StarCitizen-Handels-Planer" target="_blank" rel="noopener">GitHub</a></p>
    <p><span class="de">This site is not endorsed by or affiliated with the Cloud Imperium or Roberts Space Industries group of companies. All game content and materials are copyright Cloud Imperium Rights LLC and Cloud Imperium Rights Ltd. Star Citizen®, Squadron 42®, Roberts Space Industries®, and Cloud Imperium® are registered trademarks of Cloud Imperium Rights LLC. All rights reserved. Alle Angaben ohne Gewähr.</span><span class="en">This site is not endorsed by or affiliated with the Cloud Imperium or Roberts Space Industries group of companies. All game content and materials are copyright Cloud Imperium Rights LLC and Cloud Imperium Rights Ltd. Star Citizen®, Squadron 42®, Roberts Space Industries®, and Cloud Imperium® are registered trademarks of Cloud Imperium Rights LLC. All rights reserved. No guarantee.</span></p>
  </footer>
</div>
<div class="toast" id="toast"></div>
<script>
/* ---------- Data and storage ---------- */
// RAW is the data set embedded at build time; DATA_URL points to the daily build on GitHub Pages.
const RAW = /*__DATA__*/{};
const DATA_URL = '__DATA_URL__';
const LS = {theme:'sc_handel_theme', lang:'sc_handel_lang', raw:'sc_handel_raw_v1', ship:'sc_handel_ship'};
const root=document.documentElement;
// Read a JSON value from localStorage; null if missing or storage is blocked.
function load(k){try{const v=localStorage.getItem(k);return v?JSON.parse(v):null;}catch(e){return null;}}
// Write a JSON value to localStorage; ignores blocked storage.
function save(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}
// Until a language has been chosen, follow the browser: German for German browsers, English for all others.
let LANG = load(LS.lang) || (/^de/i.test(navigator.language||'')?'de':'en');
if(LANG!=='en') LANG='de';
// UI strings per language (data, not comments).
const I18N = {
  de:{all:'alle',legalOnly:'nur legal',illegalOnly:'nur illegal',allSys:'alle Systeme',custom:'eigener Wert',
      ware:'Ware',buyAt:'Kaufen bei',buy:'~Kauf',sellAt:'Verkaufen bei',sell:'~Verk.',margin:'Marge/SCU',perLoad:'Gewinn/Ladung',cost:'Einsatz/Ladung',stock:'Bestand',
      typ:'Typ',sellPlace:'Verkaufsort',buyPlace:'Kaufort',allPlaces:'alle Orte',bestBuy:'Bester Kauf',bestSell:'Bester Verkauf',nPlaces:'#Orte',place:'Ort',price:'Preis',asOf:'Stand',cont:'Container',
      bulk:'Top legale Bulk-Routen',bulkSub:'Kauf-Bestand ≥ {n} SCU – Ware in Menge kaufbar, die praktikablen Frachtrouten.',
      legal:'Höchste Margen insgesamt',legalSub:'Inkl. Nischen- und Kleinmengen – teils nur in Kleinstmengen handelbar, Bestand prüfen.',
      illegal:'Illegale Routen',illegalSub:'Hohe Marge, hohes Risiko. Nur an versteckten Konsolen / Outlaw-Stationen.',
      plkTip:'Im Fracht-Logbuch öffnen',stockLow:'Bestand < Laderaum',noRows:'Keine Ware passt zu den Filtern.',reset:'Filter zurücksetzen',
      own:'eigene Daten',buyPlaces:'Kauforte (günstigster zuerst)',sellPlaces:'Verkaufsorte (teuerster zuerst)',illegalTag:'illegal',
      refOk:'Neuester Stand geladen.',refSame:'Du hast bereits den neuesten Stand.',refErr:'GitHub nicht erreichbar – bestehende Daten bleiben.',loading:'⏳ lädt…',
      built:'gebaut',github:'GitHub-Stand',patch:'Patch',goods:'Waren',prices:'Preiszeilen',goodsN:'Waren',rowsN:'Zeilen'},
  en:{all:'all',legalOnly:'legal only',illegalOnly:'illegal only',allSys:'all systems',custom:'custom',
      ware:'Commodity',buyAt:'Buy at',buy:'~Buy',sellAt:'Sell at',sell:'~Sell',margin:'Margin/SCU',perLoad:'Profit/load',cost:'Outlay/load',stock:'Stock',
      typ:'Type',sellPlace:'Sell location',buyPlace:'Buy location',allPlaces:'all places',bestBuy:'Best buy',bestSell:'Best sell',nPlaces:'#Places',place:'Place',price:'Price',asOf:'As of',cont:'Container',
      bulk:'Top legal bulk routes',bulkSub:'Buy stock ≥ {n} SCU – available in quantity, the practical cargo routes.',
      legal:'Highest margins overall',legalSub:'Incl. niche and small quantities – some only tradable in tiny amounts, check stock.',
      illegal:'Illegal routes',illegalSub:'High margin, high risk. Only at hidden terminals / outlaw stations.',
      plkTip:'Open in the cargo ledger',stockLow:'stock < cargo',noRows:'No commodity matches the filters.',reset:'Reset filters',
      own:'own data',buyPlaces:'Buy places (cheapest first)',sellPlaces:'Sell places (highest first)',illegalTag:'illegal',
      refOk:'Latest build loaded.',refSame:'You already have the latest build.',refErr:'GitHub unreachable – keeping current data.',loading:'⏳ loading…',
      built:'built',github:'GitHub build',patch:'Patch',goods:'commodities',prices:'price rows',goodsN:'commodities',rowsN:'rows'}
};
// Translate key k into the current language, filling {placeholders} from v.
function t(k,v){let s=(I18N[LANG][k]??I18N.de[k]??k);if(v)for(const x in v)s=s.replace('{'+x+'}',v[x]);return s;}
// Format a number rounded to whole aUEC in the locale of the current language; "–" for null.
function fmt(n){return n==null?'–':Math.round(n).toLocaleString(LANG==='de'?'de-DE':'en-US');}
// Escape text for safe insertion into HTML.
function esc(s){return String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
// Shorthand for document.querySelector.
const $=s=>document.querySelector(s);
// Show a short message at the bottom of the page for 2.6 s.
let toastT=null;function toast(m){const e=$('#toast');e.textContent=m;e.classList.add('show');clearTimeout(toastT);toastT=setTimeout(()=>e.classList.remove('show'),2600);}

/* ---------- Data (embedded or cached GitHub build) ---------- */
// Use the cached GitHub build if it has the same schema, else the embedded data.
function loadRaw(){const c=load(LS.raw);return (c&&c.schema===RAW.schema&&c.wares)?c:RAW;}
let D=loadRaw();
let SYS=[], TYPS=[];
// Make d the active data set and refill all filter options and the build status line.
function ingest(d){
  D=d; SYS=[...new Set(d.wares.flatMap(w=>[w.ks,w.vs]).filter(Boolean))].sort();
  TYPS=[...new Set(d.wares.map(w=>w.t).filter(Boolean))].sort();
  for(const id of ['rKs','rVs','wKs','wVs']) fillSel($('#'+id),SYS,t('allSys'));
  for(const id of ['sSys','bSys']) fillChk($('#'+id),SYS);
  fillSel($('#wTyp'),TYPS,t('all'));
  fillSel($('#sOrt'),[...new Set(d.bysell.map(r=>r[0]))].sort((a,b)=>a.localeCompare(b)),t('allPlaces'));
  fillSel($('#bOrt'),[...new Set(d.bybuy.map(r=>r[0]))].sort((a,b)=>a.localeCompare(b)),t('allPlaces'));
  $('#buildStat').textContent=(d.source==='refresh'?t('github'):t('built'))+' '+d.generated+' · '+t('patch')+' '+d.patch+' · '+d.wares.length+' '+t('goodsN')+' · '+d.rows.length+' '+t('prices')+(d.rows.some(r=>r[9])?' · '+d.rows.filter(r=>r[9]).length+' '+t('own'):'');
}
// Fill a system checkbox group, keeping ticked boxes; no box ticked means all systems.
function fillChk(box,items){const cur=new Set(chkVals(box));box.querySelectorAll('label').forEach(l=>l.remove());box.insertAdjacentHTML('beforeend',items.map(x=>`<label><input type="checkbox" value="${esc(x)}"${cur.has(x)?' checked':''}>${esc(x)}</label>`).join(''));}
// Return the values of the ticked checkboxes in a group.
function chkVals(box){return [...box.querySelectorAll('input:checked')].map(i=>i.value);}
// Fill a select with a leading "all" option, keeping the current choice if still present.
function fillSel(sel,items,first){const cur=sel.value;sel.innerHTML='<option value="">'+esc(first)+'</option>'+items.map(x=>`<option value="${esc(x)}">${esc(x)}</option>`).join('');if([...sel.options].some(o=>o.value===cur))sel.value=cur;}
// Commodity by index (rows and location records store the index, not the name).
const W=i=>D.wares[i];
// Badge marking an illegal commodity.
function illTag(w){return w.il?` <span class="ill">${t('illegalTag')}</span>`:'';}
// Badge with the star system name.
function sysTag(s){return s?` <span class="sys">${esc(s)}</span>`:'';}

/* ---------- Cargo hold ---------- */
// Fill the ship select, restore the saved ship/SCU and wire both inputs to re-render routes.
function shipSetup(){
  const sel=$('#ship'); sel.innerHTML=D.ships.map(([n,s],i)=>`<option value="${i}">${esc(n)} (${s} SCU)</option>`).join('')+`<option value="custom">${t('custom')}</option>`;
  const p=load(LS.ship)||{i:0,scu:D.ships[0][1]};
  sel.value=p.i; $('#scu').value=p.scu;
  sel.addEventListener('change',()=>{if(sel.value!=='custom')$('#scu').value=D.ships[+sel.value][1];saveShip();renderRoutes();});
  $('#scu').addEventListener('input',()=>{sel.value='custom';saveShip();renderRoutes();});
}
// Remember the chosen ship and SCU.
function saveShip(){save(LS.ship,{i:$('#ship').value,scu:+$('#scu').value||0});}
// Current cargo size in SCU (never negative).
function scuNow(){return Math.max(0,+$('#scu').value||0);}

/* ---------- Places as links into the cargo ledger (since 1.54.0) ---------- */
// A shop or place text ("Admin Office (Endgame)") with its system becomes a link when the cargo ledger knows the
// place: the ledger's own list (LB.places, this page) or, inside the cockpit, the list the cockpit hands over
// (D.lbplaces). Same matching as the ledger's shopPlace: the place of that system whose name is in the text, or
// starts with the text's last part; the longest name wins. Unknown places stay plain text.
const PLK={};
function plPlaces(){return (typeof LB!=='undefined'&&LB.places&&LB.places.length)?LB.places:(D.lbplaces||[]);}
function plLoc(text,sys){const k=text+'|'+sys; if(k in PLK) return PLK[k]; const norm=s=>String(s||'').toLowerCase().replace(/[^a-z0-9]/g,'');
  const all=norm(text), last=norm(String(text).split(' - ').pop().replace(/^.*\(([^()]*)\)\s*$/,'$1')); let best=null;
  for(const p of plPlaces()){if(sys&&p.sys!==sys) continue; const n=norm(p.n); if(!n) continue;
    if((all.includes(n)||(last.length>=4&&n.startsWith(last)))&&(!best||p.n.length>best.n.length)) best=p;}
  // Spelling slips in the price data ("Sheperd´s Rest" for "Shepherd's Rest"): one letter off, names of 8+ letters.
  if(!best) for(const p of plPlaces()){if(sys&&p.sys!==sys) continue; const n=norm(p.n); if(n.length>=8&&(near1(all,n)||near1(last,n))){best=p; break;}}
  return PLK[k]=best?'p:'+best.id:null;}
// True when a and b differ by at most one inserted, removed or changed letter.
function near1(a,b){if(a===b) return true; if(Math.abs(a.length-b.length)>1) return false; let i=0,j=0,d=0;
  while(i<a.length&&j<b.length){if(a[i]===b[j]){i++;j++;continue;} if(++d>1) return false; if(a.length>b.length) i++; else if(b.length>a.length) j++; else {i++;j++;}}
  return d+(a.length-i)+(b.length-j)<=1;}
function plk(text,sys){const loc=plLoc(text,sys); return loc?`<a class="plk" href="#" data-loc="${esc(loc)}" title="${esc(t('plkTip'))}">${esc(text)}</a>`:esc(text);}

/* ---------- Routes ---------- */
// Render one route table: filter by system and search, cap at n rows, compute outlay and
// profit per load and warn when the buy stock is below the cargo size.
function routeTable(ids,n,scu){
  const q=($('#rQ').value||'').trim().toLowerCase(), ks=$('#rKs').value, vs=$('#rVs').value;
  const list=ids.map(W).filter(w=>(!ks||w.ks===ks)&&(!vs||w.vs===vs)&&(!q||(w.w+' '+w.ko+' '+w.vo).toLowerCase().includes(q))).slice(0,n);
  if(!list.length) return `<div class="empty">${t('noRows')}<button class="btn" type="button" data-reset="r">${t('reset')}</button></div>`;
  const rows=list.map(w=>{
    const low=w.ki!=null&&scu>w.ki;
    return `<tr><td><b>${esc(w.w)}</b>${illTag(w)}</td><td>${plk(w.ko,w.ks)}${sysTag(w.ks)}</td><td class="num">${fmt(w.kp)}</td><td>${plk(w.vo,w.vs)}${sysTag(w.vs)}</td><td class="num">${fmt(w.vp)}</td><td class="num m">${fmt(w.m)}</td><td class="num">${fmt(w.kp*scu)}</td><td class="num"><b>${fmt(w.m*scu)}</b>${low?` <span class="warn" title="${t('stockLow')}">⚠ ${fmt(w.ki)} SCU</span>`:''}</td></tr>`;}).join('');
  return `<div class="tablewrap"><table><thead><tr><th>${t('ware')}</th><th>${t('buyAt')}</th><th class="num">${t('buy')}</th><th>${t('sellAt')}</th><th class="num">${t('sell')}</th><th class="num">${t('margin')}</th><th class="num">${t('cost')}</th><th class="num">${t('perLoad')}</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}
// Render the three route sections (bulk, highest margin, illegal).
function renderRoutes(){
  const scu=scuNow(), [nb,nl,ni]=D.routes_n;
  $('#routes').innerHTML=
    `<h2>🏆 ${t('bulk')}</h2><p class="sub">${t('bulkSub',{n:D.bulk_min})}</p>${routeTable(D.routes.bulk,nb,scu)}`+
    `<h2>💰 ${t('legal')}</h2><p class="sub">${t('legalSub')}</p>${routeTable(D.routes.legal,nl,scu)}`+
    `<h2>🕶️ ${t('illegal')}</h2><p class="sub">${t('illegalSub')}</p>${routeTable(D.routes.illegal,ni,scu)}`;
}

/* ---------- All commodities ---------- */
let wSort={k:'m',dir:-1}, wOpen=null;
// Render the commodity table with filters, sortable columns and the opened detail row.
function renderWares(){
  const q=($('#wQ').value||'').trim().toLowerCase(), typ=$('#wTyp').value, leg=$('#wLeg').value, ks=$('#wKs').value, vs=$('#wVs').value;
  let list=D.wares.map((w,i)=>({w,i})).filter(({w})=>(!typ||w.t===typ)&&(leg==='all'||(leg==='illegal')===!!w.il)&&(!ks||w.ks===ks)&&(!vs||w.vs===vs)&&(!q||(w.w+' '+w.t+' '+w.ko+' '+w.vo).toLowerCase().includes(q)));
  const k=wSort.k, dir=wSort.dir;
  list.sort((a,b)=>{const x=a.w[k],y=b.w[k];if(x==null&&y==null)return 0;if(x==null)return 1;if(y==null)return -1;return (typeof x==='string'?x.localeCompare(y):x-y)*dir;});
  if(!list.length){$('#wares').innerHTML=`<div class="empty">${t('noRows')}<button class="btn" type="button" data-reset="w">${t('reset')}</button></div>`;return;}
  // Sortable header cell with the current sort arrow.
  const th=(key,label,num)=>`<th class="sortable${num?' num':''}" data-sort="${key}">${label}${wSort.k===key?`<span class="arr">${dir<0?'▼':'▲'}</span>`:''}</th>`;
  const rows=list.map(({w,i})=>`<tr class="row" data-i="${i}" aria-expanded="${wOpen===i}"><td><b>${esc(w.w)}</b>${illTag(w)}</td><td>${esc(w.t)}</td><td class="num">${fmt(w.kp)}</td><td>${plk(w.ko,w.ks)}${sysTag(w.ks)}</td><td class="num">${w.ki==null?'–':fmt(w.ki)}</td><td class="num">${fmt(w.vp)}</td><td>${plk(w.vo,w.vs)}${sysTag(w.vs)}</td><td class="num m">${fmt(w.m)}</td><td class="num">${w.nk}/${w.nv}</td></tr>`+(wOpen===i?detailRow(i):'')).join('');
  $('#wares').innerHTML=`<div class="tablewrap"><table><thead><tr>${th('w',t('ware'))}${th('t',t('typ'))}${th('kp',t('bestBuy'),1)}<th>${t('place')}</th>${th('ki',t('stock'),1)}${th('vp',t('bestSell'),1)}<th>${t('place')}</th>${th('m',t('margin'),1)}<th class="num">${t('nPlaces')}</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}
// Detail row of commodity i: all buy places (cheapest first) and sell places (highest first).
function detailRow(i){
  const rs=D.rows.filter(r=>r[0]===i), buys=rs.filter(r=>r[1]===0).sort((a,b)=>a[2]-b[2]), sells=rs.filter(r=>r[1]===1).sort((a,b)=>b[2]-a[2]);
  // Price table for one side; withInv adds the stock column.
  const tbl=(lst,withInv)=>lst.length?`<table><thead><tr><th>${t('place')}</th><th class="num">${t('price')}</th>${withInv?`<th class="num">${t('stock')}</th>`:''}<th>${t('cont')}</th><th>${t('asOf')}</th></tr></thead><tbody>${lst.map(r=>`<tr><td>${plk(r[3],r[5])}${r[4]&&r[4]!==r[3]?' <span class="sys">'+esc(r[4])+'</span>':''}${sysTag(r[5])}</td><td class="num">${fmt(r[2])}</td>${withInv?`<td class="num">${r[6]==null?'–':fmt(r[6])}</td>`:''}<td>${esc(r[7])}</td><td>${esc(r[8])}${r[9]?` <span class="own">${t('own')}</span>`:''}</td></tr>`).join('')}</tbody></table>`:`<p class="sub">–</p>`;
  return `<tr class="detail"><td colspan="9"><div class="inner"><div><h4>${t('buyPlaces')}</h4>${tbl(buys,true)}</div><div><h4>${t('sellPlaces')}</h4>${tbl(sells,false)}</div></div></td></tr>`;
}

/* ---------- By location: one row per place and commodity, sortable ---------- */
// Column definition: k = sort key (index in the record or 'w' for the commodity name),
// l = label key, num = numeric, m = margin style, f = cell renderer.
const SELL_COLS=[{k:0,l:'sellPlace',f:r=>plk(r[0],r[1])+sysTag(r[1])},{k:'w',l:'ware',f:r=>`<b>${esc(W(r[2]).w)}</b>${illTag(W(r[2]))}`},{k:3,l:'sell',num:1,f:r=>fmt(r[3])},{k:4,l:'buy',num:1,f:r=>fmt(r[4])},{k:5,l:'buyAt',f:r=>plk(r[5],r[6])+sysTag(r[6])},{k:7,l:'margin',num:1,m:1,f:r=>fmt(r[7])},{k:8,l:'asOf',f:r=>esc(r[8])}];
const BUY_COLS=[{k:0,l:'buyPlace',f:r=>plk(r[0],r[1])+sysTag(r[1])},{k:'w',l:'ware',f:r=>`<b>${esc(W(r[2]).w)}</b>${illTag(W(r[2]))}`},{k:3,l:'buy',num:1,f:r=>fmt(r[3])},{k:8,l:'stock',num:1,f:r=>r[8]==null?'–':fmt(r[8])},{k:4,l:'sell',num:1,f:r=>fmt(r[4])},{k:5,l:'sellAt',f:r=>plk(r[5],r[6])+sysTag(r[6])},{k:7,l:'margin',num:1,m:1,f:r=>fmt(r[7])},{k:9,l:'asOf',f:r=>esc(r[9])}];
// Current sort column and direction per location view.
const locSort={sell:{k:7,dir:-1},buy:{k:7,dir:-1}};
// Sort value of a location record: commodity name for 'w', otherwise the field at index k.
function locVal(r,k){return k==='w'?W(r[2]).w:r[k];}
// Render a location view: filter by systems, place and search, sort, then build the table.
function renderLoc(id,recs,cols,qId,ortId,sysId){
  const q=($('#'+qId).value||'').trim().toLowerCase(), ort=$('#'+ortId).value, sys=new Set(chkVals($('#'+sysId)));
  const list=recs.filter(r=>(!sys.size||sys.has(r[1]))&&(!ort||r[0]===ort)&&(!q||(r[0]+' '+W(r[2]).w+' '+r[5]).toLowerCase().includes(q)));
  if(!list.length){$('#'+id).innerHTML=`<div class="empty">${t('noRows')}<button class="btn" type="button" data-reset="${id}">${t('reset')}</button></div>`;return;}
  const st=locSort[id], k=st.k, dir=st.dir;
  list.sort((a,b)=>{const x=locVal(a,k),y=locVal(b,k);if(x==null&&y==null)return 0;if(x==null)return 1;if(y==null)return -1;const c=(typeof x==='string')?x.localeCompare(y):x-y;return c!==0?c*dir:(b[7]-a[7]);});
  const head=cols.map(c=>`<th class="sortable${c.num?' num':''}" data-lsort="${id}:${c.k}">${t(c.l)}${k===c.k?`<span class="arr">${dir<0?'▼':'▲'}</span>`:''}</th>`).join('');
  const body=list.map(r=>'<tr>'+cols.map(c=>`<td class="${c.m?'num m':(c.num?'num':'')}">${c.f(r)}</td>`).join('')+'</tr>').join('');
  $('#'+id).innerHTML=`<p class="sub">${list.length} ${t('rowsN')}</p><div class="tablewrap"><table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}
// Render the "by sell location" view.
function renderSell(){renderLoc('sell',D.bysell,SELL_COLS,'sQ','sOrt','sSys');}
// Render the "by buy location" view.
function renderBuy(){renderLoc('buy',D.bybuy,BUY_COLS,'bQ','bOrt','bSys');}

/*LB_JS*/
/* ---------- Views / events ---------- */
const VIEWS={routes:renderRoutes,wares:renderWares,sell:renderSell,buy:renderBuy,ledger:()=>LB.render(),sessions:()=>SZ.render(),gamelog:()=>GL.render(),rep:()=>RF.render()};
// Switch to tab v and render it.
function showView(v){document.querySelectorAll('.tab').forEach(b=>b.setAttribute('aria-selected',b.dataset.view===v));for(const k in VIEWS)$('#view-'+k)?.classList.toggle('hide',k!==v);VIEWS[v]();}
document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>showView(b.dataset.view)));
// Re-render the visible view (after language or data changes).
function rerenderAll(){for(const k in VIEWS){const el=$('#view-'+k);if(el&&!el.classList.contains('hide'))VIEWS[k]();}}
// Filter inputs re-render their view, debounced by 130 ms.
let deb=null;
for(const [id,fn] of [['rQ',renderRoutes],['rKs',renderRoutes],['rVs',renderRoutes],['wQ',renderWares],['wTyp',renderWares],['wLeg',renderWares],['wKs',renderWares],['wVs',renderWares],['sQ',renderSell],['sOrt',renderSell],['sSys',renderSell],['bQ',renderBuy],['bOrt',renderBuy],['bSys',renderBuy]]){
  const el=$('#'+id); el.addEventListener(el.tagName==='INPUT'&&el.type!=='checkbox'?'input':'change',()=>{clearTimeout(deb);deb=setTimeout(fn,130);});
}
// Delegated clicks: reset filters, sort location views, sort commodities, open/close a detail row.
document.addEventListener('click',e=>{
  // A place link opens that place in the cargo ledger: here directly, inside the cockpit via its cargo area.
  const pl=e.target.closest('a.plk'); if(pl){e.preventDefault(); const loc=pl.dataset.loc;
    if(window.Cockpit&&Cockpit.open) Cockpit.open('loc',loc); else if(typeof LB!=='undefined'&&LB.openLoc) LB.openLoc(loc); return;}
  const rs=e.target.closest('[data-reset]'); if(rs){const v=rs.dataset.reset; const ids={r:['rQ','rKs','rVs'],w:['wQ','wTyp','wLeg','wKs','wVs'],sell:['sQ','sOrt','sSys'],buy:['bQ','bOrt','bSys']}[v]||[]; ids.forEach(i=>{const el=$('#'+i);if(el.classList.contains('chk'))el.querySelectorAll('input').forEach(c=>c.checked=false);else el.value=el.id==='wLeg'?'all':'';}); rerenderAll(); return;}
  const lth=e.target.closest('th[data-lsort]'); if(lth){const [id,kk]=lth.dataset.lsort.split(':'); const k=kk==='w'?'w':+kk; const st=locSort[id]; locSort[id]= st.k===k?{k,dir:-st.dir}:{k,dir:(k==='w'||k===0||k===5)?1:-1}; (id==='sell'?renderSell:renderBuy)(); return;}
  const th=e.target.closest('th[data-sort]'); if(th){const k=th.dataset.sort; wSort= wSort.k===k?{k,dir:-wSort.dir}:{k,dir:(k==='w'||k==='t')?1:-1}; renderWares(); return;}
  const tr=e.target.closest('tr.row'); if(tr){const i=+tr.dataset.i; wOpen=wOpen===i?null:i; renderWares();}
});
// Header buttons: toggle theme; switch language and rebuild all texts.
$('#themeBtn').addEventListener('click',()=>{const n=root.getAttribute('data-theme')==='dark'?'light':'dark';root.setAttribute('data-theme',n);save(LS.theme,n);});
$('#langBtn').addEventListener('click',e=>{const lb=e.target.closest('[data-lang]');if(!lb||lb.dataset.lang===LANG)return;LANG=lb.dataset.lang;save(LS.lang,LANG);root.setAttribute('data-lang',LANG);root.setAttribute('lang',LANG);ingest(D);shipSetup();rerenderAll();});
// Load the latest data.json built on GitHub (daily 05:00 UTC) and cache it.
async function refresh(){
  // The browser never calls star-head directly; it only reads the daily build from GitHub Pages.
  const btn=$('#refreshBtn'); if(btn.dataset.busy)return; btn.dataset.busy='1'; btn.disabled=true;
  try{
    const r=await fetch(DATA_URL,{cache:'no-store'}); if(!r.ok)throw new Error('HTTP '+r.status);
    const g=await r.json(); if(!g||g.schema!==RAW.schema||!Array.isArray(g.wares)||!g.wares.length)throw new Error('schema');
    if(g.generated===D.generated){toast(t('refSame'));return;}
    g.source='refresh'; save(LS.raw,g); ingest(g); shipSetup(); rerenderAll(); toast(t('refOk'));
  }catch(e){toast(t('refErr'));}
  finally{btn.dataset.busy='';btn.disabled=false;}
}
$('#refreshBtn').addEventListener('click',refresh);
// Right-click on the refresh button drops the cached build and returns to the embedded data.
$('#refreshBtn').addEventListener('contextmenu',e=>{e.preventDefault();try{localStorage.removeItem(LS.raw);}catch(x){}ingest(RAW);shipSetup();rerenderAll();toast(t('built')+' '+RAW.generated);});

/* ---------- Init ---------- */
// Apply saved theme and language, then render the routes tab.
(function init(){
  const th=load(LS.theme); if(th)root.setAttribute('data-theme',th);
  root.setAttribute('data-lang',LANG); root.setAttribute('lang',LANG);
  ingest(D); shipSetup(); showView('routes');
})();
/*FH_JS*/
</script>
<!--FH_DIALOG-->
</body>
</html>
"""

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
