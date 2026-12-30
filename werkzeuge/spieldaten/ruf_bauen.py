# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       05.12.2026
# Geändert:       19.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Baut die Ruf-Tabelle (ruf_tabelle.json) aus den Spieldaten von Star
#   Citizen statt aus den Anmerkungen der Community-Übersetzung. Je Auftrag
#   der Auftragsgeneratoren (Game2.dcb, libs/foundry/records/contracts/
#   contractgenerator) stehen dort Titel- und Textschlüssel, Organisation und
#   Rufleiter, Ruf-Betrag, Mindeststufe und Bauplan-Belohnung.
#
#   Ergebnis (Entscheidungen E1–E6 des Konzepts Ruf v2, 05.12.2026):
#     missions   Titel -> [[Organisation, XP, XP, Mindest-XP|None, Textschlüssel,
#                Name der Mindeststufe [EN, DE]|None, Leiter der Mindeststufe,
#                Leiter des Rufs], …]; die beiden Leiter-Felder sind leer, wenn
#                es die Leiter der Organisation ist (Ling: Freischaltung über
#                die Transport-Leiter). Titel der Spieldaten ersetzen die alten;
#                alte Titel ohne Gegenstück bleiben stehen.
#     contracts  Auftrags-ID (= contractDefinitionId im Game.log, die letzten
#                8 Hex-Ziffern ohne Bindestriche) -> [Titel-Nr. in ctitles,
#                [[Organisation, XP, Leiter ('' = die der Organisation)], …],
#                Mindest-XP|None, Bauplan 0/1]
#     ctitles    Titel der Aufträge (Liste, auf die contracts zeigt)
#     norep      Auftrags-IDs ohne Ruf für die Tabelle
#     names      Auftragsname (debugName, auch im Game.log) -> Auftrags-ID,
#                für Logs älterer Patches, deren IDs es nicht mehr gibt
#     ladders    Organisation -> [[XP, Rang], …] (E1: Schwellen aus den
#                Spieldaten, Leiter der Organisation laut `scopes`)
#     sladders   weitere Leitern, auf die Aufträge zahlen oder über die sie
#                freigeschaltet werden: Leiter -> {"n": [DE, EN], "r": [[XP, Rang], …]}
#     drift      Organisation -> [[XP, Verfall, Stunden], …] (E3, nur Anzeige)
#     penalties  Titel -> [[Organisation, Abzug], …] (E5, nur Warnung)
#     snames     Leiter -> [DE, EN]: Überschrift im mobiGlas (Sprachdatei des
#                Spiels; Ansehen = mobiGlas_Reputation_Standing)
#     stiles0    Leiter -> Kacheln vor dem ersten Rang („Nicht berechtigt“),
#                belegt durch Roberts Screenshots vom 05.12.2026
#     sshown     Organisation -> [Leiter]: zweite Leitern, die das mobiGlas
#                zeigt, ohne dass ein Auftrag der Spieldaten darauf einzahlt
#                (Foxwell: Security, Roberts Screenshots vom 19.12.2026)
#     okeys      Organisation -> Textschlüssel ihres Namens; damit erkennt der
#                Screenshot-Abgleich auch übersetzte Namen aus der Sprachdatei
#                des Spielers („Vereinten Ressourcenarbeiter“, Robert 30.12.2026)
#     scopes, tiles0  wie bisher (Roberts mobiGlas-Screenshots vom 21.11.2026;
#                Northrock seit 05.12.2026 Kopfgeldjagd, die oben steht; die
#                Gilden von 5.0 seit 19.12.2026 auf reputationscope_guild:
#                Mercenary Guild per Screenshot belegt, Interstellar Transport
#                Guild, United Resource Workers und Academy of Science nur aus
#                den Spieldaten, im mobiGlas noch nicht gesehen)
#   Die Zuordnung Organisation -> Leiter (scopes) bleibt bei den Screenshots;
#   ebenso die Ausnahmen in FEST (Shubin ohne Elite). Rangnamen: die englischen
#   der Spieldaten (Eigennamen stets im Original, Robert 10.12.2026). Ruf auf einer
#   zweiten Leiter zählt getrennt (E2). Die verborgene Leiter „affinity“ (E4),
#   Abzüge (E5) und Organisationen ohne Rangleiter in der Tabelle (E6: Ruto,
#   Tar Pits) bleiben aus der Schätzung; das Skript nennt sie.
#
#   Dazu schreibt es missionstexte_en.json: die englischen Missionsbeschreibungen
#   (Wortlaut © CIG) zu den Textschlüsseln der Tabelle, für den Reiter „Ruf“
#   (Robert 15.12.2026). --nur-texte schreibt nur diese Datei.
#
#   Aufruf (bei jedem neuen Patch einmal, dann die JSON committen):
#     py werkzeuge/spieldaten/ruf_bauen.py --p4k "F:\...\StarCitizen\LIVE\Data.p4k"
#     py werkzeuge/spieldaten/ruf_bauen.py --ordner "E:\ssc data\_claude_extrakt"
#       (Ordner mit Game2.dcb und global_en.ini)
#
#   Benötigt: Python 3.14+ (für die p4k).
# =============================================================================
"""Build the reputation table (ruf_tabelle.json) from Star Citizen's game data."""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import dcb as dcbmod  # noqa: E402

