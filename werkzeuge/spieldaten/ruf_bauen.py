# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       05.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Baut die Ruf-Tabelle (ruf_tabelle.json) aus den Spieldaten von Star
#   Citizen statt aus den Anmerkungen der Community-Übersetzung. Je Auftrag
#   der Auftragsgeneratoren (Game2.dcb, libs/foundry/records/contracts/
#   contractgenerator) stehen dort Titel- und Textschlüssel, Organisation und
#   Rufleiter, Ruf-Betrag, Mindeststufe und Bauplan-Belohnung.
#
#   Ergebnis, im bisherigen Schema plus zwei neue Teile:
#     missions   Titel -> [[Organisation, XP, XP, Mindest-XP|None, Textschlüssel,
#                (Name der Mindeststufe [EN, DE])], …]
#                (Titel der Spieldaten ersetzen die alten; alte Titel ohne
#                Gegenstück in den Spieldaten bleiben stehen)
#     contracts  Auftrags-ID (= contractDefinitionId im Game.log, die letzten
#                8 Hex-Ziffern ohne Bindestriche) -> [Titel-Nr. in ctitles,
#                [[Organisation, XP, andere Leiter 0/1], …], Mindest-XP|None,
#                Bauplan 0/1]
#     ctitles    Titel der Aufträge (Liste, auf die contracts zeigt)
#     norep      Auftrags-IDs ohne Ruf für die Tabelle (kein Ruf bei Abschluss,
#                nur verborgene Leiter oder Organisation ohne Rangleiter)
#     names      Auftragsname (debugName, auch im Game.log) -> Auftrags-ID,
#                für Logs älterer Patches, deren IDs es nicht mehr gibt
#   Rangleitern, Leiter je Organisation (scopes) und tiles0 bleiben wie in der
#   bisherigen Tabelle (sc-market + Screenshot-Korrekturen aus ruf_daten.py).
#   Zahlt ein Auftrag auf eine andere sichtbare Leiter derselben Organisation
#   als die der Tabelle (Covalex, Eckhart, Red Wind, Northrock), zählt er
#   vorerst mit und ist markiert – wie bisher bei den Anmerkungen; die
#   Trennung je Leiter ist eine offene Entscheidung (Konzept Ruf v2, E2).
#   Die verborgene Leiter „affinity“ und Organisationen ohne Rangleiter in
#   der Tabelle bleiben draußen; das Skript nennt sie.
#
#   Aufruf (bei jedem neuen Patch einmal, dann die JSON committen):
#     py werkzeuge/spieldaten/ruf_bauen.py --p4k "F:\...\StarCitizen\LIVE\Data.p4k"
#     py werkzeuge/spieldaten/ruf_bauen.py --ordner "E:\ssc data\_claude_extrakt"
#       (Ordner mit Game2.dcb, global_en.ini und – für deutsche Rangnamen –
#       global_de.ini)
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
    INHERIT = ("name", "title", "desc", "rep", "bp", "min", "minname")

    def __init__(self, rd: Reader, en: dict[str, str], de: dict[str, str] | None = None):
        self.rd, self.en, self.de = rd, en, de or {}
        self.out: dict[str, dict] = {}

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
        """Minimum rank of a contract: (XP threshold, [name EN, name DE]) or (None, None)."""
        o = self.rd.obj(ref)
        if not o:
            return None, None
        k = str(o.get("displayName") or "").lstrip("@").lower()
        return o.get("minReputation"), ((self.en.get(k, "").strip(), self.de.get(k, "").strip()) if k else None)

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

    def walk(self, c, par: dict | None = None) -> None:
        """One contract and its sub-contracts."""
        if not isinstance(c, dict):
            return
        title, desc = self.params(c)
        rep, bp = self.results(c)
        mn, mname = self.standing(c.get("minStanding"))
        e = {"name": c.get("debugName"), "title": title, "desc": desc, "rep": rep, "bp": bp,
             "min": mn, "minname": mname}
        if par:
            for k in self.INHERIT:
                if not e[k] and e[k] != 0:
                    e[k] = par[k]
        if c.get("id"):
            self.out[c["id"]] = e
        for sub in self.rd.items(c.get("subContracts")):
            self.walk(sub, e)

    def all(self) -> dict:
        """``{id: {"name", "title", "desc", "rep": [(faction file, scope file, amount)], "min", "minname", "bp"}}``."""
        for r in self.rd.recs:
            if GEN_DIR not in r["file"]:
                continue
            o = self.rd.db.read(r["struct"], r["inst"])
            for g in self.rd.items(o.get("generators")):
                if isinstance(g, dict):
                    for key in ("contracts", "introContracts", "legacyContracts"):
                        for c in self.rd.items(g.get(key)):
                            self.walk(c)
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


#: Hidden ladder of personal standing with a mission giver; the mobiGlas shows no ranks for it.
AFFINITY = "reputationscope_affinity"
#: Length of the contract ids in the table (hex digits); the build checks that they stay unique.
ID_LEN = 8


