# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       19.11.2026
# Geändert:       28.12.2026 (Server-Ereignisse join/leave/quit für die automatische Sicherung des Cockpits)
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Reiter „Sitzungen“: liest die Spiel-Logs von Star Citizen (Game.log und
#   logbackups im Ordner LIVE bzw. PTU) direkt im Browser und zeigt je Sitzung
#   Beginn, Ende, ob sie abgestürzt ist, den letzten Server/Shard mit Region,
#   den letzten Ort und das letzte Schiff. Zweck: Nach einem Absturz sehen, wo
#   man zuletzt war, um liegen gelassene Fracht wiederzufinden. Der Ort wird,
#   wo möglich, einem Ort des Fracht-Logbuchs zugeordnet (Klick öffnet ihn).
#   Ordnerwahl über ein Ordner-Auswahlfeld (geht überall, auch unter
#   C:\Programme, das Chrome für die File System Access API sperrt); wer Star
#   Citizen anderswo installiert hat, kann den Ordner zusätzlich merken lassen
#   (Chrome/Edge). Nichts verlässt den Rechner;
#   die Logs enthalten Spielername und Server-IPs.
#   Log-Zeilen (Stand Alpha 4.10.3): <Join PU> address[…] port[…] shard[…];
#   <RequestLocationInventory> … Location[…]; <Local Route Guard …> | SCHIFF_ID[…];
#   Meldung „Rechtsgebiet von … betreten“ / „Entered … Jurisdiction“; Ende normal
#   CCIGBroker::FastShutdown, Absturz „crash handler“.
#   Für den Reiter „Ruf“ liest parse() zusätzlich die Missionen: Meldungen mit
#   MissionId (Titel), <EndMission> … CompletionType[…], die Organisation aus
#   SendCommsNotification … Missions.Organization.<Org> und „Auftrag geteilt“.
#   Nach jedem Einlesen meldet das Modul „sz:loaded“; der Reiter „Ruf“ hört darauf.
#   Shard-Namen: Das Spiel zeigt beim Beitritt einen Namen (adjektiv_substantiv),
#   der im Log nicht steht und sich nicht aus der ID ableiten lässt (gleiche
#   Nummer, andere Region → anderer Name). SHARD_NAMES ist deshalb eine Tabelle
#   aus Screenshots (Uhrzeit ↔ nächster <Join PU>); die ID enthält den Build,
#   nach einem Patch passen die Einträge also nicht mehr und neue sind nötig.
#   Liegt im Ordner eine Sprachdatei (data\Localization\<Sprache>\global.ini),
#   merkt sich das Modul nur den Verweis darauf; gelesen wird sie erst, wenn der
#   Reiter „Ruf“ einen Missionstext anzeigen soll.
#   Kontoverlauf: Optional liest der Reiter kontostand.jsonl aus
#   werkzeuge/kontostand_aufzeichnen.py (eine Zeile je Änderung des aUEC-Stands
#   aus der Spiel-Telemetrie) und ordnet die Zeilen über die Uhrzeit den
#   Sitzungen zu: Stand am Anfang und Ende, Differenz, größere Sprünge; kleine
#   Änderungen unter 1.000 aUEC werden zusammengefasst. Die Datei lässt sich
#   (Chrome/Edge) merken, weil sie nicht unter C:\Programme liegt.
#   Handel: Käufe/Verkäufe am Warenterminal (<…SendCommodityBuyRequest> price/
#   quantity in cSCU, <…SendCommoditySellRequest> amount/quantity) werden den
#   Kontoänderungen zugeordnet (gleicher Betrag ±1 aUEC, höchstens 90 s Abstand)
#   und beschriftet. Die Kaufzeile nennt nur eine GUID; der Name kommt aus der
#   Warenliste des Terminals direkt davor, aus der Tabelle waren_kennnummern.json
#   (jeder Bau nimmt sie mit) oder aus den im Logbuch gemerkten Kennnummern.
#   Messung: Beginn bei einer gewählten Kontoänderung oder „jetzt“, Ende per
#   Knopf; gezeigt werden alle Änderungen dazwischen und das Delta. Der Zustand
#   liegt im localStorage (scha_messung_v1). Seit 1.87.2 startet und beendet
#   auch die Übersicht des SC Cockpits sie; der Kasten liest den Zustand deshalb
#   vor jedem Zeichnen neu (Ereignis „sc-messung“, im anderen Tab „storage“).
#   Fürs Fracht-Logbuch (1.37.0): Die erkannten Käufe und Verkäufe gehen mit
#   Ware, Ort, Kisten und autoLoading nach scha_logtrades_v1; das Logbuch bietet
#   sie zum Übernehmen an. Kisten eines Kaufs = Differenz der Kistenlisten
#   (<AddPlayerCommodityItem>) vor und nach dem Kauf, nur wenn eindeutig.
# =============================================================================
"""HTML, CSS and JS fragments of the "Sitzungen" (sessions) tab, inserted by the page builder."""
import json
import re
from pathlib import Path

#: Table of the game's commodity ids (resourceGUID -> name), next to this file; every build bakes it in.
GUID_FILE = Path(__file__).resolve().parent / "waren_kennnummern.json"


def guid_table(path: Path | None = None) -> dict[str, str]:
    """Read the id table: resourceGUID -> commodity name. A missing file gives an empty table."""
    path = path or GUID_FILE
    if not path.exists():
        return {}
    # Pasted lines end in a comma; a trailing comma before } is accepted.
    text = re.sub(r",(\s*[}\]])", r"\1", path.read_text(encoding="utf-8"))
    rows = json.loads(text).get("kennnummern", {})
    return {g: (v.get("n") if isinstance(v, dict) else v) for g, v in sorted(rows.items())
            if (v.get("n") if isinstance(v, dict) else v)}


#: Tab button, placed after the cargo ledger tab.
SZ_TAB = ('    <button class="tab" role="tab" data-view="sessions" aria-selected="false">'
          '<span class="de">Sitzungen</span><span class="en">Sessions</span></button>\n')

#: Panel markup.
SZ_HTML = r"""
  <!-- Sessions from the game logs -->
  <section class="panel hide" id="view-sessions">
    <div class="sz-bar">
      <button type="button" class="btn" id="sz-pick">📁 <span class="de">Log-Ordner laden …</span><span class="en">Load log folder …</span></button>
      <button type="button" class="btn" id="sz-reload" hidden>⟳ <span class="de">Neu einlesen</span><span class="en">Read again</span></button>
      <button type="button" class="btn" id="sz-remember" hidden>📌 <span class="de">Ordner merken …</span><span class="en">Remember folder …</span></button>
      <button type="button" class="btn" id="sz-kpick">💰 <span class="de">Kontostand-Datei laden …</span><span class="en">Load balance file …</span></button>
      <span class="de sz-dl"><a class="btn" href="https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Kontostand_Rekorder.zip" download title="Windows: Einrichtung, Aufzeichnung, Speicherort-Wahl, Anleitung">⬇ Kontostand-Rekorder (Windows)</a></span><span class="en sz-dl"><a class="btn" href="https://jaegerfeld.github.io/StarCitizen-Handels-Planer/SC_Balance_Recorder.zip" download title="Windows: setup, recording, choice of folder, guide">⬇ Balance recorder (Windows)</a></span>
      <button type="button" class="btn" id="sz-stream" aria-pressed="false"></button>
      <input type="file" id="sz-input" webkitdirectory multiple hidden>
      <input type="file" id="sz-kinput" accept=".jsonl,.json" hidden>
      <span class="sz-stat" id="sz-stat" role="status"></span>
      <span class="sz-stat" id="sz-kstat" role="status"></span>
      <span class="sz-stat sz-kstale" id="sz-kstale" role="status" hidden></span>
    </div>
    <div class="sz-hint" role="note"><span class="de"><b>Bei jedem Besuch neu laden:</b> Liegt Star Citizen unter <code>C:\Programme</code> (Standard), kann sich der Browser den Ordner nicht merken – Chrome sperrt dort den dauerhaften Zugriff. Wähle dann bei jedem Besuch einmal „Log-Ordner laden …“ und den Ordner <code>…\Roberts Space Industries\StarCitizen\LIVE</code> (oder <code>PTU</code>). Liegt Star Citizen woanders, verknüpft „Ordner merken …“ ihn dauerhaft. Am besten wählst du dort den Ordner <code>StarCitizen</code> (darin LIVE und SC-Cockpit): Dann findet die Seite auch die Kontostand-Datei des Rekorders von selbst und liest beides alle 15–30 Sekunden neu. Nach einem Umzug des Spiels wählst du mit „Anderen Ordner merken …“ den neuen Ordner.</span><span class="en"><b>Load again on every visit:</b> If Star Citizen is installed under <code>C:\Program Files</code> (the default), the browser cannot remember the folder – Chrome blocks lasting access there. Then choose “Load log folder …” once per visit and pick <code>…\Roberts Space Industries\StarCitizen\LIVE</code> (or <code>PTU</code>). If Star Citizen is elsewhere, “Remember folder …” links it for good. Best pick the <code>StarCitizen</code> folder there (it holds LIVE and SC-Cockpit): the page then also finds the recorder's balance file by itself and reads both again every 15–30 seconds. After moving the game, pick the new folder with “Remember other folder …”.</span></div>
    <p class="sz-note"><span class="de">Chrome fragt beim Laden „Dateien hochladen?“: Die Dateien bleiben trotzdem auf deinem Rechner, die Seite liest nur <code>Game.log</code> und <code>logbackups</code> und sendet nichts. Die Logs enthalten deinen Spielernamen und Server-Adressen.</span><span class="en">Chrome asks “Upload files?” when loading: the files still stay on your computer, the page only reads <code>Game.log</code> and <code>logbackups</code> and sends nothing. The logs contain your player name and server addresses.</span></p>
    <p class="sz-note" id="sz-khint"><span class="de"><b>Kontoverlauf je Sitzung:</b> „Kontostand-Rekorder“ herunterladen und entpacken, einmal <code>Telemetrie_einrichten.bat</code> starten, ab Star Citizen 5.0 im Spiel die Telemetrie einschalten und ihre Passphrase beim ersten Start des Rekorders eingeben, dann beim Spielen <code>Kontostand_aufzeichnen.bat</code> laufen lassen (<a href="https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html" target="_blank" rel="noopener">Kurzanleitung</a>, <a href="https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRIE.md" target="_blank" rel="noopener">ausführliche Anleitung</a>). Danach „Kontostand-Datei laden …“ und <code>kontostand.jsonl</code> wählen; wo sie liegt, zeigt das Fenster der Aufzeichnung.</span><span class="en"><b>Balance per session:</b> download and unzip the “Balance recorder”, run <code>Set_up_telemetry.bat</code> once, from Star Citizen 5.0 turn the telemetry on in the game and enter its passphrase at the recorder's first start, then keep <code>Record_balance.bat</code> running while you play (<a href="https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html?lang=en" target="_blank" rel="noopener">quick guide</a>, <a href="https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRY.md" target="_blank" rel="noopener">full guide</a>). Then “Load balance file …” and choose <code>kontostand.jsonl</code>; the recorder window shows where it is.</span></p>
    <div id="sz-mess" hidden></div>
    <div id="sz-last"></div>
    <div id="sz-list"></div>
  </section>
"""

#: Styles, scoped to the sessions panel.
SZ_CSS = r"""
  #view-sessions .sz-bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:0 0 6px}
  #view-sessions .sz-bar .btn{min-height:44px}
  #view-sessions .sz-bar .btn.pri{background:var(--accent);border-color:var(--accent);color:var(--bg)}
  #view-sessions .sz-hid{color:var(--muted);font-weight:600;font-family:inherit}
  #view-sessions .sz-bar .btn[aria-pressed=true]{border-color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent);font-weight:700}
  #view-sessions .sz-stat{color:var(--muted);font-size:13px}
  #view-sessions .sz-dl a.btn{display:inline-flex;align-items:center;text-decoration:none}
  #view-sessions .sz-kstale{color:var(--ink);flex-basis:100%}
  #view-sessions .sz-note{color:var(--muted);font-size:12.5px;margin:0 0 14px}
  #view-sessions [hidden]{display:none!important}
  #view-sessions .sz-hint{background:var(--panel2);border-left:4px solid var(--accent2);border-radius:0 8px 8px 0;padding:10px 12px;margin:4px 0 8px;font-size:14px}
  #view-sessions .sz-hint code{font-size:12.5px;background:var(--panel);border:1px solid var(--line);border-radius:5px;padding:0 4px}
  #view-sessions .sz-hint.loaded{display:none}
  #view-sessions .sz-note code{font-size:12px;background:var(--panel2);border:1px solid var(--line);border-radius:5px;padding:0 4px}
  #view-sessions .sz-last{border:2px solid var(--accent);border-radius:12px;padding:14px 16px;margin:0 0 18px;background:var(--panel2)}
  #view-sessions .sz-last.crash{border-color:var(--bad)}
  #view-sessions .sz-last h3{font-family:var(--disp);font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);margin:0 0 6px}
  #view-sessions .sz-shard{font-family:ui-monospace,Consolas,monospace;font-size:clamp(17px,2.4vw,22px);font-weight:700;word-break:break-all}
  #view-sessions .sz-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px 18px;margin-top:10px}
  #view-sessions .sz-grid div small{display:block;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
  #view-sessions .sz-grid div b{font-family:var(--disp);font-size:16px}
  #view-sessions .sz-end{display:inline-block;font-family:var(--disp);font-weight:700;font-size:13px;border-radius:6px;padding:2px 8px;border:1px solid var(--line)}
  #view-sessions .sz-end.crash{color:var(--bad);border-color:var(--bad)}
  #view-sessions .sz-end.ok{color:var(--ok);border-color:var(--ok)}
  #view-sessions .sz-loc{font:inherit;font-family:var(--disp);font-weight:700;font-size:16px;color:var(--accent);background:none;border:0;padding:0;min-height:32px;cursor:pointer;text-decoration:underline;text-align:left}
  #view-sessions .sz-copy{font:inherit;font-size:12.5px;min-height:32px;margin-left:8px;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer;vertical-align:middle}
  #view-sessions table td{vertical-align:top}
  #view-sessions details summary{cursor:pointer;color:var(--accent);min-height:28px}
  #view-sessions details ol{margin:4px 0;padding-left:18px;font-size:12.5px}
  #view-sessions .sz-shard .sz-id{display:block;font-size:12.5px;font-weight:400;color:var(--muted);margin-top:2px}
  #view-sessions .sz-sn{font-family:ui-monospace,Consolas,monospace;font-size:13.5px}
  #view-sessions .sz-mono{font-family:ui-monospace,Consolas,monospace;font-size:12.5px;word-break:break-all}
  #view-sessions .sz-empty{color:var(--muted);padding:12px 2px}
  #view-sessions .sz-loss{margin:12px 0 0;padding:8px 12px;border-left:4px solid var(--bad);background:var(--panel);border-radius:0 8px 8px 0}
  #view-sessions .sz-loss h4{margin:0 0 4px;font-family:var(--disp);font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--bad)}
  #view-sessions .sz-loss ul{margin:0;padding-left:18px} #view-sessions .sz-loss li{margin:3px 0}
  #view-sessions .sz-loss .sz-loc{font-size:14px;min-height:32px}
  #view-sessions .sz-lossn{display:block;margin-top:4px;color:var(--bad);font-size:12.5px}
  #view-sessions .sz-acct{margin:12px 0 0;padding:8px 12px;border-left:4px solid var(--accent2);background:var(--panel);border-radius:0 8px 8px 0}
  #view-sessions .sz-acct > small{color:var(--muted);margin-left:6px}
  #view-sessions .sz-acct.sz-muted{color:var(--muted);border-left-color:var(--line)}
  #view-sessions .sz-pos{color:var(--ok);font-weight:700} #view-sessions .sz-neg{color:var(--bad);font-weight:700}
  #view-sessions .sz-trd{color:var(--ink)}
  #view-sessions .sz-from{font:inherit;font-size:12px;min-height:32px;margin-left:6px;padding:0 8px;border-radius:8px;border:1px solid var(--line);background:var(--panel2);color:var(--accent);cursor:pointer}
  #view-sessions .sz-mess{border:2px solid var(--accent2);border-radius:12px;padding:12px 16px;margin:0 0 18px;background:var(--panel2)}
  #view-sessions .sz-mess h3{font-family:var(--disp);font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--accent2);margin:0 0 6px}
  #view-sessions .sz-mess p{margin:4px 0}
  #view-sessions .sz-mess ol{margin:6px 0;padding-left:20px;font-size:13.5px} #view-sessions .sz-mess li{margin:2px 0}
  #view-sessions .sz-mess .sz-mdelta{font-family:var(--disp);font-size:18px;margin:8px 0}
  #view-sessions .sz-mess .sz-mbar{display:flex;gap:12px;flex-wrap:wrap;margin-top:8px}
  #view-sessions .sz-mess .btn{min-height:44px}
  #view-sessions .sz-mess .btn.pri{background:var(--accent);border-color:var(--accent);color:var(--bg)}
  #view-sessions .sz-mess .sz-quiet{background:none;border-color:transparent;color:var(--muted);text-decoration:underline}
  #view-sessions .sz-mess small{color:var(--muted)}
"""

#: Behaviour. Runs after the cargo ledger script (uses LB.places and LB.openLoc).
SZ_JS = r"""
/* ---------- streamer mode: server, shard, names and ids stay off the page ---------- */
// One switch for all tabs and for the SC Cockpit: the attribute data-streamer on <html> is the state, the browser
// storage remembers it. Hidden values are never put into the page, also not into copy buttons.
const STREAM=(function(){const K='sc_streamer', R=document.documentElement, en=()=>(R.getAttribute('lang')||'de').slice(0,2)==='en';
  const on=()=>R.hasAttribute('data-streamer'), put=v=>{R.toggleAttribute('data-streamer',v); document.dispatchEvent(new CustomEvent('sc:streamer'));};
  try{if(localStorage.getItem(K)==='1') R.setAttribute('data-streamer','');}catch(e){}
  addEventListener('storage',e=>{if(e.key===K&&(e.newValue==='1')!==on()) put(e.newValue==='1');});
  return {on, set(v){try{if(v) localStorage.setItem(K,'1'); else localStorage.removeItem(K);}catch(e){} put(v);},
    hid:()=>`<span class="sz-hid">🎥 ${en()?'hidden':'verborgen'}</span>`,
    btn(b){if(!b) return; b.setAttribute('aria-pressed',String(on())); b.textContent='🎥 '+(en()?'Streamer mode: ':'Streamer-Modus: ')+(on()?(en()?'on':'an'):(en()?'off':'aus'));
      b.title=en()?'Hides server address, shard, player names and ids in “Sessions” and “Game.log”.':'Verbirgt Server-Adresse, Shard, Spielernamen und Kennungen in „Sitzungen“ und „Game.log“.';}};
})();
/* ---------- Sessions from the game logs ---------- */
const SZ=(function(){
const L=()=>(document.documentElement.getAttribute('lang')||'de').slice(0,2);
const T=(de,en)=>L()==='en'?en:de;
// The panel lives in the page (trade planner) or in the cockpit's pilot view (SZ_NODE), which stays alive while
// another area is shown, so reading in the background never runs into missing elements.
const ROOT=()=>(typeof SZ_NODE==='function'&&SZ_NODE())||document;
const $z=id=>ROOT().querySelector('#sz-'+id);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
// Cache key v2: sessions also carry the missions for the reputation tab.
// v4: sessions also carry the commodity trades (labels for the balance changes).
// v5: trades also carry shop, autoLoading and container sizes (cargo ledger takes them over).
// TKEY: the recognised trades for the cargo ledger (also in the cockpit, where the ledger runs in another area).
const MAXF=25, CKEY='scha_sessions_cache_v12', MKEY='scha_messung_v1', TKEY='scha_logtrades_v1';
const DIR_OK=typeof window.showDirectoryPicker==='function';
let FILES=[], DIR=null, PERM=false, SESS=[], BUSY=false, SRC='', INI=null;
// Balance file (kontostand.jsonl): rows, the remembered handle (Chrome/Edge) and whether it may be read.
const KOK=typeof window.showOpenFilePicker==='function';
let KROWS=null, KFILE=null, KPERM=false;
// KF2: kontostand.jsonl found in the chosen Star Citizen folder (SC-Cockpit\); a file chosen on its own (KFILE) wins.
// SIG/KMOD: what was read last, so the automatic re-reading only works when a file changed. LASTREAD: time of it.
let KF2=null, SIG='', KMOD=0, LASTREAD='';

/* ---------- parsing ---------- */
// One session per log file: start, end, how it ended, server joins, last place, ship, jurisdiction.
const RE={
  // Leaving a server (since 1.91.0, for the cockpit's automatic backup): the game drops the channel with the
  // game rules of the universe (SC_Default) and goes back to the main menu. The same line with SC_Frontend
  // comes at every join (leaving the menu) and does not count. The game writes it twice (Replicant, GameClient).
  leave:/^<([^>]+)> \[Notice\] <Channel Disconnected> [^\n]*?gamerules="SC_Default"/gm,
  quit:/^<([^>]+)> \[Notice\] <SystemQuit>/gm,
  join:/^<([^>]+)> \[Notice\] <Join PU> address\[([^\]]*)\] port\[(\d+)\] shard\[([^\]]*)\]/gm,
  loc:/^<([^>]+)> .*?<RequestLocationInventory> Player\[[^\]]*\] requested inventory for Location\[([^\]]+)\]/gm,
  ship:/^<([^>]+)> .*?<Local Route Guard[^>]*>.*?\| ([A-Z]{3,5}_[A-Za-z0-9_]+?)_\d{9,}\[/gm,
  jur:/^<([^>]+)> .*?notification "(?:Rechtsgebiet von ([^:"]+?) betreten|Entered ([^:"]+?) Jurisdiction)/gm,
  ts:/^<(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z)>/gm,
  // Starchitect planets (Nyx I since 5.0): the game names the planet's grid when it loads bases near the player.
  grid:/^<([^>]+)> SURROGATE enabling grid surrogate tracking for [^\n]*? in grid of ([A-Za-z0-9_]+)[ \t]*$/gm,
  // Own ships destroyed: the character's geid from the login line, then <Vehicle Destroyed> with that owner.
  geid:/<AccountLoginCharacterStatus_Character> Character: .*? - geid (\d+)/,
  vdes:/^<([^>]+)> .*?<Vehicle Destroyed> Vehicle '([^']+)' \[\d+\] class '([^']+)' \(owner player \[(\d+)\][^)]*\) destroyed: reason \[(\w+)\] level \[\d\] -> \[(\d)\]/gm,
  // Missions (reputation tab): notifications with a MissionId carry the title; <EndMission> the result.
  mnote:/^<([^>]+)> \[Notice\] <SHUDEvent_OnNotification> Added notification "([^"]*)" \[\d+\] to queue\. New queue size: \d+, MissionId: \[([0-9a-f-]{36})\]/gm,
  mend:/^<([^>]+)> \[Notice\] <EndMission> Ending mission for player\. MissionId\[([0-9a-f-]{36})\].*?CompletionType\[(\w+)\]/gm,
  morg:/SendCommsNotification \+?Missions\.Organization\.([A-Za-z]+)[^\n]*? - Mission: \[([0-9a-f-]{36})\]/g,
  mshare:/^<([^>]+)> \[Notice\] <SHUDEvent_OnNotification> Added notification "(?:Auftrag geteilt|Contract Shared|Mission Shared): ([^"]*)"/gm,
  // Objective markers name the contract of the game data: MissionId, contract name, contractDefinitionId.
  mmark:/missionId \[([0-9a-f-]{36})\], generator name \[[^\]]*\], contract \[([^\]]*)\](?:\[[0-9a-f-]*\])?, contractDefinitionId\[([0-9a-f-]{36})\]/g,
  // Commodity terminal: the shop's commodity list, buy (price, quantity in cSCU) and sell (amount, quantity).
  trd:/^<([^>]+)> [^\n]*?<CEntityComponentCommodityUIProvider::(LoadShopInventoryData|SendCommodityBuyRequest|SendCommoditySellRequest|AddPlayerCommodityItem)[^\n]*/gm,
  // Inventory (since 1.49.0): item buys at shops, moves into and out of a place's storage (terminal), freight
  // elevator orders and the items it hands out.
  itm:/^<([^>]+)> [^\n]*?<(CEntityComponentShoppingProvider::SendStandardItemBuyRequest|CEntityComponentShopUIProvider::SendShopBuyRequest|CEntityComponent(?:Shop(?:ping)?|ShopUI)Provider::RmShopFlowResponse|Add Inventory Management Move|Inventory Mgmt Request Queued|Player Inventory Request Complete|Update Inventory Location|InventoryManagement|UnstowPendingEntities|CEntityComponentFreightElevatorUIProvider::FillUnstowRequest)>[^\n]*/gm};
function all(re,text){re.lastIndex=0; const out=[]; let m; while((m=re.exec(text))) out.push(m); return out;}
function parse(text,name){
  const ts=all(RE.ts,text.slice(0,20000)), tail=all(RE.ts,text.slice(-60000));
  const crash=text.includes('crash handler taking over')||text.includes('All crash related data');
  const normal=text.includes('CCIGBroker::FastShutdown');
  const joins=all(RE.join,text).map(m=>({t:m[1],addr:m[2],port:m[3],shard:m[4]}));
  const locs=all(RE.loc,text).filter(m=>m[2]!=='INVALID_LOCATION_ID'), ships=all(RE.ship,text), jurs=all(RE.jur,text);
  const last=a=>a.length?a[a.length-1]:null, lo=last(locs), sh=last(ships), ju=last(jurs);
  return {name,start:ts[0]?.[1]||'',end:tail.length?tail[tail.length-1][1]:'',ended:crash?'crash':normal?'ok':'open',joins,
    loc:lo?{t:lo[1],raw:lo[2]}:null, ship:sh?{t:sh[1],raw:sh[2]}:null, jur:ju?{t:ju[1],n:ju[2]||ju[3]}:null, mis:missions(text), lost:losses(text), tr:trades(text,locs), it:itemEvents(text,locs),
    lp:logPlaces(locs,all(RE.grid,text)), srv:serverEvents(joins,text)};}
// Server events in time order for the cockpit's automatic backup (since 1.91.0): join, leave (back to the menu),
// quit (game closed). The doubled leave line counts once.
function serverEvents(joins,text){
  const ev=joins.map(j=>({t:j.t,k:'join'})), ms=s=>+new Date(s)||0;
  let lastLeave=-1e15;
  for(const m of all(RE.leave,text)){const x=ms(m[1]); if(x-lastLeave>5000) ev.push({t:m[1],k:'leave'}); lastLeave=x;}
  for(const m of all(RE.quit,text)) ev.push({t:m[1],k:'quit'});
  return ev.sort((a,b)=>ms(a.t)-ms(b.t));}
// Places the master data cannot know (since 1.88.0): Starchitect planets make their bases at run time and give each
// a name ("Shubin Center FTK-723"); the log writes it in brackets behind the internal name when the freight
// elevator asks for the storage: Location[location_ht_a_extraction_xl_002_hub_core_low (Shubin Center FTK-723)].
// The planet is the grid named last before that ("… in grid of nyx1"). One entry per name, the first time it was seen.
const LOGNAME=/^\s*\S+ \(([^()]+)\)\s*$/;
const logName=raw=>{const m=LOGNAME.exec(String(raw||'')); return m?m[1].trim():'';};
function logPlaces(locs,grids){const out=[], seen=new Set(); let gi=-1;
  for(const m of locs){const n=logName(m[2]); while(gi+1<grids.length&&grids[gi+1][1]<=m[1]) gi++;
    if(!n||seen.has(n)) continue; seen.add(n); out.push({t:m[1],n,raw:m[2],g:gi>=0?grids[gi][2].toLowerCase():''});}
  return out;}
// Grid name -> system and body as the map and the cargo ledger name them; other grids: "nyx2" -> Nyx, Nyx II.
const GRID={stanton1:['Stanton','Hurston'],stanton2:['Stanton','Crusader'],stanton3:['Stanton','ArcCorp'],stanton4:['Stanton','microTech'],
  pyro2:['Pyro','Monox'],pyro3:['Pyro','Bloom'],pyro6:['Pyro','Terminus']};
const ROMAN=['','I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII'];
function gridBody(g){if(GRID[g]) return GRID[g]; const m=/^([a-z]+?)(\d{1,2})$/.exec(g||''); if(!m||!ROMAN[+m[2]]) return null;
  const sys=m[1][0].toUpperCase()+m[1].slice(1); return [sys,`${sys} ${ROMAN[+m[2]]}`];}
// Hand the learned places to the cargo ledger, which keeps them with its own state (file, phone) and lists them.
function learnPlaces(){if(typeof LB==='undefined'||!LB.learnPlaces) return; const list=[], seen=new Set();
  for(const s of SESS.slice().reverse()) for(const p of s.lp||[]){const b=gridBody(p.g); if(!b||seen.has(p.n)) continue; seen.add(p.n);
    list.push({n:p.n,sys:b[0],body:b[1],raw:p.raw,t:p.t});}
  if(list.length) LB.learnPlaces(list);}
// Commodity buys and sells of one log. The buy/sell line only has a resource GUID; the name comes from the shop's
// commodity list shown just before (one second's block of LoadShopInventoryData lines): one entry = that commodity,
// several = candidates. Place = last RequestLocationInventory before the trade.
// Containers: after each buy the game lists the player's boxes of one commodity per line (AddPlayerCommodityItem,
// without the commodity name), all lines of one refresh with the same time stamp. Boxes bought = the list after the
// buy minus the matching list before it; kept only if exactly one difference fits the bought amount.
// The box list in a sell line is not what was sold (30.11.: 49 SCU sold, line says 19 × 2), so sells carry none.
// autoLoading[1] = straight into/out of the ship (Robert, 30.11.2026: one sale).
const boxesOf=ln=>{const out=[], re=/boxSize\[(\d+)\] \| unitAmount\[(\d+)\]/g; let m; while((m=re.exec(ln))) out.push([+m[1],+m[2]]); return out;};
function boxDiff(before,after,scu){const res=new Set();
  for(const A of after) for(const B of [[]].concat(before)){const bm={}; for(const [z,n] of B) bm[z]=(bm[z]||0)+n;
    const am={}; for(const [z,n] of A) am[z]=(am[z]||0)+n; let ok=true, sum=0; const d=[];
    for(const z of new Set(Object.keys(am).concat(Object.keys(bm)))){const k=(am[z]||0)-(bm[z]||0); if(k<0){ok=false; break;} if(k){d.push([+z,k]); sum+=z*k;}}
    if(ok&&d.length&&sum===scu) res.add(JSON.stringify(d.sort((a,b)=>b[0]-a[0])));}
  return res.size===1?JSON.parse([...res][0]):null;}
function trades(text,locs){const out=[], blk={}, grp={}; let li=-1;
  for(const m of all(RE.trd,text)){const t=m[1], k=m[2], ln=m[0], sid=(/shopId\[(\d+)\]/.exec(ln)||[])[1]||'';
    if(k==='AddPlayerCommodityItem'){const g=grp[sid]||(grp[sid]=[]), b=boxesOf(ln), last=g[g.length-1];
      if(last&&last.t===t) last.l.push(b); else g.push({t,l:[b]}); continue;}
    if(k==='LoadShopInventoryData'){const n=(/commodityName\[ResourceType\.([^\]]+)\]/.exec(ln)||[])[1]; if(!n) continue;
      const b=blk[sid], s=t.slice(0,19); if(!b||b.s!==s) blk[sid]={s,n:[n]}; else if(!b.n.includes(n)) b.n.push(n); continue;}
    const buy=k==='SendCommodityBuyRequest', v=+((buy?/price\[([\d.]+)\]/:/amount\[([\d.]+)\]/).exec(ln)||[])[1];
    const q=/quantity\[([\d.]+)( cSCU)?\]/.exec(ln)||[], g=(/resourceGUID\[([0-9a-f-]+)\]/.exec(ln)||[])[1]||'';
    if(!Number.isFinite(v)||!v) continue;
    while(li+1<locs.length&&locs[li+1][1]<=t) li++;
    const auto=(/autoLoading\[(\d)\]/.exec(ln)||[])[1]==='1', scu=q[2]?(+q[1])/100:+q[1]||0;
    out.push({t,buy,v:Math.round(v),scu,g,cand:blk[sid]?blk[sid].n.slice(0,20):[],loc:li>=0?locs[li][2]:'',sid,auto});}
  for(const x of out){if(!x.buy) continue; const g=grp[x.sid]||[], tt=+new Date(x.t);
    let before=null, after=null; for(const e of g){const et=+new Date(e.t); if(et<tt) before=e; else if(!after&&et-tt<=15000) after=e;}
    if(after) x.box=boxDiff(before?before.l:[],after.l,x.scu);}
  return out;}
// Item events of one log for the inventory (Konzept Gegenstände, G2):
// - buy: SendStandardItemBuyRequest or ShopUIProvider::SendShopBuyRequest (depends on the shop, both in one log),
//   with the item's class (itemName), amount, total price, shop; a buy the shop answers with another result than
//   Success is left out again. Place = last
//   RequestLocationInventory before it.
// - in/out: Add Inventory Management Move of Type[Move] from a container (backpack, body) into a place's storage
//   (…:Location:<number>) or back; ItemClass lists every moved item (several: "[a] [b] …").
// - out via the freight elevator: FillUnstowRequest names the storage and the number of items; the next that
//   many "UnstowPendingEntities … finalized spawn of '<class>_<id>'" within 60 s are those items. Other unstows
//   (gear at login, ships) are left out. Storing via the elevator only logs a count, so it is not offered.
const clsOf=s=>String(s||'').replace(/_\d{6,}$/,'');
// A single moved item's amount (a whole stack) is only in the "Queued" line of the same request; a move the game
// reports as failed is left out again. Several items in one move have no amount there: each entry counts once.
// Freight elevator (probe runs 01.12.2026): "Entities: N" counts stacks, not pieces; the elevator lays the items out
// one by one, and each one the player picks up is a "Type[Store]" from nowhere (SourceInventory[INVALID]) with its
// class. Those pickups after an order, until the next order, a change of location or 10 minutes, are its items.
// SCU boxes (probe run Levski, 01.12.2026): a box is a container with its own number; the log names its class
// ("Carryable_…InventoryContainer_1SCU_<number>") when it is opened, and every move into it or out of it like the
// backpack's. Storing it via the freight elevator writes nothing, but opening it at a storage terminal requests
// "Inventory[<number>:Container:0]" right after that storage: then the box lies in that storage (boxat).
const BOXRE=/Inventory\[(Carryable_[^,\]]*InventoryContainer[^,\]]*?)_(\d{6,}), \d+\]/g;
function itemEvents(text,locs){const out=[], pm={}, BOX={}; let li=-1, fill=null, store=null;
  for(const m of text.matchAll(BOXRE)) BOX[m[2]]=m[1];
  const cid=s=>(/^(\d+):Container:/.exec(s)||[])[1]||'';
  for(const m of all(RE.itm,text)){const t=m[1], k=m[2], ln=m[0];
    while(li+1<locs.length&&locs[li+1][1]<=t) li++; const loc=li>=0?locs[li][2]:'';
    if(k.endsWith('RmShopFlowResponse')){const r=/result\[([^\]]+)\]/.exec(ln), last=out[out.length-1];
      if(r&&r[1]!=='Success'&&!/type\[Selling\]/.test(ln)&&last&&last.kind==='buy'&&+new Date(t)-+new Date(last.t)<=15000) out.pop(); continue;}
    if(k.endsWith('SendStandardItemBuyRequest')||k.endsWith('SendShopBuyRequest')){const c=/itemName\[([^\]]+)\]/.exec(ln), q=/quantity\[(\d+)\]/.exec(ln), p=/client_price\[([\d.]+)\]/.exec(ln), sh=/shopName\[([^\]]*)\]/.exec(ln);
      if(c) out.push({k:`${t}|ib|${out.length}`,t,kind:'buy',it:[[c[1],q?+q[1]||1:1]],v:p?Math.round(+p[1]):0,shop:sh?sh[1]:'',loc}); continue;}
    if(k==='Update Inventory Location'){fill=null; store=null; continue;}
    if(k==='InventoryManagement'){const g=/Freight Inventory Grid Requesting Inventory\[([^\]]+)\] for [^:]*$/.exec(ln.replace(/ \[Team_.*$/,'')); if(!g) continue;
      const sl=/:Location:(\d+)/.exec(g[1]); if(sl){store={inv:sl[1],t:+new Date(t)}; continue;}
      const b=cid(g[1]); if(b&&BOX[b]&&store&&+new Date(t)-store.t<=300000){const last=out.findLast(e=>e.kind==='boxat'&&e.box===b);
        if(!last||last.inv!==store.inv) out.push({k:`${t}|ibx|${b}`,t,kind:'boxat',box:b,cls:BOX[b],it:[],inv:store.inv,loc});}
      continue;}
    if(k==='Add Inventory Management Move'&&fill&&!fill.spawn&&/Type\[Store\] SourceInventory\[INVALID\] TargetInventory\[INVALID\]/.test(ln)&&+new Date(t)-fill.t<=600000){
      const c=(/ItemClass\[([^\]\s]+)\]/.exec(ln)||[])[1], r=(/New Request\[(\d+)\]/.exec(ln)||[])[1]; if(!c) continue;
      const x=fill.ev.it.find(y=>y[0]===c); if(x) x[1]++; else fill.ev.it.push([c,1]); fill.ev.u=0; if(r) pm[r]={ev:fill.ev,c,t:+new Date(t)}; continue;}
    if(k==='Add Inventory Management Move'){if(!/Type\[(Move|Stack)\]/.test(ln)) continue;
      const s=(/SourceInventory\[([^\]]*)\]/.exec(ln)||[])[1]||'', d=(/TargetInventory\[([^\]]*)\]/.exec(ln)||[])[1]||'', r=(/New Request\[(\d+)\]/.exec(ln)||[])[1]||out.length;
      const sl=/:Location:(\d+)/.exec(s), dl=/:Location:(\d+)/.exec(d), sb=BOX[cid(s)]?cid(s):'', db=BOX[cid(d)]?cid(d):'';
      // Into or out of a box (not a storage): bin/bout; a box on one side of a storage move: bx.
      const kind=/:Container:/.test(s)&&dl?'in':sl&&/:Container:/.test(d)?'out':db&&!sb&&/:Container:/.test(s)?'bin':sb&&!db&&/:Container:/.test(d)?'bout':'';
      if(!kind) continue;
      const ic=(/ItemClass\[(.*?)\] StoredEntity/.exec(ln)||[])[1]||'', list=ic.startsWith('[')?[...ic.matchAll(/\[([^\]\s]+)\]/g)].map(x=>x[1]):ic.trim()?[ic.trim()]:[];
      if(!list.length) continue; const cnt={}; for(const c of list) cnt[c]=(cnt[c]||0)+1;
      const ev=kind==='bin'||kind==='bout'?{k:`${t}|i${kind}|${r}`,t,kind,it:Object.entries(cnt),box:db||sb,cls:BOX[db||sb],loc}
        :{k:`${t}|i${kind}|${r}`,t,kind,it:Object.entries(cnt),inv:(kind==='in'?dl:sl)[1],via:'terminal',loc,...((kind==='in'?sb:db)?{bx:kind==='in'?sb:db}:{})};
      out.push(ev); pm[r]={ev,t:+new Date(t)}; continue;}
    if(k==='Inventory Mgmt Request Queued'||k==='Player Inventory Request Complete'){if(!/Type\[(Move|Store|Stack)\]/.test(ln)) continue;
      const r=(/Request\[(\d+)\]/.exec(ln)||[])[1], p=r&&pm[r]; if(!p||+new Date(t)-p.t>30000) continue;
      if(p.c){if(k==='Player Inventory Request Complete'){const res=(/Result\[(\w+)\]/.exec(ln)||[])[1];
          if(res&&res!=='Succeed'){const x=p.ev.it.find(y=>y[0]===p.c); if(x&&--x[1]<=0) p.ev.it.splice(p.ev.it.indexOf(x),1);} delete pm[r];}
        continue;}
      if(k==='Inventory Mgmt Request Queued'){const a=/\. Source\[([^\]]+)\] amount\[(\d+)\]/.exec(ln);
        if(a&&p.ev.it.length===1&&p.ev.it[0][1]===1&&a[1].toLowerCase()===p.ev.it[0][0].toLowerCase()&&+a[2]>1) p.ev.it[0][1]=+a[2];}
      else{const res=(/Result\[(\w+)\]/.exec(ln)||[])[1]; if(res&&res!=='Succeed'){const i=out.indexOf(p.ev); if(i>=0) out.splice(i,1);} delete pm[r];}
      continue;}
    if(k.endsWith('FillUnstowRequest')){const n=+((/Entities: (\d+)/.exec(ln)||[])[1]||0), l=(/Location: (\d+)/.exec(ln)||[])[1]||'';
      // One event per elevator order; the game names the items only sometimes (u = how many are still unnamed).
      fill=null; if(n&&l){const ev={k:`${t}|iu|${out.length}`,t,kind:'out',it:[],u:n,inv:l,via:'aufzug',loc}; out.push(ev); fill={ev,t:+new Date(t),spawn:false};} continue;}
    if(k==='UnstowPendingEntities'&&fill&&fill.ev.u>0&&+new Date(t)-fill.t<=60000){const e=/finalized spawn of '([^']+)'/.exec(ln);
      if(e){const c=clsOf(e[1]), x=fill.ev.it.find(y=>y[0]===c); if(x) x[1]++; else fill.ev.it.push([c,1]); fill.ev.u--; fill.spawn=true;}}}
  return out;}
// Own vehicles destroyed (level 2) or disabled (level 1) in one log; per vehicle the highest level reached.
function losses(text){const g=(RE.geid.exec(text)||[])[1]; if(!g) return []; const by={};
  for(const m of all(RE.vdes,text)){if(m[4]!==g) continue; const lv=+m[6], o=by[m[2]];
    if(!o||lv>o.lv) by[m[2]]={t:m[1],cls:m[3],why:m[5],lv};}
  return Object.values(by).sort((a,b)=>a.t.localeCompare(b.t));}
// Missions of one log: per MissionId the first time, the distinct notification texts (one is the title), the
// organisation and the contract of the game data; the ends with their result; "shared" notifications by title.
function missions(text){const ids={}, Z='00000000-0000-0000-0000-000000000000';
  for(const m of all(RE.mnote,text)){if(m[3]===Z) continue; const o=ids[m[3]]||(ids[m[3]]={t:m[1],x:[],org:''});
    const s=m[2].replace(/:\s*$/,''); if(o.x.length<6&&!o.x.includes(s)) o.x.push(s);}
  RE.morg.lastIndex=0; let g; while((g=RE.morg.exec(text))){const o=ids[g[2]]; if(o&&!o.org) o.org=g[1]; else if(!o) ids[g[2]]={t:'',x:[],org:g[1]};}
  // Contract of the game data (c = contractDefinitionId, cn = contract name) for the exact reputation amount
  RE.mmark.lastIndex=0; while((g=RE.mmark.exec(text))){const o=ids[g[1]]||(ids[g[1]]={t:'',x:[],org:''}); if(!o.c){o.c=g[3]; o.cn=g[2];}}
  return {ids, ends:all(RE.mend,text).map(m=>({t:m[1],id:m[2],r:m[3]})), shares:all(RE.mshare,text).map(m=>({t:m[1],x:m[2].replace(/:\s*$/,'')}))};}

/* ---------- names ---------- */
// Region from the shard name, e.g. pub_euw1b_13165946_260 -> euw1.
const REG={euw1:['EU-West','EU West'],euc1:['EU-Mitte','EU Central'],use1:['US-Ost','US East'],usw2:['US-West','US West'],usw1:['US-West','US West'],ape1:['Asien-Ost','Asia East'],apse2:['Asien-Pazifik Südost','Asia Pacific Southeast'],apne1:['Asien-Pazifik Nordost','Asia Pacific Northeast']};
// Display names of shards as the game shows them when joining. They are not in the log and do not follow
// from the id, so this is a table from screenshots (Robert, 19.11.–16.12.2026, build 13165946: 50 shards,
// no conflicts; 19.–28.12.2026, build 13459838 (5.0): 12 shards). The id contains the build: after a patch
// these entries simply stop matching. pub_apse2a_13459838_020 showed punctual_landing once (21.12.) and
// organized_geocentric three times (21., 24., 28.12.); the table takes the latter.
const SHARD_NAMES={pub_ape1a_13165946_010:'insightful_map',pub_ape1a_13165946_060:'brave_intergalactic',pub_ape1a_13165946_070:'flamboyant_spaceport',pub_ape1a_13165946_090:'adaptable_electron',pub_ape1a_13165946_100:'delightful_force_field',pub_ape1a_13459838_010:'progressive_solar',pub_ape1a_13459838_020:'creative_praise',pub_ape1a_13459838_040:'friendly_newton',pub_ape1a_13459838_050:'reflective_thermosphere',pub_apse2a_13165946_010:'confident_antimatter',pub_apse2a_13165946_040:'wonderful_ellipse',pub_apse2a_13165946_050:'unruffled_variety',pub_apse2a_13165946_060:'heuristic_spherical',pub_apse2a_13165946_070:'diligent_data',pub_apse2a_13165946_080:'resourceful_operation',pub_apse2a_13165946_100:'lucid_vicinity',pub_apse2a_13459838_020:'organized_geocentric',pub_apse2a_13459838_040:'priceless_training',pub_euw1b_13165946_010:'flamboyant_terra',pub_euw1b_13165946_030:'knowledgeable_solar_system',pub_euw1b_13165946_040:'insightful_propulsion',pub_euw1b_13165946_050:'artistic_geostationary',pub_euw1b_13165946_080:'meticulous_session',pub_euw1b_13165946_090:'analytical_oxygen',pub_euw1b_13165946_140:'meticulous_absorption',pub_euw1b_13165946_150:'analytical_absorption',pub_euw1b_13165946_170:'balanced_reflector',pub_euw1b_13165946_180:'focused_launch',pub_euw1b_13165946_190:'reverent_alien',pub_euw1b_13165946_210:'dynamic_perihelion',pub_euw1b_13165946_230:'vivid_velocity',pub_euw1b_13165946_250:'sweet_ultraviolet_rays',pub_euw1b_13165946_280:'confident_relativity',pub_euw1b_13165946_300:'reliable_combustion',pub_euw1b_13165946_340:'meticulous_planetarium',pub_euw1b_13165946_370:'visionary_calculation',pub_euw1b_13165946_390:'meticulous_alien',pub_euw1b_13165946_400:'awesome_experiment',pub_euw1b_13165946_410:'punctual_thermosphere',pub_euw1b_13165946_420:'optimistic_hubble',pub_euw1b_13165946_440:'observant_shield',pub_euw1b_13165946_450:'capable_ions',pub_euw1b_13165946_480:'stellar_nasa',pub_euw1b_13165946_490:'zealous_radiation',pub_euw1b_13165946_500:'admiring_rendezvous',pub_euw1b_13165946_520:'elated_comet',pub_euw1b_13165946_540:'triumphant_ionosphere',pub_euw1b_13165946_550:'polished_vehicle',pub_euw1b_13459838_040:'artistic_celestial',pub_euw1b_13459838_130:'pioneering_exobiology',pub_euw1b_13459838_170:'inventive_rendezvous',pub_euw1b_13459838_180:'resolute_location',pub_euw1b_13459838_240:'systematic_turbulence',pub_euw1b_13459838_260:'gracious_transport',pub_use1b_13165946_060:'sincere_challenger',pub_use1b_13165946_090:'honorable_zeal',pub_use1b_13165946_240:'spirited_hypothesis',pub_use1b_13165946_300:'stoic_exposure',pub_use1b_13165946_320:'magical_wavelength',pub_use1b_13165946_330:'brilliant_size',pub_use1b_13165946_430:'triumphant_praise',pub_use1b_13165946_450:'delightful_positron'};
// Shard for display: the known name in front, the id below; unknown shards show the id only.
function shardHtml(id,big){if(STREAM.on()) return STREAM.hid(); const n=SHARD_NAMES[id];
  if(!n) return big?esc(id):`<span class="sz-mono">${esc(id)}</span>`;
  return big?`${esc(n)}<small class="sz-id">${esc(id)}</small>`:`<b class="sz-sn">${esc(n)}</b><br><span class="sz-mono">${esc(id)}</span>`;}
const copyBtn=id=>STREAM.on()?'':`<button type="button" class="sz-copy" data-copy="${esc(id)}">${T('kopieren','copy')}</button>`;
const addrHtml=j=>STREAM.on()?STREAM.hid():esc(j.addr+':'+j.port);
function region(shard){const m=/^pub_([a-z]+\d)/.exec(shard||''); if(!m) return ''; const r=REG[m[1]]; return r?`${T(r[0],r[1])} (${m[1]})`:m[1];}
const MAKERS={AEGS:'Aegis',ANVL:'Anvil',ARGO:'Argo',BANU:'Banu',CNOU:'C.O.',CRUS:'Crusader',DRAK:'Drake',ESPR:'Esperia',GAMA:'Gatac',GLSN:'Gallant',GRIN:'Greycat',KRIG:'Kruger',MISC:'MISC',MRAI:'Mirai',ORIG:'Origin',RSI:'RSI',TMBL:'Tumbril',VNCL:'Vanduul',XIAN:'Aopoa'};
function shipName(raw){const p=raw.split('_'); const mk=MAKERS[p[0]]||p[0]; return mk+' '+p.slice(1).join(' ');}
// Split internal names into words: "HDMSEdmond" -> hdms edmond, "Area056" -> area 056.
const words=s=>String(s).replace(/([a-z])([A-Z])/g,'$1 $2').replace(/([A-Z]+)([A-Z][a-z])/g,'$1 $2').replace(/([A-Za-z])(\d)/g,'$1 $2').toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
const STOP=new Set(['stanton','nyx','pyro','outpost','station','the','and','von','mining','hydro','base','paf','rr','social']);
// Map an internal location name to a cargo-ledger place: internal station codes first, then shared words and numbers.
// Log names that differ from the place name. Castra and Magnus are the systems these gateways will lead to
// later; as long as Castra and Magnus are not in the game, the codes stand for the Stanton–Nyx gateways.
// Check this on every patch (Game.log: Location[RR_JP_…]).
const ALIAS={GrimHEX:'Green Imperial Housing Exchange',RR_JP_NyxCastra:'RR_JP_NyxStanton',RR_JP_StantonMagnus:'RR_JP_StantonNyx'};
function placeOf(raw){const P=(typeof LB!=='undefined'&&LB.places)||[]; if(!raw) return null;
  // A named base of a Starchitect planet: only its own name counts (the internal name is the building type).
  const ln=logName(raw); if(ln) return P.find(p=>p.n===ln)||null;
  const al=ALIAS[raw]; if(al){const hit=P.find(p=>p.rr===al||p.n===al); if(hit) return hit;}
  const byRR=P.find(p=>p.rr===raw); if(byRR) return byRR;
  // Drop system/planet prefixes such as "Stanton1b" or "Nyx": their digits are no part of the place name.
  const core=String(raw).split('_').filter(x=>!/^(Stanton|Pyro|Nyx)\d*[a-z]?$/.test(x)).join('_');
  const norm=x=>/^\d+$/.test(x)?String(+x):x;
  const w=words(core).filter(x=>!STOP.has(x)).map(norm), nums=w.filter(x=>/^\d+$/.test(x)), txt=w.filter(x=>!/^\d+$/.test(x));
  let best=null, score=0;
  for(const p of P){const pw=new Set(words(p.n).map(norm));
    if(nums.some(n=>!pw.has(n))) continue;
    const s=txt.filter(x=>pw.has(x)).length;
    if(s>score){score=s; best=p;}}
  // At least one shared word (a number alone never counts); two if the internal name has many words.
  return score>=1&&(score>=2||txt.length<=2)?best:null;}
function prettyLoc(raw){const ln=logName(raw); if(ln) return ln; return String(raw).replace(/^RR_/,'').replace(/_/g,' ').replace(/([a-z])([A-Z])/g,'$1 $2');}

/* ---------- reading the folder ---------- */
function cacheGet(){try{return JSON.parse(localStorage.getItem(CKEY)||'{}');}catch(e){return {};}}
function cacheSet(c){try{const keys=Object.keys(c); if(keys.length>80) for(const k of keys.slice(0,keys.length-80)) delete c[k]; localStorage.setItem(CKEY,JSON.stringify(c));}catch(e){}}
// Current logs: Game.log, and Game(1).log etc., which the game writes when it cannot move the old Game.log aside.
const GAMELOG=/^Game ?\(\d+\)\.log$|^Game\.log$/i;
// The newest MAXF log files of a folder: Game.log (and Game(1).log …) plus logbackups/*.log.
// The remembered folder can be LIVE/PTU itself or the Star Citizen folder above it: then LIVE (else PTU) holds
// the logs, and SC-Cockpit\ next to it the files of the balance recorder.
async function logDir(d){if(!d) return null;
  try{for await (const [n,h] of d.entries()) if((h.kind==='file'&&GAMELOG.test(n))||(h.kind==='directory'&&n==='logbackups')) return d;}catch(e){return d;}
  for(const s of ['LIVE','PTU']){try{return await d.getDirectoryHandle(s);}catch(e){}}
  return d;}
async function recFile(name){if(!DIR||!PERM) return null; try{return await (await DIR.getDirectoryHandle('SC-Cockpit')).getFileHandle(name);}catch(e){return null;}}
async function readDir(){const L=await logDir(DIR); INI=await iniFromDir(L); const fs=await filesFromDir(L);
  SIG=fs.map(f=>f.name+'|'+f.size+'|'+f.lastModified).sort().join(';');
  await readFiles(fs,L===DIR?DIR.name:DIR.name+'\\'+L.name); await kFromFolder();}
// Balance file of the recorder in the Star Citizen folder, if no file was chosen on its own.
async function kFromFolder(){if(KFILE) return; const h=await recFile('kontostand.jsonl'); KF2=h;
  if(h){try{const f=await h.getFile(); if(f.lastModified!==KMOD) await readK(f,true);}catch(e){}} else render();}
async function filesFromDir(dir){const out=[];
  // Each file keeps its handle (_h): a log the game writes to can change between getFile() and reading it.
  try{for await (const [n,h] of dir.entries()) if(h.kind==='file'&&GAMELOG.test(n)){const f=await h.getFile(); f._h=h; out.push(f);}}catch(e){}
  try{const b=await dir.getDirectoryHandle('logbackups'); for await (const [n,h] of b.entries()) if(h.kind==='file'&&n.endsWith('.log')) out.push(await h.getFile());}catch(e){}
  return out;}
// Language file of the game (data/Localization/<language>/global.ini) in the chosen folder; German first.
function iniFromInput(list){const c=[...list].filter(f=>/(^|\/)data\/Localization\/[^/]+\/global\.ini$/i.test(f.webkitRelativePath||''));
  return c.find(f=>/german/i.test(f.webkitRelativePath))||c[0]||null;}
// Chrome (seen in version 158) refuses .ini files in a folder picked with the File System Access API: getFileHandle
// throws a TypeError "Name is not allowed", and entries() leaves the file out. INIBLOCK names the language folder
// where that happened, so the reputation tab can tell "blocked" from "not there".
let INIBLOCK=null;
async function iniFromDir(dir){let blk=null;
  try{const loc=await (await dir.getDirectoryHandle('data')).getDirectoryHandle('Localization'); let first=null;
    for await (const [n,h] of loc.entries()){if(h.kind!=='directory') continue; try{const f=await (await h.getFileHandle('global.ini')).getFile(); f._lang=n; if(/german/i.test(n)){INIBLOCK=null; return f;} first=first||f;}
      catch(e){if(e&&e.name==='TypeError') blk=blk||n;}}
    INIBLOCK=first?null:blk; return first;}catch(e){INIBLOCK=null; return null;}}
// Accept the LIVE/PTU folder (Game.log + logbackups/*.log) or the logbackups folder itself.
function filesFromInput(list){return [...list].filter(f=>{const p=(f.webkitRelativePath||f.name).split('/');
  return (p.length===2&&GAMELOG.test(p[1]))||(p.length===2&&p[0]==='logbackups'&&p[1].endsWith('.log'))||(p.length===3&&p[1]==='logbackups'&&p[2].endsWith('.log'));});}
// Text of one log. Chrome refuses to read a file that changed after getFile() (NotReadableError): while the game
// runs, Game.log changes all the time. Then take a fresh snapshot from the handle, up to three times.
async function logText(f){try{return await f.text();}catch(e){if(!f._h) throw e;
  for(let k=0;k<3;k++){await new Promise(r=>setTimeout(r,200)); try{return await (await f._h.getFile()).text();}catch(e2){}} throw e;}}
async function readFiles(files,label,once){if(BUSY) return; BUSY=true; SRC=label;
  try{await readFilesNow(files,label,once);}
  // Whatever goes wrong, reading must not stay "busy": that blocked every later read (02.12.2026: no sessions at all).
  catch(e){SIG=''; stat(T(`⚠ Logs gerade nicht lesbar (${e&&e.name||'Fehler'}). Nächster Versuch beim nächsten Einlesen.`,`⚠ Logs not readable right now (${e&&e.name||'error'}). Next try on the next read.`)); render();}
  finally{BUSY=false;}}
async function readFilesNow(files,label,once){
  const pick=files.sort((a,b)=>b.lastModified-a.lastModified).slice(0,MAXF), all=files.length;
  FILES=files.slice();  // every log of the folder, for the Game.log tab
  if(!pick.length){stat(T(`⚠ Im Ordner „${label}“ liegen keine Game.log und kein logbackups-Ordner. Bitte den Ordner LIVE (oder PTU) wählen.`,`⚠ No Game.log or logbackups folder in “${label}”. Please choose the LIVE (or PTU) folder.`)); render(); loaded(); return;}
  // The new list replaces the shown one only at the end; a file that cannot be read is left out, not the whole list.
  const cache=cacheGet(), next=[]; let i=0, bad=0;
  for(const f of pick){i++; stat(T(`Lese ${i} von ${pick.length} Sitzungen …`,`Reading ${i} of ${pick.length} sessions …`));
    const key=f.name+'|'+f.size+'|'+f.lastModified; let s=cache[key];
    if(!s){try{s=parse(await logText(f),f.name); if(!GAMELOG.test(f.name)) cache[key]=s;}catch(e){bad++; continue;}}
    next.push(s); await new Promise(r=>setTimeout(r,0));}
  if(bad) SIG='';  // read again on the next tick
  if(!next.length&&SESS.length) throw Object.assign(new Error('no log readable'),{name:'NotReadableError'});
  // The same session can be both a current log and, later, a copy in logbackups: keep it once (the newest file read first).
  const seen=new Set(); SESS=next.filter(s=>{if(!s.start) return true; if(seen.has(s.start)) return false; seen.add(s.start); return true;});
  cacheSet(cache); SESS.sort((a,b)=>(b.start||'').localeCompare(a.start||''));
  // What was loaded: the folder (browsers give no full path), the files and when.
  const gl=pick.filter(f=>GAMELOG.test(f.name)).map(f=>f.name).sort(), nG=gl.length, nB=pick.length-nG, hm=l=>new Date().toLocaleTimeString(l,{hour:'2-digit',minute:'2-digit'});
  const what=()=>[gl.join(' + '),nB?T(`${nB} ${nB===1?'Datei':'Dateien'} aus logbackups`,`${nB} ${nB===1?'file':'files'} from logbackups`):''].filter(Boolean).join(' + ')+(all>pick.length?T(` (die neuesten ${pick.length} von ${all})`,` (newest ${pick.length} of ${all})`):'');
  LASTREAD=new Date().toISOString();
  stat(T(`✓ Geladen: Ordner „${label}“ – ${what()} · ${SESS.length} ${SESS.length===1?'Sitzung':'Sitzungen'} · ${hm('de-DE')}`,`✓ Loaded: folder “${label}” – ${what()} · ${SESS.length} ${SESS.length===1?'session':'sessions'} · ${hm('en-GB')}`)+(bad?T(` · ${bad} ${bad===1?'Datei':'Dateien'} gerade nicht lesbar, nächster Versuch gleich`,` · ${bad} ${bad===1?'file':'files'} not readable right now, next try shortly`):'')+(once?T(' · beim nächsten Besuch erneut laden (Ordner wird nicht gemerkt)',' · load again on your next visit (folder is not remembered)'):'')); render(); loaded();}
function stat(t){$z('stat').textContent=t;}
// Tell other tabs (reputation) that the sessions changed.
function loaded(){learnPlaces(); publishTrades(); publishItems(); document.dispatchEvent(new CustomEvent('sz:loaded'));}
// Hand the item events to the inventory (same browser storage as the trades); the place as ledger id when known.
const IKEY='scha_logitems_v1';
function publishItems(){const ev=[];
  for(const s of SESS) for(const e of s.it||[]){const p=e.loc?placeOf(e.loc):null; ev.push(Object.assign({},e,{pl:p?p.id:''}));}
  ev.sort((a,b)=>a.t.localeCompare(b.t));
  try{localStorage.setItem(IKEY,JSON.stringify({at:new Date().toISOString(),ev}));}catch(e){}
  document.dispatchEvent(new CustomEvent('sc:logitems'));}
// Hand the recognised trades to the cargo ledger: name and place resolved here, where the log is known.
// Key = time, shop, commodity, amount; the ledger remembers which keys it took over or dropped.
function publishTrades(){const names=guidNames(), tr=[];
  for(const s of SESS) for(const x of s.tr||[]){if(!x.scu) continue; const p=x.loc?placeOf(x.loc):null, n=names[x.g]||'';
    tr.push({k:`${x.t}|${x.sid||''}|${x.g}|${x.scu}`,g:x.g||'',t:x.t,buy:x.buy,v:x.v,scu:x.scu,name:n,cand:n?[]:(x.cand||[]).slice(0,8),
      loc:x.loc||'',pl:p?p.id:'',auto:!!x.auto,box:Array.isArray(x.box)?x.box:null});}
  tr.sort((a,b)=>a.t.localeCompare(b.t));
  try{localStorage.setItem(TKEY,JSON.stringify({at:new Date().toISOString(),tr}));}catch(e){}
  document.dispatchEvent(new CustomEvent('sc:logtrades'));}

/* ---------- remembered folder (Chrome/Edge) ---------- */
function idb(){return new Promise((res,rej)=>{const r=indexedDB.open('scha_sessions',1); r.onupgradeneeded=()=>r.result.createObjectStore('h'); r.onsuccess=()=>res(r.result); r.onerror=()=>rej(r.error);});}
async function idbSet(v,k='dir'){try{const db=await idb(); await new Promise(res=>{const tx=db.transaction('h','readwrite'); tx.objectStore('h').put(v,k); tx.oncomplete=res; tx.onerror=res;});}catch(e){}}
async function idbGet(k='dir'){try{const db=await idb(); return await new Promise(res=>{const r=db.transaction('h').objectStore('h').get(k); r.onsuccess=()=>res(r.result||null); r.onerror=()=>res(null);});}catch(e){return null;}}

/* ---------- balance file (werkzeuge/kontostand_aufzeichnen.py) ---------- */
// One JSON object per line: {t, auec, schiff?} on each change, {t, verbunden} when the stream started.
function parseK(text){const out=[]; for(const ln of String(text).split(/\r?\n/)){if(!ln.trim()) continue;
    try{const o=JSON.parse(ln); if(o&&typeof o.t==='string'&&(Number.isFinite(o.auec)||o.verbunden)) out.push(o);}catch(e){}}
  return out.sort((a,b)=>a.t.localeCompare(b.t));}
function kstat(t){$z('kstat').textContent=t;}
// Ask the browser for access to a remembered file or folder. Says at once that it asks, and afterwards what came of it:
// a refused or closed prompt used to leave the page unchanged, without a word.
const ASKING=n=>T(`🔓 Frage den Browser um Erlaubnis für „${n}“ … Die Abfrage erscheint oben im Browserfenster.`,`🔓 Asking the browser for access to “${n}” … The prompt appears at the top of the browser window.`);
async function askPerm(h,mode,say,alt){say(ASKING(h.name)); let r='', err='';
  try{r=await h.requestPermission({mode});}catch(e){err=(e&&e.name)||'Error';}
  if(r==='granted') return true;
  say(err?T(`⚠ Kein Zugriff auf „${h.name}“: Der Browser lässt die Abfrage nicht zu (${err}).`,`⚠ No access to “${h.name}”: the browser does not allow the request (${err}).`)+' '+alt
    :T(`⚠ Kein Zugriff auf „${h.name}“: Der Browser hat die Erlaubnis nicht erteilt (abgelehnt oder Abfrage geschlossen).`,`⚠ No access to “${h.name}”: the browser did not grant it (refused or prompt closed).`)+' '+alt);
  return false;}
async function readK(file,fromFolder){try{KMOD=file.lastModified; KROWS=parseK(await file.text()); const n=KROWS.filter(x=>Number.isFinite(x.auec)), l=n[n.length-1];
    const nm=fromFolder?T(`${file.name} (aus dem Star-Citizen-Ordner)`,`${file.name} (from the Star Citizen folder)`):file.name;
    kstat(n.length?T(`✓ Geladen: 💰 ${nm} · ${n.length} ${n.length===1?'Eintrag':'Einträge'} · letzter ${fmtT(l.t)}`,`✓ Loaded: 💰 ${nm} · ${n.length} ${n.length===1?'entry':'entries'} · last ${fmtT(l.t)}`)
      :T(`✓ Geladen: 💰 ${file.name}, enthält aber noch keinen Kontostand.`,`✓ Loaded: 💰 ${file.name}, but it holds no balance yet.`));}
  catch(e){KROWS=null; kstat(T(`⚠ 💰 ${file.name} nicht lesbar.`,`⚠ 💰 ${file.name} not readable.`));}
  render();}
// Chrome/Edge: pick and remember the file; elsewhere the plain file input. A remembered file asks for permission once.
async function kpick(){
  if(KFILE&&!KPERM){KPERM=await askPerm(KFILE,'read',kstat,T('Klick auf „💰 Kontostand-Datei laden …“ und wähl sie neu, dann gilt die Erlaubnis gleich mit.','Click “💰 Load balance file …” and pick it again; that grants access as well.'));
    if(KPERM){try{return await readK(await KFILE.getFile());}catch(e){KPERM=false; kstat(T(`⚠ 💰 ${KFILE.name} nicht lesbar.`,`⚠ 💰 ${KFILE.name} not readable.`));}}
    KFILE=null; render(); return;}
  if(!KOK) return $z('kinput').click();
  try{const [h]=await window.showOpenFilePicker({id:'sc-konto',types:[{description:'Kontostand (JSONL)',accept:{'application/json':['.jsonl','.json']}}]});
    KFILE=h; KPERM=true; await idbSet(h,'kfile'); await readK(await h.getFile());}
  catch(e){if(e&&e.name!=='AbortError') kstat(T('💰 Datei nicht geöffnet.','💰 File not opened.'));}}
async function kinit(){if(!KOK) return; const h=await Promise.race([idbGet('kfile'),new Promise(r=>setTimeout(()=>r(null),1500))]); if(!h) return;
  KFILE=h; try{KPERM=(await h.queryPermission({mode:'read'}))==='granted';}catch(e){KPERM=false;}
  if(KPERM) await readK(await h.getFile()); else render();}
// Balance rows inside one session (start −1 min to end +2 min; an open newest session runs on), with the jumps.
function acct(s){if(!KROWS||!s.start) return null; const a=+new Date(s.start)-60000;
  const b=s.end&&!(s===SESS[0]&&s.ended==='open')?+new Date(s.end)+120000:Infinity;
  const r=KROWS.filter(x=>Number.isFinite(x.auec)&&+new Date(x.t)>=a&&+new Date(x.t)<=b); if(!r.length) return null;
  const jumps=[], small={n:0,sum:0};
  for(let i=1;i<r.length;i++){const d=r[i].auec-r[i-1].auec; if(!d) continue;
    if(Math.abs(d)<1000){small.n++; small.sum+=d;} else jumps.push({t:r[i].t,d,auec:r[i].auec,ship:r[i].schiff||''});}
  return {from:r[0].auec,to:r[r.length-1].auec,d:r[r.length-1].auec-r[0].auec,t0:r[0].t,t1:r[r.length-1].t,jumps,small};}

/* ---------- labels: which balance change was a commodity trade ---------- */
// Commodity ids of the game: the table waren_kennnummern.json, baked in by the build (checked or learned ids).
const GUIDS=/*__GUIDS__*/{};
// Commodity names are proper names of the game: always the English original, as in the game data (Robert, 10.12.2026).
const COM={RantaDung:'Ranta Dung',Taranite:'Taranite',FreshFood:'Fresh Food',CompBoard:'Compboard',OrganiMass:'Organics',ConstructionMaterials:'Construction Materials',QuantumFuel:'Quantum Fuel',Iron:'Iron',Copper:'Copper',Tungsten:'Tungsten',Waste:'Waste'};
const comName=n=>COM[n]||String(n).replace(/([a-z])([A-Z])/g,'$1 $2');
// Name per GUID: the hand-checked table, else what all shop lists before buys/sells of that GUID have in common.
function guidNames(){const c={};
  for(const s of SESS) for(const x of s.tr||[]){if(!x.g||!x.cand.length) continue; c[x.g]=c[x.g]?c[x.g].filter(n=>x.cand.includes(n)):x.cand.slice();}
  const out={}; for(const g in c) if(c[g].length===1) out[g]=c[g][0];
  // Ids the cargo ledger learned from confirmed takeovers (scha_guidmap_v1); the checked table wins.
  let learned={}; try{const m=JSON.parse(localStorage.getItem('scha_guidmap_v1')||'{}')||{}; for(const g in m) if(m[g]&&m[g].n) learned[g]=m[g].n;}catch(e){}
  return Object.assign(out,learned,GUIDS);}
// Pair balance changes with trades: same direction, amount within 1 aUEC, at most 90 s apart; each trade once.
// Key of a change = time + new balance. Result: Map key -> trade.
let LAB=new Map(), LABSIG='';
function labels(){let gl=''; try{gl=localStorage.getItem('scha_guidmap_v1')||'';}catch(e){}
  const sig=(KROWS?KROWS.length:0)+'|'+SESS.reduce((n,s)=>n+1+(s.tr||[]).length,0)+'|'+gl.length; if(sig===LABSIG) return LAB; LABSIG=sig; LAB=new Map();
  if(!KROWS) return LAB; const names=guidNames(), used=new Set(), TR=[];
  for(const s of SESS) for(const x of s.tr||[]) TR.push(x);
  const R=KROWS.filter(x=>Number.isFinite(x.auec));
  for(let i=1;i<R.length;i++){const d=R[i].auec-R[i-1].auec; if(!d) continue; const tt=+new Date(R[i].t); let best=null, bd=90001;
    for(const x of TR){if(used.has(x)||x.buy!==(d<0)||Math.abs(Math.abs(d)-x.v)>1) continue; const dt=Math.abs(+new Date(x.t)-tt); if(dt<bd){bd=dt; best=x;}}
    if(best){used.add(best); LAB.set(R[i].t+'|'+R[i].auec,Object.assign({name:names[best.g]||''},best));}}
  return LAB;}
function tradeHtml(x){if(!x) return ''; const p=x.loc?placeOf(x.loc):null, where=p?p.n:x.loc?prettyLoc(x.loc):'';
  const what=x.name?comName(x.name):T('Ware','commodity'), amt=x.scu?`${nf(x.scu)} SCU `:'';
  return ` · <span class="sz-trd">${x.buy?'🛒 '+T('Kauf','Buy'):'📦 '+T('Verkauf','Sale')} ${esc(amt+what)}${where?' · '+esc(where):''}</span>`;}
function labelOf(t,auec){return labels().get(t+'|'+auec);}

/* ---------- short summary for the cockpit's board (sc_bord_v1) ---------- */
// The newest session that joined a server, its balance changes with reason and its trades, in plain data.
// Written whenever this tab draws; the SC Cockpit's overview reads it (same browser storage online).
const BKEY='sc_bord_v1';
// Region of a shard in both languages, so the cockpit shows it in the language chosen there.
function regPair(shard){const m=/^pub_([a-z]+\d)/.exec(shard||''); if(!m) return null; const r=REG[m[1]]; return r?[`${r[0]} (${m[1]})`,`${r[1]} (${m[1]})`]:[m[1],m[1]];}
function publishBord(s){if(!s) return; try{
  const j=s.joins.length?s.joins[s.joins.length-1]:null, p=s.loc?placeOf(s.loc.raw):null, names=guidNames();
  const where=raw=>{if(!raw) return ''; const q=placeOf(raw); return q?q.n:prettyLoc(raw);};
  const out={v:1,at:new Date().toISOString(),
    s:{start:s.start,end:s.end,ended:s.ended,shard:j?j.shard:'',sname:j?(SHARD_NAMES[j.shard]||''):'',reg:j?regPair(j.shard):null,
      loc:s.loc?{n:p?p.n:prettyLoc(s.loc.raw),id:p?'p:'+p.id:'',t:s.loc.t}:null,
      ship:s.ship?{raw:s.ship.raw,n:shipName(s.ship.raw),t:s.ship.t}:null,
      jur:s.jur?{n:s.jur.n,t:s.jur.t}:null,
      lost:(s.lost||[]).map(l=>({n:shipName(l.cls),lv:l.lv,why:l.why,t:l.t}))},
    k:null,
    tr:(s.tr||[]).filter(x=>x.scu>0).map(x=>({t:x.t,buy:x.buy,v:x.v,scu:x.scu,n:names[x.g]||'',w:where(x.loc)})).slice(-200)};
  if(KROWS){const R=KROWS.filter(x=>Number.isFinite(x.auec)), l=R[R.length-1], k=acct(s);
    if(l){const mid=new Date(); mid.setHours(0,0,0,0); const before=R.filter(x=>+new Date(x.t)<+mid), base=before.length?before[before.length-1]:R.find(x=>+new Date(x.t)>=+mid);
      out.k={bal:l.auec,t:l.t,today:base?l.auec-base.auec:0,
        sess:k?{from:k.from,to:k.to,d:k.d,t0:k.t0,t1:k.t1,small:k.small}:null,
        rows:k?k.jumps.slice(-12).map(x=>{const lb=labelOf(x.t,x.auec); return {t:x.t,d:x.d,lab:lb?{buy:lb.buy,n:lb.name||'',scu:lb.scu||0,w:where(lb.loc)}:null};}):[]};}}
  localStorage.setItem(BKEY,JSON.stringify(out)); document.dispatchEvent(new CustomEvent('sc:bord'));}catch(e){}}

/* ---------- measurement: balance from a chosen reading (or now) to an end the player sets ---------- */
// The cockpit's overview starts and stops the same measurement (same key), so the box reads it anew before drawing.
const messLoad=()=>{try{return JSON.parse(localStorage.getItem(MKEY)||'null');}catch(e){return null;}};
let MESS=messLoad();
function messSave(){try{if(MESS) localStorage.setItem(MKEY,JSON.stringify(MESS)); else localStorage.removeItem(MKEY);}catch(e){}
  try{dispatchEvent(new CustomEvent('sc-messung'));}catch(e){}}
// Start reading = last balance at or before the start; changes = every later reading up to the end.
function messData(){if(!MESS||!KROWS) return null; const R=KROWS.filter(x=>Number.isFinite(x.auec)), a=+new Date(MESS.a), b=MESS.b?+new Date(MESS.b):Infinity;
  let base=null; const ins=[]; for(const r of R){const x=+new Date(r.t); if(x<=a) base=r; else if(x<=b) ins.push(r);}
  if(!base&&ins.length) base=ins.shift(); if(!base) return {base:null,ch:[],d:0};
  const ch=[]; let prev=base; for(const r of ins){const d=r.auec-prev.auec; if(d) ch.push({t:r.t,d,auec:r.auec,ship:r.schiff||''}); prev=r;}
  return {base,ch,d:prev.auec-base.auec,last:prev};}
function messHtml(){const m=messData(), run=MESS&&!MESS.b;
  if(!MESS) return `<h3>⏱ ${T('Messung','Measurement')}</h3><p>${T('Miss, was eine Fahrt bringt: Starte jetzt, oder bei einer Kontoänderung unten mit „ab hier messen“. Beenden setzt das Ende.','Measure what a run earns: start now, or at a balance change below with “measure from here”. Stop sets the end.')}</p>
    <div class="sz-mbar"><button type="button" class="btn pri" data-mess="start">▶ ${T('Messung ab jetzt','Measure from now')}</button></div>`;
  const head=`<h3>⏱ ${run?T('Messung läuft','Measuring'):T('Messung beendet','Measurement done')}</h3><p>${T('Beginn','Start')} ${fmtT(MESS.a)}${m&&m.base?` · ${T('Stand','balance')} <b>${nf(m.base.auec)}</b> aUEC`:''}${MESS.b?` · ${T('Ende','End')} ${fmtT(MESS.b)}`:''}</p>`;
  if(!m||!m.base) return head+`<p>${T('In der Kontostand-Datei gibt es für diesen Zeitraum noch keinen Stand.','The balance file has no reading for this period yet.')}</p>`+messBar(run);
  const list=m.ch.length?`<ol>${m.ch.map(c=>`<li>${tOnly(c.t)} · ${sgn(c.d)} aUEC${tradeHtml(labelOf(c.t,c.auec))}${!labelOf(c.t,c.auec)&&c.ship?` · ${esc(shipName(c.ship))}`:''} → ${nf(c.auec)}</li>`).join('')}</ol>`
    :`<p>${T('Noch keine Änderung.','No change yet.')}</p>`;
  return head+list+`<p class="sz-mdelta">Delta ${sgn(m.d)} aUEC <small>${m.ch.length} ${T(m.ch.length===1?'Änderung':'Änderungen',m.ch.length===1?'change':'changes')}${run?' · '+(KFILE&&KPERM?T('liest alle 15 s nach','refreshes every 15 s'):T('neue Zeilen mit „Neu einlesen“ oder Datei neu laden','new rows: “Read again” or load the file again')):''}</small></p>`
    +(m.ch.some(c=>!labelOf(c.t,c.auec))?`<p><small>${SESS.length?T('Ohne Beschriftung: kein passender Kauf oder Verkauf im geladenen Log (z. B. Versicherung, Tanken, Prämie). Nach der Fahrt den Log-Ordner neu laden, damit neue Käufe dazukommen.','Unlabelled: no matching buy or sale in the loaded log (e.g. insurance, fuel, reward). Reload the log folder after the run to add new trades.')
      :T('Käufe und Verkäufe werden beschriftet, sobald der Log-Ordner geladen ist.','Buys and sales get labelled once the log folder is loaded.')}</small></p>`:'')+messBar(run);}
function messBar(run){return `<div class="sz-mbar">${run?`<button type="button" class="btn pri" data-mess="stop">■ ${T('Messung beenden','Stop measuring')}</button>`
  :`<button type="button" class="btn pri" data-mess="start">▶ ${T('Neue Messung ab jetzt','New measurement from now')}</button>`}<button type="button" class="btn sz-quiet" data-mess="clear">${T('Messung verwerfen','Discard measurement')}</button></div>`;}
function messRender(){let el=null; try{el=$z('mess');}catch(e){} if(!el) return; MESS=messLoad(); el.hidden=!KROWS; el.className='sz-mess'; if(KROWS) el.innerHTML=messHtml();}
// Started or stopped elsewhere: in the cockpit's overview (same page) or in another tab of the same site.
addEventListener('sc-messung',()=>messRender());
addEventListener('storage',e=>{if(e.key===MKEY) messRender();});
async function messAct(k,from){MESS=messLoad();
  if(k==='start'){MESS={a:new Date().toISOString(),b:null};}
  else if(k==='from'){MESS={a:from,b:null};}
  else if(k==='stop'&&MESS){if(KFILE&&KPERM){try{KROWS=parseK(await (await KFILE.getFile()).text());}catch(e){}} MESS.b=new Date().toISOString();}
  else if(k==='clear'){MESS=null;}
  messSave(); render(); if(k==='from') $z('mess').scrollIntoView({behavior:'smooth',block:'start'});}
// A running measurement re-reads the remembered file every 15 s and redraws only its own box.
setInterval(async()=>{MESS=messLoad(); if(!MESS||MESS.b||!KFILE||!KPERM||document.hidden||!$z('mess')?.offsetParent) return;
  try{const r=parseK(await (await KFILE.getFile()).text()); if(r.length!==(KROWS||[]).length){KROWS=r; messRender();}}catch(e){}},15000);
// Main way: the folder input works everywhere, also under C:\Program Files.
function pick(){$z('input').click();}
// Optional: remember the folder (Chrome/Edge). Chrome refuses folders under C:\Program Files.
async function remember(){
  try{const d=await window.showDirectoryPicker({id:'sc-logs',mode:'read'}); DIR=d; PERM=true; await idbSet(d); await readDir();}
  catch(e){stat(T('Nicht gemerkt. Liegt Star Citizen unter C:\\Programme, sperrt Chrome das Merken; nimm dann „Log-Ordner laden …“.','Not remembered. If Star Citizen is under C:\\Program Files, Chrome blocks remembering; use “Load log folder …” instead.'));}}
async function reload(){if(KFILE&&KPERM){try{await readK(await KFILE.getFile());}catch(e){}}
  if(!DIR) return pick();
  if(!PERM){PERM=await askPerm(DIR,'read',stat,T('Klick noch einmal auf 🔓, oder nimm „Log-Ordner laden …“.','Click 🔓 again, or use “Load log folder …”.')); render(); if(!PERM) return;}
  try{await readDir();}
  catch(e){stat(T(`⚠ Ordner „${DIR.name}“ nicht erreichbar (verschoben oder gelöscht?). Nimm „Log-Ordner laden …“.`,`⚠ Folder “${DIR.name}” not reachable (moved or deleted?). Use “Load log folder …”.`));}}
// Draw the empty state at once; the remembered folder (IndexedDB) may answer late or not at all.
async function init(){render(); kinit(); const d=DIR_OK?await Promise.race([idbGet(),new Promise(r=>setTimeout(()=>r(null),1500))]):null; if(d){DIR=d; try{PERM=(await d.queryPermission({mode:'read'}))==='granted';}catch(e){PERM=false;}}
  if(DIR&&PERM) await readDir(); else render();}
// Read again by itself: the balance file every 15 s, the logs every 30 s, each only when a file changed and the
// page is visible. Works in the cockpit's background reader as well, so its overview stays current.
let TICK=0;
async function autoRead(){if(BUSY||document.hidden) return; TICK++;
  const kh=KFILE&&KPERM?KFILE:KF2;
  if(kh){try{const f=await kh.getFile(); if(f.lastModified!==KMOD) await readK(f,kh===KF2);}catch(e){}}
  if(TICK%2||!DIR||!PERM) return;
  try{const L=await logDir(DIR), fs=await filesFromDir(L), sig=fs.map(f=>f.name+'|'+f.size+'|'+f.lastModified).sort().join(';');
    // The language file came, went or was rewritten: take the current one, and redraw if nothing else does.
    const ni=await iniFromDir(L), iniNew=!!ni!==!!INI||!!(ni&&INI&&ni.lastModified!==INI.lastModified); if(iniNew) INI=ni;
    if(sig!==SIG){SIG=sig; await readFiles(fs,L===DIR?DIR.name:DIR.name+'\\'+L.name); if(!KFILE&&!KF2) await kFromFolder();}
    else if(iniNew) loaded();}catch(e){}}
setInterval(autoRead,15000);
// For the cockpit's data sources panel: state, and the actions it offers (each runs from a click).
function sources(){return {ok:DIR_OK, dir:DIR?{name:DIR.name,perm:PERM}:null, read:LASTREAD,
  lang:INI?(INI._lang||String(INI.webkitRelativePath||'').split('/').slice(-2,-1)[0]||'?'):null, iniBlocked:INI?null:INIBLOCK,
  k:KFILE?{name:KFILE.name,perm:KPERM,own:true}:KF2?{name:'SC-Cockpit\\'+KF2.name,perm:true,own:false}:null,
  krows:KROWS?KROWS.length:0};}
// The language file is not fixed: translation tools and the launcher replace it while the game runs. So look
// again whenever it is needed, instead of trusting what the first reading found.
async function iniNow(){if(DIR&&PERM){try{INI=await iniFromDir(await logDir(DIR));}catch(e){}} return INI;}
async function useDir(h){DIR=h; PERM=true; SIG=''; await idbSet(h); try{await readDir();}catch(e){}}
// Ask for every remembered file and folder that lacks access, in one click. Chrome may offer "allow on every visit".
async function allow(){const out=[];
  if(DIR&&!PERM){try{PERM=(await DIR.requestPermission({mode:'read'}))==='granted';}catch(e){} out.push(PERM);}
  if(KFILE&&!KPERM){try{KPERM=(await KFILE.requestPermission({mode:'read'}))==='granted';}catch(e){} out.push(KPERM);}
  if(DIR&&PERM){SIG=''; try{await readDir();}catch(e){}}
  if(KFILE&&KPERM){try{await readK(await KFILE.getFile());}catch(e){}}
  render(); return out.every(Boolean);}
async function kOwn(){await kpick();}
async function kFolder(){KFILE=null; KPERM=false; KMOD=0; await idbSet(null,'kfile'); KROWS=null; await kFromFolder(); render();}

/* ---------- rendering ---------- */
const fmtT=s=>s?new Date(s).toLocaleString(L()==='en'?'en-GB':'de-DE',{dateStyle:'short',timeStyle:'short'}):'–';
const tOnly=s=>s?new Date(s).toLocaleTimeString(L()==='en'?'en-GB':'de-DE',{hour:'2-digit',minute:'2-digit'}):'';
function dur(a,b){if(!a||!b) return '–'; const m=Math.max(0,Math.round((new Date(b)-new Date(a))/60000)); return m>=60?`${Math.floor(m/60)} h ${m%60} min`:`${m} min`;}
function endTag(s){return s.ended==='crash'?`<span class="sz-end crash">⚠ ${T('abgestürzt','crashed')} ${tOnly(s.end)}</span>`
  :s.ended==='ok'?`<span class="sz-end ok">✓ ${T('beendet','closed')} ${tOnly(s.end)}</span>`:`<span class="sz-end">… ${T('läuft oder ohne Abschluss','running or no proper end')}</span>`;}
const WHY={Collision:['Kollision','collision'],SelfDestruct:['Selbstzerstörung','self-destruct'],Combat:['Kampf','combat'],GameRules:['Spielregel','game rules']};
// Ledger ships of the same model (all words of the log name in the model name, fewest extra words), with cargo on board.
function ledgerShips(cls){const S=(typeof LB!=='undefined'&&LB.ships)?LB.ships():[], w=shipName(cls).toLowerCase().split(/\s+/);
  const hit=S.map(s=>({s,m:String(s.m||'').toLowerCase().split(/[\s']+/)})).filter(x=>w.every(v=>x.m.includes(v)));
  const best=Math.min(...hit.map(x=>x.m.length)); return hit.filter(x=>x.m.length===best).map(x=>x.s);}
function lossHtml(s){if(!s.lost||!s.lost.length) return '';
  const rows=s.lost.map(l=>{const why=WHY[l.why]?T(WHY[l.why][0],WHY[l.why][1]):l.why, on=ledgerShips(l.cls).filter(x=>x.scu>0);
    return `<li><b>${esc(shipName(l.cls))}</b> ${l.lv>=2?T('zerstört','destroyed'):T('außer Gefecht','disabled')} · ${esc(why)} · ${tOnly(l.t)}${on.map(x=>
      `<br><button type="button" class="sz-loc" data-loc="s:${esc(x.id)}">📦 ${T(`${x.scu} SCU laut Logbuch an Bord von „${esc(x.n)}“ – prüfen`,`${x.scu} SCU on board “${esc(x.n)}” per the ledger – check`)}</button>`).join('')}</li>`;}).join('');
  return `<div class="sz-loss"><h4>💥 ${T('Eigene Schiffe verloren','Own ships lost')}</h4><ul>${rows}</ul></div>`;}
function lossCount(s){const n=(s.lost||[]).length; return n?`<span class="sz-lossn">💥 ${n} ${T(n===1?'Schiff verloren':'Schiffe verloren',n===1?'ship lost':'ships lost')}</span>`:'';}
const nf=n=>Math.abs(n).toLocaleString(L()==='en'?'en-GB':'de-DE');
// Signed amount: the sign is always written; colour only adds to it.
const sgn=d=>`<span class="${d>0?'sz-pos':d<0?'sz-neg':''}">${d>0?'+':d<0?'−':'±'}${nf(d)}</span>`;
function acctHtml(s){if(!KROWS) return ''; const k=acct(s);
  if(!k) return `<div class="sz-acct sz-muted">💰 ${T('Für diese Sitzung gibt es keine Kontostand-Aufzeichnung.','No balance recording for this session.')}</div>`;
  const n=k.jumps.length+k.small.n;
  return `<div class="sz-acct"><b>💰 ${T('Konto','Balance')} ${nf(k.from)} → ${nf(k.to)} aUEC (${sgn(k.d)})</b><small>${T('aufgezeichnet','recorded')} ${tOnly(k.t0)}–${tOnly(k.t1)}</small>${n?`<details><summary>${T(n===1?'1 Änderung':`${n} Änderungen`,n===1?'1 change':`${n} changes`)}</summary><ol>${k.jumps.map(j=>
    `<li>${tOnly(j.t)} · ${sgn(j.d)} aUEC${tradeHtml(labelOf(j.t,j.auec))||(j.ship?` · ${esc(shipName(j.ship))}`:'')}<button type="button" class="sz-from" data-from="${esc(j.t)}">⏱ ${T('ab hier messen','measure from here')}</button></li>`).join('')}${k.small.n?`<li>${T(k.small.n===1?'1 kleine Änderung unter 1.000':`${k.small.n} kleine Änderungen unter 1.000 zusammen`,k.small.n===1?'1 small change under 1,000':`${k.small.n} small changes under 1,000 together`)} ${sgn(k.small.sum)} aUEC</li>`:''}</ol></details>`:''}</div>`;}
function locHtml(l){if(!l) return '–'; const p=placeOf(l.raw);
  return p?`<button type="button" class="sz-loc" data-loc="p:${esc(p.id)}" title="${T('Im Fracht-Logbuch öffnen','Open in the cargo ledger')}">${esc(p.n)}</button>`:`<span title="${esc(l.raw)}">${esc(prettyLoc(l.raw))}</span>`;}
// The balance file ends well before the newest session began: recorder not running, or writing elsewhere (game moved).
function kstale(){const el=$z('kstale'); let msg='';
  if(KROWS&&SESS.length){const n=KROWS.filter(x=>Number.isFinite(x.auec)), l=n[n.length-1], s=SESS.find(x=>x.joins.length)||SESS[0];
    if(l&&s&&s.start&&+new Date(s.start)-+new Date(l.t)>10*60000)
      msg=T(`⚠ Die Kontostand-Datei endet am ${fmtT(l.t)}, die neueste Sitzung begann ${fmtT(s.start)}. Lief der Rekorder? Nach einem Umzug des Spiels schreibt er womöglich in eine andere Datei: Sein Fenster zeigt sie oben („Kontostand-Aufzeichnung → …“). Dann „Andere Kontostand-Datei …“ und diese wählen.`,
        `⚠ The balance file ends at ${fmtT(l.t)}, the newest session began ${fmtT(s.start)}. Was the recorder running? After the game moved it may write to another file: its window shows it at the top (“Balance recorder → …”). Then “Other balance file …” and pick that one.`);}
  el.textContent=msg; el.hidden=!msg;}
function render(){STREAM.btn($z('stream')); const last=$z('last'), list=$z('list'), has=!!SESS.length; $z('khint').hidden=!!KROWS; messRender(); kstale();
  $z('kpick').innerHTML=KFILE&&!KPERM?`🔓 ${T('Kontostand-Datei: Zugriff erlauben','Balance file: allow access')}`:`💰 ${T(KROWS?'Andere Kontostand-Datei …':'Kontostand-Datei laden …',KROWS?'Other balance file …':'Load balance file …')}`;
  $z('pick').classList.toggle('pri',!has&&!(DIR&&!PERM&&!/^⚠/.test($z('stat').textContent))); $z('reload').hidden=!DIR; $z('remember').hidden=!DIR_OK;
  $z('remember').innerHTML=`📌 ${DIR?T('Anderen Ordner merken …','Remember other folder …'):T('Ordner merken …','Remember folder …')}`;
  $z('reload').innerHTML=DIR&&!PERM?`🔓 ${T('Zugriff erlauben und einlesen','Allow access and read')}`:`⟳ ${T('Neu einlesen','Read again')}`;
  $z('reload').classList.toggle('pri',!!(DIR&&!PERM&&!/^⚠/.test($z('stat').textContent)));
  if(!has){last.innerHTML=''; list.innerHTML=`<p class="sz-empty">${DIR&&!PERM?T(`Der Ordner „${esc(DIR.name)}“ ist gemerkt; der Browser braucht nach dem Neuladen einmal deine Erlaubnis.`,`The folder “${esc(DIR.name)}” is remembered; after reloading, the browser needs your permission once.`)
    :T('Lade den Log-Ordner von Star Citizen (LIVE oder PTU). Dann siehst du hier, auf welchem Server und wo du zuletzt warst, auch nach einem Absturz.','Load the Star Citizen log folder (LIVE or PTU). Then you see here which server you were on and where, also after a crash.')}</p>`; return;}
  // "Last" = the newest session that joined a server (menu-only sessions are skipped).
  const s=SESS.find(x=>x.joins.length)||SESS[0], j=s.joins[s.joins.length-1];
  publishBord(s);
  // The newest crash, if it is not the session shown as "last": after a crash one usually starts again.
  const c=SESS.find(x=>x.ended==='crash'&&x.joins.length), cj=c&&c.joins[c.joins.length-1];
  const crashCard=c&&c!==s?`<div class="sz-last crash"><h3>⚠ ${T('Letzter Absturz','Last crash')} · ${fmtT(c.end)}</h3>
    <div class="sz-shard">${shardHtml(cj.shard,true)}${copyBtn(cj.shard)}</div>
    <div class="sz-grid"><div><small>Region</small><b>${esc(region(cj.shard))}</b></div><div><small>Server</small><b class="sz-mono">${addrHtml(cj)}</b></div>
      <div><small>${T('Letzter Ort','Last place')}</small>${locHtml(c.loc)}${c.loc?`<small>${tOnly(c.loc.t)}</small>`:''}</div>
      <div><small>${T('Letztes Schiff','Last ship')}</small><b>${c.ship?esc(shipName(c.ship.raw)):'–'}</b></div></div>${acctHtml(c)}${lossHtml(c)}</div>`:'';
  last.innerHTML=crashCard+`<div class="sz-last${s.ended==='crash'?' crash':''}"><h3>${T('Zuletzt','Last time')} · ${fmtT(s.start)}</h3>
    ${j?`<div class="sz-shard">${shardHtml(j.shard,true)}${copyBtn(j.shard)}</div>`:`<div>${T('Kein Server-Beitritt in dieser Sitzung.','No server join in this session.')}</div>`}
    <div class="sz-grid">
      <div><small>Region</small><b>${j?esc(region(j.shard)):'–'}</b></div>
      <div><small>Server</small><b class="sz-mono">${j?addrHtml(j):'–'}</b>${j?`<small>${T('beigetreten','joined')} ${tOnly(j.t)}</small>`:''}</div>
      <div><small>${T('Letzter Ort','Last place')}</small>${locHtml(s.loc)}${s.loc?`<small>${tOnly(s.loc.t)}</small>`:''}</div>
      <div><small>${T('Letztes Schiff','Last ship')}</small><b>${s.ship?esc(shipName(s.ship.raw)):'–'}</b>${s.ship?`<small>${tOnly(s.ship.t)}</small>`:''}</div>
      <div><small>${T('Rechtsgebiet','Jurisdiction')}</small><b>${s.jur?esc(s.jur.n):'–'}</b>${s.jur?`<small>${tOnly(s.jur.t)}</small>`:''}</div>
      <div><small>${T('Ende','End')}</small>${endTag(s)}</div>
    </div>${acctHtml(s)}${lossHtml(s)}</div>`;
  list.innerHTML=`<h2>${T('Letzte Sitzungen','Recent sessions')}</h2><div class="tablewrap"><table><thead><tr><th>${T('Beginn','Start')}</th><th>${T('Dauer','Duration')}</th>${KROWS?`<th>${T('Konto','Balance')}</th>`:''}<th>${T('Ende','End')}</th><th>${T('Letzter Shard','Last shard')}</th><th>${T('Letzter Ort','Last place')}</th><th>${T('Letztes Schiff','Last ship')}</th><th>${T('Server-Beitritte','Server joins')}</th></tr></thead><tbody>${SESS.map(x=>{const lj=x.joins[x.joins.length-1];
    return `<tr><td>${fmtT(x.start)}</td><td>${dur(x.start,x.end)}</td>${KROWS?`<td>${(k=>k?sgn(k.d)+' aUEC':'–')(acct(x))}</td>`:''}<td>${endTag(x)}${lossCount(x)}</td><td>${lj?`${shardHtml(lj.shard)}<br><small>${esc(region(lj.shard))}</small>`:'–'}</td><td>${locHtml(x.loc)}</td><td>${x.ship?esc(shipName(x.ship.raw)):'–'}</td>
      <td>${x.joins.length?`<details><summary>${x.joins.length}</summary><ol>${x.joins.map(k=>`<li>${tOnly(k.t)} · ${shardHtml(k.shard)}</li>`).join('')}</ol></details>`:'0'}</td></tr>`}).join('')}</tbody></table></div>
    <p class="sz-note">${T('Mehrere Beitritte in einer Sitzung entstehen meist über das Hauptmenü. Maßgeblich ist der letzte. Ob das Spiel dich gezielt auf denselben Shard zurücklässt, steht nicht im Log. Shard-Namen (wie im Spiel beim Beitritt) stammen aus einer Tabelle eigener Screenshots und gelten nur für den Spielstand, zu dem sie erfasst wurden; unbekannte Shards zeigen nur die ID.','Several joins in one session usually come from the main menu; the last one counts. Whether the game lets you back onto the same shard is not in the log. Shard names (as the game shows them when joining) come from a table of own screenshots and only hold for the game build they were recorded in; unknown shards show the id only.')}</p>`;}

/* ---------- events ---------- */
$z('pick').addEventListener('click',pick);
STREAM.btn($z('stream')); $z('stream').addEventListener('click',()=>STREAM.set(!STREAM.on())); document.addEventListener('sc:streamer',()=>{if(started) render(); else STREAM.btn($z('stream'));});
$z('reload').addEventListener('click',reload);
$z('remember').addEventListener('click',remember);
$z('kpick').addEventListener('click',kpick);
$z('kinput').addEventListener('change',e=>{const f=e.target.files[0]; if(f) readK(f); e.target.value='';});
$z('input').addEventListener('change',e=>{INI=iniFromInput(e.target.files); const f=filesFromInput(e.target.files); const root=(e.target.files[0]?.webkitRelativePath||'').split('/')[0]; readFiles(f,root||'Logs',true); e.target.value='';});
ROOT().querySelector('#view-sessions').addEventListener('click',async e=>{const c=e.target.closest('[data-copy]');
  if(c){try{await navigator.clipboard.writeText(c.dataset.copy); c.textContent=T('kopiert ✓','copied ✓');}catch(x){c.textContent=T('nicht möglich','not possible');} setTimeout(()=>{c.textContent=T('kopieren','copy');},1600); return;}
  const ms=e.target.closest('[data-mess]'); if(ms) return messAct(ms.dataset.mess);
  const fr=e.target.closest('[data-from]'); if(fr) return messAct('from',fr.dataset.from);
  const l=e.target.closest('[data-loc]'); if(l&&typeof LB!=='undefined'&&LB.openLoc) LB.openLoc(l.dataset.loc);});
let started=false;
return {render(){if(!started){started=true; init();} else render();}, start(){if(!started){started=true; init();}},
  files:()=>FILES, reload, sources, useDir, allow, kOwn, kFolder, folderFile:recFile, autoRead, _items:itemEvents,
  pick, sessions:()=>SESS, ini:()=>INI, iniNow, _setIni:f=>{INI=f;}, status:()=>$z('stat').textContent, _parse:parse, _placeOf:placeOf, _fromInput:filesFromInput, _read:readFiles, _shipName:shipName, _parseK:parseK, _acct:acct, _loadK:t=>{KROWS=parseK(t); render();}, _labels:()=>labels(), _publish:publishTrades, _bord:()=>{const s=SESS.find(x=>x.joins.length)||SESS[0]; publishBord(s); try{return JSON.parse(localStorage.getItem(BKEY)||'null');}catch(e){return null;}}, _boxDiff:boxDiff, _mess:()=>messData(), _load:(list)=>{SESS=list; render(); loaded();}};
})();
"""

# Bake the id table into the script (one place, also used by the SC Cockpit build).
if SZ_JS.count("/*__GUIDS__*/{}") != 1:
    raise ValueError("Platzhalter /*__GUIDS__*/{} fehlt oder ist doppelt")
SZ_JS = SZ_JS.replace("/*__GUIDS__*/{}", json.dumps(guid_table(), ensure_ascii=False))