OUT = ROOT / "ruf_tabelle.json"
#: English mission descriptions of the missions in the table (text © CIG), shown in the Reputation tab.
OUT_TEXTS = ROOT / "missionstexte_en.json"
GEN_DIR = "/contracts/contractgenerator/"
#: Markup removed from titles, the same as ruf_daten.norm_title and normT in the page.
RE_TAGS = re.compile(r"<[^>]+>|\[BP\]\*?|\*")


def norm_title(title: str) -> str:
    """Title as it is compared with the log: markup removed, spaces collapsed."""
    return re.sub(r"\s+", " ", RE_TAGS.sub(" ", title)).strip()


def ini(text: str) -> dict[str, str]:
    """Key (lower case, without @) -> value of a global.ini."""
    out = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.lower().split(",")[0].lstrip("\ufeff")] = v
    return out


class Reader:
    """Record access on top of dcb.DCB: references, arrays and polymorphic pointers."""

    def __init__(self, db):
        self.db = db
        self.recs = list(db.records())
        self.by_guid = {r["guid"]: r for r in self.recs}
        self._cache: dict[str, dict | None] = {}

    def rec(self, ref) -> dict | None:
        """Record dict of a reference value, or None."""
        if isinstance(ref, tuple) and ref and ref[0] == "ref":
            return self.by_guid.get(ref[1])
        return None

    def obj(self, ref) -> dict | None:
        """Values of the record a reference points to (cached)."""
        r = self.rec(ref)
        if not r:
            return None
        if r["guid"] not in self._cache:
            self._cache[r["guid"]] = self.db.read(r["struct"], r["inst"])
        return self._cache[r["guid"]]

    def fname(self, ref) -> str | None:
        """File name (without folder and .xml) of the record a reference points to."""
        r = self.rec(ref)
        return r["file"].rsplit("/", 1)[-1][:-4] if r else None

    def items(self, v, depth: int = 2, named: bool = False) -> list:
        """Elements of an array value: dicts for structs and pointers (with named: (struct name, dict)),
        ref tuples for references."""
        if not (isinstance(v, tuple) and v and v[0] == "arr"):
            return []
        db = self.db
        _, t, cnt, first, psi = v
        out = []
        for i in range(cnt):
            if t == 0x10:
                out.append(db.read(psi, first + i, depth))
            elif t in (0x110, 0x210):
                p, s = db.arr["st" if t == 0x110 else "w"]
                si, ii = struct.unpack_from("<II", db.d, p + (first + i) * s)
                if si != 0xFFFFFFFF:
                    o = db.read(si, ii, depth)
                    out.append((db.bstr(db.structs[si][0]), o) if named else o)
            elif t == 0x310:
                p, s = db.arr["r"]
                out.append(("ref", dcbmod.guid(db.d[p + (first + i) * s + 4:p + (first + i) * s + 20])))
        return out