def merge(old: dict, cat: dict, names: dict[str, str]) -> tuple[dict, dict]:
    """New table from the old one and the contracts of the game data.

    Per contract and organisation one amount: the one on the ladder of the table if the contract pays there,
    else the one on another shown ladder (flagged, see the module head). The hidden affinity ladder is left out.

    Returns:
        The table and a report ``{"skip_org": Counter, "other_scope": Counter, …}``.
    """
    ladders, scopes = old.get("ladders", {}), old.get("scopes", {})
    rep = {"skip_org": Counter(), "other_scope": Counter(), "no_title": 0, "two_results": 0}
    missions: dict[str, set] = {}
    contracts, by_name, titles, norep = {}, {}, {}, set()
    for cid, e in sorted(cat.items()):
        per_org: dict[str, list] = {}
        for fac, scope, amt in e["rep"]:
            org = names.get(fac or "", fac)
            # Losses (rivals of the giver, failing) and the hidden affinity ladder stay out
            if not amt or amt <= 0 or scope == AFFINITY:
                continue
            if org not in ladders:
                rep["skip_org"][org] += 1
                continue
            other = 1 if scopes.get(org) and scope != scopes[org] else 0
            have = per_org.get(org)
            if have is not None and have[3] == scope:
                # Two results on the same ladder for completing (Shubin: 200 + 50): both are paid (assumption)
                have[1] += int(amt)
                rep["two_results"] += 1
            elif have is None or (have[2] and not other):
                per_org[org] = [org, int(amt), other, scope]
        key = cid.replace("-", "")[-ID_LEN:]
        if key in contracts or key in norep:
            raise SystemExit(f"Auftrags-IDs nicht mehr eindeutig auf {ID_LEN} Stellen ({cid}) – ID_LEN erhöhen")
        if not per_org:
            norep.add(key)
            continue
        pay = [v[:3] for v in per_org.values()]
        for v in per_org.values():
            if v[2]:
                rep["other_scope"][f"{v[0]} ({v[3]})"] += 1
        title = norm_title(e["title"])
        if not title:
            rep["no_title"] += 1
        mn = int(e["min"]) if e["min"] is not None else None
        contracts[key] = [titles.setdefault(title, len(titles)), pay, mn, 1 if e["bp"] else 0]
        if e["name"]:
            by_name.setdefault(e["name"], set()).add(key)
        if title:
            for org, amt, _ in pay:
                # 6th field: name of the minimum rank [EN, DE] – it can belong to another ladder than the table's
                missions.setdefault(title, set()).add((org, amt, amt, mn, e["desc"], e["minname"] if mn else None))
    # Titles the game data does not know (older patches, events) keep their old entries
    kept = {t: v for t, v in old.get("missions", {}).items() if t not in missions}
    rep["kept_old"] = len(kept)
    rep["replaced"] = sum(1 for t in old.get("missions", {}) if t in missions)
    out_m = {t: sorted(([*x[:5], list(x[5])] if x[5] else list(x[:5]) for x in v),
                       key=lambda x: (x[0], x[1], x[2], x[3] if x[3] is not None else -1, x[4]))
             for t, v in missions.items()}
    out_m.update(kept)
    table = {
        "missions": dict(sorted(out_m.items())),
        "ctitles": list(titles),
        "contracts": contracts,
        # Only unique names: a name used by several contracts says nothing about the amount
        "names": {n: next(iter(ids)) for n, ids in sorted(by_name.items()) if len(ids) == 1},
        "norep": sorted(norep),
    }
    return table, rep


def main(argv: list[str]) -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--p4k", type=Path, help="Data.p4k von Star Citizen (LIVE)")
    ap.add_argument("--ordner", type=Path, help="Ordner mit Game2.dcb, global_en.ini (und global_de.ini)")
    ap.add_argument("--aus", type=Path, default=OUT, help="Zieldatei (Standard: ruf_tabelle.json)")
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
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    en = ini(en_t)
    rd = Reader(dcbmod.DCB(dcb_bytes))
    cat = build(rd, en, ini(de_t))
    table, rep = merge(old, cat, org_names(rd, en))
    ladder_src = old.get("quelle", "").split("; ", 1)[-1] if "; " in old.get("quelle", "") else "bisherige Tabelle"
    out = {
        "stand": date.today().isoformat(),
        "quelle": f"Spieldaten {PATCH}{' ' + build_info if build_info else ''} (Auftragsgeneratoren in Game2.dcb, "
                  f"Titel aus global.ini); {ladder_src}",
        **table,
        "ladders": old.get("ladders", {}),
        "scopes": old.get("scopes", {}),
        "tiles0": old.get("tiles0", {}),
    }
    a.aus.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    by_org = Counter(p[0] for v in table["contracts"].values() for p in v[1])
    print(f"Geschrieben: {a.aus} ({a.aus.stat().st_size // 1024} KB)")
    print(f"  Aufträge in den Spieldaten: {len(cat)}, davon mit Ruf in der Tabelle: {len(table['contracts'])}")
    print(f"  Titel: {len(table['missions'])} (aus den Spieldaten ersetzt: {rep['replaced']}, "
          f"alt behalten: {rep['kept_old']}); eindeutige Auftragsnamen: {len(table['names'])}")
    print("  Je Organisation: " + ", ".join(f"{o} {n}" for o, n in sorted(by_org.items())))
    if rep["skip_org"]:
        print("  Ohne Rangleiter in der Tabelle (nicht übernommen): "
              + ", ".join(f"{o} {n}" for o, n in rep["skip_org"].most_common()))
    if rep["other_scope"]:
        print("  Ruf auf einer anderen sichtbaren Leiter als der der Tabelle (mitgezählt, markiert): "
              + ", ".join(f"{o} {n}" for o, n in rep["other_scope"].most_common()))
    if rep["two_results"]:
        print(f"  Aufträge mit zwei Ruf-Ergebnissen auf derselben Leiter (addiert): {rep['two_results']}")
    if rep["no_title"]:
        print(f"  Aufträge ohne Titel (nur über die ID zuzuordnen): {rep['no_title']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
