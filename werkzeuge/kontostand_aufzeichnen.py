# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       29.11.2026
# Geändert:       29.11.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Läuft neben Star Citizen und schreibt den aUEC-Kontostand mit, sobald er
#   sich ändert: eine Zeile je Änderung in kontostand.jsonl (Uhrzeit, Stand,
#   Schiffsklasse). Der Reiter „Sitzungen“ liest die Datei ein und zeigt daraus
#   den echten Kontoverlauf je Sitzung (Konzept B6 „Gewinn je Fahrt“).
#
#   Quelle ist der Telemetrie-Strom des Spiels (gRPC auf 127.0.0.1:2942,
#   einzuschalten mit GRPC_CLIENT_SERVER_ENABLED=true, Launcher neu starten).
#   CIG veröffentlicht kein Schema; die Feldnummern stammen aus einem eigenen
#   Probelauf mit 4.10.3 (Kontostand im Spiel abgeglichen). Ändert ein Patch
#   sie, meldet das Programm „Kontostand nicht gefunden“ statt falscher Zahlen.
#
#   Datenschutz: geschrieben werden nur Uhrzeit, Kontostand und Schiffsklasse.
#   Kein Spielername, keine Kennungen; das Programm sendet nichts nach außen.
#
#   Benötigt: Python 3.10+ und grpcio (py -m pip install grpcio).
# =============================================================================
"""Record the Star Citizen aUEC balance from the game's telemetry stream into a JSONL file."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HOST = "127.0.0.1:2942"
METHOD = "/sc.game.telemetry.v1.GameTelemetryService/TelemetryStream"
#: Field paths in the stream (from the 4.10.3 probe): player status → aUEC; vehicle → class name.
F_AUEC = (6, 2, 4)
F_SHIP = (3, 2, 2)
#: Seconds of messages without a balance before the program warns (menus and loading screens).
WARN_AFTER = 60
DEFAULT_FILE = Path(os.environ.get("USERPROFILE") or Path.home()) / "SC-Cockpit" / "kontostand.jsonl"


def _varint(buf: bytes, i: int) -> tuple[int, int]:
    n = shift = 0
    while True:
        b = buf[i]
        i += 1
        n |= (b & 0x7F) << shift
        if b < 0x80:
            return n, i
        shift += 7


def read_fields(buf: bytes, paths: tuple[tuple[int, ...], ...]) -> dict:
    """Return {path: value} for the wanted field paths of one protobuf message.

    Only descends into length-delimited fields that lie on a wanted path, so unknown parts of
    the message are skipped, never guessed. Integers come back as int, leaf bytes as str.
    """
    out: dict = {}
    _walk(buf, (), paths, out)
    return out


def _walk(buf: bytes, prefix: tuple[int, ...], paths, out: dict) -> None:
    i = 0
    try:
        while i < len(buf):
            key, i = _varint(buf, i)
            num, wire = key >> 3, key & 7
            here = prefix + (num,)
            if wire == 0:
                v, i = _varint(buf, i)
                if here in paths:
                    out[here] = v
            elif wire == 1:
                i += 8
            elif wire == 5:
                i += 4
            elif wire == 2:
                ln, i = _varint(buf, i)
                sub = buf[i:i + ln]
                i += ln
                if here in paths:
                    out[here] = sub.decode("utf-8", "replace")
                elif any(p[:len(here)] == here for p in paths):
                    _walk(sub, here, paths, out)
            else:
                return  # unknown wire type: stop rather than misread
    except IndexError:
        return


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_line(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def record(path: Path, grpc) -> None:
    """Read the stream until it ends; write a line whenever balance or ship class changes."""
    call = grpc.insecure_channel(HOST).unary_stream(
        METHOD, request_serializer=lambda x: x, response_deserializer=lambda b: b)
    last: tuple | None = None
    since = time.time()
    warned = connected = False
    for raw in call(b""):
        if not connected:  # mark the start only once data really arrives
            write_line(path, {"t": now(), "verbunden": True})
            print("Verbunden – warte auf den Kontostand …")
            connected = True
        f = read_fields(raw, (F_AUEC, F_SHIP))
        auec = f.get(F_AUEC)
        if not isinstance(auec, int):
            if not warned and time.time() - since > WARN_AFTER:
                print(f"Kontostand nicht gefunden (seit {WARN_AFTER} s). Im Menü oder Ladebildschirm "
                      "ist das normal; im Universum heißt es: Ein Patch hat das Feld verschoben.")
                warned = True
            continue
        since, warned = time.time(), False
        cur = (auec, f.get(F_SHIP, ""))
        if cur != last:
            row = {"t": now(), "auec": auec}
            if cur[1]:
                row["schiff"] = cur[1]
            write_line(path, row)
            diff = "" if last is None else f"  ({auec - last[0]:+,} aUEC)".replace(",", ".")
            print(f"{time.strftime('%H:%M:%S')}  {auec:,} aUEC{diff}".replace(",", "."))
            last = cur


def main(argv: list[str]) -> int:
    for s in (sys.stdout, sys.stderr):  # cp1252 consoles: replace instead of crashing
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--datei", type=Path, default=DEFAULT_FILE, help=f"Ziel (Standard {DEFAULT_FILE})")
    a = ap.parse_args(argv)
    try:
        import grpc
    except ImportError:
        print("grpcio fehlt. Einmal installieren:  py -m pip install grpcio")
        return 2
    print(f"Kontostand-Aufzeichnung → {a.datei}")
    print("Beenden mit Strg+C. Das Fenster darf offen bleiben, während du spielst.")
    print("Warte auf das Spiel … (Telemetrie eingeschaltet? Siehe werkzeuge/README.md)")
    while True:
        try:
            record(a.datei, grpc)
            print("Spiel beendet oder Strom abgerissen – warte auf das Spiel …")
        except KeyboardInterrupt:
            print("\nBeendet.")
            return 0
        except grpc.RpcError as e:
            if e.code() != grpc.StatusCode.UNAVAILABLE:
                print(f"Telemetrie-Fehler: {e.code().name} – neuer Versuch in 10 s")
        try:
            time.sleep(10)
        except KeyboardInterrupt:
            print("\nBeendet.")
            return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