class Contracts:
    """Reads the contracts of the contract generators with what they pay for completing them."""

    #: Fields a sub-contract ("…_Hard_2") takes from its parent when it does not set them itself.
    INHERIT = ("name", "title", "desc", "rep", "bp", "min", "minname", "minscope")

    def __init__(self, rd: Reader, en: dict[str, str], de: dict[str, str] | None = None):
        self.rd, self.en, self.de = rd, en, de or {}
        self.out: dict[str, dict] = {}
        #: Rank record (guid) -> ladder it belongs to.
        # rank record -> all ladders that list it (hauling and two delivery ladders share their ranks)
        self.scope_of: dict[str, set] = {}
        for sc, lad in scope_ladders(rd, en).items():
            for g in lad["guids"]:
                self.scope_of.setdefault(g, set()).add(sc)

    def amount(self, ref):
        """Reputation amount of a reward record."""
        return (self.rd.obj(ref) or {}).get("reputationAmount")

    def on_complete(self, v) -> bool:
        """Whether a result applies when the mission is completed. missionResults is a row of five flags;
        the first one is set on 2,773 of 2,874 reputation results with a positive amount (counted 05.12.2026,
        4.10.3) and is read as "complete" (assumption). No flag set at all: applies always (10 results)."""
        if not (isinstance(v, tuple) and v and v[0] == "arr" and v[1] == 0x1 and v[2]):
            return True
        p, sz = self.rd.db.arr["bool"]
        flags = [self.rd.db.d[p + (v[3] + i) * sz] for i in range(v[2])]
        return bool(flags[0]) or not any(flags)

    def standing(self, ref) -> tuple:
        """Minimum rank of a contract: (XP threshold, [name EN, name DE], ladders listing the rank) or (None, None, None)."""
        o = self.rd.obj(ref)
        if not o:
            return None, None, None
        k = str(o.get("displayName") or "").lstrip("@").lower()
        r = self.rd.rec(ref)
        return (o.get("minReputation"), ((self.en.get(k, "").strip(), self.de.get(k, "").strip()) if k else None),
                self.scope_of.get(r["guid"], set()) if r else set())

    def params(self, c: dict) -> tuple[str, str]:
        """Title (English text) and description key (lower case) of a contract."""
        title = desc = ""
        for sp in self.rd.items((c.get("paramOverrides") or {}).get("stringParamOverrides")):
            if not isinstance(sp, dict):
                continue
            key = str(sp.get("value") or "").lstrip("@").lower()
            if sp.get("param") == "Title":
                title = self.en.get(key, "")
            elif sp.get("param") == "Description":
                desc = key
        return title, desc

    def results(self, c: dict) -> tuple[list, bool]:
        """Reputation paid for completing (faction file, scope file, amount) and whether a blueprint is paid."""
        cres = c.get("contractResults") or {}
        items = self.rd.items(cres.get("contractResults"), depth=4, named=True) if isinstance(cres, dict) else []
        rep, bp = [], False
        for name, cr in items:
            bp = bp or name == "BlueprintRewards"
            ra = cr.get("contractResultReputationAmounts") if isinstance(cr, dict) else None
            if isinstance(ra, dict) and ra.get("reward") and self.on_complete(cr.get("missionResults")):
                rep.append((self.rd.fname(ra.get("factionReputation")), self.rd.fname(ra.get("reputationScope")),
                            self.amount(ra.get("reward"))))
        return rep, bp

    @staticmethod
    def min_scope(gscope, mscope) -> str | None:
        """Ladder of the minimum rank: the generator's ladder if it lists the rank, else the ladder that does.
        Eckhart contracts come from a generator on Eckhart's ladder but ask for a contractor rank (800 XP)."""
        if not mscope or gscope in mscope:
            return gscope
        return sorted(mscope)[0]  # several ladders without the generator's: first by name (reported by merge)

    def walk(self, c, par: dict | None = None, gscope: str | None = None) -> None:
        """One contract and its sub-contracts. gscope: ladder of the generator; the minimum rank is checked on it
        (rank records are shared by several ladders, e.g. hauling and delivery, so the record alone is ambiguous)."""
        if not isinstance(c, dict):
            return
        title, desc = self.params(c)
        rep, bp = self.results(c)
        mn, mname, mscope = self.standing(c.get("minStanding"))
        e = {"name": c.get("debugName"), "title": title, "desc": desc, "rep": rep, "bp": bp,
             "min": mn, "minname": mname, "minscope": self.min_scope(gscope, mscope) if mn is not None else None}
        # Without an own minimum the sub-contract inherits rank and ladder of its parent together
        if par:
            for k in self.INHERIT:
                if not e[k] and e[k] != 0:
                    e[k] = par[k]
        if c.get("id"):
            self.out[c["id"]] = e
        for sub in self.rd.items(c.get("subContracts")):
            self.walk(sub, e, gscope)

    def all(self) -> dict:
        """``{id: {"name", "title", "desc", "rep": [(faction file, scope file, amount)], "min", "minname", "bp"}}``."""
        for r in self.rd.recs:
            if GEN_DIR not in r["file"]:
                continue
            o = self.rd.db.read(r["struct"], r["inst"])
            for g in self.rd.items(o.get("generators")):
                if isinstance(g, dict):
                    gscope = self.rd.fname(g.get("reputationScope"))
                    for key in ("contracts", "introContracts", "legacyContracts"):
                        for c in self.rd.items(g.get(key)):
                            self.walk(c, None, gscope)
        return self.out


def build(rd: Reader, en: dict[str, str], de: dict[str, str] | None = None) -> dict:
    """All contracts of the contract generators with the reputation they pay (see Contracts.all)."""
    return Contracts(rd, en, de).all()


def org_names(rd: Reader, en: dict[str, str]) -> dict[str, str]:
    """Faction file name -> English display name ("factionreputation_lawful_lingfamilyhauling" -> Ling Family Hauling)."""
    out = {}
    for r in rd.recs:
        if "/factionreputation/" not in r["file"]:
            continue
        o = rd.db.read(r["struct"], r["inst"])
        k = str(o.get("displayName") or "").lstrip("@").lower()
        if en.get(k):
            out[r["file"].rsplit("/", 1)[-1][:-4]] = en[k].strip()
    return out


def org_keys(rd: Reader, en: dict[str, str]) -> dict[str, str]:
    """English display name -> text key of the organisation's name ("Interstellar Transport Guild" ->
    "transportguild_repui_name"), so that the page can read the name from the player's translation."""
    out = {}
    for r in rd.recs:
        if "/factionreputation/" not in r["file"]:
            continue
        o = rd.db.read(r["struct"], r["inst"])
        k = str(o.get("displayName") or "").lstrip("@").lower()
        if en.get(k):
            out.setdefault(en[k].strip(), k)
    return dict(sorted(out.items()))


_LADDERS: dict = {}


def scope_ladders(rd: Reader, en: dict[str, str]) -> dict[str, dict]:
    """All reputation ladders of the game data: ladder file name -> {"rows": [[XP, name EN, drift, hours]],
    "guids": rank record guids}. Ranks below 0 ("not eligible") are left out; the table has tiles0 for them."""
    if id(rd) in _LADDERS:
        return _LADDERS[id(rd)]
    out = {}
    for r in rd.recs:
        if "/reputation/scopes/" not in r["file"]:
            continue
        o = rd.db.read(r["struct"], r["inst"], 3)
        rows, guids = [], []
        for ref in rd.items((o.get("standingMap") or {}).get("standings")):
            so = rd.obj(ref)
            if not so:
                continue
            guids.append(ref[1])
            k = str(so.get("displayName") or "").lstrip("@").lower()
            x = so.get("minReputation")
            if x is not None and x >= 0:
                rows.append([int(x), en.get(k, "").strip(), so.get("driftReputation") or 0, so.get("driftTimeHours") or 0])
        out[r["file"].rsplit("/", 1)[-1][:-4]] = {"rows": sorted(rows), "guids": guids}
    _LADDERS[id(rd)] = out
    return out


#: Hidden ladder of personal standing with a mission giver; the mobiGlas shows no ranks for it (E4).
AFFINITY = "reputationscope_affinity"
#: Length of the contract ids in the table (hex digits); the build checks that they stay unique.
ID_LEN = 8
#: What Robert's mobiGlas screenshots (21.11.2026) show differently from the game data: highest rank shown.
FEST = {"Shubin Interstellar": 38000}
#: Headings of the ladders in the mobiGlas [DE, EN], from the game's language files (RepScope_*_Name; the general
#: standing with an organisation is headed mobiGlas_Reputation_Standing, seen as "ANSEHEN" on 05.12.2026).
#: Our own names: the bounty hunters' guild (no key) and Headhunters ship combat (its key reads "Ansehen" in German,
#: the same as the main ladder of Headhunters, so the heading could not tell the two apart).
SCOPE_NAMES = {
    "factionreputationscope": ["Ansehen", "Standing"],
    "reputationscope_hauling": ["Frachttransport", "Hauling"],
    "reputationscope_security": ["Security", "Security"],
    "reputationscope_bounty": ["Kopfgeldjagd", "Bounty Hunting"],
    "reputationscope_bounty_bountyhuntersguild": ["Kopfgeldjäger-Gilde", "Bounty Hunters Guild"],
    "reputationscope_shipcombat_headhunters": ["Raumkampf", "Ship combat"],
    "reputationscope_emergency": ["Notfallunterstützung", "Emergency Support"],
    "reputationscope_courier": ["Kurier", "Courier"],
    "reputationscope_hiredmuscle": ["Söldner", "Hired Muscle"],
    # The guilds of 5.0 have no name key of their own; the mobiGlas heads them "ANSEHEN" (Robert's screenshot 19.12.2026)
    "reputationscope_guild": ["Ansehen", "Standing"],
}
#: Tiles before the first rank per ladder ("Nicht berechtigt"), as Robert's screenshots of 05.12.2026 show them.
STILES0 = {"factionreputationscope": 0, "reputationscope_hauling": 1, "reputationscope_bounty": 1,
           "reputationscope_security": 1}
#: Second ladders the mobiGlas shows although no contract of the game data pays to them (Robert's screenshots of
#: 19.12.2026, patch 5.0.0): shown in the tab and alignable by screenshot, but not tracked from the log.
SHOWN = {"Foxwell Enforcement": ["reputationscope_security"]}


def ladders_from_game(old: dict, lad: dict) -> tuple[dict, dict, dict]:
    """E1: rank ladders of the table orgs from the game data, with the English rank names of the game.

    Proper names stay in the English original (Robert, 10.12.2026): no German rank names from translations.

    Returns:
        ladders (org -> [[XP, name]]) and drift (org -> [[XP, drift, h]]).
    """
    scopes, old_l = old.get("scopes", {}), old.get("ladders", {})
    ladders, drift = {}, {}
    # Organisations of the old table and those newly given a ladder in `scopes` (the guilds of 5.0)
    for org in sorted(set(old_l) | set(scopes)):
        sc = scopes.get(org)
        rows = lad.get(sc, {}).get("rows") if sc else None
        if not rows:
            if org in old_l:
                ladders[org] = old_l[org]      # ladder not in the game data: keep the old one
            continue
        top = FEST.get(org)
        ladders[org] = [[x, en] for x, en, _, _ in rows if top is None or x <= top]
        d = [[x, dr, h] for x, _, dr, h in rows if dr and dr < 0]
        if d:
            drift[org] = d
    return ladders, drift


def _pay(e: dict, title: str, names: dict, ladders: dict, own, rep: dict, penalties: dict) -> dict[tuple, list]:
    """Reputation of one contract per (organisation, ladder): {(org, ladder or ''): [org, XP, ladder or '']}."""
    per: dict[tuple, list] = {}
    for fac, scope, amt in e["rep"]:
        org = names.get(fac or "", fac)
        if not amt or scope == AFFINITY:
            continue
        if org not in ladders:
            rep["skip_org"][org] += 1
            continue
        if amt < 0:
            # E5: a loss for completing (rival of the giver) – only a warning at the mission
            if title:
                penalties.setdefault(title, set()).add((org, int(amt)))
            rep["penalty"][org] += 1
            continue
        key = (org, own(org, scope))
        if key in per:
            # Two results on the same ladder for completing (Shubin: 200 + 50): both are paid (assumption)
            per[key][1] += int(amt)
            rep["two_results"] += 1
        else:
            per[key] = [org, int(amt), key[1]]
    return per


def _kept_scope(x: list, ladders: dict, lad: dict, used: set, rep: dict) -> list:
    """Entry of a title kept from the old table: its minimum rank gets the ladder that is the only one to list it
    (Eckhart: 800 XP is a contractor rank). Entries already carrying a ladder stay as they are."""
    if len(x) > 6 or x[3] is None or any(r[0] == x[3] for r in ladders.get(x[0], [])):
        return x
    cand = [sc for sc, v in lad.items() if any(r[0] == x[3] for r in v["rows"])]
    if len(cand) != 1:
        rep["kept_unknown"][x[0]] += 1
        return x
    used.add(cand[0])
    rep["min_other"][f"{x[0]} ({cand[0]})"] += 1
    return [*x[:5], x[5] if len(x) > 5 else None, cand[0], ""]


def merge(old: dict, cat: dict, names: dict[str, str], lad: dict) -> tuple[dict, dict]:
    """New table from the old one and the contracts of the game data.

    Per contract, organisation and ladder one amount (two results on the same ladder are added). Reputation on
    another shown ladder than the organisation's own one is kept apart (E2); affinity, losses and organisations
    without a ladder in the table stay out of the estimate (E4–E6).

    Returns:
        The table and a report ``{"skip_org": Counter, "other_scope": Counter, …}``.
    """
    ladders, drift = ladders_from_game(old, lad)
    scopes = old.get("scopes", {})
    rep = {"skip_org": Counter(), "other_scope": Counter(), "no_title": 0, "two_results": 0, "penalty": Counter(),
           "min_other": Counter(), "kept_unknown": Counter()}
    missions: dict[str, set] = {}
    penalties: dict[str, set] = {}
    contracts, by_name, titles, norep = {}, {}, {}, set()
    used_scopes: set[str] = set()
    own = lambda org, sc: "" if not sc or sc == scopes.get(org) else sc  # noqa: E731
    for cid, e in sorted(cat.items()):
        title = norm_title(e["title"])
        per = _pay(e, title, names, ladders, own, rep, penalties)
        k8 = cid.replace("-", "")[-ID_LEN:]
        if k8 in contracts or k8 in norep:
            raise SystemExit(f"Auftrags-IDs nicht mehr eindeutig auf {ID_LEN} Stellen ({cid}) – ID_LEN erhöhen")
        if not per:
            norep.add(k8)
            continue
        pay = list(per.values())
        for org, _, sc in pay:
            if sc:
                rep["other_scope"][f"{org} ({sc})"] += 1
                used_scopes.add(sc)
        if not title:
            rep["no_title"] += 1
        mn = int(e["min"]) if e["min"] is not None else None
        contracts[k8] = [titles.setdefault(title, len(titles)), pay, mn, 1 if e["bp"] else 0]
        if e["name"]:
            by_name.setdefault(e["name"], set()).add(k8)
        if title:
            for org, amt, sc in pay:
                msc = own(org, e["minscope"]) if mn else ""
                if msc:
                    used_scopes.add(msc)
                    rep["min_other"][f"{org} ({msc})"] += 1
                mname = tuple(e["minname"]) if mn and e["minname"] else None
                missions.setdefault(title, set()).add((org, amt, amt, mn, e["desc"], mname, msc, sc))
    kept = {t: [_kept_scope(x, ladders, lad, used_scopes, rep) for x in v]
            for t, v in old.get("missions", {}).items() if t not in missions}
    rep["kept_old"] = len(kept)
    rep["replaced"] = sum(1 for t in old.get("missions", {}) if t in missions)

    def entry(x):
        out = [*x[:5]]
        if x[5] or x[6] or x[7]:
            out += [list(x[5]) if x[5] else None, x[6], x[7]]
        return out

    out_m = {t: sorted((entry(x) for x in v), key=lambda x: (x[0], x[1], x[2], x[3] if x[3] is not None else -1, x[4]))
             for t, v in missions.items()}
    out_m.update(kept)
    sladders = {}
    for sc in sorted(used_scopes | {sc for v in SHOWN.values() for sc in v}):
        rows = lad.get(sc, {}).get("rows") or []
        sladders[sc] = {"n": SCOPE_NAMES.get(sc, [sc, sc]),
                        "r": [[x, en] for x, en, _, _ in rows]}
    table = {
        "missions": dict(sorted(out_m.items())),
        "ctitles": list(titles),
        "contracts": contracts,
        # Only unique names: a name used by several contracts says nothing about the amount
        "names": {n: next(iter(ids)) for n, ids in sorted(by_name.items()) if len(ids) == 1},
        "norep": sorted(norep),
        "ladders": ladders,
        "sladders": sladders,
        "drift": drift,
        "penalties": {t: sorted(map(list, v)) for t, v in sorted(penalties.items())},
        "snames": {sc: SCOPE_NAMES[sc] for sc in sorted(set(scopes.values()) | used_scopes) if sc in SCOPE_NAMES},
        "stiles0": STILES0,
        "sshown": SHOWN,
    }
    return table, rep


def manifest_info(man: Path) -> str:
    """Branch, version and date of the game build from its build_manifest.id, or "" if it cannot be read."""
    if not man.exists():
        return ""
    try:
        m = json.loads(man.read_text(encoding="utf-8"))["Data"]
        return f'{m.get("Branch", "")} {m.get("Version", "")} ({m.get("BuildDateStamp", "")})'.strip()
    except (ValueError, KeyError):
        return ""


def write_texts(missions: dict, en: dict[str, str], patch: str) -> None:
    """Write the English descriptions of the table's missions to missionstexte_en.json.

    Args:
        missions: ``missions`` of the reputation table (the text key is the fifth field of an entry).
        en: Key -> value of the English global.ini.
        patch: Game version the texts come from.
    """
    keys = sorted({e[4] for entries in missions.values() for e in entries if e[4]})
    texts = {k: en[k] for k in keys if en.get(k)}
    OUT_TEXTS.write_text(json.dumps({"patch": patch, "texts": texts}, ensure_ascii=False, indent=0),
                         encoding="utf-8", newline="\n")
    print(f"Geschrieben: {OUT_TEXTS} ({len(texts)} von {len(keys)} Missionstexten)")


def main(argv: list[str]) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--p4k", type=Path, help="Data.p4k von Star Citizen (LIVE)")
    ap.add_argument("--ordner", type=Path, help="Ordner mit Game2.dcb, global_en.ini (und global_de.ini)")
    ap.add_argument("--aus", type=Path, default=OUT, help="Zieldatei (Standard: ruf_tabelle.json)")
    ap.add_argument("--nur-texte", action="store_true", help="nur missionstexte_en.json zur vorhandenen Tabelle")
    a = ap.parse_args(argv)
    build_info = ""
    if a.ordner:
        dcb_bytes = (a.ordner / "Game2.dcb").read_bytes()
        en_t = (a.ordner / "global_en.ini").read_text(encoding="utf-8-sig", errors="replace")
        de_p = a.ordner / "global_de.ini"
        de_t = de_p.read_text(encoding="utf-8-sig", errors="replace") if de_p.exists() else ""
    elif a.p4k:
        import p4k
        got = p4k.get(a.p4k, ["Data\\Game2.dcb", "Data\\Localization\\english\\global.ini",
                              "Data\\Localization\\german_(germany)\\global.ini"])
        dcb_bytes = got["Data\\Game2.dcb"]
        en_t = got["Data\\Localization\\english\\global.ini"].decode("utf-8-sig", "replace")
        de_t = (got.get("Data\\Localization\\german_(germany)\\global.ini") or b"").decode("utf-8-sig", "replace")
        build_info = manifest_info(a.p4k.parent / "build_manifest.id")
    else:
        ap.error("--p4k oder --ordner angeben")
    sys.path.insert(0, str(ROOT))
    from version import PATCH
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    en = ini(en_t)
    if a.nur_texte:
        write_texts(old["missions"], en, PATCH)
        return 0
    rd = Reader(dcbmod.DCB(dcb_bytes))
    cat = build(rd, en, ini(de_t))
    table, rep = merge(old, cat, org_names(rd, en), scope_ladders(rd, en))
    out = {
        "stand": date.today().isoformat(),
        "quelle": f"Spieldaten {PATCH}{' ' + build_info if build_info else ''} (Aufträge, Ruf und Rangleitern aus "
                  f"Game2.dcb, Titel aus global.ini); Leiter je Organisation aus mobiGlas-Screenshots (21.11.2026)",
        "quelle_en": f"game data {PATCH}{' ' + build_info if build_info else ''} (contracts, reputation and rank ladders "
                     f"from Game2.dcb, titles from global.ini); ladder per organisation from mobiGlas screenshots (21 Nov 2026)",
        **table,
        "scopes": old.get("scopes", {}),
        "tiles0": old.get("tiles0", {}),
        # Name keys of the organisations: the screenshot alignment reads translated names (Robert 30.12.2026)
        "okeys": org_keys(rd, en),
    }
    a.aus.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    write_texts(table["missions"], en, PATCH)
    by_org = Counter(p[0] for v in table["contracts"].values() for p in v[1] if not p[2])
    print(f"Geschrieben: {a.aus} ({a.aus.stat().st_size // 1024} KB)")
    print(f"  Aufträge in den Spieldaten: {len(cat)}, davon mit Ruf in der Tabelle: {len(table['contracts'])}")
    print(f"  Titel: {len(table['missions'])} (aus den Spieldaten ersetzt: {rep['replaced']}, "
          f"alt behalten: {rep['kept_old']}); eindeutige Auftragsnamen: {len(table['names'])}")
    print("  Je Organisation: " + ", ".join(f"{o} {n}" for o, n in sorted(by_org.items())))
    if rep["skip_org"]:
        print("  Ohne Rangleiter in der Tabelle (nicht übernommen): "
              + ", ".join(f"{o} {n}" for o, n in rep["skip_org"].most_common()))
    if rep["other_scope"]:
        print("  Ruf auf einer zweiten Leiter (getrennt gezählt): "
              + ", ".join(f"{o} {n}" for o, n in rep["other_scope"].most_common()))
    if rep["min_other"]:
        print("  Freigeschaltet über eine andere Leiter: "
              + ", ".join(f"{o} {n}" for o, n in rep["min_other"].most_common()))
    if rep["kept_unknown"]:
        print("  Alte Titel mit Mindeststufe auf unbekannter Leiter: "
              + ", ".join(f"{o} {n}" for o, n in rep["kept_unknown"].most_common()))
    if rep["penalty"]:
        print("  Abzüge bei Abschluss (nur Warnung): " + ", ".join(f"{o} {n}" for o, n in rep["penalty"].most_common()))
    if table["drift"]:
        print("  Verfall (nur Anzeige): " + ", ".join(table["drift"]))
    if rep["two_results"]:
        print(f"  Aufträge mit zwei Ruf-Ergebnissen auf derselben Leiter (addiert): {rep['two_results']}")
    if rep["no_title"]:
        print(f"  Aufträge ohne Titel (nur über die ID zuzuordnen): {rep['no_title']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
