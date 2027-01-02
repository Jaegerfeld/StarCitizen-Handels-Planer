# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       18.11.2026
# Geändert:       02.01.2027
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Oberfläche des Reiters „Fracht-Logbuch“ (HTML, CSS, JS): Der Spieler führt
#   Buch, welche Ware in welchen Containern an welcher Station oder auf welchem
#   seiner Schiffe liegt. Links die eigenen Schiffe mit Füllbalken (Überladen
#   je Schiff schaltbar, Standard +1/3), rechts die Orte mit Frachtaufzug nach
#   System und Planet, in der Mitte der gewählte Ort mit seinen Posten.
#   Verschieben per Drag & Drop oder per Klick/Antippen mit Mengenabfrage
#   (Container-Anzahl oder SCU), Einbuchen, Ausbuchen, Journal mit Rückgängig.
#   Warnungen (Laderaum, Containergröße, illegal, flüchtig) sperren nie.
#   Schritt 2: Suche über alle Orte und Schiffe, Lagerwert je Posten, Ort und
#   gesamt (Verkaufspreis aus den star-head-Daten dieser Seite, sonst UEX-
#   Durchschnitt), optionaler Einkaufspreis mit Gewinn-Schätzung, Sprung zu
#   „Alle Waren“ für alle Verkaufsorte.
#   1.8: Umpacken in andere Containergrößen (nur echte Größen, Rest gierig in
#   kleinere), Speicherdatei frei wählbar (File System Access API in Chrome/Edge,
#   z. B. USB-Stick oder geteilter Ordner; Änderungen von außen werden erkannt),
#   Suchergebnisse mit Wert.
#   Gespeichert wird nur im Browser; Export als JSON (auch wieder einlesbar)
#   und XLSX (ohne fremde Bibliothek, eigener ZIP-Schreiber). Kein Server.
#   Alles ist mit lb- bzw. #view-ledger abgegrenzt.
#   Gemeinsame Flotte (seit 1.23.0): Die eigenen Schiffe sind die gemeinsame
#   Flotte der SC-Tools (flotte.py, auch im Komponenten-Reiter des Schiffskauf-
#   Planers). Das Logbuch übernimmt beim Start und bei Änderungen in einem anderen
#   Tab neue, umbenannte und entfernte Schiffe (nur Typen mit Laderaum) und
#   schreibt seine eigenen zurück; Ladung, Überladen und Journal bleiben hier.
#   Ein Schiff mit Fracht an Bord wird nie von außen entfernt.
#   Aus dem Log (seit 1.37.0): Der Reiter „Sitzungen“ legt erkannte Käufe und
#   Verkäufe am Warenterminal unter scha_logtrades_v1 ab. Das Feld „Aus dem Log
#   erkannt“ bietet sie zum Übernehmen an (Konvention: Ware liegt im Stations-
#   inventar; Umladen Station/Schiff bleibt Handarbeit). Erst ab dem Einschalten,
#   wahlweise automatisch; Handel direkt am Schiff (autoLoading), unklare Ware
#   oder unklarer Ort fragen immer nach. Kisten eines Kaufs, die das Log nicht
#   nennt, schätzt das Logbuch aus der Menge; fragen nur mit „Kistengrößen
#   abfragen“ (seit 1.55.0). Konzept: Hilfe + Tipps/
#   Fracht-Logbuch/Konzept_Logbuch_aus_dem_Log.md (L1–L6, 30.11.2026).
#   Was überwacht wird (seit 1.61.0): Im Inventar wählt der Spieler, welche
#   Arten und Unterarten (aus dem Katalog) aus dem Log übernommen werden, dazu
#   das Merkmal Wikelo; ersetzt den Schalter „nur Wichtiges“. Auslagern zählt
#   nach Bestand, gemischte Ereignisse übernehmen nur den überwachten Teil.
#   Konzept: Hilfe + Tipps/Fracht-Logbuch/Konzept_Inventar_Ueberwachung.md.
#   Leeren (seit 1.95.0): Am gewählten Schiff oder Ort bucht „Laderaum leeren“
#   bzw. „Lager leeren“ alle Fracht dort aus (mit Rückfrage), der Papierkorb an
#   einer Ware nur diese Sorte (sofort, Rückgängig holt sie zurück). Gedacht zum
#   Aufräumen, wenn das Log einen Verkauf oder Schiffswechsel nicht erkannt hat.
#   Einbuchen (seit 1.95.0): Knöpfe +1, +5, +10, +50 neben „Anzahl“ zählen die
#   Zahl im Feld per Klick hoch (Roberts Entwurf vom 02.01.2027). Seit 1.96.0
#   startet die Anzahl bei 0, und mit gehaltener Alt-Taste ziehen die Knöpfe ab
#   (Beschriftung −1, −5 …), nie unter 0.
# =============================================================================
"""HTML, CSS and JS fragments of the "Fracht-Logbuch" tab, inserted by the page builder."""
from einzelstuecke_seite import ES_CSS, ES_JS

#: Tab button, placed after the existing view tabs.
LB_TAB = ('    <button class="tab" role="tab" data-view="ledger" aria-selected="false">'
          '<span class="de">Fracht-Logbuch</span><span class="en">Cargo ledger</span></button>\n')

#: Panel and dialogs.
LB_HTML = r"""
  <!-- Cargo ledger -->
  <section class="panel hide" id="view-ledger">
    <div class="lb-mode" id="lb-mode" role="group" aria-label="Logbuch / Ledger">
      <button type="button" class="btn" data-mode="cargo"><span class="de">Fracht</span><span class="en">Cargo</span></button>
      <button type="button" class="btn" data-mode="items"><span class="de">Inventar</span><span class="en">Inventory</span></button>
    </div>
    <div class="lb-bar">
      <button type="button" class="btn" id="lb-undo" disabled>↶ <span class="de">Rückgängig</span><span class="en">Undo</span></button>
      <label class="lb-find"><span class="de">Ware im Logbuch suchen</span><span class="en">Find a commodity in the ledger</span><input type="search" id="lb-fq" autocomplete="off"></label>
      <span class="lb-sp"></span>
      <span class="lb-total" id="lb-total" aria-live="polite"></span>
      <button type="button" class="btn" id="lb-xlsx">⬇ <span class="de">Export XLSX</span><span class="en">Export XLSX</span></button>
      <button type="button" class="btn" id="lb-json">⬇ <span class="de">Export JSON</span><span class="en">Export JSON</span></button>
      <button type="button" class="btn" id="lb-imp">⬆ <span class="de">JSON einlesen</span><span class="en">Import JSON</span></button>
      <button type="button" class="btn" id="lb-handy">📱 <span class="de">Aufs Handy …</span><span class="en">To the phone …</span></button>
      <button type="button" class="btn" id="lb-store">💾 <span class="de">Speicherort …</span><span class="en">Storage …</span></button>
      <button type="button" class="btn danger lb-wipe" id="lb-wipe">🗑 <span class="lb-o-c"><span class="de">Fracht: alles löschen …</span><span class="en">Cargo: delete all …</span></span><span class="lb-o-i"><span class="de">Inventar: alles löschen …</span><span class="en">Inventory: delete all …</span></span></button>
      <input type="file" id="lb-file" accept=".json,application/json" hidden>
    </div>
    <p class="lb-note" id="lb-storeinfo"></p>
    <div id="lb-inbox" class="lb-inbox" aria-live="polite" hidden></div>
    <div id="lb-found" class="lb-found" aria-live="polite"></div>
    <div class="lb-grid">
      <aside class="lb-col" aria-labelledby="lb-hs">
        <h3 id="lb-hs"><span class="de">Meine Schiffe</span><span class="en">My ships</span></h3>
        <div id="lb-ships"></div>
        <button type="button" class="btn lb-add" id="lb-addship">+ <span class="de">Schiff hinzufügen</span><span class="en">Add ship</span></button>
      </aside>
      <main class="lb-mid" id="lb-mid" aria-live="polite"></main>
      <aside class="lb-col" aria-labelledby="lb-hp">
        <h3 id="lb-hp"><span class="de">Orte</span><span class="en">Places</span></h3>
        <label class="lb-f"><span class="de">Suche</span><span class="en">Search</span><input type="search" id="lb-q" autocomplete="off"></label>
        <div class="lb-f2">
          <label class="lb-f"><span class="de">System</span><span class="en">System</span><select id="lb-sys"></select></label>
          <label class="lb-chk"><input type="checkbox" id="lb-only"> <span class="lb-o-c"><span class="de">nur mit Fracht, Schiff oder Notiz</span><span class="en">with cargo, a ship or a note only</span></span><span class="lb-o-i"><span class="de">nur mit Gegenständen</span><span class="en">with items only</span></span></label>
        </div>
        <div id="lb-places" class="lb-places"></div>
      </aside>
    </div>
    <details class="lb-journal"><summary><span class="de">Journal</span><span class="en">Journal</span> <span id="lb-jn"></span></summary><ol id="lb-log"></ol></details>
  </section>

  <dialog id="lb-dlg" class="lb-dlg" aria-labelledby="lb-dt"><form method="dialog" id="lb-form"><h3 id="lb-dt"></h3><div id="lb-db"></div><div class="lb-warn" id="lb-dw" role="status"></div><div class="lb-dbtn" id="lb-dbtn"></div></form></dialog>
  <datalist id="lb-wlist"></datalist><datalist id="lb-slist"></datalist><datalist id="lb-ilist"></datalist><datalist id="lb-qlist"></datalist>
"""

#: Styles, all scoped to the ledger panel and its dialog.
LB_CSS = r"""
  #view-ledger .lb-mode{display:flex;gap:8px;margin:0 0 10px}
  #view-ledger .lb-mode .btn{min-height:40px}
  #view-ledger .lb-mode .btn[aria-pressed="true"],#view-ledger .lb-igrp .btn[aria-pressed="true"]{border-color:var(--accent);color:var(--accent);font-weight:700}
  #view-ledger.lb-items-on .lb-find,#view-ledger.lb-items-on #lb-found,#view-ledger.lb-items-on #lb-total{display:none}
  #view-ledger .lb-o-i,#view-ledger.lb-items-on .lb-o-c{display:none}
  #view-ledger.lb-items-on .lb-o-i{display:inline}
  #view-ledger .lb-wipe{margin-left:12px}
  #view-ledger .lb-iform{display:grid;grid-template-columns:minmax(0,2fr) 84px minmax(0,1fr);gap:10px 12px;align-items:end;background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:12px 0 14px}
  #view-ledger .lb-iform h3{grid-column:1/-1;margin:0;font-size:16px}
  #view-ledger .lb-iform .lb-f{margin:0}
  #view-ledger .lb-iform input,#view-ledger .lb-iform select{width:100%;min-height:38px}
  #view-ledger .lb-i-x,#view-ledger .lb-i-l{grid-column:1/-1}
  #view-ledger .lb-ibtn{grid-column:1/-1;display:flex;gap:8px;flex-wrap:wrap} #view-ledger .lb-ibtn .btn{min-height:40px}
  #view-ledger .lb-ierr{grid-column:1/-1;margin:0;color:var(--bad,#c0392b);font-weight:600;min-height:0}
  #view-ledger .lb-ierr:empty{display:none}
  #view-ledger .lb-iform .bad{outline:2px solid var(--bad,#c0392b);outline-offset:1px}
  #view-ledger .lb-imeta{display:block;color:var(--muted);font-size:12px;font-weight:400}
  #view-ledger .lb-ihint{grid-column:1/-1;margin:-4px 0 2px;color:var(--muted);font-size:12.5px}
  #view-ledger .lb-iqbox{display:contents}
  #view-ledger .lb-gchips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px} #view-ledger .lb-gchip{min-height:36px}
  #view-ledger .lb-gchip[aria-pressed="true"]{border-color:var(--accent);color:var(--accent);font-weight:700}
  #view-ledger .lb-gsub{align-items:center;padding-left:10px;border-left:3px solid var(--accent)} #view-ledger .lb-gsub span{font-size:13px;color:var(--muted)}
  @media (pointer:coarse){#view-ledger .lb-gchip{min-height:44px}}
  #view-ledger .lb-itools{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:end;margin:12px 0 10px}
  #view-ledger .lb-itools .lb-f{margin:0;flex:1 1 220px} #view-ledger .lb-itools input{width:100%;min-height:38px}
  #view-ledger .lb-igrp{display:flex;gap:8px;align-items:center;color:var(--muted);font-size:14px} #view-ledger .lb-igrp .btn{min-height:36px}
  #view-ledger .lb-isum{color:var(--muted);font-size:14px;flex-basis:100%}
  #view-ledger .lb-itab{width:100%;border-collapse:collapse;background:var(--panel)}
  #view-ledger .lb-itab th,#view-ledger .lb-itab td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle;font-size:14px}
  #view-ledger .lb-itab th{font-size:13px;color:var(--muted);background:var(--panel2)}
  #view-ledger .lb-itab td.num,#view-ledger .lb-itab th.num{text-align:right;white-space:nowrap}
  #view-ledger .lb-itab tr.grp td{background:var(--panel2);font-weight:700}
  #view-ledger .lb-itab tr.grp small{font-weight:400;color:var(--muted);margin-left:8px}
  #view-ledger .lb-itab .act{white-space:nowrap;text-align:right}
  #view-ledger .lb-itab th .lb-isort{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:4px;min-height:32px;padding:0 2px;font:inherit;color:inherit}
  #view-ledger .lb-itab th .lb-isort:hover{color:var(--text)} #view-ledger .lb-itab th .lb-isort:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:3px}
  #view-ledger .lb-itab th[aria-sort="ascending"],#view-ledger .lb-itab th[aria-sort="descending"]{color:var(--accent)}
  #view-ledger .lb-iqf{margin:0;flex:0 0 auto} #view-ledger .lb-iqf select{min-height:38px}
  #view-ledger .lb-itab .act .btn{min-height:36px;padding:4px 10px;font-size:13px}
  #view-ledger .lb-itab .act .lb-idel{margin-left:14px;border-color:transparent;color:var(--muted)}
  #view-ledger .lb-itab .act .lb-idel:hover{color:var(--bad,#c0392b);border-color:currentColor}
  #view-ledger .lb-iloc{background:none;border:0;padding:0;font:inherit;color:var(--accent);text-decoration:underline;text-underline-offset:3px;cursor:pointer;text-align:left}
  #view-ledger .lb-iq{display:inline-block;border:1px solid var(--line);border-radius:5px;padding:0 6px;font-size:12.5px;color:var(--muted)}
  #view-ledger .lb-iempty{color:var(--muted);padding:16px 6px}
  #view-ledger .lb-ihere{margin:12px 0 0}
  #view-ledger .lb-iback{margin:0 0 6px}
  #view-ledger .lb-place.home{border-color:var(--accent2,var(--accent));background:var(--panel2)}
  #view-ledger .lb-ghome{color:var(--accent2,var(--accent))}
  #view-ledger .lb-place.fav{border-color:var(--accent)}
  #view-ledger .lb-gfav{color:var(--accent)}
  #view-ledger .lb-park{margin:14px 0 0;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--panel2)}
  #view-ledger .lb-park h3{margin:0 0 6px;font-size:15px}
  #view-ledger .lb-park ul{list-style:none;margin:0 0 8px;padding:0;display:flex;flex-direction:column;gap:6px}
  #view-ledger .lb-park li{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;justify-content:space-between}
  #view-ledger .lb-park li small{color:var(--muted)}
  #view-ledger .lb-park .btn{min-height:36px;padding:4px 10px;font-size:13px}
  #view-ledger .lb-park form{display:flex;flex-wrap:wrap;gap:8px;align-items:end}
  #view-ledger .lb-park select{min-height:36px;max-width:100%}
  #view-ledger .lb-at{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin:8px 0 0}
  #view-ledger .lb-at select{min-height:36px;max-width:100%}
  #view-ledger .lb-homeflag{display:inline-flex;align-items:center;font-weight:700;color:var(--accent2,var(--accent));margin-right:4px}
  @media (max-width:760px){#view-ledger .lb-itab .note-col{display:none}}
  #view-ledger .lb-bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:0 0 6px}
  #view-ledger .lb-inbox{border:1px solid var(--line);border-radius:10px;background:var(--panel2);padding:10px 12px;margin:0 0 10px}
  #view-ledger .lb-inbox[hidden],#view-ledger.lb-items-on #lb-inbox{display:none}
  #view-ledger .lb-inbox.quiet{background:none;padding:6px 12px;color:var(--muted)}
  #view-ledger .lb-ibh{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}
  #view-ledger .lb-ibh>span{flex:1 1 320px}
  #view-ledger .lb-ibh h3{font-family:var(--disp);font-size:15px;margin:0;flex:1 1 auto}
  #view-ledger .lb-inbox .btn{min-height:44px}
  #view-ledger .lb-inbox ol{list-style:none;margin:8px 0 0;padding:0;display:flex;flex-direction:column}
  #view-ledger .lb-tr{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;border-top:1px solid var(--line);padding:8px 0}
  #view-ledger .lb-trx{flex:1 1 280px;overflow-wrap:anywhere}
  #view-ledger .lb-trx small{color:var(--muted)}
  #view-ledger .lb-tr label{display:flex;flex-direction:column;gap:2px;font-size:12px;color:var(--muted);max-width:100%}
  #view-ledger .lb-tr select,#view-ledger .lb-tr input{font:inherit;font-size:14px;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:6px 8px;min-height:40px;max-width:100%}
  #view-ledger .lb-tr .btn{min-height:40px;padding:4px 14px}
  #view-ledger .lb-need{flex-basis:100%;color:var(--bad);font-size:13px}
  #view-ledger .lb-guess{flex-basis:100%;color:var(--muted);font-size:13px}
  #view-ledger .lb-quiet{background:none;border:none;color:var(--muted);text-decoration:underline;cursor:pointer;min-height:40px;padding:0 6px;font:inherit;font-size:13px}
  #view-ledger .lb-auto{display:inline-flex;gap:6px;align-items:center;min-height:44px;cursor:pointer}
  #view-ledger .lb-auto input{width:20px;height:20px}
  #view-ledger .lb-iun{color:var(--muted)}
  #view-ledger .lb-wsum{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center;flex-basis:100%;font-size:13px;color:var(--muted)}
  #view-ledger .lb-wsum .btn{min-height:44px}
  #view-ledger .lb-watch{flex-basis:100%;border:1px solid var(--line);border-radius:10px;background:var(--panel);padding:10px 12px;margin-top:6px}
  #view-ledger .lb-watch h4{margin:0 0 4px;font-size:14px}
  #view-ledger .lb-wpre{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:center;margin:0 0 6px}
  #view-ledger .lb-wpre label,#view-ledger .lb-wart,#view-ledger .lb-wua{display:inline-flex;gap:6px;align-items:center;min-height:44px;cursor:pointer}
  #view-ledger .lb-watch input{width:20px;height:20px;flex:none}
  #view-ledger .lb-wgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:4px 18px}
  #view-ledger .lb-wblk h5{margin:8px 0 0;font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
  #view-ledger .lb-wrow{display:flex;flex-wrap:wrap;align-items:center;gap:0 6px}
  #view-ledger .lb-wart small,#view-ledger .lb-wua small{color:var(--muted)}
  #view-ledger .lb-wsub{display:flex;flex-direction:column;padding-left:28px;flex-basis:100%}
  #view-ledger .lb-wexp{min-height:44px;min-width:44px}
  #view-ledger .lb-whint{font-size:12px;color:var(--muted);margin:8px 0 0}
  #view-ledger .lb-ibf{display:flex;gap:12px;justify-content:flex-end;flex-wrap:wrap}
  #view-ledger .lb-bar .btn{min-height:44px}
  #view-ledger .lb-sp{flex:1}
  #view-ledger .lb-find{display:flex;flex-direction:column;gap:3px;font-size:12px;color:var(--muted)}
  #view-ledger .lb-find input{font:inherit;font-size:14px;background:var(--panel2);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:7px 10px;min-height:44px;min-width:240px}
  #view-ledger .lb-total{font-family:var(--disp);font-weight:700;font-size:15px}
  .lb-found:empty{display:none}
  .lb-found{background:var(--panel2);border:1px solid var(--accent);border-radius:10px;padding:10px 12px;margin:0 0 12px}
  .lb-fw{margin:4px 0} .lb-fw b{font-family:var(--disp);font-size:15.5px;margin-right:6px}
  .lb-floc{font:inherit;font-size:13.5px;min-height:36px;margin:3px 6px 3px 0;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
  .lb-floc:hover,.lb-floc:focus-visible{border-color:var(--accent);color:var(--accent)}
  .lb-sell{font-size:13px;color:var(--muted);margin-top:3px}
  .lb-val{font-family:var(--disp);font-weight:700;font-size:15px;margin:0 0 6px}
  .lb-pos{color:var(--ok)} .lb-neg{color:var(--bad)}
  .lb-note .btn{min-height:36px;margin-left:8px;padding:4px 12px}
  .lb-note.warn{color:var(--ink);background:var(--panel2);border-left:4px solid var(--accent2);border-radius:0 8px 8px 0;padding:8px 10px;white-space:normal;font-size:12.5px}
  .lb-ask{display:block;margin:4px 0}
  .lb-dlg .lb-info{font-size:13.5px;margin:0 0 10px}
  .lb-link{font:inherit;font-size:13px;background:none;border:0;color:var(--accent);text-decoration:underline;cursor:pointer;min-height:32px;padding:0 4px}
  #view-ledger .lb-note{color:var(--muted);font-size:12.5px;margin:0 0 12px}
  #view-ledger .lb-grid{display:grid;grid-template-columns:250px minmax(0,1fr) 270px;gap:14px;align-items:start}
  #view-ledger .lb-col{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:10px}
  #view-ledger h3{font-family:var(--disp);font-size:15px;letter-spacing:.06em;text-transform:uppercase;color:var(--accent);margin:0 0 8px}
  #view-ledger .lb-add{width:100%;margin-top:8px;min-height:44px;justify-content:center}
  .lb-imp{display:block;margin-top:4px}
  .lb-ship,.lb-place{display:block;width:100%;text-align:left;font:inherit;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 10px;margin:0 0 6px;min-height:44px;cursor:pointer}
  .lb-ship:hover,.lb-place:hover,.lb-ship:focus-visible,.lb-place:focus-visible{border-color:var(--accent)}
  .lb-ship[aria-current="true"],.lb-place[aria-current="true"]{border:2px solid var(--accent)}
  .lb-ship.drop,.lb-place.drop{background:var(--glow);border-color:var(--accent);border-style:dashed}
  .lb-ship b,.lb-place b{font-family:var(--disp);font-size:15.5px}
  .lb-ship small,.lb-place small{display:block;color:var(--muted);font-size:12px}
  .lb-fill{position:relative;height:8px;border-radius:5px;background:var(--line);margin:5px 0 2px;overflow:hidden}
  .lb-fill i{position:absolute;left:0;top:0;bottom:0;background:var(--accent)}
  .lb-fill i.over{background:repeating-linear-gradient(45deg,var(--bad) 0 4px,var(--accent2) 4px 8px)}
  .lb-fill s{position:absolute;top:-2px;bottom:-2px;width:2px;background:var(--ink);opacity:.6}
  .lb-scu{font-size:12px;color:var(--muted)} .lb-scu .lb-ow{color:var(--bad);font-weight:700}
  #view-ledger .lb-f{display:flex;flex-direction:column;gap:3px;font-size:12px;color:var(--muted);margin:0 0 8px}
  #view-ledger .lb-f input,#view-ledger .lb-f select,.lb-dlg input,.lb-dlg select{font:inherit;font-size:14px;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:7px 10px;min-height:40px}
  #view-ledger .lb-f2{display:flex;gap:8px;align-items:end;flex-wrap:wrap}
  .lb-chk{display:flex;gap:6px;align-items:center;font-size:13.5px;min-height:40px;cursor:pointer;margin:0 0 8px}
  .lb-chk input{width:18px;height:18px;accent-color:var(--accent)}
  .lb-places{max-height:640px;overflow:auto;padding-right:2px}
  .lb-gsys{font-family:var(--disp);font-weight:700;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent2);margin:10px 0 4px}
  .lb-gbody{font-size:12px;color:var(--muted);margin:6px 0 3px}
  .lb-badge{float:right;font-family:var(--disp);font-weight:700;font-size:12.5px;color:var(--accent)}
  #view-ledger .lb-mid{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px;min-height:340px;display:flex;flex-direction:column}
  /* Notes sit at the bottom of the middle column. */
  .lb-memo{margin-top:auto;padding-top:14px}
  .lb-memo label{display:block;font-family:var(--disp);font-weight:700;font-size:14px;margin:8px 0 6px;padding-top:12px;border-top:1px solid var(--line)}
  .lb-memo textarea{display:block;width:100%;box-sizing:border-box;min-height:104px;resize:vertical;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--panel2);color:var(--ink);font:inherit;font-size:15px;line-height:1.45}
  .lb-memo textarea:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
  .lb-memostat{color:var(--muted);font-size:12.5px;margin-top:4px;min-height:1.3em}
  .lb-memoflag{display:block;color:var(--accent2,var(--accent));font-weight:700}
  .lb-ival small{color:var(--muted)}
  .lb-merk{margin-top:16px;padding-top:12px;border-top:1px solid var(--line)}
  .lb-merk h3{font-family:var(--disp);font-size:15px;margin:0 0 6px}
  .lb-merk ul{list-style:none;margin:0 0 8px;padding:0;display:flex;flex-direction:column;gap:6px}
  .lb-merk li{background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:2px 10px 6px}
  .lb-merk li label{display:flex;gap:8px;align-items:flex-start;min-height:40px;padding-top:9px;cursor:pointer;overflow-wrap:anywhere}
  .lb-merk li small{display:block;color:var(--muted);font-size:12.5px;padding-left:24px}
  .lb-merkrow{display:flex;gap:6px} .lb-merkrow input{flex:1 1 auto;min-width:0;min-height:40px} .lb-merkrow .btn{min-height:40px;white-space:nowrap}
  .lb-merk+.lb-memo{margin-top:0}
  .lb-mid h2{margin:0;font-size:22px}
  .lb-meta{color:var(--muted);font-size:13px;margin:2px 0 10px}
  .lb-acts{display:flex;gap:8px;flex-wrap:wrap;margin:6px 0 12px}
  .lb-acts .btn{min-height:44px}
  .lb-acts .btn.pri{background:var(--accent);border-color:var(--accent);color:var(--bg)}
  .lb-acts .btn.danger{margin-left:auto}
  .lb-wdel{font:inherit;min-width:44px;min-height:36px;border-radius:8px;border:1px solid var(--line);background:none;color:var(--ink);cursor:pointer}
  .lb-wdel:hover,.lb-wdel:focus-visible{border-color:var(--bad);color:var(--bad)}
  .lb-ware{border-top:1px solid var(--line);padding:10px 0 6px}
  .lb-ware:first-of-type{border-top:0}
  .lb-wh{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
  .lb-wh b,.lb-wname{font-family:var(--disp);font-size:16.5px;font-weight:700}
  .lb-wname{background:none;border:0;padding:2px 0;min-height:28px;color:var(--ink);cursor:pointer;text-align:left;text-decoration:underline dotted;text-underline-offset:4px;text-decoration-color:var(--muted)}
  .lb-wname:hover,.lb-wname:focus-visible{color:var(--accent);text-decoration:underline solid} .lb-wh .lb-tot{margin-left:auto;font-family:var(--disp);font-weight:700}
  .lb-tag{font-size:11px;font-weight:700;border-radius:20px;padding:0 8px;border:1px solid var(--line);color:var(--muted)}
  .lb-tag.il{border-color:var(--bad);color:var(--bad)} .lb-tag.vol{border-color:var(--accent2);color:var(--accent2)}
  .lb-chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
  .lb-chip{font:inherit;font-family:var(--disp);font-weight:700;font-size:14px;min-height:44px;min-width:88px;padding:0 12px;border-radius:8px;border:1px solid var(--line);background:var(--panel2);color:var(--ink);cursor:grab}
  .lb-chip:hover,.lb-chip:focus-visible{border-color:var(--accent);color:var(--accent)}
  .lb-chip small{font-weight:500;color:var(--muted);margin-left:4px}
  .lb-empty{color:var(--muted);padding:16px 4px}
  .lb-empty .btn{margin-top:10px;min-height:44px}
  .lb-journal{margin-top:14px;border:1px solid var(--line);border-radius:10px;padding:8px 12px;background:var(--panel2)}
  .lb-journal summary{cursor:pointer;font-family:var(--disp);font-weight:700;min-height:32px;display:flex;align-items:center;gap:6px}
  .lb-journal ol{margin:6px 0 4px;padding-left:22px;max-height:260px;overflow:auto;font-size:13px}
  .lb-journal li{margin:2px 0} .lb-journal time{color:var(--muted);font-variant-numeric:tabular-nums;margin-right:6px}
  .lb-dlg{border:1px solid var(--line);border-radius:12px;background:var(--panel);color:var(--ink);padding:18px 20px;width:min(460px,94vw);box-shadow:var(--shadow)}
  .lb-dlg::backdrop{background:rgba(0,0,0,.45)}
  .lb-dlg h3{font-family:var(--disp);font-size:20px;margin:0 0 10px}
  .lb-dlg label{display:flex;flex-direction:column;gap:4px;font-size:12.5px;color:var(--muted);margin:0 0 10px}
  .lb-dlg .lb-row{display:flex;gap:10px;flex-wrap:wrap}
  .lb-dlg .lb-row>label{flex:1 1 120px}
  .lb-dlg .lb-row>label.lb-cnt{flex:0 1 84px;min-width:0}
  .lb-dlg .lb-cnt input{width:100%;min-width:0}
  .lb-dlg .lb-step{display:flex;gap:6px;flex-wrap:wrap;align-self:flex-end;margin:0 0 10px}
  .lb-stepb{font:inherit;font-family:var(--disp);font-weight:700;font-size:14px;min-width:40px;min-height:40px;padding:0 6px;border-radius:8px;border:1px solid var(--line);background:var(--panel2);color:var(--ink);cursor:pointer}
  .lb-stepb:hover,.lb-stepb:focus-visible{border-color:var(--accent);color:var(--accent)}
  .lb-stepb.minus,.lb-stepb.minus:hover,.lb-stepb.minus:focus-visible{border-color:var(--bad);color:var(--bad)}
  @media (hover:none){.lb-dlg .lb-althint{display:none}}
  .lb-dlg fieldset{border:1px solid var(--line);border-radius:8px;margin:0 0 10px;padding:4px 10px;display:flex;gap:14px}
  .lb-dlg fieldset label{flex-direction:row;align-items:center;gap:6px;font-size:14px;color:var(--ink);margin:0;min-height:40px}
  .lb-dlg .lb-hint{font-size:12.5px;color:var(--muted);margin:-4px 0 10px}
  .lb-warn:empty{display:none}
  .lb-warn{background:var(--panel2);border-left:4px solid var(--accent2);border-radius:0 8px 8px 0;padding:8px 10px;font-size:13px;margin:0 0 10px}
  .lb-warn p{margin:0 0 3px}
  .lb-dbtn{display:flex;gap:10px;flex-wrap:wrap;margin-top:6px}
  .lb-dbtn .btn{min-height:44px}
  .lb-dbtn .pri{background:var(--accent);border-color:var(--accent);color:var(--bg)}
  .lb-dbtn .danger{border-color:var(--bad);color:var(--bad);margin-left:auto}
  @media (max-width:900px){
    #view-ledger .lb-grid{grid-template-columns:minmax(0,1fr)}
    #view-ledger .lb-mid{order:-1}
    .lb-places{max-height:360px}
  }
""" + ES_CSS

#: Behaviour. Runs before the page's view switcher, which calls ``LB.render``.
LB_JS = r"""
/* ---------- Cargo ledger ---------- */
const LB=(function(){
const M=/*__LB__*/null;
const KEY='scha_ledger_v1';
const L=()=>(document.documentElement.getAttribute('lang')||'de').slice(0,2);
const T=(de,en)=>L()==='en'?en:de;
const $l=id=>document.getElementById('lb-'+id);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const nf=n=>Number(n||0).toLocaleString(L()==='en'?'en-US':'de-DE');
if(!M){return {places:[], openLoc(){}, render(){const b=document.getElementById('view-ledger');
  if(b) b.innerHTML=`<p class="lb-empty">${T('Die Stammdaten (Orte, Waren, Schiffe) waren beim letzten Bau nicht erreichbar. Der nächste Bau holt sie neu.','The master data (places, commodities, ships) was unavailable at the last build. The next build fetches it again.')}</p>`;}};}
const PL={}; for(const p of M.places) PL[p.id]=p;
// Places learned from the Game.log (since 1.88.0): Starchitect planets (Nyx I since 5.0) make their bases at run
// time, so no master data names them; the sessions tab reads each name from the log when a freight elevator is
// opened there. Kept in the ledger (S.lp), so they travel with the storage file and the phone, and listed like any
// other place (lg marks them). A place the master data knows by the same id stays as it is.
const cleanLp=a=>Array.isArray(a)?a.filter(p=>p&&typeof p.n==='string'&&p.n.trim()&&typeof p.sys==='string'&&p.sys.trim()).slice(0,500)
  .map(p=>({n:p.n.trim().slice(0,100),sys:p.sys.trim().slice(0,40),body:String(p.body||'').slice(0,40),...(p.raw?{raw:String(p.raw).slice(0,160)}:{}),t:typeof p.t==='string'?p.t:''})):[];
const placeKey=p=>[p.sys!=='Stanton'?1:0,p.sys,p.body||'',p.n];
const byPlace=(a,b)=>{const x=placeKey(a), y=placeKey(b); for(let i=0;i<4;i++){if(x[i]<y[i]) return -1; if(x[i]>y[i]) return 1;} return 0;};
// Add learned places to the place list; returns those that were new (already known ids are skipped).
function mergeLp(a){const add=[];
  for(const p of cleanLp(a)){const id=`${p.sys}|${p.n}`; if(PL[id]) continue;
    const q={id,n:p.n,sys:p.sys,body:p.body,max:0,lg:1,...(p.body?{pl:p.body}:{})}; M.places.push(q); PL[id]=q; add.push(p);}
  if(add.length) M.places.sort(byPlace);
  return add;}
function addLp(a){const add=mergeLp(a); if(add.length) S.lp=(S.lp||[]).concat(add); return add;}
const WA={}; for(const w of M.wares) WA[w.id]=w;
const SH={}; for(const s of M.ships) SH[s.id]=s;

/* ---------- state ---------- */
// The whole ledger: own ships, stock posts (location, commodity, container size, count), journal,
// free-text notes per location ('p:<id>', 's:<id>', '*' = general).
let S={v:1,ships:[],stock:[],log:[],sel:null,notes:{},items:[],home:null,fav:[],at:{},lp:[],lg:{on:null,auto:false,done:{}}};
const NOTE_ALL='*';
const cleanNotes=o=>{const out={}; if(o&&typeof o==='object') for(const k in o) if(typeof o[k]==='string'&&o[k].trim()) out[k]=o[k].slice(0,4000); return out;};
// Items (see "important items"): keep only complete entries, texts cut to a sane length.
const cleanItems=a=>Array.isArray(a)?a.filter(x=>x&&typeof x.l==='string'&&typeof x.n==='string'&&x.n.trim()&&x.c>=1)
  .map(x=>({l:x.l,n:x.n.trim().slice(0,80),c:Math.floor(x.c),...(x.k?{k:String(x.k).slice(0,120)}:{}),...(x.bp>0?{bp:Math.round(x.bp)}:{}),...(x.q?{q:String(x.q).replace(/(\d)\s*\/\s*(?=\d)/g,'$1/').slice(0,30)}:{}),...(x.o?{o:1}:{}),...(x.x?{x:String(x.x).slice(0,200)}:{})})):[];
// Home base: one place ('p:<id>') that leads every place list and target choice; unknown places are dropped.
const cleanHome=h=>typeof h==='string'&&h.slice(0,2)==='p:'&&PL[h.slice(2)]?h:null;
// Favourite places: known places only, each once, in the order they were marked.
const cleanFav=a=>Array.isArray(a)?[...new Set(a.filter(h=>cleanHome(h)))]:[];
// Where a ship of the fleet is parked: {fleetId:{l:'p:<id>', t:ISO date}}; unknown places are dropped.
const cleanAt=o=>{const out={}; if(o&&typeof o==='object') for(const k in o){const v=o[k]; if(v&&cleanHome(v.l)) out[String(k)]={l:v.l,t:typeof v.t==='string'?v.t:''};} return out;};
// Trades from the log: on = from when they are offered (switch-on time), auto = take ready ones without asking,
// done = keys taken over ('u') or dropped ('x'); keys older than 120 days are forgotten (they are past "on" anyway).
// box: what each SCU box holds (from the log) and in which storage it was counted; watch: what is watched (see cleanWatch).
const cleanBox=o=>{const out={}; if(!o||typeof o!=='object') return out; for(const id of Object.keys(o).slice(-60)){const b=o[id]; if(!b||typeof b!=='object') continue;
  const it={}; if(b.it&&typeof b.it==='object') for(const c in b.it) if(b.it[c]>0) it[c]=Math.floor(b.it[c]); out[String(id)]={c:String(b.c||''),it,l:cleanHome(b.l)?b.l:null};} return out;};
// sz: ask for the container sizes of a buy when the log does not name them (off by default since 1.55.0).
// watch: what the inventory takes from the log (since 1.61.0, replaces fok): preset p and, for 'eigen', the rules r.
/* What is watched: a list of rules, each {wo:'global', art, ua (sub-kind), m:'wikelo' or k (catalogue key), an}.
   Today only 'global' and art/ua/m are set; places (wo:'ort:…') and single items (k) are kept for later.
   Presets: 'alles' = no rule (all on), 'wichtig' = the old "important only" switch. Konzept:
   Hilfe + Tipps/Fracht-Logbuch/Konzept_Inventar_Ueberwachung.md (07.12.2026). */
const WPRE={alles:[],wichtig:[{wo:'global',art:'5',an:false},{wo:'global',art:'6',an:false},{wo:'global',art:'1',ua:'Granate',an:false},
  {wo:'global',art:'2',ua:'Magazin',an:false},{wo:'global',art:'7',ua:'Hacking-/Zugangschip',an:false},{wo:'global',art:'7',ua:'Sicherung',an:false}]};
const cleanRule=q=>{if(!q||typeof q!=='object') return null; const r={wo:typeof q.wo==='string'?q.wo:'global',an:q.an!==false};
  if(typeof q.k==='string') r.k=q.k.toLowerCase(); else if(q.m==='wikelo') r.m='wikelo'; else if(typeof q.art==='string'){r.art=q.art; if(typeof q.ua==='string') r.ua=q.ua;} else return null; return r;};
// Without a stored choice: the old switch "important only" (fok, on by default) becomes the preset 'wichtig', off becomes 'alles'.
const cleanWatch=(o,fok)=>{if(!o||typeof o!=='object') return {v:1,p:fok?'wichtig':'alles',r:[]};
  const p=['alles','wichtig','eigen'].includes(o.p)?o.p:'wichtig'; return {v:1,p,r:p==='eigen'&&Array.isArray(o.r)?o.r.map(cleanRule).filter(Boolean).slice(0,500):[]};};
const cleanLg=o=>{const out={on:null,auto:false,done:{},inv:{},box:{},watch:{v:1,p:'wichtig',r:[]},sz:false}; if(!o||typeof o!=='object') return out; out.box=cleanBox(o.box); out.watch=cleanWatch(o.watch,o.fok!==false); out.sz=o.sz===true;
  if(typeof o.on==='string') out.on=o.on; out.auto=!!o.auto; const lim=new Date(Date.now()-120*864e5).toISOString();
  // Inventory: item events count from ion on (set when they arrived, so older ones do not flood in); inv: storage
  // number of the game -> ledger place, confirmed once by the player.
  if(typeof o.ion==='string') out.ion=o.ion; if(typeof o.nul==='string') out.nul=o.nul; if(o.iv===2) out.iv=2; out.inv={}; if(o.inv&&typeof o.inv==='object') for(const k in o.inv) if(cleanHome(o.inv[k])) out.inv[String(k)]=o.inv[k];
  if(o.done&&typeof o.done==='object') for(const k in o.done) if(k>=lim&&(o.done[k]==='u'||o.done[k]==='x')) out.done[k]=o.done[k];
  return out;};
const UNDO=[];
function load(){try{const s=JSON.parse(localStorage.getItem(KEY)||'null'); if(s&&s.v===1) S=Object.assign(S,s);}catch(e){} S.lp=cleanLp(S.lp); mergeLp(S.lp); S.notes=cleanNotes(S.notes); S.items=cleanItems(S.items); S.home=cleanHome(S.home); S.fav=cleanFav(S.fav); S.at=cleanAt(S.at); S.lg=cleanLg(S.lg); if(S.lg.on&&S.lg.iv!==2){S.lg.ion=new Date(Math.max(Date.parse(S.lg.on)||0,Date.now()-864e5)).toISOString(); S.lg.iv=2;}}
function save(){S.saved=new Date().toISOString(); try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){} pushFleet(); pubInv(); if(FH&&FPERM) scheduleWrite();}
/* ---------- inventory for the other planners (G3, since 1.51.0) ---------- */
// Blueprint and Wikelo planner (same origin, also inside the cockpit) read the stock from here: English catalogue
// name, count (cSCU for resources), quality band, place. Written after every save and once the catalogue is there.
// q: quality per material slot of a crafted ship part ("664/616/616"). aus: crafted parts that are out of the storage
// (fitted or carried); kept apart, so nobody counts them as lying somewhere.
const PKEY='sc_inventar_v1';
let PUBT=0;
function pubInv(){clearTimeout(PUBT); PUBT=setTimeout(()=>{
  if(!KAT&&S.items.some(y=>y.k)){katLoad().then(()=>pubWrite()); return;} pubWrite();},300);}
function pubWrite(){const all=S.items.map(y=>{const x=kItem(y.k)||kByName(y.n), m=/(\d+)\s*[–-]\s*(\d+)/.exec(y.q||'');
    return {k:y.k||'',en:x?x[1]:y.n,c:y.c,b:m?[+m[1],+m[2]]:null,l:y.l,ln:locName(y.l),...(cKey(y)?{q:cKey(y)}:{})};}), items=all.filter((_,i)=>!S.items[i].o), aus=all.filter((_,i)=>S.items[i].o);
  try{localStorage.setItem(PKEY,JSON.stringify({v:1,at:new Date().toISOString(),items,...(aus.length?{aus}:{})}));}catch(e){}
  // On window: inside the cockpit each tool's "document" is its own shadow root, the window is shared.
  window.dispatchEvent(new CustomEvent('sc:inventar'));}

/* ---------- shared fleet (flotte.py) ---------- */
// Own ships are the shared fleet of the SC tools (id, UEX model id, own name); type, overload and cargo stay here.
const defName=s=>SH[s.t]?.n||'';
// Write all own ships to the shared fleet (the name counts as "own" only when it differs from the type name).
function pushFleet(){if(!window.SCFleet) return;
  SCFleet.upsertMany(S.ships.map(s=>({id:s.id,uex:s.t,model:defName(s),name:s.n===defName(s)?'':s.n})));}
// Take over ships added, renamed or removed in another tool. Only types with cargo space come into the ledger;
// a ship with cargo aboard is never removed from outside. Returns true if the ledger changed.
function pullFleet(){if(!window.SCFleet) return false; const o=SCFleet.read(); let ch=false;
  for(const f of o.ships){const s=shipById(f.id);
    if(!s){if(SH[f.uex]){S.ships.push({id:f.id,t:f.uex,n:f.name||SH[f.uex].n,ov:false,op:33}); ch=true;} continue;}
    if(SH[f.uex]&&s.t!==f.uex){s.t=f.uex; ch=true;}
    const n=f.name||SH[s.t]?.n||s.n; if(s.n!==n){s.n=n; ch=true;}}
  for(const s of [...S.ships]) if(o.del.includes(s.id)&&!used('s:'+s.id)){
    S.ships=S.ships.filter(x=>x!==s); delete S.notes['s:'+s.id]; if(S.sel==='s:'+s.id) S.sel=null; ch=true;}
  return ch;}

/* ---------- storage file (File System Access API: Chrome and Edge) ---------- */
// The ledger can live in a JSON file of the player's choice (USB stick, shared folder). The file
// handle is kept in IndexedDB; after a reload the browser asks once for access again. Before each
// write the file's modification time is checked, so changes made elsewhere are never overwritten.
const FS_OK=typeof window.showSaveFilePicker==='function';
let FH=null, FPERM=false, FLAST=0, FTIMER=null, FSTATE='';
function idb(){return new Promise((res,rej)=>{const r=indexedDB.open('scha_ledger_fs',1); r.onupgradeneeded=()=>r.result.createObjectStore('h'); r.onsuccess=()=>res(r.result); r.onerror=()=>rej(r.error);});}
async function idbSet(v){try{const db=await idb(); await new Promise((res,rej)=>{const tx=db.transaction('h','readwrite'); if(v) tx.objectStore('h').put(v,'file'); else tx.objectStore('h').delete('file'); tx.oncomplete=res; tx.onerror=()=>rej(tx.error);});}catch(e){}}
async function idbGet(){try{const db=await idb(); return await new Promise(res=>{const r=db.transaction('h').objectStore('h').get('file'); r.onsuccess=()=>res(r.result||null); r.onerror=()=>res(null);});}catch(e){return null;}}
const fileText=()=>JSON.stringify({app:'sc-fracht-logbuch',v:1,saved:S.saved,ships:S.ships,stock:S.stock,log:S.log,notes:S.notes,items:S.items,home:S.home,fav:S.fav,at:S.at,lp:S.lp},null,1);
async function readFile(h){const f=await h.getFile(); const txt=await f.text(); const o=txt.trim()?JSON.parse(txt):null;
  if(o&&(o.app!=='sc-fracht-logbuch'||o.v!==1||!Array.isArray(o.ships)||!Array.isArray(o.stock))) throw new Error('format');
  return {o,mod:f.lastModified};}
function applyData(o){if(Array.isArray(o.lp)) addLp(o.lp); S.ships=o.ships; S.stock=o.stock.filter(p=>p&&p.l&&p.n>0); S.log=Array.isArray(o.log)?o.log:[]; if(o.notes) S.notes=cleanNotes(o.notes); if(Array.isArray(o.items)) S.items=cleanItems(o.items); if('home' in o) S.home=cleanHome(o.home); if('fav' in o) S.fav=cleanFav(o.fav); if('at' in o) S.at=cleanAt(o.at); if('lg' in o) S.lg=cleanLg(o.lg); if(o.saved) S.saved=o.saved;}
async function writeFile(force){if(!FH||!FPERM) return;
  try{const f=await FH.getFile(); if(!force&&FLAST&&f.lastModified>FLAST+1000){FSTATE='conflict'; storeInfo(); return;}
    const w=await FH.createWritable(); await w.write(fileText()); await w.close(); FLAST=(await FH.getFile()).lastModified; FSTATE=''; storeInfo();}
  catch(e){FPERM=false; FSTATE='err'; storeInfo();}}
function scheduleWrite(){clearTimeout(FTIMER); FTIMER=setTimeout(()=>writeFile(false),400);}
// Bring browser and file together: the newer one wins (by its "saved" time).
async function syncFile(){try{const {o,mod}=await readFile(FH); FLAST=mod;
    if(o&&(o.saved||'')>(S.saved||'')){snap(true); applyData(o); try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){} log(T(`Aus Datei geladen: ${FH.name}`,`Loaded from file: ${FH.name}`)); render();}
    else await writeFile(true);
    FSTATE=''; storeInfo();}
  catch(e){FSTATE='err'; storeInfo();}}
// Last JSON import: shown under the buttons until the next one, also after reloading the page.
const IMPKEY='scha_ledger_lastimp';
function lastImp(){try{return JSON.parse(localStorage.getItem(IMPKEY)||'null');}catch(e){return null;}}
function storeInfo(){storeBase(); const box=$l('storeinfo'), li=lastImp(); if(!box||!li||!li.n) return;
  box.insertAdjacentHTML('beforeend',`<span class="lb-imp">✓ ${T(`Zuletzt eingelesen: „${esc(li.n)}“ am ${esc(dateTxt(li.t))}, ${esc(new Date(li.t).toLocaleTimeString(L()==='en'?'en-GB':'de-DE',{hour:'2-digit',minute:'2-digit'}))} (${li.s} Schiffe, ${li.p} Posten)`,`Last imported: “${esc(li.n)}” on ${esc(dateTxt(li.t))}, ${esc(new Date(li.t).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit'}))} (${li.s} ships, ${li.p} posts)`)}</span>`);}
function storeBase(){const box=$l('storeinfo'); if(!box) return; box.classList.toggle('warn',!!FSTATE||(FH&&!FPERM));
  if(!FH){box.innerHTML=T('Dein Logbuch wird in diesem Browser gespeichert. Unter „Speicherort …“ kannst du es zusätzlich in eine Datei legen, z. B. auf einen USB-Stick oder in einen geteilten Ordner.','Your ledger is stored in this browser. Under “Storage …” you can also keep it in a file, e.g. on a USB stick or in a shared folder.'); return;}
  const n=esc(FH.name);
  if(FSTATE==='conflict'){box.innerHTML=T(`Die Datei „${n}“ wurde inzwischen woanders geändert.`,`The file “${n}” was changed elsewhere in the meantime.`)+`<button type="button" class="btn" data-fs="load">${T('Aus Datei laden','Load from file')}</button><button type="button" class="btn" data-fs="over">${T('Datei überschreiben','Overwrite file')}</button>`; return;}
  if(!FPERM){const ask=FASK==='ask'?`<b class="lb-ask" role="status">🔓 ${T('Frage den Browser um Erlaubnis … Die Abfrage erscheint oben im Browserfenster.','Asking the browser for access … The prompt appears at the top of the browser window.')}</b>`
      :FASK==='no'?`<b class="lb-ask" role="status">⚠ ${T('Der Browser hat die Erlaubnis nicht erteilt (abgelehnt oder Abfrage geschlossen). Bis dahin speichert das Logbuch nur im Browser. Noch einmal versuchen, oder unter „Speicherort …“ die Datei neu wählen.','The browser did not grant access (refused or prompt closed). Until then the ledger saves only in the browser. Try again, or pick the file anew under “Storage …”.')}</b>`
      :FASK?`<b class="lb-ask" role="status">⚠ ${T(`Der Browser lässt die Abfrage nicht zu (${esc(FASK.slice(4))}). Wähl die Datei unter „Speicherort …“ neu.`,`The browser does not allow the request (${esc(FASK.slice(4))}). Pick the file anew under “Storage …”.`)}</b>`:'';
    box.innerHTML=T(`Speicherdatei „${n}“ ist verknüpft, der Browser braucht nach dem Neuladen einmal deine Erlaubnis.`,`Storage file “${n}” is linked; after reloading, the browser needs your permission once.`)+ask+`<button type="button" class="btn" data-fs="re"${FASK==='ask'?' disabled':''}>${FASK==='no'?T('Noch einmal erlauben','Allow again'):T('Zugriff erlauben','Allow access')}</button>`; return;}
  if(FSTATE==='err'){box.innerHTML=T(`Speicherdatei „${n}“ nicht erreichbar (z. B. Stick abgezogen). Im Browser ist alles gespeichert.`,`Storage file “${n}” not reachable (e.g. stick removed). Everything is saved in the browser.`)+`<button type="button" class="btn" data-fs="re">${T('Erneut versuchen','Try again')}</button>`; return;}
  box.innerHTML=T(`Gespeichert in diesem Browser und in der Datei „${n}“.`,`Saved in this browser and in the file “${n}”.`);}
const PICK={types:[{description:'SC Fracht-Logbuch (JSON)',accept:{'application/json':['.json']}}]};
async function fsNew(){try{const h=await window.showSaveFilePicker({...PICK,suggestedName:'SC_Fracht_Logbuch.json'}); FH=h; FPERM=true; FLAST=0; await idbSet(h); await writeFile(true); log(T(`Speicherdatei angelegt: ${h.name}`,`Storage file created: ${h.name}`)); save(); render(); toast(T(`Logbuch wird jetzt auch in „${h.name}“ gespeichert.`,`The ledger is now also saved to “${h.name}”.`));}catch(e){if(e.name!=='AbortError') toast(T('Datei konnte nicht angelegt werden.','Could not create the file.'));}}
async function fsOpen(){try{const [h]=await window.showOpenFilePicker(PICK); if(await h.requestPermission({mode:'readwrite'})!=='granted') return;
    const {o,mod}=await readFile(h);
    if(o&&(S.ships.length||S.stock.length)&&!confirm(T(`Logbuch aus „${h.name}“ laden? Es ersetzt den Stand in diesem Browser (${S.ships.length} Schiffe, ${S.stock.length} Posten). Rückgängig ist möglich.`,`Load the ledger from “${h.name}”? It replaces the state in this browser (${S.ships.length} ships, ${S.stock.length} posts). Undo is possible.`))) return;
    FH=h; FPERM=true; FLAST=mod; await idbSet(h);
    if(o){snap(true); applyData(o); log(T(`Aus Datei geladen: ${h.name}`,`Loaded from file: ${h.name}`));} save(); render(); if(!o) await writeFile(true);
    toast(T(`Speicherdatei verknüpft: ${h.name}`,`Storage file linked: ${h.name}`));}
  catch(e){if(e.name!=='AbortError') toast(T('Datei nicht lesbar: keine Logbuch-JSON dieses Tools.','File not readable: not a ledger JSON of this tool.'));}}
async function fsUnlink(){FH=null; FPERM=false; FSTATE=''; await idbSet(null); storeInfo(); toast(T('Verknüpfung gelöst. Das Logbuch bleibt im Browser; die Datei bleibt unverändert.','Link removed. The ledger stays in the browser; the file is left unchanged.'));}
// Ask for access again; the box says that it asks and, if not granted, why nothing changed.
let FASK='';
async function fsReconnect(){if(!FH) return; FASK='ask'; storeInfo(); let r='';
  try{r=await FH.requestPermission({mode:'readwrite'});}catch(e){r='err:'+((e&&e.name)||'Error');}
  if(r==='granted'){FASK=''; FPERM=true; try{await syncFile();}catch(e){FSTATE='err'; storeInfo();} return;}
  FASK=r.startsWith('err:')?r:'no'; storeInfo();}
async function fsInit(){storeInfo(); if(!FS_OK) return; const h=await idbGet(); if(!h) return; FH=h;
  try{FPERM=(await h.queryPermission({mode:'readwrite'}))==='granted';}catch(e){FPERM=false;}
  if(FPERM) await syncFile(); else storeInfo();}
function openStore(){
  const cur=FH?T(`Verknüpft mit der Datei „${esc(FH.name)}“. Jede Änderung wird dort und im Browser gespeichert.`,`Linked to the file “${esc(FH.name)}”. Every change is saved there and in the browser.`):T('Gespeichert nur in diesem Browser.','Saved in this browser only.');
  if(!FS_OK){dialog(T('Speicherort','Storage'),`<p class="lb-info">${cur}</p><p class="lb-info">${T('Dein Browser kann keine Datei dauerhaft verknüpfen (das können Chrome und Edge). Nutze „Export JSON“ und „JSON einlesen“, um das Logbuch auf einen Stick oder in einen geteilten Ordner zu legen.','Your browser cannot link a file permanently (Chrome and Edge can). Use “Export JSON” and “Import JSON” to keep the ledger on a stick or in a shared folder.')}</p>`,[{id:'cx',label:T('Schließen','Close')}]); dlgAct=()=>closeDlg(); return;}
  const btns=[{id:'new',label:T('Neue Datei anlegen …','Create new file …'),cls:'pri'},{id:'open',label:T('Vorhandene Datei öffnen …','Open existing file …')},{id:'cx',label:T('Schließen','Close')}];
  if(FH) btns.push({id:'un',label:T('Verknüpfung lösen','Unlink file'),cls:'danger'});
  dialog(T('Speicherort','Storage'),`<p class="lb-info">${cur}</p><p class="lb-hint">${T('Die Datei kann auf einem USB-Stick oder in einem geteilten Ordner liegen. Liegt dort schon ein Logbuch, nimm „Vorhandene Datei öffnen“. Im Browser bleibt immer eine Kopie.','The file can sit on a USB stick or in a shared folder. If a ledger is already there, use “Open existing file”. A copy always stays in the browser.')}</p>`,btns);
  dlgAct=b=>{closeDlg(); if(b==='new') fsNew(); else if(b==='open') fsOpen(); else if(b==='un') fsUnlink();};}
// Remember the state before a change so it can be undone.
// Notes are typed text with their own saving; a snapshot only carries them where an action replaces
// or removes notes (import, file, phone, removing a ship), so undo never eats text typed since.
function snap(withNotes){UNDO.push(JSON.stringify({ships:S.ships,stock:S.stock,items:S.items,home:S.home,fav:S.fav,at:S.at,lg:S.lg,...(withNotes?{notes:S.notes}:{})})); if(UNDO.length>50) UNDO.shift();}
function log(text){S.log.unshift({t:new Date().toISOString(),x:text}); if(S.log.length>500) S.log.length=500;}
function commit(text,undoable=true){log(text); save(); render(); toastUndo(text,undoable);}
function undo(){const u=UNDO.pop(); if(!u) return; const o=JSON.parse(u); S.ships=o.ships; S.stock=o.stock; if(o.items) S.items=o.items; if('home' in o) S.home=o.home; if(o.fav) S.fav=o.fav; if(o.at) S.at=o.at; if(o.lg) S.lg=cleanLg(o.lg); if(o.notes) S.notes=o.notes; log(T('Rückgängig gemacht','Undone')); save(); render(); toast(T('Rückgängig gemacht.','Undone.'));}
function toastUndo(text){toast(text+' · '+T('Rückgängig: Strg+Z oder Knopf oben','Undo: Ctrl+Z or button above'));}

/* ---------- helpers ---------- */
const shipById=id=>S.ships.find(s=>s.id===id);
function locName(loc){if(!loc) return '–'; const [k,id]=[loc.slice(0,1),loc.slice(2)];
  if(k==='s'){const s=shipById(id); return s?s.n:'?';} const p=PL[id]; return p?p.n:id;}
function used(loc){return S.stock.filter(p=>p.l===loc).reduce((a,p)=>a+p.z*p.n,0);}
// Cargo space of an own ship: base from the data, max with overload switched on.
function cap(s){const base=SH[s.t]?.scu||0; return {base, max:s.ov?Math.round(base*(1+(s.op||33)/100)):base};}
function maxBox(loc){if(!loc) return 32; if(loc[0]==='s'){const s=shipById(loc.slice(2)); return SH[s?.t]?.cs||32;} return PL[loc.slice(2)]?.max||32;}
function wTags(w){if(!w) return ''; return (w.il?`<span class="lb-tag il">⚠ ${T('illegal','illegal')}</span>`:'')+
  (w.vq?`<span class="lb-tag vol">⚡ ${T('Quantum-flüchtig','quantum-volatile')}</span>`:'')+(w.vt?`<span class="lb-tag vol">⏳ ${T('verdirbt mit der Zeit','decays over time')}</span>`:'');}
// Add containers to a location, merging with an existing post of the same commodity and size.
// Add containers to a location; posts merge only with the same commodity, size and buy price,
// so different purchase prices stay separate and the profit estimate stays honest.
function put(loc,w,z,n,bp){const p=S.stock.find(q=>q.l===loc&&q.w===w&&q.z===z&&q.bp===bp); if(p) p.n+=n; else S.stock.push(bp==null?{l:loc,w,z,n}:{l:loc,w,z,n,bp});}
// Sell price per SCU: best sell place from this page's star-head data (same source as the routes),
// else the UEX average; null if neither knows the commodity.
let SELL=null, SELLD=null;
const normN=s=>String(s||'').toLowerCase().replace(/\s*\((raw|ore|refined)\)/g,'').trim();
function sell(wid){
  // Exact names only: "Aluminum (Ore)" must not get the price of refined "Aluminum".
  if(typeof D!=='undefined'&&D!==SELLD){SELLD=D; SELL={}; for(const x of (D.wares||[])){const a=x.w.toLowerCase().trim(); if(!(a in SELL)) SELL[a]=x;}}
  const w=WA[wid]; if(!w) return null; const x=SELL&&SELL[w.n.toLowerCase().trim()];
  if(x&&x.vp) return {p:x.vp,at:x.vo,sys:x.vs,src:'sh',name:x.w};
  return w.ps?{p:w.ps,src:'uex'}:null;}
// Value and profit estimate of a set of posts (profit only where a buy price was entered).
function worth(posts){let v=0,known=0,pr=0,hasBp=false,unknown=0;
  for(const q of posts){const si=sell(q.w); if(!si){unknown++; continue;} known++; v+=si.p*q.z*q.n; if(q.bp!=null){hasBp=true; pr+=(si.p-q.bp)*q.z*q.n;}}
  return {v:Math.round(v),known,unknown,pr:Math.round(pr),hasBp};}
// Note that a value leaves out posts without a known sell price (raw ores, niche goods).
const missTxt=n=>n?` · <span class="lb-sell">${T(`${n} ${n===1?'Posten':'Posten'} ohne Verkaufspreis nicht enthalten`,`${n} ${n===1?'post':'posts'} without sell price not included`)}</span>`:'';
const profitTxt=pr=>`<b class="${pr>=0?'lb-pos':'lb-neg'}">${pr>=0?'+':'−'}${nf(Math.abs(pr))} aUEC</b>`;
// Read a price as players type it: "6840", "6.840", "6 840", "68,4".
function parsePrice(v){let s=String(v||'').trim().replace(/\s/g,''); if(!s) return null;
  if(/^\d{1,3}([.,]\d{3})+$/.test(s)) s=s.replace(/[.,]/g,''); else s=s.replace(',','.');
  const n=Number(s); return Number.isFinite(n)&&n>=0?n:NaN;}
function take(p,n){p.n-=n; if(p.n<=0) S.stock.splice(S.stock.indexOf(p),1);}
function warnings(loc,w,z,addScu){const out=[]; const wa=WA[w];
  if(loc&&loc[0]==='s'){const s=shipById(loc.slice(2)); if(s){const c=cap(s), u=used(loc)+addScu;
    if(u>c.max) out.push(T(`Mehr Fracht als Laderaum: ${nf(u)} von ${nf(c.max)} SCU${s.ov?' (mit Überladen)':''}.`,`More cargo than space: ${nf(u)} of ${nf(c.max)} SCU${s.ov?' (with overload)':''}.`));
    else if(u>c.base) out.push(T(`Überladen: ${nf(u-c.base)} SCU liegen außerhalb des Frachtgitters und können verrutschen oder verloren gehen.`,`Overloaded: ${nf(u-c.base)} SCU sit outside the cargo grid and can shift or be lost.`));}}
  const mb=maxBox(loc); if(z>mb) out.push(loc[0]==='s'?T(`Dieses Schiff nimmt Container nur bis ${mb} SCU.`,`This ship only takes containers up to ${mb} SCU.`):T(`Der Frachtaufzug dort nimmt Container nur bis ${mb} SCU.`,`The freight elevator there only takes containers up to ${mb} SCU.`));
  if(wa?.il) out.push(T('Illegale Ware: Scans und Zoll beachten.','Illegal commodity: mind scans and customs.'));
  if(wa?.vq||wa?.vt) out.push(T('Flüchtige Ware: verdirbt mit der Zeit oder bei Quantum-Sprüngen.','Volatile commodity: decays over time or on quantum jumps.'));
  return out;}

/* ---------- rendering ---------- */
function fillBar(s,loc){const c=cap(s), u=used(loc), top=Math.max(c.max,u,1);
  const pct=Math.min(100,u/top*100), mark=c.base/top*100, over=u>c.base;
  return `<div class="lb-fill" role="img" aria-label="${nf(u)} / ${nf(c.base)} SCU"><i class="${over?'over':''}" style="width:${pct}%"></i>${c.max>c.base?`<s style="left:${mark}%"></s>`:''}</div>
    <div class="lb-scu">${nf(u)} / ${nf(c.base)} SCU${SH[s.t]?.su!=null?` <span title="${T('Laderaum aus den Spieldaten (von FleetYards bestätigt); UEX meldet einen anderen Wert','Cargo from the game data (confirmed by FleetYards); UEX reports a different value')}">(UEX: ${nf(SH[s.t].su)})</span>`:''}${over?` · <span class="lb-ow">⚠ ${T('überladen','overloaded')} +${nf(u-c.base)}</span>`:''}${s.ov&&!over?` · ${T('Überladen an','overload on')} (+${s.op||33} %)`:''}</div>`;}
function renderShips(){const box=$l('ships');
  box.innerHTML=S.ships.length?S.ships.map(s=>{const loc='s:'+s.id;
    return `<button type="button" class="lb-ship" data-loc="${loc}" aria-current="${S.sel===loc}"><b>${esc(s.n)}</b><small>${esc(SH[s.t]?.n||'?')}</small>${itemFlag(loc)}${S.notes[loc]?memoFlag():''}${merkFlag(loc)}${fillBar(s,loc)}</button>`}).join('')
   :`<p class="lb-empty">${T('Noch kein Schiff. Lege deine Frachtschiffe an, dann siehst du ihren Laderaum.','No ship yet. Add your cargo ships to see their cargo space.')}</p>`;}
// Places: the home base first, then the favourites (both whatever search and filter say), then by system and
// body. In the items view the badge counts the entries of a place and the filter means "with items only".
function renderPlaces(){const q=($l('q').value||'').trim().toLowerCase(), sys=$l('sys').value, only=$l('only').checked, items=MODE==='items';
  const btn=(p,kind)=>{const loc='p:'+p.id, u=used(loc), ni=itemsAt(loc).length, top=!!kind;
    return `<button type="button" class="lb-place${kind?' '+kind:''}" data-loc="${esc(loc)}" aria-current="${S.sel===loc}">${items?(ni?`<span class="lb-badge">🎖 ${nf(ni)}</span>`:''):(u?`<span class="lb-badge">${nf(u)} SCU</span>`:'')}<b>${kind==='home'?'🏠 ':kind==='fav'?'★ ':''}${esc(p.n)}</b>${top?`<small>${esc(p.sys)}${p.body?' · '+esc(p.body):''}</small>`:''}${parkFlag(loc)}${!items&&p.max?`<small>${T('Aufzug bis','elevator up to')} ${p.max} SCU</small>`:''}${items?(u?`<small>${nf(u)} SCU ${T('Fracht','cargo')}</small>`:''):itemFlag(loc)}${S.notes[loc]?memoFlag():''}${merkFlag(loc)}</button>`;};
  const hp=S.home?PL[S.home.slice(2)]:null;
  const fv=favList();
  let html=(hp?`<div class="lb-gsys lb-ghome">🏠 ${T('Homebase','Home base')}</div>`+btn(hp,'home'):'')
    +(fv.length?`<div class="lb-gsys lb-gfav">★ ${T('Favoriten','Favourites')}</div>`+fv.map(f=>btn(f,'fav')).join(''):''), n=0, lastS='', lastB=null;
  const top=new Set([hp,...fv]);
  for(const p of M.places){const loc='p:'+p.id, u=used(loc); if(top.has(p)) continue;
    if(sys&&p.sys!==sys) continue; if(only&&(items?!itemsAt(loc).length:(!u&&!S.notes[loc]&&!merkAt(loc).length&&!shipsAt(loc).length))) continue; if(q&&!(p.n+' '+p.body+' '+p.sys).toLowerCase().includes(q)) continue;
    if(p.sys!==lastS){html+=`<div class="lb-gsys">${esc(p.sys)}</div>`; lastS=p.sys; lastB=null;}
    if(p.body!==lastB){html+=`<div class="lb-gbody">${esc(p.body||T('im All','in space'))}</div>`; lastB=p.body;}
    html+=btn(p,false); n++;}
  $l('places').innerHTML=html+(n?'':`<p class="lb-empty">${hp||fv.length?T('Kein weiterer Ort passt zu Suche und Filter.','No other place matches the search and filter.'):T('Kein Ort passt zu Suche und Filter.','No place matches the search and filter.')}</p>`);}
/* ---------- reminders of the cockpit (only where window.SCData exists) ---------- */
// A reminder belongs to a place by its ledger location (loc) or, for purchase reminders of the component
// planner, by its shop text ("Platinum Bay - Port Tressler (Stanton)"): the place of that star system whose
// name is in the text, or starts with the text's last part ("ARC-L1", "Seraphim"); the longest name wins.
const normS=s=>String(s||'').toLowerCase().replace(/[^a-z0-9]/g,'');
const SHOPLOC={};
function shopPlace(shop){if(!shop) return null; if(shop in SHOPLOC) return SHOPLOC[shop];
  const m=String(shop).match(/^(.*?)(?:\s*\(([^()]*)\))?$/), body=m[1], sys=m[2]||'', all=normS(body), last=normS(body.split(' - ').pop());
  let best=null; for(const p of M.places){if(sys&&p.sys!==sys) continue; const n=normS(p.n); if(!n) continue;
    if((all.includes(n)||(last.length>=4&&n.startsWith(last)))&&(!best||p.n.length>best.n.length)) best=p;}
  return SHOPLOC[shop]=best?'p:'+best.id:null;}
const merkLoc=m=>m.loc||shopPlace(m.shop);
// Open reminders to deal with at a place, or belonging to a ship.
function merkAt(loc){if(!window.SCData) return []; const ship=loc[0]==='s'?loc.slice(2):null;
  return SCData.open().filter(m=>ship!==null?(m.ship===ship||m.loc===loc):merkLoc(m)===loc);}
const merkFlag=loc=>{const n=merkAt(loc).length; return n?`<small class="lb-memoflag">☑ ${n} ${T('Merker',n===1?'reminder':'reminders')}</small>`:'';};
function merkHtml(loc,isShip){if(!window.SCData) return ''; const list=merkAt(loc);
  // The ledger only knows ships with cargo space; other ships of the fleet get their name from the shared fleet.
  const shipName=id=>{const s=shipById(id); if(s) return s.n; const f=window.SCFleet?SCFleet.read().ships.find(x=>x.id===id):null; return f?(f.name||f.model):'';};
  const rows=list.map(m=>{const meta=[isShip?(merkLoc(m)?'📍 '+esc(locName(merkLoc(m))):m.shop?'📍 '+esc(m.shop):''):(m.ship!=null&&shipName(m.ship)?'🚀 '+esc(shipName(m.ship)):''),
      !isShip&&m.shop?esc(String(m.shop).split(' - ')[0]):'',m.price?`${nf(m.price*(m.n||1))} aUEC`:''].filter(Boolean).join(' · ');
    return `<li><label><input type="checkbox" data-merk="${esc(m.id)}"> <span>${m.n>1?esc(m.n)+' × ':''}${esc(m.text)}</span></label>${meta?`<small>${meta}</small>`:''}</li>`;}).join('');
  return `<section class="lb-merk"><h3>☑ ${isShip?T('Für dieses Schiff zu erledigen','To do for this ship'):T('Hier zu erledigen','To do here')}${list.length?` (${list.length})`:''}</h3>
    ${list.length?`<ul>${rows}</ul>`:`<p class="lb-sell">${isShip?T('Kein offener Merker für dieses Schiff.','No open reminder for this ship.'):T('Kein offener Merker für diesen Ort.','No open reminder for this place.')}</p>`}
    <form class="lb-merkadd" data-loc="${esc(loc)}"><label class="lb-f">${isShip?T('Neuer Merker für dieses Schiff','New reminder for this ship'):T('Neuer Merker für diesen Ort','New reminder for this place')}
      <span class="lb-merkrow"><input type="text" maxlength="200" autocomplete="off"><button type="submit" class="btn">+ ${T('Merker','Reminder')}</button></span></label></form></section>`;}

// Mark in the lists: this place or ship has a note (icon plus word).
const memoFlag=()=>`<small class="lb-memoflag">📝 ${T('Notiz','note')}</small>`;
// Notes box at the bottom of the middle column: free text for the shown place or ship, general notes otherwise.
function memoHtml(key,name){return `<section class="lb-memo"><label for="lb-memo">📝 ${key===NOTE_ALL?T('Allgemeine Notizen','General notes'):T('Notizen zu','Notes on')+' '+esc(name)}</label>
    <textarea id="lb-memo" data-key="${esc(key)}" rows="4" maxlength="4000" placeholder="${esc(T('z. B. hier kaufen: 2 × Kühler „Arctic“ …','e.g. buy here: 2 × “Arctic” cooler …'))}">${esc(S.notes[key]||'')}</textarea>
    <div class="lb-memostat" id="lb-memostat" aria-live="polite">${T('Freitext. Wird beim Tippen gespeichert und mit exportiert.','Free text. Saved as you type and included in the exports.')}</div></section>`;}
// Redraw the middle column; a note being typed keeps focus and caret.
function renderMid(){const a=document.activeElement, keep=a&&a.id==='lb-memo'?[a.dataset.key,a.selectionStart,a.selectionEnd,a.scrollTop]:null;
  renderMid0();
  if(keep){const t=$l('memo'); if(t&&t.dataset.key===keep[0]){t.focus({preventScroll:true}); try{t.setSelectionRange(keep[1],keep[2]);}catch(e){} t.scrollTop=keep[3];}}}
function renderMid0(){if(MODE==='items'){renderMidItems(); return;} const box=$l('mid'), loc=S.sel;
  if(!loc){box.innerHTML=`<div class="lb-empty"><h2>${T('Fracht-Logbuch','Cargo ledger')}</h2><p>${T('Wähle rechts einen Ort oder links ein Schiff. Dort buchst du Fracht ein und verschiebst sie per Klick oder Ziehen.','Pick a place on the right or a ship on the left. Book cargo in there and move it by click or drag.')}</p>${S.ships.length?'':`<button type="button" class="btn" data-act="addship">+ ${T('Erstes Schiff hinzufügen','Add your first ship')}</button>`}</div>`+memoHtml(NOTE_ALL); return;}
  const isShip=loc[0]==='s', s=isShip?shipById(loc.slice(2)):null, p=isShip?null:PL[loc.slice(2)];
  if(isShip&&!s||!isShip&&!p){S.sel=null; renderMid0(); return;}
  const posts=S.stock.filter(q=>q.l===loc), byW={};
  for(const q of posts)(byW[q.w]=byW[q.w]||[]).push(q);
  const meta=isShip?`${esc(SH[s.t]?.n||'?')} · ${T('Container bis','containers up to')} ${SH[s.t]?.cs||'?'} SCU`:`${esc(p.sys)}${p.body?' · '+esc(p.body):''}${p.max?` · ${T('Aufzug bis','elevator up to')} ${p.max} SCU`:''}${p.lg?` · ${T('aus dem Game.log','from the Game.log')}`:''}${p.sd?` · ${T('aus den Spieldaten','from the game data')}`:''}`;
  const wv=worth(posts);
  let html=`<h2>${isHome(loc)?'🏠 ':isFav(loc)?'★ ':''}${esc(isShip?s.n:p.n)}</h2><div class="lb-meta">${meta}</div>${isShip?fillBar(s,loc):''}
    ${wv.known?`<div class="lb-val">${T('Lagerwert','Cargo value')} ≈ ${nf(wv.v)} aUEC${wv.hasBp?` · ${T('Gewinn','profit')} ≈ ${profitTxt(wv.pr)}`:''}${missTxt(wv.unknown)}</div>`:''}
    <div class="lb-acts"><button type="button" class="btn pri" data-act="in">+ ${T('Fracht einbuchen','Book cargo in')}</button>${isShip?`<button type="button" class="btn" data-act="editship">✎ ${T('Schiff bearbeiten','Edit ship')}</button>`:homeBtn(loc)}${posts.length?`<button type="button" class="btn danger" data-act="clearloc">🗑 ${isShip?T('Laderaum leeren …','Empty the hold …'):T('Lager leeren …','Empty the storage …')}</button>`:''}</div>${isShip?atHtml(s.id):''}`;
  const ws=Object.keys(byW).sort((a,b)=>(WA[a]?.n||'').localeCompare(WA[b]?.n||''));
  if(!ws.length) html+=`<p class="lb-empty">${T('Hier liegt nichts. Buche Fracht ein oder ziehe einen Posten von einem anderen Ort hierher.','Nothing here. Book cargo in or drag a post here from another place.')}</p>`;
  for(const w of ws){const list=byW[w].sort((a,b)=>b.z-a.z||(a.bp??-1)-(b.bp??-1)), tot=list.reduce((a,q)=>a+q.z*q.n,0), si=sell(+w), ww=worth(list);
    const sellTxt=si?(si.src==='sh'?`${T('Bester Verkauf','Best sell')}: ${esc(si.at)}${si.sys?` (${esc(si.sys)})`:''} · ${nf(si.p)} aUEC/SCU`
      :`${T('UEX-Durchschnittspreis','UEX average price')} ${nf(si.p)} aUEC/SCU`):T('Kein Verkaufspreis bekannt.','No sell price known.');
    const wn=si?.src==='sh'&&si.name?si.name:wareLinkName(WA[w]?.n);
    html+=`<div class="lb-ware"><div class="lb-wh">${wn?`<button type="button" class="lb-wname" data-wares="${esc(wn)}" title="${esc(T(`Alle Kauf- und Verkaufsorte von ${wn}`,`All buy and sell places of ${wn}`))}">${esc(WA[w]?.n||wn)}</button>`:`<b>${esc(WA[w]?.n||'?')}</b>`}${wTags(WA[w])}<span class="lb-tot">${nf(tot)} SCU${si?` · ≈ ${nf(ww.v)} aUEC`:''}</span><button type="button" class="lb-wdel" data-clearw="${esc(w)}" title="${esc(T(`${WA[w]?.n||'?'}: alles hier ausbuchen (${nf(tot)} SCU)`,`${WA[w]?.n||'?'}: book out all of it here (${nf(tot)} SCU)`))}" aria-label="${esc(T(`${WA[w]?.n||'?'}: alles hier ausbuchen`,`${WA[w]?.n||'?'}: book out all of it here`))}">🗑</button></div>
      <div class="lb-sell">${sellTxt}${ww.hasBp?` · ${T('Gewinn','profit')} ≈ ${profitTxt(ww.pr)}`:''}${si?.src==='sh'?` <button type="button" class="lb-link" data-wares="${esc(si.name)}">${T('alle Verkaufsorte ↗','all sell places ↗')}</button>`:''}</div>
      <div class="lb-chips">${list.map(q=>
      `<button type="button" class="lb-chip" draggable="true" data-i="${S.stock.indexOf(q)}" title="${T('Klicken: verschieben oder ausbuchen · Ziehen: auf ein Schiff oder einen Ort','Click: move or book out · Drag: onto a ship or place')}">${q.z} SCU × ${q.n}<small>= ${nf(q.z*q.n)}${q.bp!=null?` · ${T('à','at')} ${nf(q.bp)}`:''}</small></button>`).join('')}</div></div>`;}
  box.innerHTML=html+(isShip?'':parkHtml(loc))+merkHtml(loc,isShip)+memoHtml(loc,isShip?s.n:p.n);}
function renderLog(){$l('jn').textContent=S.log.length?`(${S.log.length})`:'';
  $l('log').innerHTML=S.log.slice(0,200).map(e=>`<li><time>${new Date(e.t).toLocaleString(L()==='en'?'en-GB':'de-DE',{dateStyle:'short',timeStyle:'short'})}</time>${esc(e.x)}</li>`).join('')||`<li>${T('Noch keine Buchung.','No entries yet.')}</li>`;}
// "To the phone" needs the phone module (HY) of the trade planner page; without it (cockpit) the button is
// hidden. Checked on every draw, not at start: on that page HY is declared after this script runs first.
function noPhone(){try{return typeof HY==='undefined';}catch(e){return false;}}
function render(){const sys=$l('sys'), cur=sys.value; $l('handy').hidden=noPhone();
  sys.innerHTML=`<option value="">${T('alle Systeme','all systems')}</option>`+[...new Set(M.places.map(p=>p.sys))].map(x=>`<option${x===cur?' selected':''}>${esc(x)}</option>`).join('');
  $l('wlist').innerHTML=M.wares.map(w=>`<option value="${esc(w.n)}">`).join('');
  $l('slist').innerHTML=M.ships.map(s=>`<option value="${esc(s.n)}">${s.scu} SCU${s.su!=null?` (UEX ${s.su})`:''}</option>`).join('');
  renderShips(); renderPlaces(); renderMid(); renderLog(); renderFound(); storeInfo(); renderInbox(); $l('undo').disabled=!UNDO.length; $l('wipe').disabled=MODE==='items'?!S.items.length:!S.stock.length; itemLists(); if(MODE!=='items') itemsHere();
  const all=worth(S.stock), scu=S.stock.reduce((a,p)=>a+p.z*p.n,0);
  $l('total').innerHTML=scu?`${T('Gesamt','Total')}: ${nf(scu)} SCU${all.known?` · ≈ ${nf(all.v)} aUEC`:''}`:'';}
// Where is a commodity? Every place and ship holding it, with container sizes; a click selects it.
function renderFound(){const q=normN($l('fq').value), box=$l('found'); if(q.length<2){box.innerHTML=''; return;}
  const byW={}; for(const p of S.stock){const n=WA[p.w]?.n||''; if(normN(n).includes(q)) (byW[p.w]=byW[p.w]||[]).push(p);}
  const ws=Object.keys(byW).sort((a,b)=>(WA[a]?.n||'').localeCompare(WA[b]?.n||''));
  if(!ws.length){box.innerHTML=`<p class="lb-sell" style="margin:0">${T(`Nichts mit „${esc($l('fq').value.trim())}“ im Logbuch.`,`Nothing matching “${esc($l('fq').value.trim())}” in the ledger.`)}</p>`; return;}
  box.innerHTML=ws.map(w=>{const posts=byW[w], byL={}; for(const p of posts)(byL[p.l]=byL[p.l]||[]).push(p);
    const tot=posts.reduce((a,p)=>a+p.z*p.n,0), wv=worth(posts), val=v=>v.known?` · ≈ ${nf(v.v)} aUEC`:'';
    return `<div class="lb-fw"><b>${esc(WA[w]?.n)}</b><span class="lb-sell">${nf(tot)} SCU${val(wv)}${wv.hasBp?` · ${T('Gewinn','profit')} ≈ ${profitTxt(wv.pr)}`:''}${wv.known?'':` · ${T('kein Verkaufspreis bekannt','no sell price known')}`}</span><br>${Object.entries(byL).map(([l,ps])=>
      `<button type="button" class="lb-floc" data-loc="${esc(l)}">${l[0]==='s'?'🚀 ':''}${esc(locName(l))} · ${ps.map(p=>`${p.z}×${p.n}`).join(', ')}${val(worth(ps))}</button>`).join('')}</div>`;}).join('');}
function select(loc){S.sel=loc; save(); render(); if(matchMedia('(max-width:900px)').matches) $l('mid').scrollIntoView({behavior:'smooth',block:'start'});}

/* ---------- item catalogue (inventory, since 1.48.0) ---------- */
// Built per patch from the game data (werkzeuge/spieldaten/katalog_bauen.py → gegenstaende_katalog.json); the
// build puts it next to the page as a script (window.SC_KATALOG), loaded on the first visit of the inventory.
// items: [key, name EN, name DE ('' = as EN), group, sub-type, size, grade]; key = class name as in the game log,
// 'res:<ResourceType>' for resources. baender: quality bands (0–1000) of the resources in mit_band.
// KATDONE: loading has ended, with the catalogue (KAT set) or without it (KAT null).
let KATDONE=false, KAT=null, KATP=null, KBY=null, KNAME=null, KBAND=null;
const KAT_URL=typeof LB_KATALOG_URL==='string'?LB_KATALOG_URL:'gegenstaende_katalog.js';
function katLoad(){if(KATP) return KATP;
  KATP=new Promise(ok=>{if(window.SC_KATALOG){ok(window.SC_KATALOG); return;}
    const s=document.createElement('script'); s.src=KAT_URL; s.onload=()=>ok(window.SC_KATALOG||null); s.onerror=()=>ok(null); document.head.appendChild(s);})
  .then(k=>{KATDONE=true; if(!k||!Array.isArray(k.items)){if(MODE==='items') render(); return null;} KAT=k; KBY=new Map(k.items.map(x=>[x[0].toLowerCase(),x])); KNAME=new Map(); KBAND=new Set(k.mit_band||[]);
    for(const x of k.items) for(const nm of [x[1],x[2]]) if(nm){const l=nm.toLowerCase(); if(!KNAME.has(l)) KNAME.set(l,[]); if(!KNAME.get(l).includes(x)) KNAME.get(l).push(x);}
    katMigrate(); if(MODE==='items') render(); return k;});
  return KATP;}
// Game.log sometimes appends the entity id to the class (Carryable_1H_SQ_Pyro_Serverblade_7_981730389886): without it.
const kItem=k=>{if(!k||!KBY) return null; const l=String(k).toLowerCase(); return KBY.get(l)||KBY.get(l.replace(/_\d{9,}$/,''))||null;};
// Item names are proper names: always the English original of the game (Robert, 10.12.2026). The German name of
// the catalogue (x[2]) only helps the search, so that typing it still finds the item.
const kName=x=>x?x[1]:'';
const kGroup=g=>KAT&&KAT.gruppen&&KAT.gruppen[g]?T(KAT.gruppen[g][0],KAT.gruppen[g][1]):'';
// What a catalogue entry is, in a few words. Ship parts and weapons: type · size · class · grade, from the item's
// description in the game data (catalogue "merkmale"; missing parts are left out). Other entries: group and sub-type.
// German type of ship components from the sub-kind (the game's German text calls a power plant "Triebwerk").
function kMeta(x){if(!x) return ''; const m=KAT&&KAT.merkmale&&KAT.merkmale[String(x[0]).toLowerCase()];
  if(x[3]==='komponente'||x[3]==='waffe'){const ua=x[8]||'', uaEn=(KAT.unterarten||{})[ua]||ua;
    const art=T(String(x[7])==='8'&&ua?ua:(m&&(m[1]||m[0]))||ua, (m&&m[0])||uaEn)||kGroup(x[3]);
    const b=[art]; if(x[3]==='komponente'&&x[5]) b.push('S'+x[5]);
    if(m&&m[2]) b.push(m[2]); if(m&&m[3]) b.push(m[3]==='Bespoke'?'Bespoke':T('Güte ','grade ')+m[3]);
    return b.filter(Boolean).join(' · ');}
  return [kGroup(x[3]),x[4]].filter(Boolean).join(' · ');}
// A typed name -> catalogue entry: exact name (DE or EN, any case), else null. Several with the same name: the one that
// can be crafted (the others are fixed to a ship or a station), else the first.
const kByName=n=>{const a=KNAME&&KNAME.get(String(n||'').trim().toLowerCase()); return a&&a.length?a.find(x=>cPart(x[0]))||a[0]:null;};
// The entry being changed keeps its class while its name stays (Serac exists for the 890 Jump and the Polaris).
const kOfForm=n=>{const e=IEDIT!=null?S.items[IEDIT]:null, a=kByName(n), w=e&&e.k&&e.n===String(n).trim()?kItem(e.k):null; return w&&(cPart(w[0])||!a||!cPart(a[0]))?w:a;};
const bandsOf=x=>x&&KBAND&&KBAND.has(x[0])?((KAT.baender_abw||{})[x[0]]||KAT.baender||[]):null;
const bandTxt=b=>`${b[0]}–${b[1]}`;
// Keys the game renamed with a patch (lower-case old key -> new key); same item, same GUID.
const KAT_RENAMED={'res:plasmafuel':'res:HydrogenFuel'};   // Star Citizen 5.0
// Old free-text entries: give them their catalogue entry where the name is unique there.
// Entries with a renamed key move to the new key.
// Entries named after a class ("Carryable 1H SQ Pyro Serverblade 7") or keyed with an entity id get the catalogue class.
function katMigrate(){let n=0; for(const x of S.items){const r=x.k&&KAT_RENAMED[String(x.k).toLowerCase()]; if(r&&kItem(r)){x.k=r; n++; continue;}
  if(!x.k||!KBY.has(String(x.k).toLowerCase())){const c=kItem(x.k)||kItem(x.n.trim().replace(/\s+/g,'_')); if(c){x.k=c[0]; n++; continue;}}
  if(x.k) continue; const a=KNAME.get(x.n.toLowerCase()); if(a&&a.length===1){x.k=a[0][0]; n++;}} if(n) save();}
const dispName=x=>{const c=kItem(x.k); return c?kName(c):x.n;};
const nameCell=x=>{const c=kItem(x.k), m=kMeta(c); return `<b>${esc(dispName(x))}</b>${m?`<small class="lb-imeta">${esc(m)}</small>`:''}`;};
// Kind, sub-kind and Wikelo mark of an entry, the same as in the selection of what is watched; 'frei' = not in the catalogue.
const kindOf=x=>{const c=kItem(x.k); return c?(c.length<10?['S','',0]:[String(c[7]),c[8]||'',c[9]]):['frei','',0];};
// Suggestions while typing: the catalogue (40 best: name starts with the text first), else the old lists.
function itemSuggest(q){if(!KAT||String(q||'').trim().length<2){itemLists(); return;}
  // Spaces, hyphens and other signs do not count ("adrenapen" finds "Adrena-Pen").
  const nz=v=>String(v||'').toLowerCase().replace(/[^a-z0-9äöüß]/g,''), s=nz(q), hit=[], more=[], seen=new Set(); if(!s){itemLists(); return;}
  // Each name once (the game has 14 classes "VariPuck S3 Gimbal Mount"), so that they do not use up the 40 places.
  for(const x of KAT.items){const a=nz(x[1]), b=nz(x[2]), st=a.startsWith(s)||b.startsWith(s), k=kName(x).toLowerCase();
    if(!st&&!a.includes(s)&&!b.includes(s)||seen.has(k)) continue; seen.add(k); (st?hit:more).push(x); if(hit.length>=40) break;}
  // The exact name first, then shorter names (the plain item before its variants).
  const rank=x=>(nz(x[1])===s||nz(x[2])===s?0:1)*1000+Math.min(x[1].length,(x[2]||x[1]).length);
  const list=hit.sort((u,v)=>rank(u)-rank(v)).concat(more).slice(0,40);
  $l('ilist').innerHTML=list.map(x=>`<option value="${esc(kName(x))}">${esc(kMeta(x))}</option>`).join('');}
// Quality: a resource with bands gets the bands to choose from, anything else free text (optional).
// A ship part that can be crafted gets the fields for its values.
const qualKind=n=>{const x=kOfForm(n); return bandsOf(x)?'band':x&&cPart(x[0])?'c:'+lc(x[0]):'text';};
function qualField(n,q){const x=kOfForm(n), bs=bandsOf(x);
  if(!bs&&x&&cPart(x[0])) return craftField(x[0],q);
  if(bs) return `<label class="lb-f lb-i-q">${T('Qualitätsband','Quality band')}<select id="lb-iq"><option value="">${T('– nicht angegeben –','– not given –')}</option>${bs.map(b=>`<option${bandTxt(b)===q?' selected':''}>${bandTxt(b)}</option>`).join('')}</select></label>`;
  return `<label class="lb-f lb-i-q">${T('Qualität (optional)','Quality (optional)')}<input id="lb-iq" list="lb-qlist" autocomplete="off" maxlength="30" value="${esc(q||'')}"></label>`;}
// Filter by kind (since 1.83.0): kind -> chosen sub-kinds (empty set = the whole kind); 'wikelo' = Wikelo items of any kind.
// Several choices add up, like the ticks of the watch selection; nothing chosen = everything.
const IGF=new Map();
const gfOk=x=>{if(!IGF.size) return true; const [a,u,w]=kindOf(x), s=IGF.get(a); return !!(w&&IGF.has('wikelo')||s&&(!s.size||s.has(u)));};
// Inventory tools (since 1.64.0): sort by name, quality or count (header click, remembered), quality filter "from N";
// both views (whole inventory and one place) share search, kind and quality filter.
const ISKEY='sc_logbuch_isort_v1';
let ISORT=(()=>{try{const o=JSON.parse(localStorage.getItem(ISKEY)||'null'); if(o&&['n','q','c'].includes(o.k)&&(o.d===1||o.d===-1)) return o;}catch(e){} return {k:'n',d:1};})();
let IQF=0;
// Quality as a number: the first number of the entry ("700–799" -> 700, "850" -> 850); none -> null.
const qNum=x=>{const a=cOf(x); if(a) return Math.min(...a); const m=String(x.q||'').match(/\d+/); return m?+m[0]:null;};
function iMatch(x,ln){const q=ISQ.trim().toLowerCase(), qn=qNum(x);
  return gfOk(x)&&(!IQF||qn!=null&&qn>=IQF)&&(!q||[x.n,dispName(x),kMeta(kItem(x.k)),x.q||'',ln||'',x.x||''].join(' ').toLowerCase().includes(q));}
// Row order; entries without a quality stay last in both directions, ties by name and quality.
function iCmp(nameOf){return (a,b)=>{const d=ISORT.d; let r=0;
  if(ISORT.k==='c') r=(a.x.c-b.x.c)*d;
  else if(ISORT.k==='q'){const u=qNum(a.x),v=qNum(b.x); r=u==null&&v==null?0:u==null?1:v==null?-1:(u-v)*d;}
  else r=nameOf(a).localeCompare(nameOf(b))*d;
  return r||nameOf(a).localeCompare(nameOf(b))||String(a.x.q||'').localeCompare(String(b.x.q||''));};}
function sortTh(k,label,cls){const on=ISORT.k===k, dir=ISORT.d===1;
  return `<th${cls?` class="${cls}"`:''} aria-sort="${on?(dir?'ascending':'descending'):'none'}"><button type="button" class="lb-isort" data-isort="${k}" title="${esc(T('Sortieren','Sort'))}">${label}${on?(dir?' ▲':' ▼'):''}</button></th>`;}
function itabHead(first){return `<thead><tr>${sortTh('n',first)}${sortTh('q',T('Qualität','Quality'))}${sortTh('c',T('Stück','Count'),'num')}<th class="note-col">${T('Notiz','Note')}</th><th></th></tr></thead>`;}
// Quality filter: only where entries carry a quality; thresholds = the lower ends of the catalogue bands.
function qualFilter(list){if(!list.some(x=>qNum(x)!=null)){IQF=0; return '';}
  const th=(KAT&&KAT.baender||[]).map(b=>b[0]).filter(v=>v>0);
  return `<label class="lb-f lb-iqf">${T('Qualität','Quality')}<select id="lb-iqf"><option value="0">${T('alle','all')}</option>${th.map(v=>`<option value="${v}"${IQF===v?' selected':''}>${T('ab','from')} ${v}</option>`).join('')}</select></label>`;}

/*__EINZELSTUECKE__*/
/* ---------- stock value (G5, since 1.53.0) ---------- */
// Per entry: own purchase price from the log (bp) first, else the cheapest shop price of the item (catalogue,
// KAT.preise from the Wiki API / UEX), else for resources the best sell price per SCU from the trade data (M.px;
// counts are cSCU). Entries without any price are counted apart, so the sum never pretends to be complete.
let PXS=null;
function pxSell(n){if(!M.px||!M.px.n) return 0; if(!PXS){PXS=new Map(); for(const k in M.px.p) for(const [i,kind,pr] of M.px.p[k]) if(kind===1){const w=String(M.px.n[i]).toLowerCase(); if(pr>(PXS.get(w)||0)) PXS.set(w,pr);}}
  return PXS.get(String(n||'').toLowerCase())||0;}
function itemVal(y){if(y.bp>0) return y.bp*y.c; const x=kItem(y.k)||kByName(y.n);
  const sp=x&&KAT&&KAT.preise?KAT.preise[String(x[0]).toLowerCase()]:0; if(sp>0) return sp*y.c;
  const px=pxSell(x?x[1]:y.n); return px>0?px*y.c/100:null;}
// Real-money items: most paints (and more over time) are sold for real money only, so having no in-game price is
// expected; without a price they are counted apart ("real money, no in-game value") instead of "without a price".
// Extend here: catalogue groups and single catalogue keys (lower case) that count as real-money items.
const ECHTGELD={gruppen:new Set(['paint']), keys:new Set([])};
const isEchtgeld=y=>{const x=kItem(y.k)||kByName(y.n); return !!x&&(ECHTGELD.gruppen.has(x[3])||ECHTGELD.keys.has(String(x[0]).toLowerCase()));};
function valSum(list){let v=0, miss=0, echt=0; for(const y of list){if(y.o) continue; const w=itemVal(y); if(w!=null) v+=w; else if(isEchtgeld(y)) echt++; else miss++;} return {v,miss,echt};}
function valTxt(list){if(!KAT) return ''; const {v,miss,echt}=valSum(list); if(!v&&!miss&&!echt) return '';
  const tip=T(`Wert: eigener Kaufpreis aus dem Log, sonst günstigster Shop-Preis (UEX-Angebote über die Star Citizen Wiki API, Stand ${KAT.preise_stand||'–'}), bei Ressourcen bester Verkaufspreis je SCU.`,`Value: own purchase price from the log, else the cheapest shop price (UEX offers via the Star Citizen Wiki API, as of ${KAT.preise_stand||'–'}), for resources the best sell price per SCU.`)+' '+T('Paints und andere Echtgeld-Gegenstände ohne Spielpreis gehen nicht in die Summe ein.','Paints and other real-money items without an in-game price are not part of the sum.');
  return ` · <span class="lb-ival" title="${esc(tip)}">≈ ${nf(Math.round(v))} aUEC${miss||echt?` <small>(${[miss?`${nf(miss)} ${T(miss===1?'Eintrag':'Einträge',miss===1?'entry':'entries')} ${T('ohne Preis','without a price')}`:'',echt?`${nf(echt)} ${T('Echtgeld, ohne Spielwert','real money, no in-game value')}`:''].filter(Boolean).join(' · ')})</small>`:''}</span>`;}

/* ---------- inventory from the game log (G2, since 1.49.0) ---------- */
// The sessions tab leaves item events under IKEY: buys, moves into and out of a place's storage, items handed
// out by the freight elevator. Same switch as the cargo matching (S.lg.on/auto), counted from S.lg.ion.
const IKEY='scha_logitems_v1', IED={};
function logItems(){try{const o=JSON.parse(localStorage.getItem(IKEY)||'null'); return o&&Array.isArray(o.ev)?o:null;}catch(e){return null;}}
// Start of the inventory matching: from ion on, or from the zero point (nul) if the player set a later one.
// The zero point only moves the limit: nothing is marked done, so taking it back brings the older events again.
const iBase=()=>S.lg.ion||S.lg.on, iFrom=()=>{const b=iBase(); return S.lg.nul&&S.lg.nul>b?S.lg.nul:b;};
const iOpen=from=>{const o=logItems(); if(!o||!S.lg.on) return []; return o.ev.filter(e=>e&&e.k&&e.t>=from&&!S.lg.done[e.k]&&Array.isArray(e.it)&&(e.it.length||e.u>0||e.kind==='boxat'));};
const iSkipped=nul=>{const b=iBase(); if(!nul||nul<=b) return 0; return iOpen(b).filter(e=>e.t<nul&&e.kind!=='bin'&&e.kind!=='bout').length;};
function iPending(){const o=logItems(); if(!o||!S.lg.on) return []; const from=iFrom();
  return o.ev.filter(e=>e&&e.k&&e.t>=from&&!S.lg.done[e.k]&&Array.isArray(e.it)&&(e.it.length||e.u>0||e.kind==='boxat'));}
/* SCU boxes: the log tells what goes into a box and out of it, and when it is opened at a storage terminal; not how
   it got there (the freight elevator writes nothing). boxSync keeps S.lg.box up to date without asking; a box seen in
   a storage is offered once ("boxat"), then its content counts there like stored items. */
const boxOf=id=>S.lg.box[id]||(S.lg.box[id]={c:'',it:{},l:null});
// The place of a storage number: remembered, else the place of the session (G4, 02.12.2026: in 534 logs each of the
// 76 places had exactly one storage number, so the session place is safe and no longer asked for; still changeable).
const invPlace=e=>e.inv&&S.lg.inv[e.inv]?S.lg.inv[e.inv]:e.inv&&e.pl&&PL[e.pl]?'p:'+e.pl:null;
const boxAdd=(b,it,sg)=>{for(const [c,n] of it){b.it[c]=(b.it[c]||0)+sg*n; if(b.it[c]<=0) delete b.it[c];}};
const boxName=c=>{const n=(/(\d+)SCU/i.exec(c||'')||[])[1]; return n?T(`Box ${n} SCU`,`${n} SCU box`):T('Box','Box');};
const boxList=b=>Object.entries(b.it);
function boxSync(){const o=logItems(); if(!o||!S.lg.on) return false; const from=iFrom(); let ch=false;
  for(const e of o.ev){if(!e||!e.k||e.t<from||S.lg.done[e.k]) continue;
    if(e.kind==='bin'||e.kind==='bout'){const b=boxOf(e.box); if(e.cls) b.c=e.cls; boxAdd(b,e.it,e.kind==='bin'?1:-1); S.lg.done[e.k]='u'; ch=true; continue;}
    // A storage move from/into a box already counted in that storage only moves things inside it: no stock change.
    if(e.bx&&S.lg.box[e.bx]&&S.lg.box[e.bx].l&&e.inv&&invPlace(e)===S.lg.box[e.bx].l){boxAdd(S.lg.box[e.bx],e.it,e.kind==='in'?-1:1); S.lg.done[e.k]='u'; ch=true; continue;}
    if(e.kind==='boxat'){const b=boxOf(e.box); if(e.cls) b.c=e.cls; const l=invPlace(e);
      if(l&&b.l===l||!boxList(b).length){if(l) b.l=l; S.lg.done[e.k]='u'; ch=true;}}}
  if(ch) save(); return ch;}
/* ---------- what is watched (since 1.61.0) ---------- */
// The rules in force: the preset's or the player's own. The most specific matching rule decides: item (k) before
// Wikelo before sub-kind before kind; no rule = watched. Wikelo "on" thus beats a kind that is off (Robert's example:
// ship components and Wikelo items only), a rule for the single item beats Wikelo.
const wRules=()=>S.lg.watch.p==='eigen'?S.lg.watch.r:WPRE[S.lg.watch.p]||[];
function wRank(q,x,noWik){if(q.wo!=='global') return -1;
  if(q.k) return q.k===String(x[0]).toLowerCase()?4:-1;
  if(q.m) return !noWik&&x[9]?3:-1;
  if(q.ua!=null) return q.art===x[7]&&q.ua===x[8]?2:-1;
  return q.art===x[7]?1:-1;}
function wOn(x,noWik){let best=null, rk=-1; for(const q of wRules()){const r=wRank(q,x,noWik); if(r>rk){rk=r; best=q;}} return best?best.an:true;}
// An item from the log: unknown to the catalogue (new patch content, old catalogue) counts as watched, so it never vanishes.
const watched=c=>{const x=kItem(c); return !x||x.length<10||wOn(x,false);};
// Whether an event is offered: something watched in it, stacks without a name (what they are is unknown), and when
// taking out, also anything that is in the inventory at that place (E3: the stock decides, so it stays right).
function iRelevant(e){
  if(e.kind==='boxat'){const it=boxList(S.lg.box[e.box]||{it:{}}); return !it.length||it.some(([c])=>watched(c));}
  if(e.u>0||e.it.some(([c])=>watched(c))) return true;
  if(e.kind==='in'&&e.it.some(([c])=>cOut(c).length)) return true;
  if(e.kind!=='out') return false; const l=invPlace(e)||(e.pl&&PL[e.pl]?'p:'+e.pl:null);
  return !l||e.it.some(([c])=>haveAt(l,c)>0);}
const iShown=()=>{const l=iPending(); return KAT?l.filter(iRelevant):l;};
// Items of an event split into watched and not watched (the latter are named, not taken over).
const iSplit=it=>{const a=[], b=[]; for(const p of it) (watched(p[0])?a:b).push(p); return [a,b];};
const unTxt=b=>b.length?T(`nicht überwacht: ${b.map(([c,n])=>`${n}× ${clsName(c)}`).join(', ')}`,`not watched: ${b.map(([c,n])=>`${n}× ${clsName(c)}`).join(', ')}`):'';
// Stock at a place for picking what an elevator order took out (the log gives only the count): key -> name.
const stockAt=l=>{const m=new Map(); for(const y of S.items) if(y.l===l&&!y.o&&y.k&&!m.has(y.k.toLowerCase())) m.set(y.k.toLowerCase(),[y.k,y.n]); return [...m.values()];};
// Picked items of an event as [[class,n]] (choice '-' = not in the inventory, nothing taken off).
// Each unnamed stack: the chosen item and how many pieces (default 1).
const iPicks=e=>{const ed=IED[e.k]||{}, p=ed.p||[], q=ed.q||[], m={}; p.forEach((c,i)=>{if(c&&c!=='-'&&!c.startsWith('box:')) m[c]=(m[c]||0)+Math.max(1,Math.floor(+q[i]||1));}); return Object.entries(m);};
// Boxes chosen for unnamed elevator stacks: their content leaves the storage with them.
const iBoxPicks=e=>[...new Set(((IED[e.k]||{}).p||[]).filter(c=>c&&c.startsWith('box:')).map(c=>c.slice(4)))];
const iAll=e=>{const m=new Map(e.it.map(([c,n])=>[c,n])); for(const [c,n] of iPicks(e)) m.set(c,(m.get(c)||0)+n);
  for(const id of iBoxPicks(e)) for(const [c,n] of boxList(S.lg.box[id]||{it:{}})) m.set(c,(m.get(c)||0)+n); return [...m.entries()];};
const clsName=c=>{const x=kItem(c); return x?kName(x):String(c).replace(/_/g,' ');};
const haveAt=(l,c)=>S.items.filter(y=>y.l===l&&!y.o&&String(y.k||'').toLowerCase()===String(c).toLowerCase()).reduce((a,y)=>a+y.c,0);
// Where an event happened and what it still needs: a buy goes to the storage of the place of the session; a move
// names the storage by number (learned once, G-D6); taking out more than is listed asks first (G-D7).
function iState(e){const ed=IED[e.k]||{}, need=[]; let l=ed.l||null, sug=null;
  if(e.kind==='boxat'){if(!l) l=invPlace(e); if(!l){sug=e.pl&&PL[e.pl]?'p:'+e.pl:null; need.push('inv');} return {l,need,sug,miss:[]};}
  if(e.kind==='buy'){if(!ed.dest) need.push('dest'); if(ed.dest==='bag') return {l:null,need,sug,miss:[],bag:true}; if(!l&&e.pl&&PL[e.pl]) l='p:'+e.pl;}
  else if(!l) l=invPlace(e);
  if(!l){sug=e.pl&&PL[e.pl]?'p:'+e.pl:null; need.push(e.kind!=='buy'&&e.inv?'inv':'loc');}
  const miss=e.kind==='out'&&l?e.it.filter(([c,n])=>haveAt(l,c)<n):[];
  if(miss.length&&!ed.ok) need.push('alt');
  if(e.u>0&&l&&((ed.p||[]).filter(Boolean).length<e.u)) need.push('pick');
  if(cOpen(e,l)) need.push('craft');
  return {l,need,sug,miss};}
function iApply(e,st){if(e.inv&&st.l&&!S.lg.inv[e.inv]) S.lg.inv[e.inv]=st.l;  // learn the storage number on taking over
  if(e.kind==='boxat'){const b=boxOf(e.box), it=boxList(b), txt=it.map(([c,n])=>`${n}× ${clsName(c)}`).join(', ');
    if(b.l&&b.l!==st.l) for(const [c,n] of it){let rest=n; for(const y of S.items.filter(y=>y.l===b.l&&!isCr(y)&&String(y.k||'').toLowerCase()===c.toLowerCase())){const d=Math.min(y.c,rest); y.c-=d; rest-=d; if(!rest) break;}}
    const [wa,wb]=KAT?iSplit(it):[it,[]];
    for(const [c,n] of wa){const y=S.items.find(y=>y.l===st.l&&String(y.k||'').toLowerCase()===c.toLowerCase()&&!y.q); if(y) y.c+=n; else S.items.push({l:st.l,n:clsName(c),k:c,c:n});}
    S.items=S.items.filter(y=>y.c>0); b.l=st.l; S.lg.done[e.k]='u';
    const wt=wb.length?wa.map(([c,n])=>`${n}× ${clsName(c)}`).join(', ')||'–':txt;
    log(T(`Aus dem Log: ${boxName(b.c)} im Lager ${locName(st.l)}, Inhalt übernommen: ${wt}`,`From the log: ${boxName(b.c)} in storage ${locName(st.l)}, content taken over: ${wt}`)+(wb.length?' · '+unTxt(wb)+T(' (nicht ins Inventar)',' (not into the inventory)'):'')); return;}
  for(const id of iBoxPicks(e)) if(S.lg.box[id]) S.lg.box[id].l=null;
  if(e.bx) boxAdd(boxOf(e.bx),e.it,e.kind==='in'?-1:1);
  const l=st.l, all=iAll(e), unk=e.u>0?((IED[e.k]||{}).p||[]).filter(c=>c==='-').length:0;
  const txt=all.map(([c,n])=>`${n}× ${clsName(c)}`).concat(unk>0?[T(`${unk} ${unk===1?'Stapel':'Stapel'} nicht im Inventar`,`${unk} ${unk===1?'stack':'stacks'} not in the inventory`)]:[]).join(', ');
  if(e.kind==='out'){for(const [c,n] of all) takeOff(l,c,n,e);
    S.items=S.items.filter(y=>y.c>0);
    log(T(`Aus dem Log: ausgelagert ${txt} ← ${locName(l)}${e.via==='aufzug'?' (Frachtaufzug)':''}`,`From the log: taken out ${txt} ← ${locName(l)}${e.via==='aufzug'?' (freight elevator)':''}`));}
  else if(st.bag) log(T(`Aus dem Log: gekauft ${txt} für ${nf(e.v)} aUEC, getragen (nicht im Lager)`,`From the log: bought ${txt} for ${nf(e.v)} aUEC, carried (not in storage)`));
  else{const each=e.kind==='buy'&&e.v&&e.it[0]?Math.round(e.v/Math.max(1,e.it[0][1])):0, [wa,wb]=e.kind==='in'&&cAsk(e,l).length?iSplit(cBack(e,l)):KAT?iSplit(e.it):[e.it,[]]; S.items=S.items.filter(y=>y.c>0);
    for(const [c,n] of wa){const y=S.items.find(y=>y.l===l&&String(y.k||'').toLowerCase()===c.toLowerCase()&&!y.q);
      if(y){y.c+=n; if(each) y.bp=each;} else S.items.push({l,n:clsName(c),k:c,c:n,...(each?{bp:each}:{})});}
    const wt=wb.length?e.it.filter(([c])=>!wb.some(w=>w[0]===c)).map(([c,n])=>`${n}× ${clsName(c)}`).join(', ')||'–':txt;
    log((e.kind==='buy'?T(`Aus dem Log: gekauft ${wt} → ${locName(l)} für ${nf(e.v)} aUEC`,`From the log: bought ${wt} → ${locName(l)} for ${nf(e.v)} aUEC`)
      :T(`Aus dem Log: eingelagert ${wt} → ${locName(l)}`,`From the log: stored ${wt} → ${locName(l)}`))+(wb.length?' · '+unTxt(wb)+T(' (nicht ins Inventar)',' (not into the inventory)'):''));}
  S.lg.done[e.k]='u';}
function iTake(list,auto){if(!list.some(e=>!iState(e).need.length)) return false;
  // In time order, each checked against the stock as the ones before left it (stored, then taken out again).
  snap(); const go=[]; for(const e of [...list].sort((a,b)=>a.t.localeCompare(b.t))){const st=iState(e); if(st.need.length) continue; iApply(e,st); delete IED[e.k]; go.push(e);}
  save(); render();
  toastUndo((auto?T('Automatisch aus dem Log übernommen: ','Taken over from the log automatically: '):T('Aus dem Log übernommen: ','Taken over from the log: '))+`${go.length} ${T(go.length===1?'Bewegung':'Bewegungen',go.length===1?'movement':'movements')}`); return true;}
// Taking over without asking needs the catalogue: without it nothing can be told apart, so the selection would not
// count (until 1.65.2 events that came in before the catalogue was loaded were all taken over). So: load it first;
// if that fails, the events stay open for the player to decide, unless everything is watched anyway.
function iAuto(){if(!S.lg.on) return false; boxSync(); if(!S.lg.auto) return false;
  if(!KATDONE){katLoad().then(()=>{if(!iAuto()&&MODE==='items') render();}); return false;}
  if(!KAT&&S.lg.watch.p!=='alles') return false;
  return iTake(iShown(),true);}
function iRow(e,st){const k=esc(e.k), icon={buy:'🛒',in:'⬇',out:'⬆',boxat:'📦'}[e.kind];
  if(e.kind==='boxat'){const b=S.lg.box[e.box]||{it:{}}, items=boxList(b).map(([c,n])=>KAT&&!watched(c)?`<span class="lb-iun">${nf(n)}× ${esc(clsName(c))} (${T('nicht überwacht','not watched')})</span>`:`${nf(n)}× ${esc(clsName(c))}`).join(', ');
    const inv=st.need.includes('inv')?`<label>${T(`Lager Nr. ${esc(e.inv)} – welche Station?`,`Storage no. ${esc(e.inv)} – which station?`)}<select data-iinvsel="${k}"><option value="">${T('bitte wählen','please choose')}</option>${placeOptions((IED[e.k]||{}).s||st.sug)}</select></label><button type="button" class="btn" data-iinv="${k}">✓ ${T('Merken','Remember')}</button>`:'';
    return `<li class="lb-tr"><div class="lb-trx"><small>${lgTime(e.t)}</small> <b>📦 ${T(`${boxName(b.c)} im Lager geöffnet`,`${boxName(b.c)} opened in storage`)}: ${items}</b>${st.l?' · '+esc(locName(st.l)):''}</div>
      <p class="lb-need">${T('Der Inhalt stammt aus dem Log (eingelegt, herausgenommen). Übernehmen zählt ihn in diesem Lager.','The content comes from the log (put in, taken out). Taking over counts it in this storage.')}${b.l&&st.l&&b.l!==st.l?' '+T(`Bisher gezählt in ${esc(locName(b.l))}, dort wird er abgezogen.`,`So far counted in ${esc(locName(b.l))}; it is taken off there.`):''}</p>${inv}
      <button type="button" class="btn" data-itake="${k}"${st.need.length?' disabled':''}>${T('Übernehmen','Take over')}</button><button type="button" class="lb-quiet" data-idrop="${k}">${T('Verwerfen','Drop')}</button></li>`;}
  const what=e.kind==='buy'?T('Kauf','Buy'):e.kind==='in'?T('Eingelagert','Stored'):e.via==='aufzug'?T('Ausgelagert (Frachtaufzug)','Taken out (freight elevator)'):T('Ausgelagert','Taken out');
  const un=e.kind!=='out'&&KAT, items=e.it.map(([c,n])=>un&&!watched(c)?`<span class="lb-iun" title="${esc(T('nicht überwacht: wird nicht ins Inventar übernommen','not watched: not taken into the inventory'))}">${nf(n)}× ${esc(clsName(c))} (${T('nicht überwacht','not watched')})</span>`:`${nf(n)}× ${esc(clsName(c))}`).concat(e.u>0?[T(`${e.u} Stapel ohne Namen im Log`,`${e.u} ${e.u===1?'stack':'stacks'} without a name in the log`)]:[]).join(', ');
  const where=st.l?' · '+esc(locName(st.l)):'', extra=e.kind==='buy'&&e.v?` · ${nf(e.v)} aUEC`:'';
  let inputs='';
  if(st.need.includes('inv')) inputs+=`<label>${T(`Lager Nr. ${esc(e.inv)} – welche Station?`,`Storage no. ${esc(e.inv)} – which station?`)}<select data-iinvsel="${k}"><option value="">${T('bitte wählen','please choose')}</option>${placeOptions((IED[e.k]||{}).s||st.sug)}</select></label><button type="button" class="btn" data-iinv="${k}">✓ ${T('Merken','Remember')}</button>`;
  else if(st.need.includes('loc')) inputs+=`<label>${T('Ort','Place')}<select data-iloc="${k}"><option value="">${T('bitte wählen','please choose')}</option>${placeOptions((IED[e.k]||{}).l||st.sug)}</select></label>`;
  if(e.u>0&&st.l){const opts=stockAt(st.l), p=(IED[e.k]||{}).p||[], q=(IED[e.k]||{}).q||[];
    inputs+=`<p class="lb-need">${T('Welche? Das Spiel nennt hier nur die Zahl der Stapel. Hebst du die Gegenstände im Spiel einzeln auf, erkennt die Seite sie selbst. Hast du sie per Aufzug wieder eingelagert, „Verwerfen“: Das Zurückschicken steht nicht im Log.','Which ones? The game logs only the number of stacks here. If you pick the items up one by one in the game, the page recognises them itself. If you sent them back down with the elevator, “Drop”: sending back is not in the log.')}</p>`+Array.from({length:e.u},(_,i)=>`<label>${T('Stück','Pieces')}<input type="number" min="1" step="1" inputmode="numeric" class="lb-qty" data-ipq="${k}" data-i="${i}" value="${esc(q[i]||1)}"></label><label>${T('Stapel','Stack')} ${i+1}<select data-ipick="${k}" data-i="${i}"><option value="">${T('bitte wählen','please choose')}</option>${opts.map(([c,n])=>`<option value="${esc(c)}"${p[i]===c?' selected':''}>${esc(clsName(c)||n)}</option>`).join('')}${Object.entries(S.lg.box).filter(([,b])=>b.l===st.l&&boxList(b).length).map(([id,b])=>`<option value="box:${esc(id)}"${p[i]==='box:'+id?' selected':''}>📦 ${esc(boxName(b.c))} · ${esc(boxList(b).map(([c,n])=>`${n}× ${clsName(c)}`).join(', ').slice(0,60))}</option>`).join('')}<option value="-"${p[i]==='-'?' selected':''}>${T('steht nicht im Inventar','not in the inventory')}</option></select></label>`).join('');}
  if(st.need.includes('dest')) inputs+=`<p class="lb-need">${T('Wohin ging der Kauf? Das wählst du am Kiosk, das Log nennt es nicht.','Where did the buy go? You choose that at the kiosk; the log does not say.')}</p><button type="button" class="btn" data-idest="lager" data-k="${k}">🏬 ${T('Ins Lager','Into storage')}${st.sug||st.l?' · '+esc(locName(st.l||st.sug)):''}</button><button type="button" class="btn" data-idest="bag" data-k="${k}">🎒 ${T('Getragen (Rucksack, Panzerung)','Carried (backpack, armour)')}</button>`;
  if(st.need.includes('alt')) inputs+=`<p class="lb-need">⚠ ${T(`Laut Inventar lag dort weniger: ${st.miss.map(([c,n])=>`${n}× ${esc(clsName(c))}`).join(', ')}. War das schon vorher dort?`,`Per the inventory there was less: ${st.miss.map(([c,n])=>`${n}× ${esc(clsName(c))}`).join(', ')}. Was it there before?`)} <button type="button" class="btn" data-iok="${k}">${T('Ja, übernehmen','Yes, take over')}</button></p>`;
  if(st.l) inputs+=cAskHtml(e,st.l);
  return `<li class="lb-tr"><div class="lb-trx"><small>${lgTime(e.t)}</small> <b>${icon} ${what}: ${items}</b>${where}${extra}</div>${inputs}
    ${st.need.includes('dest')?'':`<button type="button" class="btn" data-itake="${k}"${st.need.length?' disabled':''}>${T('Übernehmen','Take over')}</button>`}<button type="button" class="lb-quiet" data-idrop="${k}">${T('Verwerfen','Drop')}</button></li>`;}
function iInboxHtml(){const o=logItems();
  if(!S.lg.on) return o&&o.ev.length?`<div class="lb-inbox quiet"><div class="lb-ibh"><span>📒 ${T('Der Reiter „Sitzungen“ erkennt Käufe im Laden sowie Ein- und Auslagern ins Stationslager im Game.log. Das Inventar kann sie dir zum Übernehmen anbieten, wie beim Fracht-Abgleich und mit demselben Schalter.','The “Sessions” tab recognises shop buys and storing into or taking out of a station storage in the game log. The inventory can offer them for you to take over, as with the cargo matching and with the same switch.')}</span><button type="button" class="btn pri" data-ilg="on">${T('Abgleich einschalten','Turn on')}</button><button type="button" class="btn" data-ilg="on0">${T('Ab jetzt einschalten (Älteres überspringen)','Turn on from now (skip older)')}</button></div></div>`:'';
  if(!KATDONE) return `<div class="lb-inbox quiet"><div class="lb-ibh"><span>📒 ${T('Katalog wird geladen …','Loading the catalogue …')}</span></div></div>`;
  boxSync(); const all=iPending(), list=iShown(), hid=all.length-list.length;
  const fok=nulHtml()+(KAT?wHtml(hid):`<div class="lb-wsum"><span>⚠ ${T('Der Katalog ist nicht geladen: Deine Auswahl, was überwacht wird, kann gerade nicht greifen. Automatisch wird nichts übernommen. Lade die Seite neu.','The catalogue is not loaded: your selection of what is watched cannot work right now. Nothing is taken over automatically. Reload the page.')}</span></div>`);
  if(!list.length) return `<div class="lb-inbox quiet"><div class="lb-ibh"><span>📒 ${T(`Abgleich mit dem Game.log an. Nichts Neues im Inventar${o?` (zuletzt gelesen ${hm(o.at)})`:''}.`,`Log matching on. Nothing new for the inventory${o?` (last read ${hm(o.at)})`:''}.`)}</span>${fok}</div></div>`;
  const st=list.map(iState), ready=st.filter(s=>!s.need.length).length;
  return `<div class="lb-inbox"><div class="lb-ibh"><h3>📒 ${T('Aus dem Log erkannt','Recognised in the log')} (${list.length})</h3><label class="lb-auto"><input type="checkbox" data-ilga${S.lg.auto?' checked':''}> ${T('automatisch übernehmen','take over automatically')}</label><button type="button" class="btn pri" data-ilg="all"${ready?'':' disabled'}>${T(`Alle übernehmen (${ready})`,`Take over all (${ready})`)}</button>${fok}</div>
    <ol>${list.map((e,i)=>iRow(e,st[i])).join('')}</ol><div class="lb-ibf"><button type="button" class="lb-quiet" data-ilg="drop">${T('alle verwerfen','drop all')}</button></div></div>`;}
// Zero point: the player skips the first matching (or any span) without ticking every row; it can be taken back.
function nulHtml(){if(S.lg.nul){const n=iSkipped(S.lg.nul);
    return `<div class="lb-wsum"><span>⏱ ${T(`Nullpunkt: ${hm(S.lg.nul)}`,`Zero point: ${hm(S.lg.nul)}`)}${n?T(` · ${n} ${n===1?'älteres Ereignis':'ältere Ereignisse'} übersprungen`,` · ${n} older ${n===1?'event':'events'} skipped`):''}</span>`
      +`<button type="button" class="btn" data-ilg="nul">${T('Verschieben …','Move …')}</button><button type="button" class="btn" data-ilg="nul0">${T('Nullpunkt zurücknehmen','Take back zero point')}</button></div>`;}
  return `<div class="lb-wsum"><span>⏱ ${T('Ältere Ereignisse nicht einzeln abhaken?','Skip older events without ticking each?')}</span><button type="button" class="btn" data-ilg="nul">${T('Nullpunkt setzen …','Set zero point …')}</button></div>`;}
const dtLocal=iso=>{const d=iso?new Date(iso):new Date(); return new Date(d.getTime()-d.getTimezoneOffset()*6e4).toISOString().slice(0,16);};
function openNul(){const now=dtLocal(), base=iBase();
  const pick=()=>{const v=$l('nz')&&$l('nz').value, d=v?new Date(v):null; if(!d||isNaN(d)) return null; return new Date(Math.min(d.getTime(),Date.now())).toISOString();};
  dialog(T('Nullpunkt für den Abgleich','Zero point for the matching'),`<p class="lb-info">${T('Ereignisse aus dem Log vor diesem Zeitpunkt bietet das Inventar nicht mehr an. Sie werden nicht übernommen und nicht als erledigt markiert: Nimmst du den Nullpunkt zurück, erscheinen sie wieder.','The inventory no longer offers log events before this point. They are not taken over and not marked done: if you take the zero point back, they appear again.')}</p>`
    +`<label>${T('Zeitpunkt','Point in time')}<input type="datetime-local" id="lb-nz" value="${S.lg.nul?dtLocal(S.lg.nul):now}" max="${now}"></label><p class="lb-hint">${T('Vorgabe ist jetzt. Ein früherer Zeitpunkt lässt neuere Ereignisse stehen.','The default is now. An earlier point keeps newer events.')}</p>`,
    [{id:'ok',label:T('Nullpunkt setzen','Set zero point'),cls:'pri'},{id:'cx',label:T('Abbrechen','Cancel')}],
    ()=>{const z=pick(); if(!z) return [T('Bitte Datum und Uhrzeit wählen.','Please choose a date and time.')]; if(base&&z<=base) return [T(`Liegt vor dem Beginn des Abgleichs (${hm(base)}): ändert nichts.`,`Before the start of the matching (${hm(base)}): changes nothing.`)];
      const n=iSkipped(z); return [{i:n?T(`${n} ${n===1?'Ereignis wird':'Ereignisse werden'} übersprungen.`,`${n} ${n===1?'event is':'events are'} skipped.`):T('Davor liegt nichts Offenes.','Nothing open lies before it.')}];});
  dlgAct=b=>{if(b==='cx'){closeDlg(); return;} const z=pick(); if(!z||(base&&z<=base)){$l('nz').focus(); return;} closeDlg(); const n=iSkipped(z); snap(); S.lg.nul=z;
    commit(T(`Nullpunkt gesetzt: ${hm(z)}${n?`, ${n} ${n===1?'Ereignis':'Ereignisse'} übersprungen`:''}`,`Zero point set: ${hm(z)}${n?`, ${n} ${n===1?'event':'events'} skipped`:''}`));};}
// The selection: a summary line (what is watched, how many events are hidden) and the panel to change it.
let WOPEN=false; const WEXP=new Set();
const WBLK=[['Ausrüstung','Equipment',['1','2','3','4','5','6','7']],['Schiff','Ship',['8','9','13']],
  ['Ressourcen','Resources',['10a','10b','10c','10d','10e','10f']],['Sammeln & Sonstiges','Collecting & other',['11','12','S']]];
let WIDX=null;  // kind -> {n, wik, ua: Map sub-kind -> count}, from the catalogue
function wIdx(){if(WIDX||!KAT) return WIDX; WIDX=new Map();
  for(const x of KAT.items){if(x.length<10) continue; let a=WIDX.get(x[7]); if(!a) WIDX.set(x[7],a={n:0,wik:0,ua:new Map()}); a.n++; if(x[9]) a.wik++; a.ua.set(x[8],(a.ua.get(x[8])||0)+1);}
  return WIDX;}
const artName=a=>KAT&&KAT.arten&&KAT.arten[a]?T(KAT.arten[a][0],KAT.arten[a][1]):a;
const uaName=u=>u?(L()==='en'&&KAT&&KAT.unterarten&&KAT.unterarten[u]?KAT.unterarten[u]:u):T('ohne Unterart','no sub-kind');
// State of a kind / sub-kind without Wikelo (what the boxes show): 1 on, 0 off, 0.5 partly.
const uaOn=(a,u)=>wOn(['','','','','','','',a,u,0],true);
function artState(a){const ix=wIdx(), m=ix&&ix.get(a); if(!m) return 1; let on=0; for(const u of m.ua.keys()) if(uaOn(a,u)) on++; return on===m.ua.size?1:on?0.5:0;}
const wWik=()=>wRules().some(q=>q.wo==='global'&&q.m==='wikelo'&&q.an);
function wSumTxt(){const ix=wIdx(); if(!ix) return ''; let full=0, part=0; for(const a of ix.keys()){const s=artState(a); if(s===1) full++; else if(s) part++;}
  return T(`Überwacht: ${full} von ${ix.size} Arten`,`Watched: ${full} of ${ix.size} kinds`)+(part?T(`, ${part} teilweise`,`, ${part} partly`):'')+(wWik()?' + Wikelo':'');}
function wHtml(hid){if(!KAT||!wIdx()||!wIdx().size) return '';
  const pre={alles:T('Alles','Everything'),wichtig:T('Nur Wichtiges','Important only'),eigen:T('Eigene Auswahl','Own choice')}[S.lg.watch.p];
  const sum=`<div class="lb-wsum"><span>👁 ${wSumTxt()} · ${pre}${hid?` · <b>${T(`${hid} ${hid===1?'Ereignis':'Ereignisse'} ausgeblendet (nicht überwacht)`,`${hid} ${hid===1?'event':'events'} hidden (not watched)`)}</b>`:''}</span>
    <button type="button" class="btn" data-wopen aria-expanded="${WOPEN}">${WOPEN?T('Auswahl schließen','Close selection'):T('Auswahl ändern','Change selection')}</button></div>`;
  return sum+(WOPEN?wPanel():'');}
function wPanel(){const ix=wIdx(), p=S.lg.watch.p, wik=[...ix.values()].reduce((s,m)=>s+m.wik,0);
  const radio=(v,de,en,tip)=>`<label title="${esc(tip)}"><input type="radio" name="lb-wpre" data-wpre="${v}"${p===v?' checked':''}> ${T(de,en)}</label>`;
  const box=(attrs,st,label,n)=>`<input type="checkbox" ${attrs}${st===1?' checked':''}${st===0.5?' data-wpart':''}> ${label} <small>${nf(n)}${st===0.5?T(' · teilweise',' · partly'):''}</small>`;
  const art=a=>{const m=ix.get(a); if(!m) return ''; const st=artState(a), subs=[...m.ua.entries()].sort((u,v)=>u[0].localeCompare(v[0])), many=subs.length>1, open=WEXP.has(a);
    return `<div class="lb-wrow"><label class="lb-wart">${box(`data-wart="${esc(a)}"`,st,esc(artName(a)),m.n)}</label>${many?`<button type="button" class="lb-quiet lb-wexp" data-wexp="${esc(a)}" aria-expanded="${open}">${open?'▾':'▸'} ${T(`${subs.length} Unterarten`,`${subs.length} sub-kinds`)}</button>`:''}
      ${many&&open?`<div class="lb-wsub">${subs.map(([u,n])=>`<label class="lb-wua">${box(`data-wua="${esc(u)}" data-wart2="${esc(a)}"`,uaOn(a,u)?1:0,esc(uaName(u)),n)}</label>`).join('')}</div>`:''}</div>`;};
  return `<div class="lb-watch" role="group" aria-label="${esc(T('Was soll überwacht werden?','What should be watched?'))}"><h4>${T('Was soll aus dem Log ins Inventar kommen?','What should go from the log into the inventory?')}</h4>
    <div class="lb-wpre">${radio('alles','Alles','Everything',T('Jeder erkannte Gegenstand wird angeboten.','Every recognised item is offered.'))}${radio('wichtig','Nur Wichtiges','Important only',T('Ohne Essen & Trinken, Medizin, Magazine, Granaten, Hacking-Chips und Sicherungen (Fuse).','Without food & drink, medicine, magazines, grenades, hacking chips and fuses.'))}${radio('eigen','Eigene Auswahl','Own choice',T('Was du unten anhakst.','What you tick below.'))}</div>
    <label class="lb-wart"><input type="checkbox" data-wwik${wWik()?' checked':''}> ${T('Wikelo-Gegenstände immer überwachen','Always watch Wikelo items')} <small>${nf(wik)} ${T('im Katalog','in the catalogue')}${KAT.wikelo_stand?T(`, Rezepte Stand ${KAT.wikelo_stand}`,`, recipes as of ${KAT.wikelo_stand}`):''}</small></label>
    <div class="lb-wgrid">${WBLK.map(([de,en,as])=>`<div class="lb-wblk"><h5>${T(de,en)}</h5>${as.map(art).join('')}</div>`).join('')}</div>
    <p class="lb-whint">${T('Gilt für neue Ereignisse aus dem Log. Was schon im Inventar steht, bleibt. Auslagern wird angeboten, solange der Gegenstand dort im Inventar steht. Von Hand eintragen kannst du alles. Bauplan- und Wikelo-Planer sehen nur, was im Inventar steht.','Applies to new events from the log. What is in the inventory already stays. Taking out is offered as long as the item is in the inventory there. You can add anything by hand. The blueprint and Wikelo planners only see what is in the inventory.')}</p></div>`;}
// A change of the selection: from now on the own choice, starting from the rules in force.
function wSet(fn,text){snap(); const r=wRules().map(q=>({...q})); S.lg.watch={v:1,p:'eigen',r:fn(r)||r}; commit(text);}
function wArt(a,on){wSet(r=>{const k=r.filter(q=>!(q.wo==='global'&&q.art===a)); if(!on) k.push({wo:'global',art:a,an:false}); return k;},
  T(`Überwachung: ${artName(a)} ${on?'an':'aus'}`,`Watching: ${artName(a)} ${on?'on':'off'}`));}
function wUa(a,u,on){wSet(r=>{const k=r.filter(q=>!(q.wo==='global'&&q.art===a&&q.ua===u)); const base=wOnRules(k,a); if(base!==on) k.push({wo:'global',art:a,ua:u,an:on}); return k;},
  T(`Überwachung: ${artName(a)} · ${uaName(u)} ${on?'an':'aus'}`,`Watching: ${artName(a)} · ${uaName(u)} ${on?'on':'off'}`));}
const wOnRules=(r,a)=>{const q=r.find(q=>q.wo==='global'&&q.art===a&&q.ua==null&&!q.k&&!q.m); return q?q.an:true;};
function wWikSet(on){wSet(r=>{const k=r.filter(q=>!(q.wo==='global'&&q.m==='wikelo')); if(on) k.push({wo:'global',m:'wikelo',an:true}); return k;},
  T(`Überwachung: Wikelo-Gegenstände ${on?'immer':'nicht extra'}`,`Watching: Wikelo items ${on?'always':'not extra'}`));}
function wPreset(p){snap(); S.lg.watch={v:1,p,r:p==='eigen'?wRules().map(q=>({...q})):[]};
  commit(T(`Überwachung: ${{alles:'Alles',wichtig:'Nur Wichtiges',eigen:'Eigene Auswahl'}[p]}`,`Watching: ${{alles:'everything',wichtig:'important only',eigen:'own choice'}[p]}`));}
// After drawing: half-ticked kinds show as indeterminate; keep the focus on the box just used.
function wAfter(focus){view.querySelectorAll('input[data-wpart]').forEach(i=>{i.indeterminate=true;}); if(focus) view.querySelector(focus)?.focus();}

// New item events from the sessions tab (this page or another tab): take what is ready, else redraw.
document.addEventListener('sc:logitems',()=>{if(!iAuto()&&MODE==='items') render();});
window.addEventListener('storage',e=>{if(e.key===IKEY&&!iAuto()&&MODE==='items') render();});

/* ---------- important items (medals, scrip, resources with a quality): what lies where ---------- */
// One entry {l:place or ship ('p:…' / 's:…' as for cargo), n:name, c:count, q:quality (free text), x:note}.
// The items view uses the ledger's own selection: ships on the left, places on the right; the middle shows
// the items of the selected place with the form to add one, or all items with a search when nothing is selected.
// Suggestions only help typing; any name can be entered. M.wikelo: the ingredients of Wikelo's trades
// (from the Wikelo-Planer's published data at build time); they are marked as such in the list.
const ITEM_SUG=['MG Scrip','Council Scrip','Wikelo Favor','Polaris Bit','ASD Secure Drive','ASD Lab Sample',
  'Government Cartography Agency Medal','Tevarin War Service Marker','UEE 6th Platoon Medal','UNE Unification War Medal',
  'UNE Gold Ingot','UNE Silver Ingot','Large Artifact Fragment','Medium Artifact Fragment','Small Artifact Fragment',
  'Carinite','Carinite (Pure)','Jaclium','Saldynium','Sadaryx','Irradiated Valakkar Pearl','Irradiated Valakkar Fang','Yormandi Eye','Yormandi Tongue'];
const QUAL_SUG=['Pristine','Worn','Flawed','Damaged','Grade AAA','Grade AA','Grade A','Grade B','Grade C'];
// IKEEP: keep what is typed in the form across a redraw (false right after a submit, an edit or a cancel).
let MODE='cargo', IGRP='item', IEDIT=null, ISQ='', IKEEP=true;
const iKey=(l,n,q,o)=>l+'|'+String(n).toLowerCase()+'|'+String(q||'').toLowerCase()+(o?'|o':'');
const parseCount=v=>{const d=String(v??'').replace(/[^\d]/g,''); return d?parseInt(d,10):NaN;};
const itemsAt=loc=>S.items.filter(x=>x.l===loc);
const pcs=n=>`${nf(n)} ${T('Stück',n===1?'piece':'pieces')}`;
const itemFlag=loc=>{const n=itemsAt(loc).length; return n?`<small class="lb-memoflag">🎖 ${n} ${T(n===1?'Gegenstand':'Gegenstände',n===1?'item':'items')}</small>`:'';};
/* home base */
const isHome=loc=>!!S.home&&S.home===loc;
function homeBtn(loc){if(!loc||loc[0]!=='p') return '';
  return (isHome(loc)?`<span class="lb-homeflag">🏠 ${T('Homebase','Home base')}</span><button type="button" class="btn" data-act="unhome">${T('Homebase aufheben','Unset home base')}</button>`
    :`<button type="button" class="btn" data-act="home">🏠 ${T('Als Homebase merken','Set as home base')}</button>`+favBtn(loc));}
/* favourite places: after the home base in every place list and target choice */
const isFav=loc=>S.fav.includes(loc);
const favList=()=>S.fav.filter(l=>l!==S.home).map(l=>PL[l.slice(2)]).filter(Boolean);
const favBtn=loc=>isFav(loc)?`<button type="button" class="btn" data-act="unfav" aria-pressed="true">★ ${T('Favorit – entfernen','Favourite – remove')}</button>`
  :`<button type="button" class="btn" data-act="fav" aria-pressed="false">☆ ${T('Als Favorit merken','Add to favourites')}</button>`;
function setFav(loc,on){if(!loc||loc[0]!=='p'||on===isFav(loc)) return; snap(); S.fav=on?[...S.fav,loc]:S.fav.filter(l=>l!==loc);
  commit(on?T(`Favorit: ${locName(loc)}`,`Favourite: ${locName(loc)}`):T(`Kein Favorit mehr: ${locName(loc)}`,`No longer a favourite: ${locName(loc)}`));}
/* where ships are parked: any ship of the shared fleet, also those without cargo space */
const fleetAll=()=>window.SCFleet?SCFleet.read().ships:S.ships.map(s=>({id:s.id,name:s.n,model:defName(s)}));
const fleetName=f=>f.name||f.model||'?';
const shipsAt=loc=>fleetAll().filter(f=>S.at[f.id]&&S.at[f.id].l===loc);
const parkFlag=loc=>{const n=shipsAt(loc).length; return n?`<small class="lb-memoflag">🚀 ${n} ${T(n===1?'Schiff':'Schiffe',n===1?'ship':'ships')}</small>`:'';};
const dateTxt=s=>{const d=new Date(s); return s&&!isNaN(d)?d.toLocaleDateString(L()==='en'?'en-GB':'de-DE'):'';};
function park(id,loc){const f=fleetAll().find(x=>x.id===id); if(!f) return; const old=S.at[id]?.l||null; if((loc||null)===old) return; snap();
  if(loc) S.at[id]={l:loc,t:new Date().toISOString()}; else delete S.at[id];
  commit(loc?T(`${fleetName(f)} steht an ${locName(loc)}`,`${fleetName(f)} is parked at ${locName(loc)}`):T(`${fleetName(f)}: Standort gelöscht`,`${fleetName(f)}: location cleared`));}
// Place view: the ships parked here, and a choice to park one more here.
function parkHtml(loc){const here=shipsAt(loc), rest=fleetAll().filter(f=>!(S.at[f.id]&&S.at[f.id].l===loc));
  return `<section class="lb-park" aria-labelledby="lb-parkh"><h3 id="lb-parkh">🚀 ${T('Schiffe hier','Ships here')}</h3>
    ${here.length?`<ul>${here.map(f=>`<li><span><b>${shipById(f.id)?`<button type="button" class="lb-iloc" data-loc="s:${esc(f.id)}">${esc(fleetName(f))}</button>`:esc(fleetName(f))}</b>${f.name&&f.model?` <small>${esc(f.model)}</small>`:''} <small>· ${T('seit','since')} ${dateTxt(S.at[f.id].t)}</small></span><button type="button" class="btn" data-unpark="${esc(f.id)}" aria-label="${esc(T('Standort löschen','Clear location')+': '+fleetName(f))}">${T('Steht nicht mehr hier','Not here any more')}</button></li>`).join('')}</ul>`
      :`<p class="lb-empty">${T('Hier steht kein Schiff.','No ship parked here.')}</p>`}
    ${rest.length?`<form class="lb-parkadd" data-loc="${esc(loc)}"><label class="lb-f">${T('Schiff hier abstellen','Park a ship here')}<select id="lb-parksel">${rest.map(f=>`<option value="${esc(f.id)}">${esc(fleetName(f))}${S.at[f.id]?` (${T('jetzt','now')}: ${esc(locName(S.at[f.id].l))})`:''}</option>`).join('')}</select></label><button type="submit" class="btn">${T('Abstellen','Park')}</button></form>`
      :fleetAll().length?'':`<p class="lb-empty">${T('Noch kein Schiff in deiner Flotte.','No ship in your fleet yet.')}</p>`}</section>`;}
// Ship view: where this ship stands.
function atHtml(id){const cur=S.at[id]?.l||'';
  return `<div class="lb-at"><label class="lb-f">📍 ${T('Steht an','Parked at')} <select data-park="${esc(id)}"><option value="">${T('– unbekannt –','– unknown –')}</option>${placeOptions(cur)}</select></label>${cur?`<button type="button" class="lb-iloc" data-loc="${esc(cur)}">${T('zum Ort','to the place')} →</button> <small class="note">${T('seit','since')} ${dateTxt(S.at[id].t)}</small>`:''}</div>`;}
// Places for a choice: home base, favourites, then all places by system.
function placeOptions(selected){const hp=S.home?PL[S.home.slice(2)]:null, fv=favList(), top=new Set([hp,...fv]), o=p=>`<option value="p:${esc(p.id)}"${'p:'+p.id===selected?' selected':''}>${esc(p.n)}${p.body?' · '+esc(p.body):''}</option>`;
  let out=(hp?`<optgroup label="🏠 ${T('Homebase','Home base')}">${o(hp)}</optgroup>`:'')+(fv.length?`<optgroup label="★ ${T('Favoriten','Favourites')}">${fv.map(o).join('')}</optgroup>`:''), ls='';
  for(const p of M.places){if(top.has(p)) continue; if(p.sys!==ls){out+=(ls?'</optgroup>':'')+`<optgroup label="${esc(p.sys)}">`; ls=p.sys;} out+=o(p);}
  return out+(ls?'</optgroup>':'');}
function setHome(loc){const old=S.home; if((loc||null)===(old||null)) return; snap(); S.home=loc&&loc[0]==='p'?loc:null;
  commit(S.home?T(`Homebase: ${locName(S.home)}`,`Home base: ${locName(S.home)}`):T(`Homebase aufgehoben (${locName(old)})`,`Home base unset (${locName(old)})`));}
// Switch between cargo and items; the selected place stays. The host page (cockpit) follows the event with its own tabs.
// Setting the view that is already shown changes nothing (the cockpit sets it on every redraw of its area,
// which must not throw away an entry being edited).
function mode(m){const next=m==='items'?'items':'cargo', ch=next!==MODE; MODE=next; if(ch){IEDIT=null; IKEEP=false;} if(MODE==='items') katLoad();
  view.classList.toggle('lb-items-on',MODE==='items');
  for(const b of $l('mode').querySelectorAll('button')) b.setAttribute('aria-pressed',String(b.dataset.mode===MODE));
  if(ch){render(); view.dispatchEvent(new CustomEvent('lb-mode',{detail:MODE,bubbles:true}));}}
function itemLists(){const wk=M.wikelo||[], wkSet=new Set(wk.map(n=>n.toLowerCase())), seen=new Set();
  $l('ilist').innerHTML=[...S.items.map(x=>x.n),...wk,...ITEM_SUG,...M.wares.map(w=>w.n)].filter(n=>{const k=n.toLowerCase(); if(seen.has(k)) return false; seen.add(k); return true;})
    .map(n=>`<option value="${esc(n)}">${wkSet.has(n.toLowerCase())?T('Wikelo-Zutat','Wikelo ingredient'):''}</option>`).join('');
  $l('qlist').innerHTML=[...new Set([...QUAL_SUG,...S.items.map(x=>x.q).filter(Boolean)])].map(n=>`<option value="${esc(n)}">`).join('');}
// Form at the selected place: add an item there, or change one (then with the place, to move it).
function itemFormHtml(){const e=IEDIT!=null?S.items[IEDIT]:null;
  return `<form class="lb-iform" id="lb-iform" novalidate>
    <h3>${e&&ISPLIT?`🛠 ${T('Gecraftetes Teil','Crafted part')}: ${esc(e.n)}`:e?T('Eintrag ändern','Change entry'):T('Gegenstand hier eintragen','Add an item here')}</h3>
    ${e&&ISPLIT?'':`<p class="lb-ihint">${KAT?T(`Tipp: Beim Tippen schlägt der Katalog Gegenstände aus dem Spiel vor (${nf(KAT.items.length)}, Patch ${esc(KAT.patch||'')}). Anderes geht als freier Text.`,`Tip: while you type, the catalogue suggests items from the game (${nf(KAT.items.length)}, patch ${esc(KAT.patch||'')}). Anything else works as free text.`):T('Der Katalog lädt …','Loading the catalogue …')}</p>`}
    ${e&&ISPLIT&&e.c>1?`<p class="lb-ihint">${T(`Im Stapel liegen ${nf(e.c)} Stück. Die Stückzahl unten wird mit diesen Werten als eigener Eintrag abgetrennt.`,`The stack holds ${nf(e.c)} pieces. The count below is taken off it as its own entry with these values.`)}</p>`:''}
    <label class="lb-f lb-i-n">${T('Gegenstand','Item')}<input id="lb-in"${e&&ISPLIT?' readonly':''} list="lb-ilist" autocomplete="off" maxlength="80" value="${esc(e?e.n:'')}"></label>
    <label class="lb-f lb-i-c">${T('Stück','Count')}<input id="lb-ic" inputmode="numeric" autocomplete="off" value="${e&&!ISPLIT?e.c:1}"></label>
    <span id="lb-iqbox" class="lb-iqbox" data-kind="${esc(qualKind(e?e.n:''))}">${qualField(e?e.n:'',e&&e.q||'')}</span>
    <label class="lb-f lb-i-x">${T('Notiz (optional)','Note (optional)')}<input id="lb-ix" autocomplete="off" maxlength="200" value="${esc(e&&e.x||'')}"></label>
    ${e?`<label class="lb-f lb-i-l">${T('Liegt an (zum Verschieben ändern)','Is at (change it to move the item)')}<select id="lb-il">${targetOptions(null)}</select></label>`:''}
    ${e&&!ISPLIT&&isCr(e)?`<label class="lb-check"><input type="checkbox" id="lb-io"${e.o?' checked':''}> ${T('Eingebaut oder dabei (liegt gerade nicht im Lager)','Fitted or carried (not in the storage right now)')}</label>`:''}
    <div class="lb-ibtn"><button type="submit" class="btn pri">${e?T('Speichern','Save'):T('Eintragen','Add')}</button>${e?`<button type="button" class="btn" id="lb-icancel">${T('Abbrechen','Cancel')}</button>`:''}</div>
    <p class="lb-ierr" id="lb-ierr" role="alert"></p></form>`;}
const qual=x=>craftCell(x)||(x.q?`<span class="lb-iq">${esc(x.q)}</span>`:'<span class="note">–</span>');
const itemAct=r=>`<td class="act">${craftBtn(r)}<button type="button" class="btn" data-iedit="${r.i}" aria-label="${esc(T('Ändern','Change')+': '+r.x.n)}">${T('Ändern','Change')}</button><button type="button" class="btn lb-idel" data-idel="${r.i}" aria-label="${esc(T('Entfernen','Remove')+': '+r.x.n)}">${T('Entfernen','Remove')}</button></td>`;
// Kind filter: the kinds that occur, in the blocks' order of the watch selection, with their count; a chosen kind with
// several sub-kinds gets a row of its own below. What no longer occurs is dropped from the choice.
function groupChips(list=S.items){const by=new Map(); let wik=0;
  for(const x of list){const [a,u,w]=kindOf(x); if(!by.has(a)) by.set(a,{n:0,ua:new Map()}); const m=by.get(a); m.n++; m.ua.set(u,(m.ua.get(u)||0)+1); if(w) wik++;}
  for(const [a,s] of [...IGF]){if(a==='wikelo'?!wik:!by.has(a)){IGF.delete(a); continue;} if(a!=='wikelo'&&s.size){for(const u of [...s]) if(!by.get(a).ua.has(u)) s.delete(u); if(!s.size) IGF.delete(a);}}
  const order=[...WBLK.flatMap(b=>b[2]),'frei'], keys=[...by.keys()].sort((a,b)=>order.indexOf(a)-order.indexOf(b));
  if(keys.length<2&&!IGF.size&&!(wik&&wik<list.length)&&![...by.values()].some(m=>m.ua.size>1)) return '';
  const nm=a=>a==='frei'?T('Ohne Katalog','Not in the catalogue'):artName(a);
  const b=(attr,on,txt,n)=>`<button type="button" class="btn lb-gchip" ${attr} aria-pressed="${on}">${on?'✓ ':''}${esc(txt)} <small>${nf(n)}</small></button>`;
  const subs=keys.filter(a=>IGF.has(a)&&by.get(a).ua.size>1).map(a=>{const s=IGF.get(a), m=by.get(a);
    return `<div class="lb-gchips lb-gsub" role="group" aria-label="${esc(T('Unterarten','Sub-kinds')+': '+nm(a))}"><span>${esc(nm(a))}:</span>${[...m.ua].sort((x,y)=>uaName(x[0]).localeCompare(uaName(y[0]))).map(([u,n])=>b(`data-igf="${esc(a)}" data-igu="${esc(u)}"`,s.has(u),uaName(u),n)).join('')}</div>`;}).join('');
  return `<div class="lb-gchips" role="group" aria-label="${T('Nach Art filtern','Filter by kind')}">${b('data-igf="all"',!IGF.size,T('Alle','All'),list.length)}${keys.map(a=>b(`data-igf="${esc(a)}"`,IGF.has(a),nm(a),by.get(a).n)).join('')}${wik?b('data-igf="wikelo"',IGF.has('wikelo'),'Wikelo',wik):''}</div>${subs}`;}
function gfToggle(a,u){if(a==='all') IGF.clear(); else if(u==null){if(IGF.has(a)) IGF.delete(a); else IGF.set(a,new Set());}
  else{const s=IGF.get(a)||new Set(); if(s.has(u)) s.delete(u); else s.add(u); IGF.set(a,s);}}
// All items, grouped by item or by place; the home base leads where places are ordered.
function itemOverview(){
  const rows=S.items.map((x,i)=>({x,i,ln:locName(x.l)})).filter(r=>iMatch(r.x,r.ln));
  if(!rows.length) return `<p class="lb-iempty">${T('Kein Eintrag passt zu dieser Suche.','No entry matches this search.')}</p>`;
  const byItem=IGRP==='item', gk=r=>byItem?(r.x.k||r.x.n).toLowerCase():r.x.l, groups=new Map(), hf=l=>isHome(l)?0:1;
  for(const r of rows){const k=gk(r); if(!groups.has(k)) groups.set(k,[]); groups.get(k).push(r);}
  const gsum=g=>g.reduce((a,r)=>a+r.x.c,0);
  const order=[...groups.values()].sort((a,b)=>ISORT.k==='c'&&gsum(a)!==gsum(b)?(gsum(a)-gsum(b))*ISORT.d:byItem?dispName(a[0].x).localeCompare(dispName(b[0].x)):hf(a[0].x.l)-hf(b[0].x.l)||a[0].ln.localeCompare(b[0].ln));
  const locBtn=r=>`<button type="button" class="lb-iloc" data-goloc="${esc(r.x.l)}">${isHome(r.x.l)?'🏠 ':r.x.l[0]==='s'?'🚀 ':'📍 '}${esc(r.ln)}</button>`;
  const body=order.map(g=>{const sum=g.reduce((a,r)=>a+r.x.c,0), np=new Set(g.map(r=>r.x.l)).size;
    g.sort(ISORT.k==='n'&&ISORT.d===1&&byItem?(a,b)=>hf(a.x.l)-hf(b.x.l)||a.ln.localeCompare(b.ln)||String(a.x.q||'').localeCompare(String(b.x.q||'')):iCmp(r=>byItem?r.ln:dispName(r.x)));
    const head=byItem?`${nameCell(g[0].x)}<small>${pcs(sum)} · ${nf(np)} ${T(np===1?'Ort':'Orte',np===1?'place':'places')}</small>`
      :`${locBtn(g[0])}<small>${nf(g.length)} ${T(g.length===1?'Eintrag':'Einträge',g.length===1?'entry':'entries')} · ${pcs(sum)}</small>`;
    return `<tr class="grp"><td colspan="5">${head}</td></tr>`+g.map(r=>`<tr><td>${byItem?locBtn(r):nameCell(r.x)}</td><td>${qual(r.x)}</td><td class="num">${nf(r.x.c)}</td><td class="note-col">${esc(r.x.x||'')}</td>${itemAct(r)}</tr>`).join('');}).join('');
  return `<div class="tablewrap"><table class="lb-itab">${itabHead(byItem?T('Ort','Place'):T('Gegenstand','Item'))}<tbody>${body}</tbody></table></div>`;}
// Table of one place: search, group and quality filter applied, sorted by the header choice.
function placeTable(loc){const list=S.items.map((x,i)=>({x,i})).filter(r=>r.x.l===loc&&iMatch(r.x,'')).sort(iCmp(r=>dispName(r.x)));
  if(!list.length) return `<p class="lb-iempty">${T('Kein Eintrag passt zu dieser Suche.','No entry matches this search.')}</p>`;
  return `<div class="tablewrap"><table class="lb-itab">${itabHead(T('Gegenstand','Item'))}<tbody>${list.map(r=>`<tr><td>${nameCell(r.x)}</td><td>${qual(r.x)}</td><td class="num">${nf(r.x.c)}</td><td class="note-col">${esc(r.x.x||'')}</td>${itemAct(r)}</tr>`).join('')}</tbody></table></div>`;}
// Middle column of the items view.
function renderMidItems(){const box=$l('mid'), loc=S.sel, a=document.activeElement; SIT=null;
  const keep=IKEEP&&$l('iform')?{c:[...box.querySelectorAll('[data-cv],[data-cs]')].map(i=>i.value),cd:!!box.querySelector('.lb-craft details[open]'),v:['in','ic','iq','ix'].map(i=>$l(i)?.value),loc,ed:IEDIT}:null, foc=IKEEP&&a&&a.id&&box.contains(a)?a.id:null; IKEEP=true;
  if(loc){const isShip=loc[0]==='s', s=isShip?shipById(loc.slice(2)):null, p=isShip?null:PL[loc.slice(2)];
    if(isShip&&!s||!isShip&&!p){S.sel=null; renderMidItems(); return;}
    const list=S.items.map((x,i)=>({x,i})).filter(r=>r.x.l===loc), sum=list.reduce((n,r)=>n+r.x.c,0), lx=list.map(r=>r.x);
    const meta=isShip?esc(SH[s.t]?.n||'?'):`${esc(p.sys)}${p.body?' · '+esc(p.body):''}`, u=used(loc);
    box.innerHTML=`${iInboxHtml()}<p class="lb-iback"><button type="button" class="lb-link" data-iall>← ${T('Ganzes Inventar','Whole inventory')}</button></p>
      <h2>${isHome(loc)?'🏠 ':isFav(loc)?'★ ':''}${esc(isShip?s.n:p.n)}</h2><div class="lb-meta">${meta}${list.length?` · ${nf(list.length)} ${T(list.length===1?'Eintrag':'Einträge',list.length===1?'entry':'entries')}, ${pcs(sum)}${valTxt(list.map(r=>r.x))}`:''}</div>
      <div class="lb-acts">${homeBtn(loc)}<button type="button" class="btn" data-mode2="cargo">📦 ${u?`${nf(u)} SCU `:''}${T('Fracht an diesem Ort','Cargo at this place')} →</button></div>
      ${itemFormHtml()}
      ${list.length?`${list.length>1||ISQ||IGF.size||IQF?`<div class="lb-itools"><label class="lb-f">${T('In diesem Lager suchen (Name, Qualität, Notiz)','Search this storage (name, quality, note)')}<input type="search" id="lb-isq" autocomplete="off" value="${esc(ISQ)}"></label>${qualFilter(lx)}</div>${groupChips(lx)}`:''}<div id="lb-ibox">${placeTable(loc)}</div>`
        :`<p class="lb-empty">${T('Hier liegt noch kein Gegenstand. Trag oben ein, was du hier abgelegt hast.','No item here yet. Enter above what you stored here.')}</p>`}`;
    const e=IEDIT!=null?S.items[IEDIT]:null; if(e&&$l('il')) $l('il').value=e.l;
    if(keep&&keep.loc===loc&&keep.ed===IEDIT) ['in','ic','iq','ix'].forEach((i,k)=>{if($l(i)&&keep.v[k]!=null) $l(i).value=keep.v[k];});
    // A part typed before the redraw: its fields come from the name, then what was typed in them.
    if(keep&&keep.loc===loc&&keep.ed===IEDIT){const b=$l('iqbox'), n=$l('in').value; if(b.dataset.kind!==qualKind(n)){const q=$l('iq')?.value; b.dataset.kind=qualKind(n); b.innerHTML=qualField(n,q);}
      const cs=[...b.querySelectorAll('[data-cv],[data-cs]')]; if(cs.length&&cs.length===keep.c.length){cs.forEach((i,k)=>{i.value=keep.c[k];}); if(keep.cd) b.querySelector('details').open=true; craftInput(cs.find(i=>i.matches('[data-cv]')&&i.value)||cs[0]);}}
  } else {
    const all=S.items.reduce((n,x)=>n+x.c,0);
    box.innerHTML=`${iInboxHtml()}<div class="lb-empty"><h2>${T('Inventar','Inventory')}</h2><p>${T('Wähle rechts einen Ort oder links ein Schiff, um dort einen Gegenstand einzutragen: Waffen, Rüstung, Essen, Werkzeuge, Schiffskomponenten, Paints, Ressourcen mit Qualität, Medaillen und Scrips.','Pick a place on the right or a ship on the left to add an item there: weapons, armour, food, tools, ship components, paints, resources with a quality, medals and scrip.')}</p></div>
      ${S.items.length?`<div class="lb-itools"><label class="lb-f">${T('Gegenstände suchen (Name, Qualität, Ort)','Search items (name, quality, place)')}<input type="search" id="lb-isq" autocomplete="off" value="${esc(ISQ)}"></label>${qualFilter(S.items)}
        <div class="lb-igrp" role="group" aria-label="${T('Gruppieren nach','Group by')}"><span>${T('Gruppieren nach:','Group by:')}</span>
          <button type="button" class="btn" data-grp="item" aria-pressed="${IGRP==='item'}">${T('Gegenstand','Item')}</button><button type="button" class="btn" data-grp="loc" aria-pressed="${IGRP==='loc'}">${T('Ort','Place')}</button></div>
        <span class="lb-isum">${nf(new Set(S.items.map(x=>x.n.toLowerCase())).size)} ${T(new Set(S.items.map(x=>x.n.toLowerCase())).size===1?'Gegenstand':'Gegenstände',new Set(S.items.map(x=>x.n.toLowerCase())).size===1?'item':'items')} · ${pcs(all)} · ${nf(new Set(S.items.map(x=>x.l)).size)} ${T(new Set(S.items.map(x=>x.l)).size===1?'Ort':'Orte',new Set(S.items.map(x=>x.l)).size===1?'place':'places')}${valTxt(S.items)}</span></div>
        ${groupChips()}
        <div id="lb-ibox">${itemOverview()}</div>`
       :`<p class="lb-iempty">${T('Noch kein Gegenstand eingetragen.','No item entered yet.')}</p>`}`;
  }
  if(foc){const el=document.getElementById(foc); if(el){el.focus({preventScroll:true}); if(foc==='lb-isq'){try{el.setSelectionRange(el.value.length,el.value.length);}catch(e){}}}}
  wAfter();}
function itemEdit(i,split){const e=S.items[i]; if(!e) return; IEDIT=i; ISPLIT=!!split; IKEEP=false; S.sel=e.l; save(); render();
  $l('iform')?.scrollIntoView({behavior:'smooth',block:'nearest'}); (split?view.querySelector('[data-cv]'):$l('in'))?.focus({preventScroll:true});}
// Add or change an entry. An entry with the same item, quality and place is added up instead of listed twice.
function itemSubmit(){const ed=IEDIT!=null&&S.items[IEDIT]?IEDIT:null;
  const n=$l('in').value.trim().replace(/\s+/g,' '), c=parseCount($l('ic').value), q=$l('iq').value.trim(), x=$l('ix').value.trim(), l=ed!=null?$l('il').value:S.sel;
  const bad=[]; if(!n) bad.push(['in',T('Trag ein, um welchen Gegenstand es geht.','Enter which item it is.')]);
  if(!(c>=1)) bad.push(['ic',T('Die Stückzahl muss mindestens 1 sein.','The count must be at least 1.')]);
  if(!l) bad.push(['il',T('Wähl den Ort oder das Schiff, wo der Gegenstand liegt.','Choose the place or ship where the item is.')]);
  // Crafted part: values no quality explains, or (taking a piece off a stack) none or more pieces than there are.
  const cb=$l('iq').dataset.bad, sp=ed!=null&&ISPLIT; if(cb) bad.push(['iq',cb]); else if(sp&&!q) bad.push(['iq',T('Trag mindestens einen Wert ein, der vom normalen abweicht.','Enter at least one value that differs from the normal one.')]);
  if(sp&&c>S.items[ed].c) bad.push(['ic',T(`Im Stapel liegen nur ${S.items[ed].c}.`,`The stack holds only ${S.items[ed].c}.`)]);
  for(const id of ['in','ic','il']) $l(id)?.classList.toggle('bad',bad.some(b=>b[0]===id));
  if(bad.length){$l('ierr').textContent=bad.map(b=>b[1]).join(' '); (bad[0][0]==='iq'?view.querySelector('.lb-craft .bad')||view.querySelector('[data-cv]'):$l(bad[0][0]))?.focus(); return;}
  const ki=kOfForm(n), o=!!$l('io')?.checked&&!!q; snap(); const e={l,n:ki?kName(ki):n,c,...(ki?{k:ki[0]}:{}),...(q?{q}:{}),...(x?{x}:{}),...(o?{o:1}:{})}; IKEEP=false;
  if(sp){const st=S.items[ed]; st.c-=c; if(!st.c) S.items.splice(ed,1); cPut(e,c,l,false); IEDIT=null; ISPLIT=false;
    commit(T(`Gecraftet: ${pcs(c)} ${n} (Q ${q}) · ${locName(l)}`,`Crafted: ${pcs(c)} ${n} (Q ${q}) · ${locName(l)}`)); return;}
  if(ed!=null){const dup=S.items.findIndex((y,i)=>i!==ed&&iKey(y.l,y.n,y.q,y.o)===iKey(l,n,q,o));
    if(dup>=0){S.items[dup].c+=c; if(x) S.items[dup].x=x; S.items.splice(ed,1);} else S.items[ed]=e;
    IEDIT=null; commit(T(`Geändert: ${pcs(c)} ${n}${q?` (${q})`:''} · ${locName(l)}`,`Changed: ${pcs(c)} ${n}${q?` (${q})`:''} · ${locName(l)}`)); return;}
  const old=S.items.find(y=>iKey(y.l,y.n,y.q,y.o)===iKey(l,n,q)); if(old){old.c+=c; if(x) old.x=x;} else S.items.push(e);
  commit(T(`Eingetragen: ${pcs(c)} ${n}${q?` (${q})`:''} · ${locName(l)}`,`Added: ${pcs(c)} ${n}${q?` (${q})`:''} · ${locName(l)}`)); $l('in')?.focus({preventScroll:true});}
function itemDel(i){const e=S.items[i]; if(!e) return; snap(); S.items.splice(i,1); IEDIT=null; IKEEP=false;
  commit(T(`Entfernt: ${pcs(e.c)} ${e.n}${e.q?` (${e.q})`:''} · ${locName(e.l)}`,`Removed: ${pcs(e.c)} ${e.n}${e.q?` (${e.q})`:''} · ${locName(e.l)}`));}
// In the cargo view: the way to the items of the selected place.
function itemsHere(){const box=$l('mid'); if(!box) return; box.querySelector('.lb-ihere')?.remove(); const loc=S.sel; if(!loc) return; const n=itemsAt(loc).length;
  box.insertAdjacentHTML('beforeend',`<p class="lb-ihere"><button type="button" class="btn" data-mode2="items">🎖 ${n?T(`${n} ${n===1?'Gegenstand':'Gegenstände'} hier`,`${n} ${n===1?'item':'items'} here`):T('Gegenstand hier eintragen','Add an item here')} →</button></p>`);}
// Show all items filtered by a text (used by the cockpit's jump from an item's name).
function findItem(q){ISQ=q||''; IGF.clear(); IQF=0; S.sel=null; IEDIT=null; IKEEP=false; if(MODE==='items') render(); else mode('items');}

/* ---------- dialogs ---------- */
let dlgOk=null;
// Open the shared dialog with a title, body, live warnings and buttons; ok(form) returns true to close.
function dialog(title,body,buttons,onInput){const d=$l('dlg'); $l('dt').textContent=title; $l('db').innerHTML=body; $l('dw').innerHTML='';
  $l('dbtn').innerHTML=buttons.map(b=>`<button type="button" class="btn ${b.cls||''}" data-b="${b.id}">${b.label}</button>`).join('');
  // onInput returns warnings (strings, shown with ⚠) and infos ({i: text}, shown with ℹ).
  dlgOk=buttons; const upd=()=>{if(onInput){const w=onInput(); $l('dw').innerHTML=w.map(x=>typeof x==='object'?`<p>ℹ ${esc(x.i)}</p>`:`<p>⚠ ${esc(x)}</p>`).join('');}};
  $l('db').oninput=upd; $l('db').onchange=upd; upd(); d.showModal(); const f=d.querySelector('input,select'); if(f) f.focus();}
function closeDlg(){$l('dlg').close();}
// Delete all cargo (cargo mode) or the whole inventory (inventory mode) after a confirmation.
// Ships, notes, home base, favourites and the log markers stay; undo works while the page is open.
function openWipe(){const it=MODE==='items', list=it?S.items:S.stock, n=list.length; if(!n) return;
  const locs=new Set(list.map(x=>x.l)).size, pl=locs===1;
  const what=it?T(`Das löscht <b>${n===1?'den einzigen Eintrag':`alle ${nf(n)} Einträge`} im Inventar</b> (${pcs(S.items.reduce((a,x)=>a+x.c,0))}) an ${nf(locs)} ${pl?'Ort':'Orten'}.`,`This deletes <b>${n===1?'the only inventory entry':`all ${nf(n)} inventory entries`}</b> (${pcs(S.items.reduce((a,x)=>a+x.c,0))}) at ${nf(locs)} ${pl?'place':'places'}.`)
    :T(`Das löscht <b>${n===1?'den einzigen Frachtposten':`alle ${nf(n)} Frachtposten`}</b> an ${pl?'1 Ort':`${nf(locs)} Orten (Stationen und Schiffe)`}.`,`This deletes <b>${n===1?'the only cargo post':`all ${nf(n)} cargo posts`}</b> at ${pl?'1 place':`${nf(locs)} places (stations and ships)`}.`);
  const keep=it?T('Fracht, Schiffe, Notizen und die Auswahl, was überwacht wird, bleiben. Schon übernommene oder verworfene Log-Ereignisse kommen nicht wieder.','Cargo, ships, notes and the selection of what is watched stay. Log events already taken over or dropped do not come back.')
    :T('Schiffe, Notizen, Homebase, Favoriten und das Inventar bleiben.','Ships, notes, home base, favourites and the inventory stay.');
  const back=T(`Rückgängig geht, solange diese Seite offen bleibt (↶ Rückgängig oder Strg+Z).${FH?` Die verknüpfte Datei „${esc(FH.name)}“ wird mit geleert.`:''} Zur Sicherheit vorher <b>Export JSON</b>.`,`You can undo while this page stays open (↶ Undo or Ctrl+Z).${FH?` The linked file “${esc(FH.name)}” is emptied as well.`:''} To be safe, use <b>Export JSON</b> first.`);
  dialog(it?T('Ganzes Inventar löschen?','Delete the whole inventory?'):T('Alle Fracht löschen?','Delete all cargo?'),`<p class="lb-info">${what}</p><p class="lb-info">${keep}</p><p class="lb-hint">${back}</p>`,
    [{id:'cx',label:T('Abbrechen','Cancel')},{id:'go',label:it?T('Ja, Inventar löschen','Yes, delete inventory'):T('Ja, alle Fracht löschen','Yes, delete all cargo'),cls:'danger'}]);
  const cx=$l('dbtn').querySelector('[data-b="cx"]'); if(cx) cx.focus();
  dlgAct=b=>{closeDlg(); if(b!=='go') return; snap();
    if(it){S.items=[]; IEDIT=null; IKEEP=false; commit(T(`Inventar geleert: ${n} ${n===1?'Eintrag':'Einträge'} an ${locs} ${pl?'Ort':'Orten'} gelöscht`,`Inventory emptied: ${n} ${n===1?'entry':'entries'} at ${locs} ${pl?'place':'places'} deleted`));}
    else{S.stock=[]; commit(T(`Alle Fracht gelöscht: ${n} Posten an ${locs} ${pl?'Ort':'Orten'}`,`All cargo deleted: ${n} ${n===1?'post':'posts'} at ${locs} ${pl?'place':'places'}`));}};}
// Tidy up one ship or place when the log missed a sale or a change of ship: one commodity goes at once
// (undo brings it back), all cargo there only after a confirmation. Ship, place, notes and inventory stay.
const scuOf=list=>list.reduce((a,q)=>a+q.z*q.n,0);
function clearWare(loc,w){const list=S.stock.filter(q=>q.l===loc&&String(q.w)===String(w)), n=list.length; if(!loc||!n) return;
  const scu=scuOf(list), name=WA[w]?.n||'?'; snap(); S.stock=S.stock.filter(q=>!list.includes(q));
  commit(T(`Sorte geleert: ${name}, ${nf(scu)} SCU in ${n} Posten aus ${locName(loc)}`,`Commodity emptied: ${name}, ${nf(scu)} SCU in ${n} ${n===1?'post':'posts'} from ${locName(loc)}`));}
function openClearLoc(){const loc=S.sel, list=loc?S.stock.filter(q=>q.l===loc):[], n=list.length; if(!n) return;
  const isShip=loc[0]==='s', scu=scuOf(list), names=[...new Set(list.map(q=>WA[q.w]?.n||'?'))].sort((a,b)=>a.localeCompare(b)), k=names.length;
  const shown=names.slice(0,8).map(esc).join(', ')+(k>8?T(` und ${k-8} weitere`,` and ${k-8} more`):'');
  const what=T(`Das bucht <b>alle Fracht</b> aus <b>${esc(locName(loc))}</b> aus: ${nf(scu)} SCU in ${nf(n)} Posten, ${k} ${k===1?'Sorte':'Sorten'} (${shown}).`,
    `This books out <b>all cargo</b> from <b>${esc(locName(loc))}</b>: ${nf(scu)} SCU in ${nf(n)} ${n===1?'post':'posts'}, ${k} ${k===1?'commodity':'commodities'} (${shown}).`);
  const keep=isShip?T('Das Schiff, sein Standort, die Notiz und das Inventar bleiben.','The ship, where it is parked, its note and the inventory stay.')
    :T('Der Ort, abgestellte Schiffe, die Notiz und das Inventar bleiben.','The place, ships parked there, its note and the inventory stay.');
  const back=T('Rückgängig geht, solange diese Seite offen bleibt (↶ Rückgängig oder Strg+Z).','You can undo while this page stays open (↶ Undo or Ctrl+Z).');
  dialog(isShip?T('Laderaum leeren?','Empty the hold?'):T('Lager leeren?','Empty the storage?'),`<p class="lb-info">${what}</p><p class="lb-info">${keep}</p><p class="lb-hint">${back}</p>`,
    [{id:'cx',label:T('Abbrechen','Cancel')},{id:'go',label:T('Ja, leeren','Yes, empty it'),cls:'danger'}]);
  const cx=$l('dbtn').querySelector('[data-b="cx"]'); if(cx) cx.focus();
  dlgAct=b=>{closeDlg(); if(b!=='go') return; snap(); S.stock=S.stock.filter(q=>q.l!==loc);
    commit(T(`Geleert: ${locName(loc)} – ${nf(scu)} SCU in ${n} Posten ausgebucht`,`Emptied: ${locName(loc)} – ${nf(scu)} SCU in ${n} ${n===1?'post':'posts'} booked out`));};}
// Targets of a move: my ships, then the home base, the favourites, then all places by system.
function targetOptions(except){const hp=S.home?PL[S.home.slice(2)]:null, fv=favList(), top=new Set([hp,...fv]); const sh=S.ships.map(s=>`<option value="s:${s.id}"${'s:'+s.id===except?' disabled':''}>${esc(s.n)}</option>`).join('');
  let pl='',ls=''; for(const p of M.places){if(top.has(p)) continue; if(p.sys!==ls){pl+=(ls?'</optgroup>':'')+`<optgroup label="${esc(p.sys)}">`; ls=p.sys;} pl+=`<option value="p:${esc(p.id)}"${'p:'+p.id===except?' disabled':''}>${esc(p.n)}${p.body?' · '+esc(p.body):''}</option>`;}
  const ho=hp?`<optgroup label="🏠 ${T('Homebase','Home base')}"><option value="p:${esc(hp.id)}"${'p:'+hp.id===except?' disabled':''}>${esc(hp.n)}${hp.body?' · '+esc(hp.body):''}</option></optgroup>`:'';
  const fo=fv.length?`<optgroup label="★ ${T('Favoriten','Favourites')}">${fv.map(f=>`<option value="p:${esc(f.id)}"${'p:'+f.id===except?' disabled':''}>${esc(f.n)}${f.body?' · '+esc(f.body):''}</option>`).join('')}</optgroup>`:'';
  return (sh?`<optgroup label="${T('Meine Schiffe','My ships')}">${sh}</optgroup>`:'')+ho+fo+pl+(pl?'</optgroup>':'');}
// Move (or book out) part of a post; target preset when dropped onto a ship or place.
function openMove(i,target){const p=S.stock[i]; if(!p) return; const w=WA[p.w];
  if(target&&target===p.l) return;
  const body=`<p class="lb-hint">${esc(w?.n||'?')} · ${p.z} SCU × ${p.n} · ${T('liegt in','at')} ${esc(locName(p.l))}</p>
    <label>${T('Nach','To')}<select id="lb-mto">${targetOptions(p.l)}</select></label>
    <fieldset><label><input type="radio" name="lb-mm" value="c" checked> ${T('Container','Containers')}</label><label><input type="radio" name="lb-mm" value="s"> SCU</label></fieldset>
    <label><span id="lb-mlab">${T('Anzahl Container','Number of containers')} (max. ${p.n})</span><input type="number" id="lb-mn" min="1" max="${p.n}" value="${p.n}" inputmode="numeric"></label>`;
  const amount=()=>{const v=Math.floor(+$l('mn').value||0), mode=document.querySelector('input[name=lb-mm]:checked').value;
    if(mode==='s'){if(v%p.z) return {err:T(`${nf(v)} SCU gehen nicht in ${p.z}-SCU-Container auf; nimm ein Vielfaches von ${p.z}.`,`${nf(v)} SCU do not split into ${p.z} SCU containers; use a multiple of ${p.z}.`)}; return {n:v/p.z};}
    return {n:v};};
  dialog(T('Verschieben','Move'),body,[{id:'mv',label:T('Verschieben','Move'),cls:'pri'},{id:'rp',label:T('Umpacken …','Repack …')},{id:'cx',label:T('Abbrechen','Cancel')},{id:'out',label:T('Ausbuchen','Book out'),cls:'danger'}],()=>{
    const mode=document.querySelector('input[name=lb-mm]:checked').value; $l('mlab').textContent=mode==='s'?`SCU (max. ${nf(p.z*p.n)})`:`${T('Anzahl Container','Number of containers')} (max. ${p.n})`;
    const a=amount(); if(a.err) return [a.err]; if(!(a.n>=1&&a.n<=p.n)) return [T(`Menge zwischen 1 und ${p.n} Containern.`,`Amount between 1 and ${p.n} containers.`)];
    return warnings($l('mto').value,p.w,p.z,a.n*p.z);});
  if(target) $l('mto').value=target;
  $l('mto').dispatchEvent(new Event('change',{bubbles:true}));
  dlgAct=b=>{if(b==='rp'){closeDlg(); openRepack(i); return;} const a=amount(); if(b==='cx'){closeDlg();return;} if(a.err||!(a.n>=1&&a.n<=p.n)){$l('mn').focus();return;}
    if(b==='out'){snap(); take(p,a.n); closeDlg(); commit(T(`Ausgebucht: ${w?.n} ${p.z} SCU × ${a.n} aus ${locName(p.l)}`,`Booked out: ${w?.n} ${p.z} SCU × ${a.n} from ${locName(p.l)}`)); return;}
    const to=$l('mto').value, from=p.l; snap(); take(p,a.n); put(to,p.w,p.z,a.n,p.bp); closeDlg();
    commit(T(`Verschoben: ${w?.n} ${p.z} SCU × ${a.n} von ${locName(from)} nach ${locName(to)}`,`Moved: ${w?.n} ${p.z} SCU × ${a.n} from ${locName(from)} to ${locName(to)}`));};}
// Pack an amount of SCU into containers of size z or smaller: as many z as fit, the rest greedily
// into the next smaller real sizes (1, 2, 4, 8, 16, 24, 32 exist in game; 10 SCU does not).
function pack(scu,z){const out=[]; let r=scu; for(const s of [...M.sizes].sort((a,b)=>b-a).filter(s=>s<=z)){const k=Math.floor(r/s); if(k){out.push([s,k]); r-=k*s;}} return out;}
const packTxt=pk=>pk.map(([s,k])=>`${k} × ${s} SCU`).join(' + ');
// Repack part or all of a post into another container size at the same place.
function openRepack(i){const p=S.stock[i]; if(!p) return; const w=WA[p.w], tot=p.z*p.n, mb=maxBox(p.l);
  const def=Math.min(mb,[...M.sizes].filter(s=>s<=tot).pop()||p.z);
  const body=`<p class="lb-hint">${esc(w?.n||'?')} · ${p.z} SCU × ${p.n} = ${nf(tot)} SCU · ${T('liegt in','at')} ${esc(locName(p.l))}</p>
    <div class="lb-row"><label>${T('SCU umpacken','SCU to repack')} (max. ${nf(tot)})<input type="number" id="lb-rs" min="${p.z}" max="${tot}" step="${p.z}" value="${tot}" inputmode="numeric"></label>
    <label>${T('Neue Containergröße','New container size')}<select id="lb-rz">${M.sizes.map(z=>`<option value="${z}"${z===def?' selected':''}>${z} SCU</option>`).join('')}</select></label></div>`;
  const vals=()=>({s:Math.floor(+$l('rs').value||0), z:+$l('rz').value});
  dialog(T('Umpacken','Repack'),body,[{id:'ok',label:T('Umpacken','Repack'),cls:'pri'},{id:'cx',label:T('Abbrechen','Cancel')}],()=>{const {s,z}=vals(), out=[];
    if(!(s>=p.z&&s<=tot)) return [T(`Menge zwischen ${p.z} und ${nf(tot)} SCU.`,`Amount between ${p.z} and ${nf(tot)} SCU.`)];
    if(s%p.z) return [T(`${nf(s)} SCU gehen nicht in ${p.z}-SCU-Container auf; nimm ein Vielfaches von ${p.z}.`,`${nf(s)} SCU do not split into ${p.z} SCU containers; use a multiple of ${p.z}.`)];
    const pk=pack(s,z); out.push({i:T(`Ergebnis: ${packTxt(pk)}`,`Result: ${packTxt(pk)}`)+(s<tot?T(`, dazu bleiben ${p.z} SCU × ${p.n-s/p.z}`,`, ${p.z} SCU × ${p.n-s/p.z} stay`):'')});
    if(pk.length>1) out.push({i:T(`${nf(s)} SCU passen nicht ganz in ${z}er-Container, der Rest kommt in kleinere.`,`${nf(s)} SCU do not fill ${z} SCU containers exactly; the rest goes into smaller ones.`)});
    if(z>mb) out.push(T(`Der Ort nimmt Container nur bis ${mb} SCU.`,`This location only takes containers up to ${mb} SCU.`));
    return out;});
  dlgAct=b=>{if(b==='cx'){closeDlg();return;} const {s,z}=vals(); if(!(s>=p.z&&s<=tot)||s%p.z){$l('rs').focus();return;}
    const pk=pack(s,z), loc=p.l; snap(); take(p,s/p.z); for(const [sz,k] of pk) put(loc,p.w,sz,k,p.bp); closeDlg();
    commit(T(`Umgepackt: ${w?.n} ${nf(s)} SCU (${p.z} SCU × ${s/p.z}) → ${packTxt(pk)} in ${locName(loc)}`,`Repacked: ${w?.n} ${nf(s)} SCU (${p.z} SCU × ${s/p.z}) → ${packTxt(pk)} at ${locName(loc)}`));};}
// Book new cargo in at the selected place or ship.
function openIn(){const loc=S.sel, mb=maxBox(loc);
  const body=`<p class="lb-hint">${T('Nach','To')} ${esc(locName(loc))}</p>
    <label>${T('Ware','Commodity')}<input id="lb-iw" list="lb-wlist" autocomplete="off" placeholder="${T('z. B. Laranite','e.g. Laranite')}"></label>
    <div class="lb-row"><label>${T('Containergröße','Container size')}<select id="lb-iz">${M.sizes.map(z=>`<option value="${z}"${z===Math.min(32,mb)?' selected':''}>${z} SCU</option>`).join('')}</select></label>
    <label class="lb-cnt">${T('Anzahl','Count')}<input type="number" id="lb-in" min="0" value="0" inputmode="numeric"></label>
    <div class="lb-step" role="group" aria-label="${T('Anzahl erhöhen, mit Alt-Taste verringern','Increase the count, with the Alt key decrease it')}">${[1,5,10,50].map(k=>`<button type="button" class="lb-stepb" data-step="${k}" data-for="in" title="${T(`Anzahl um ${k} erhöhen · mit Alt-Taste um ${k} verringern`,`Increase the count by ${k} · with the Alt key decrease it by ${k}`)}">+${k}</button>`).join('')}</div></div>
    <p class="lb-hint lb-althint">${T('Alt gedrückt halten: Die Knöpfe ziehen ab statt zu addieren.','Hold Alt: the buttons subtract instead of adding.')}</p>
    <label>${T('Einkaufspreis je SCU in aUEC (optional, für die Gewinn-Schätzung)','Buy price per SCU in aUEC (optional, for the profit estimate)')}<input id="lb-ip" inputmode="decimal" autocomplete="off" placeholder="${T('z. B. 6.840','e.g. 6,840')}"></label>`;
  const ware=()=>{const v=($l('iw').value||'').trim().toLowerCase(); return M.wares.find(w=>w.n.toLowerCase()===v)||null;};
  // The count starts at 0, so "at least 1" shows only after a try to book in (or for a negative number).
  let tried=false;
  dialog(T('Fracht einbuchen','Book cargo in'),body,[{id:'ok',label:T('Einbuchen','Book in'),cls:'pri'},{id:'cx',label:T('Abbrechen','Cancel')}],()=>{
    const w=ware(), z=+$l('iz').value, n=Math.floor(+$l('in').value||0); const out=[];
    if(($l('iw').value||'').trim()&&!w) out.push(T('Ware nicht gefunden: bitte aus der Liste wählen.','Commodity not found: please pick from the list.'));
    if(n<1&&(tried||n<0)) out.push(T('Anzahl mindestens 1.','Count at least 1.'));
    if(Number.isNaN(parsePrice($l('ip').value))) out.push(T('Einkaufspreis nicht lesbar: nur eine Zahl, z. B. 6840.','Buy price not readable: a number only, e.g. 6840.'));
    const si=w?sell(w.id):null; if(si&&n>=1) out.push({i:T(`Wert ≈ ${nf(Math.round(si.p*z*n))} aUEC (${nf(si.p)} aUEC/SCU)`,`Value ≈ ${nf(Math.round(si.p*z*n))} aUEC (${nf(si.p)} aUEC/SCU)`)});
    return out.concat(w&&n>=1?warnings(loc,w.id,z,z*n):[]);});
  dlgAct=b=>{if(b==='cx'){closeDlg();return;} const w=ware(), z=+$l('iz').value, n=Math.floor(+$l('in').value||0);
    if(!w){$l('iw').focus();return;} if(n<1){tried=true; $l('in').dispatchEvent(new Event('input',{bubbles:true})); $l('in').focus();return;}
    const bp=parsePrice($l('ip').value); if(Number.isNaN(bp)){$l('ip').focus();return;}
    const at=bp!=null?T(` zu ${nf(bp)} aUEC/SCU`,` at ${nf(bp)} aUEC/SCU`):'';
    snap(); put(loc,w.id,z,n,bp??undefined); closeDlg(); commit(T(`Eingebucht: ${w.n} ${z} SCU × ${n} in ${locName(loc)}${at}`,`Booked in: ${w.n} ${z} SCU × ${n} at ${locName(loc)}${at}`));};}
// Add or edit an own ship (type from the data, own name, overload switch).
function openShip(edit){const s=edit?shipById(S.sel.slice(2)):null;
  const body=`<label>${T('Schiffstyp','Ship type')}<input id="lb-st" list="lb-slist" autocomplete="off" value="${esc(s?SH[s.t]?.n:'')}" placeholder="${T('z. B. Crusader C2','e.g. Crusader C2')}"></label>
    <label>${T('Eigener Name (optional)','Own name (optional)')}<input id="lb-sn" value="${esc(s?s.n:'')}" placeholder="${T('z. B. Lastesel','e.g. Workhorse')}"></label>
    <label class="lb-chk" style="flex-direction:row"><input type="checkbox" id="lb-so"${s?.ov?' checked':''}> ${T('Überladen erlauben (Fracht außerhalb des Frachtgitters)','Allow overload (cargo outside the cargo grid)')}</label>
    <label>${T('Überladen bis (% über Laderaum)','Overload up to (% above cargo space)')}<input type="number" id="lb-sp" min="1" max="100" value="${s?.op||33}" inputmode="numeric"></label>`;
  const type=()=>{const v=($l('st').value||'').trim().toLowerCase(); return M.ships.find(x=>x.n.toLowerCase()===v)||M.ships.find(x=>x.n.toLowerCase().includes(v)&&v.length>2)||null;};
  const btns=[{id:'ok',label:edit?T('Speichern','Save'):T('Hinzufügen','Add'),cls:'pri'},{id:'cx',label:T('Abbrechen','Cancel')}];
  if(edit) btns.push({id:'del',label:T('Schiff entfernen','Remove ship'),cls:'danger'});
  dialog(edit?T('Schiff bearbeiten','Edit ship'):T('Schiff hinzufügen','Add ship'),body,btns,()=>{const t=type(); const out=[];
    if(($l('st').value||'').trim()&&!t) out.push(T('Schiffstyp nicht gefunden: bitte aus der Liste wählen (nur Schiffe mit Laderaum).','Ship type not found: please pick from the list (ships with cargo space only).'));
    else if(t) out.push(T(`Laderaum ${nf(t.scu)} SCU, Container bis ${t.cs||'?'} SCU.`,`Cargo ${nf(t.scu)} SCU, containers up to ${t.cs||'?'} SCU.`));
    if(edit&&s){const u=used('s:'+s.id); if(u) out.push(T(`Entfernen bucht ${nf(u)} SCU an Bord mit aus.`,`Removing also books out ${nf(u)} SCU on board.`));}
    return out;});
  dlgAct=b=>{if(b==='cx'){closeDlg();return;} const t=type();
    if(b==='del'){snap(true); const loc='s:'+s.id; S.stock=S.stock.filter(q=>q.l!==loc); S.ships=S.ships.filter(x=>x!==s); S.notes={...S.notes}; delete S.notes[loc]; S.sel=null;
      if(window.SCFleet) SCFleet.remove(s.id); closeDlg(); commit(T(`Schiff entfernt: ${s.n}`,`Ship removed: ${s.n}`)); return;}
    if(!t){$l('st').focus();return;}
    const name=($l('sn').value||'').trim()||t.n, ov=$l('so').checked, op=Math.max(1,Math.min(100,Math.round(+$l('sp').value||33)));
    snap(); if(edit){Object.assign(s,{t:t.id,n:name,ov,op}); closeDlg(); commit(T(`Schiff geändert: ${name}`,`Ship changed: ${name}`)); return;}
    const id=Date.now().toString(36); S.ships.push({id,t:t.id,n:name,ov,op}); S.sel='s:'+id; closeDlg(); commit(T(`Schiff hinzugefügt: ${name} (${t.n})`,`Ship added: ${name} (${t.n})`));};}
let dlgAct=null;

/* ---------- export / import ---------- */
function download(name,blob){const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=name; document.body.appendChild(a); a.click(); setTimeout(()=>{URL.revokeObjectURL(a.href); a.remove();},500);}
const stamp=()=>new Date().toISOString().slice(0,10);
function exportJson(){download(`SC_Fracht_Logbuch_${stamp()}.json`,new Blob([JSON.stringify({app:'sc-fracht-logbuch',v:1,exported:new Date().toISOString(),ships:S.ships,stock:S.stock,log:S.log,notes:S.notes,items:S.items,home:S.home,fav:S.fav,at:S.at,lp:S.lp},null,1)],{type:'application/json'})); toast(T('JSON gespeichert.','JSON saved.'));}
// Ships and cargo for the phone (no journal, it is not needed there).
function handyData(){return {t:new Date().toISOString(),ships:S.ships,stock:S.stock,notes:S.notes,items:S.items,home:S.home,fav:S.fav,at:S.at,lp:S.lp};}
// From the sessions tab: places named in the Game.log. New ones go into the ledger with a journal line and a note
// (quiet: no note, when the cockpit's sessions area has shown it already and hands the places over by 'sc-lp').
function learnPlaces(list,quiet){const add=addLp(list); if(!add.length) return [];
  const txt=add.map(p=>`${p.n}${p.body?` (${p.body})`:''}`).join(', ');
  log(T(`${add.length===1?'Neuer Ort':'Neue Orte'} aus dem Game.log: ${txt}`,`${add.length===1?'New place':'New places'} from the Game.log: ${txt}`)); save();
  // Quiet = handed over while the cockpit shows another area: its cargo view is not mounted, it renders when shown.
  if(quiet) return add; render();
  toast(T(`${add.length===1?'Neuer Ort':`${add.length} neue Orte`} aus dem Game.log: ${txt}`,`${add.length===1?'New place':`${add.length} new places`} from the Game.log: ${txt}`));
  return add;}
window.addEventListener('sc-lp',e=>{if(Array.isArray(e.detail)) learnPlaces(e.detail,true);});
// Take over a ledger sent from the PC; asks before replacing a non-empty ledger.
function fromHandy(d){if(!d||!Array.isArray(d.ships)||!Array.isArray(d.stock)) throw new Error('format');
  const when=new Date(d.t||Date.now()).toLocaleString(L()==='en'?'en-GB':'de-DE',{dateStyle:'short',timeStyle:'short'});
  if((S.ships.length||S.stock.length)&&!confirm(T(`Logbuch vom PC (Stand ${when}) übernehmen? Es ersetzt den Stand auf diesem Gerät (${S.ships.length} Schiffe, ${S.stock.length} Posten). Rückgängig ist möglich.`,`Take over the ledger from the PC (as of ${when})? It replaces the state on this device (${S.ships.length} ships, ${S.stock.length} posts). Undo is possible.`))) return;
  snap(true); if(Array.isArray(d.lp)) addLp(d.lp); S.ships=d.ships; S.stock=d.stock.filter(p=>p&&p.l&&p.n>0); if(d.notes) S.notes=cleanNotes(d.notes); if(Array.isArray(d.items)) S.items=cleanItems(d.items); if('home' in d) S.home=cleanHome(d.home); if('fav' in d) S.fav=cleanFav(d.fav); if('at' in d) S.at=cleanAt(d.at); S.sel=null;
  commit(T(`Vom PC übernommen (Stand ${when}): ${S.ships.length} Schiffe, ${S.stock.length} Posten`,`Taken over from the PC (as of ${when}): ${S.ships.length} ships, ${S.stock.length} posts`));}
function importJson(file){const r=new FileReader(); r.onload=()=>{try{const o=JSON.parse(r.result);
    if(o.app!=='sc-fracht-logbuch'||o.v!==1||!Array.isArray(o.ships)||!Array.isArray(o.stock)) throw new Error('format');
    if(!confirm(T(`Logbuch aus „${file.name}“ einlesen? Es ersetzt den Stand in diesem Browser (${S.ships.length} Schiffe, ${S.stock.length} Posten). Rückgängig ist möglich.`,`Import the ledger from “${file.name}”? It replaces the state in this browser (${S.ships.length} ships, ${S.stock.length} posts). Undo is possible.`))) return;
    snap(true); if(Array.isArray(o.lp)) addLp(o.lp); S.ships=o.ships; S.stock=o.stock.filter(p=>p&&p.l&&p.n>0); S.log=Array.isArray(o.log)?o.log:[]; if(o.notes) S.notes=cleanNotes(o.notes); if(Array.isArray(o.items)) S.items=cleanItems(o.items); if('home' in o) S.home=cleanHome(o.home); if('fav' in o) S.fav=cleanFav(o.fav); if('at' in o) S.at=cleanAt(o.at); S.sel=null;
    try{localStorage.setItem(IMPKEY,JSON.stringify({n:file.name,t:new Date().toISOString(),s:S.ships.length,p:S.stock.length}));}catch(e){}
    commit(T(`Eingelesen: ${file.name} (${S.ships.length} Schiffe, ${S.stock.length} Posten)`,`Imported: ${file.name} (${S.ships.length} ships, ${S.stock.length} posts)`));}
  catch(e){toast(T(`„${file.name}“ nicht lesbar: keine Logbuch-JSON dieses Tools.`,`“${file.name}” not readable: not a ledger JSON of this tool.`));}}; r.readAsText(file);}
// Minimal XLSX writer: OOXML parts in an uncompressed ZIP (no external library, works offline).
const CRC=(()=>{const t=new Uint32Array(256); for(let n=0;n<256;n++){let c=n; for(let k=0;k<8;k++) c=c&1?0xEDB88320^(c>>>1):c>>>1; t[n]=c>>>0;} return t;})();
function crc32(b){let c=0xFFFFFFFF; for(let i=0;i<b.length;i++) c=CRC[(c^b[i])&255]^(c>>>8); return (c^0xFFFFFFFF)>>>0;}
function zip(files){const enc=new TextEncoder(), parts=[], cen=[]; let off=0;
  for(const f of files){const name=enc.encode(f.name), data=enc.encode(f.data), crc=crc32(data);
    const h=new DataView(new ArrayBuffer(30)); h.setUint32(0,0x04034b50,true); h.setUint16(4,20,true); h.setUint16(6,0x0800,true); h.setUint16(8,0,true);
    h.setUint16(10,0,true); h.setUint16(12,0x5A21,true); h.setUint32(14,crc,true); h.setUint32(18,data.length,true); h.setUint32(22,data.length,true); h.setUint16(26,name.length,true);
    parts.push(new Uint8Array(h.buffer),name,data);
    const c=new DataView(new ArrayBuffer(46)); c.setUint32(0,0x02014b50,true); c.setUint16(4,20,true); c.setUint16(6,20,true); c.setUint16(8,0x0800,true); c.setUint16(10,0,true);
    c.setUint16(12,0,true); c.setUint16(14,0x5A21,true); c.setUint32(16,crc,true); c.setUint32(20,data.length,true); c.setUint32(24,data.length,true); c.setUint16(28,name.length,true); c.setUint32(42,off,true);
    cen.push(new Uint8Array(c.buffer),name); off+=30+name.length+data.length;}
  const csize=cen.reduce((a,b)=>a+b.length,0), e=new DataView(new ArrayBuffer(22));
  e.setUint32(0,0x06054b50,true); e.setUint16(8,files.length,true); e.setUint16(10,files.length,true); e.setUint32(12,csize,true); e.setUint32(16,off,true);
  return new Blob([...parts,...cen,new Uint8Array(e.buffer)],{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'});}
function xmlEsc(s){return String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g,'');}
function sheetXml(rows){return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+
  rows.map((r,i)=>`<row r="${i+1}">`+r.map(v=>typeof v==='number'?`<c t="n"${i===0?' s="1"':''}><v>${v}</v></c>`:`<c t="inlineStr"${i===0?' s="1"':''}><is><t xml:space="preserve">${xmlEsc(v)}</t></is></c>`).join('')+'</row>').join('')+'</sheetData></worksheet>';}
function xlsx(sheets){const ns='http://schemas.openxmlformats.org/', files=[
  {name:'[Content_Types].xml',data:`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="${ns}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>${sheets.map((s,i)=>`<Override PartName="/xl/worksheets/sheet${i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`).join('')}</Types>`},
  {name:'_rels/.rels',data:`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="${ns}package/2006/relationships"><Relationship Id="rId1" Type="${ns}officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>`},
  {name:'xl/workbook.xml',data:`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="${ns}spreadsheetml/2006/main" xmlns:r="${ns}officeDocument/2006/relationships"><sheets>${sheets.map((s,i)=>`<sheet name="${xmlEsc(s.name)}" sheetId="${i+1}" r:id="rId${i+1}"/>`).join('')}</sheets></workbook>`},
  {name:'xl/_rels/workbook.xml.rels',data:`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="${ns}package/2006/relationships">${sheets.map((s,i)=>`<Relationship Id="rId${i+1}" Type="${ns}officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i+1}.xml"/>`).join('')}<Relationship Id="rId${sheets.length+1}" Type="${ns}officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`},
  {name:'xl/styles.xml',data:`<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="${ns}spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf xfId="0"/><xf fontId="1" applyFont="1" xfId="0"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>`},
  ...sheets.map((s,i)=>({name:`xl/worksheets/sheet${i+1}.xml`,data:sheetXml(s.rows)}))];
  return zip(files);}
// The four sheets: stock, ships, notes, journal.
function ledgerSheets(){const locInfo=l=>{if(l[0]==='s'){const s=shipById(l.slice(2)); return [T('Schiff','Ship'),s?.n||'?','',''];} const p=PL[l.slice(2)]; return [T('Ort','Place'),p?.n||l.slice(2),p?.sys||'',p?.body||''];};
  const stock=[[T('Art','Kind'),T('Ort/Schiff','Place/ship'),'System',T('Planet/Mond','Planet/moon'),T('Ware','Commodity'),T('Containergröße (SCU)','Container size (SCU)'),T('Anzahl','Count'),'SCU',
      T('Einkaufspreis je SCU','Buy price per SCU'),T('Verkaufspreis je SCU','Sell price per SCU'),T('Bester Verkaufsort','Best sell place'),T('Wert (aUEC)','Value (aUEC)'),T('Gewinn (aUEC)','Profit (aUEC)')]]
    .concat(S.stock.map(p=>{const si=sell(p.w), scu=p.z*p.n;
      return [...locInfo(p.l),WA[p.w]?.n||'?',p.z,p.n,scu,p.bp??'',si?si.p:'',si?(si.src==='sh'?si.at:T('UEX-Durchschnitt','UEX average')):'',si?Math.round(si.p*scu):'',si&&p.bp!=null?Math.round((si.p-p.bp)*scu):''];}));
  const ships=[[T('Name','Name'),T('Typ','Type'),T('Laderaum (SCU)','Cargo (SCU)'),T('Überladen bis (SCU)','Overload up to (SCU)'),T('belegt (SCU)','used (SCU)')]]
    .concat(S.ships.map(s=>{const c=cap(s); return [s.n,SH[s.t]?.n||'?',c.base,c.max,used('s:'+s.id)];}));
  const journal=[[T('Zeit','Time'),T('Buchung','Entry')]].concat(S.log.map(e=>[new Date(e.t).toLocaleString(L()==='en'?'en-GB':'de-DE'),e.x]));
  const notes=[[T('Art','Kind'),T('Ort/Schiff','Place/ship'),'System',T('Planet/Mond','Planet/moon'),T('Notiz','Note')]]
    .concat(Object.keys(S.notes).sort().map(k=>[...(k===NOTE_ALL?[T('Allgemein','General'),'','','']:locInfo(k)),S.notes[k]]));
  const things=[[T('Art','Kind'),T('Ort/Schiff','Place/ship'),'System',T('Planet/Mond','Planet/moon'),T('Gegenstand','Item'),T('Qualität','Quality'),T('Stück','Count'),T('Notiz','Note')]]
    .concat(S.items.map(x=>[...locInfo(x.l),x.n,(x.q||'')+(x.o?' ('+T('eingebaut oder dabei','fitted or carried')+')':''),x.c,x.x||'']));
  return [{name:T('Bestand','Stock'),rows:stock},{name:T('Gegenstände','Items'),rows:things},{name:T('Schiffe','Ships'),rows:ships},{name:T('Notizen','Notes'),rows:notes},{name:'Journal',rows:journal}];}
function exportXlsx(){download(`SC_Fracht_Logbuch_${stamp()}.xlsx`,xlsx(ledgerSheets())); toast(T('XLSX gespeichert.','XLSX saved.'));}

/* ---------- trades from the game log (sessions tab) ---------- */
// The sessions tab leaves recognised buys and sells at commodity terminals under TKEY (name and place already
// resolved there). Convention: bought goods land in the station's inventory, sold goods come from there.
// Trades straight at the ship (autoLoading), unclear commodity, place or containers always wait for the player.
const TKEY='scha_logtrades_v1', ED={};
function logTrades(){try{const o=JSON.parse(localStorage.getItem(TKEY)||'null'); return o&&Array.isArray(o.tr)?o:null;}catch(e){return null;}}
function pending(){const o=logTrades(); if(!o||!S.lg.on) return []; return o.tr.filter(x=>x&&x.k&&x.scu>0&&x.t>=S.lg.on&&!S.lg.done[x.k]);}
const normW=s=>String(s||'').toLowerCase().replace(/[^a-z0-9]/g,'');
let WNORM=null;
function wareOf(name){if(!name) return null; if(!WNORM){WNORM={}; for(const w of M.wares){const k=normW(w.n); if(!(k in WNORM)) WNORM[k]=w.id;}}
  const id=WNORM[normW(name)]; return id==null?null:id;}
const boxSum=b=>b.reduce((a,[z,n])=>a+z*n,0);
const fmtBox=b=>b.map(([z,n])=>`${n} × ${z} SCU`).join(' + ');
// Containers as players type them: "3 × 8", "3x8, 1x4", "3*8" = count × size; sizes must be real ones.
// Commodity ids of the game (resourceGUID in the log) learned from confirmed takeovers: guid -> {n, s, t}.
// The sessions tab reads the same map, so balance labels name the commodity too.
const GKEY='scha_guidmap_v1';
function gmap(){try{return JSON.parse(localStorage.getItem(GKEY)||'{}')||{};}catch(e){return {};}}
function gLearn(g,n,s){if(!g||!n) return; const m=gmap(); if(m[g]&&m[g].n===n) return; m[g]={n,s,t:new Date().toISOString()}; try{localStorage.setItem(GKEY,JSON.stringify(m));}catch(e){}}
const gOf=x=>x.g||String(x.k||'').split('|')[2]||'';
// Price guess: the one commodity the price data lists at this place for this price per SCU. First the exact
// price (±1 aUEC); only if none matches, ±0.5 % (prices drift). Two or more commodities in range: no guess.
function priceGuess(x){const px=M.px; if(!px||!x.pl||!x.scu) return null; const rows=(px.p||{})[x.pl]; if(!rows) return null;
  const u=x.v/x.scu, kind=x.buy?0:1, cand=new Set((x.cand||[]).map(wareOf).filter(v=>v!=null));
  for(const tol of [1,Math.max(1,u*0.005)]){const hits=new Map();
    for(const [ni,k,p,d] of rows){if(k!==kind||Math.abs(p-u)>tol) continue; const w=wareOf(px.n[ni]); if(w==null||(cand.size&&!cand.has(w))) continue; hits.set(w,d);}
    if(hits.size===1) return {w:[...hits.keys()][0],d:[...hits.values()][0]}; if(hits.size>1) return null;}
  return null;}
function parseBoxes(s){const out=[], re=/(\d+)\s*[x×*]\s*(\d+)/gi; let m;
  while((m=re.exec(String(s||'')))){const n=+m[1], z=+m[2]; if(!n||!M.sizes.includes(z)) return null; out.push([z,n]);}
  return out.length?out:null;}
// What a trade still needs: commodity, place (or target for autoLoading), containers of a buy.
function lgState(x){const e=ED[x.k]||{}, need=[];
  let w=e.w!=null?e.w:wareOf(x.name);
  if(w==null&&!x.name){const ids=[...new Set((x.cand||[]).map(wareOf).filter(v=>v!=null))]; if(ids.length===1) w=ids[0];}
  let src='', guess=null;
  if(w==null){const l=gmap()[gOf(x)]; if(l){w=wareOf(l.n); if(w!=null) src='learned';}}
  if(w==null){guess=priceGuess(x); if(guess){w=guess.w; src='price';}}
  if(w==null) need.push('w');
  const place=x.pl&&PL[x.pl]?'p:'+x.pl:null, loc=e.loc||(x.auto?null:place);
  if(!loc) need.push(x.auto?'to':'loc');
  let box=null, est=false;
  // Containers of a buy: the player's entry, else the log's. Neither (or not adding up): with "ask for container
  // sizes" off (default) the amount goes into the largest containers the place takes (est = estimated), so the
  // buy needs no answer; the total SCU is what counts (Robert, 02.12.2026).
  if(x.buy){box=e.box!=null&&e.box!==''?parseBoxes(e.box):(Array.isArray(x.box)&&x.box.length?x.box:null);
    if(!box||boxSum(box)!==x.scu){box=null;
      if(S.lg.sz||(e.box!=null&&e.box!=='')) need.push('box'); else {box=pack(x.scu,maxBox(loc)); est=true; if(boxSum(box)!==x.scu){box=null; need.push('box');}}}}
  return {w,loc,place,box,est,need,guess,src};}
// Book one trade; returns a hint when a sale finds less in the ledger than was sold (L5: never below zero).
function lgApply(x,st){const w=WA[st.w], at=locName(st.loc);
  // Learn the commodity of this game id once a takeover confirms it (not for names the log already gave).
  if(w&&!x.name&&st.src!=='learned') gLearn(gOf(x),w.n,st.guess?'preis':'wahl');
  if(x.buy){const bp=Math.round(x.v/x.scu); for(const [z,n] of st.box) put(st.loc,st.w,z,n,bp);
    const bx=fmtBox(st.box)+(st.est?T(', Kisten geschätzt',', containers estimated'):'');
    log(T(`Aus dem Log: Kauf ${w?.n} ${nf(x.scu)} SCU (${bx}) → ${at} zu ${nf(bp)} aUEC/SCU`,`From the log: bought ${w?.n} ${nf(x.scu)} SCU (${bx}) → ${at} at ${nf(bp)} aUEC/SCU`));
    S.lg.done[x.k]='u'; return '';}
  let rest=x.scu; const here=()=>S.stock.filter(p=>p.l===st.loc&&p.w===st.w);
  // Largest containers first: the box list of a sell line is not what was sold, so the ledger picks.
  for(const p of here().sort((a,b)=>b.z-a.z)){const c=Math.min(p.n,Math.floor(rest/p.z)); if(c<1) continue; take(p,c); rest-=c*p.z;}
  // Sizes not asked for (default): the containers are only an estimate, so a rest smaller than every container
  // left there opens the smallest of them; what it does not sell stays there in smaller containers.
  if(rest>0&&!S.lg.sz){const p=here().filter(q=>q.z>rest).sort((a,b)=>a.z-b.z)[0];
    if(p){const left=p.z-rest, bp=p.bp, z=p.z; take(p,1); rest=0; for(const [sz,k] of pack(left,z)) put(st.loc,st.w,sz,k,bp);}}
  const hint=rest<=0?'':rest===x.scu?T(' · laut Logbuch lag davon dort nichts, vielleicht war es auf einem Schiff',' · the ledger had none of it there, it may have been on a ship')
    :T(` · laut Logbuch nur ${nf(x.scu-rest)} von ${nf(x.scu)} SCU dort, Rest vielleicht auf einem Schiff`,` · the ledger had only ${nf(x.scu-rest)} of ${nf(x.scu)} SCU there, the rest may be on a ship`);
  log(T(`Aus dem Log: Verkauf ${w?.n} ${nf(x.scu)} SCU ← ${at} für ${nf(x.v)} aUEC${hint}`,`From the log: sold ${w?.n} ${nf(x.scu)} SCU ← ${at} for ${nf(x.v)} aUEC${hint}`));
  S.lg.done[x.k]='u'; return hint;}
// A commodity guessed from the price is taken only row by row (one), never by "all" or the automatic mode.
function lgTake(list,auto,one){const go=list.map(x=>[x,lgState(x)]).filter(([,st])=>!st.need.length&&(one||!st.guess)); if(!go.length) return false;
  snap(); const hints=go.map(([x,st])=>lgApply(x,st)).filter(Boolean); for(const [x] of go) delete ED[x.k];
  save(); render();
  const n=go.length, head=auto?T(`Automatisch aus dem Log übernommen: ${n} ${n===1?'Buchung':'Buchungen'}`,`Taken over from the log automatically: ${n} ${n===1?'entry':'entries'}`)
    :T(`Aus dem Log übernommen: ${n} ${n===1?'Buchung':'Buchungen'}`,`Taken over from the log: ${n} ${n===1?'entry':'entries'}`);
  toastUndo(head+(hints.length?T(' · Hinweis im Journal',' · note in the journal'):'')); return true;}
// Automatic mode: take every trade that needs nothing from the player. Called when trades arrive, not on redraw.
function lgAuto(){if(!S.lg.on||!S.lg.auto) return false; return lgTake(pending(),true);}
const hm=iso=>{const d=new Date(iso); return isNaN(d)?'':d.toLocaleString(L()==='en'?'en-GB':'de-DE',{dateStyle:'short',timeStyle:'short'});};
function lgTime(iso){const d=new Date(iso), today=d.toDateString()===new Date().toDateString(), loc=L()==='en'?'en-GB':'de-DE';
  return (today?'':d.toLocaleDateString(loc,{day:'2-digit',month:'2-digit'})+' ')+d.toLocaleTimeString(loc,{hour:'2-digit',minute:'2-digit'});}
function wareOpts(x,sel){const ids=[...new Set((x.cand||[]).map(wareOf).filter(v=>v!=null))], o=w=>`<option value="${w.id}"${w.id===sel?' selected':''}>${esc(w.n)}</option>`;
  const top=ids.map(id=>WA[id]).filter(Boolean);
  return (top.length?`<optgroup label="${T('Am Terminal angeboten','Offered at the terminal')}">${top.map(o).join('')}</optgroup>`:'')+
    `<optgroup label="${T('Alle Waren','All commodities')}">${[...M.wares].sort((a,b)=>a.n.localeCompare(b.n)).map(o).join('')}</optgroup>`;}
function lgRow(x,st){const e=ED[x.k]||{}, w=st.w!=null?WA[st.w]:null, k=esc(x.k);
  const what=`${x.buy?'🛒 '+T('Kauf','Buy'):'📦 '+T('Verkauf','Sale')} ${nf(x.scu)} SCU ${w?esc(w.n):esc(x.name||T('Ware','commodity'))}`;
  const where=st.loc?(x.buy?' → ':' ← ')+esc(locName(st.loc)):st.place?' · '+esc(locName(st.place)):'';
  const detail=[x.buy&&st.box?(st.est?`≈ ${fmtBox(st.box)} (${T('Kisten geschätzt','containers estimated')})`:fmtBox(st.box)):'',x.buy?`${nf(Math.round(x.v/x.scu))} aUEC/SCU`:`${nf(x.v)} aUEC`,x.auto?T('direkt am Schiff gehandelt','traded straight at the ship'):''].filter(Boolean).join(' · ');
  let inputs='';
  if(st.need.includes('w')||e.w!=null||st.src) inputs+=`<label>${T('Ware','Commodity')}<select data-lgw="${k}"><option value="">${T('bitte wählen','please choose')}</option>${wareOpts(x,st.w)}</select></label>`;
  if(x.auto){const sh=S.ships.map(s=>`<option value="s:${s.id}"${'s:'+s.id===e.loc?' selected':''}>${esc(s.n)}</option>`).join('');
    inputs+=`<label>${x.buy?T('Geladen auf','Loaded onto'):T('Verkauft aus','Sold from')}<select data-lgl="${k}"><option value="">${T('bitte wählen','please choose')}</option>${sh?`<optgroup label="${T('Meine Schiffe','My ships')}">${sh}</optgroup>`:''}${st.place?`<optgroup label="${T('Handelsort','Trading place')}"><option value="${esc(st.place)}"${st.place===e.loc?' selected':''}>${esc(locName(st.place))}</option></optgroup>`:''}${placeOptions(e.loc)}</select></label>`;}
  else if(st.need.includes('loc')||e.loc) inputs+=`<label>${T('Ort','Place')}<select data-lgl="${k}"><option value="">${T('bitte wählen','please choose')}</option>${placeOptions(e.loc||st.loc)}</select></label>`;
  if(st.need.includes('box')||e.box!=null) inputs+=`<label>${T(`Kisten (Anzahl × Größe), zusammen ${nf(x.scu)} SCU`,`Containers (count × size), ${nf(x.scu)} SCU in all`)}<input data-lgb="${k}" value="${esc(e.box??'')}" placeholder="${T('z. B. 3 × 8, 1 × 4','e.g. 3 × 8, 1 × 4')}" autocomplete="off"></label>`;
  const NT={w:T('die Ware','the commodity'),to:T('Schiff oder Station (direkt am Schiff gehandelt)','ship or station (traded straight at the ship)'),loc:T('den Ort','the place'),
    box:e.box?T(`Kisten, die zusammen ${nf(x.scu)} SCU ergeben`,`containers adding up to ${nf(x.scu)} SCU`):T('die Kisten','the containers')};
  return `<li class="lb-tr"><div class="lb-trx"><small>${lgTime(x.t)}</small> <b>${what}</b>${where}<br><small>${detail}</small></div>${inputs}
    <button type="button" class="btn" data-lgt="${k}"${st.need.length?' disabled':''}>${T('Übernehmen','Take over')}</button><button type="button" class="lb-quiet" data-lgx="${k}">${T('Verwerfen','Drop')}</button>
    ${st.guess&&e.w==null?`<div class="lb-guess">💡 ${T(`Ware nach dem Preis erkannt: ${esc(WA[st.w]?.n||'')} (Preisdaten vom ${esc(dateTxt(st.guess.d))}). Bitte prüfen und einzeln übernehmen.`,`Commodity recognised from the price: ${esc(WA[st.w]?.n||'')} (price data of ${esc(dateTxt(st.guess.d))}). Please check and take it over on its own.`)}</div>`
      :st.src==='learned'&&e.w==null?`<div class="lb-guess">✓ ${T('Ware von einer früheren Übernahme gemerkt.','Commodity remembered from an earlier takeover.')}</div>`:''}
    ${st.need.length?`<div class="lb-need">⚠ ${T('Bitte wählen','Please choose')}: ${st.need.map(n=>NT[n]).join(', ')}</div>`:''}</li>`;}
function renderInbox(){const box=$l('inbox'); if(!box) return; if(MODE==='items'){box.hidden=true; return;} const o=logTrades();  // the inventory has its own box
  if(!S.lg.on){box.hidden=!(o&&o.tr.length); box.className='lb-inbox quiet';
    box.innerHTML=`<div class="lb-ibh"><span>📒 ${T('Der Reiter „Sitzungen“ erkennt deine Käufe und Verkäufe am Warenterminal im Game.log. Das Logbuch kann sie dir zum Übernehmen anbieten, gezählt ab dem Einschalten. Umladen zwischen Station und Schiff bleibt bei dir.','The “Sessions” tab recognises your buys and sales at commodity terminals in Game.log. The ledger can offer them for taking over, counted from when you turn this on. Moving cargo between station and ship stays with you.')} <a href="${T('https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html','https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html?lang=en')}" target="_blank" rel="noopener">${T('So geht’s ↗','How it works ↗')}</a></span><button type="button" class="btn" data-lg="on">${T('Abgleich einschalten','Turn on')}</button></div>`; return;}
  box.hidden=false; const list=pending();
  const auto=`<label class="lb-auto"><input type="checkbox" data-lga${S.lg.auto?' checked':''}> ${T('automatisch übernehmen','take over automatically')}</label>`+
    `<label class="lb-auto" title="${T('Aus: Nennt das Log die Kisten eines Kaufs nicht, schätzt das Logbuch sie aus der Menge (größte Kisten, die der Ort nimmt). An: Es fragt nach.','Off: if the log does not name the containers of a buy, the ledger estimates them from the amount (largest containers the place takes). On: it asks.')}"><input type="checkbox" data-lgsz${S.lg.sz?' checked':''}> ${T('Kistengrößen abfragen','ask for container sizes')}</label>`;
  const off=`<button type="button" class="lb-quiet" data-lg="off">${T('Abgleich ausschalten','Turn off')}</button>`;
  if(!list.length){box.className='lb-inbox quiet';
    box.innerHTML=`<div class="lb-ibh"><span>📒 ${T(`Abgleich mit dem Game.log an seit ${hm(S.lg.on)}. Nichts Neues${o?` (zuletzt gelesen ${hm(o.at)})`:''}. Neue Käufe und Verkäufe erscheinen hier, sobald du im Reiter „Sitzungen“ den Log-Ordner neu einliest.`,`Log matching on since ${hm(S.lg.on)}. Nothing new${o?` (last read ${hm(o.at)})`:''}. New buys and sales appear here once you read the log folder again in the “Sessions” tab.`)}</span>${auto}${off}${gCopyBtn()}</div>`; return;}
  const st=list.map(lgState), ready=st.filter(s=>!s.need.length&&!s.guess).length; box.className='lb-inbox';
  box.innerHTML=`<div class="lb-ibh"><h3>📒 ${T('Aus dem Log erkannt','Recognised in the log')} (${list.length})</h3>${auto}<button type="button" class="btn pri" data-lg="all"${ready?'':' disabled'}>${T(`Alle übernehmen (${ready})`,`Take over all (${ready})`)}</button></div>
    <ol>${list.map((x,i)=>lgRow(x,st[i])).join('')}</ol><div class="lb-ibf">${off}<button type="button" class="lb-quiet" data-lg="drop">${T('alle verwerfen','drop all')}</button>${gCopyBtn()}</div>`;}
function gCopyBtn(){const n=Object.keys(gmap()).length; return n?`<button type="button" class="lb-quiet" data-lg="gcopy" title="${T('Im Format von waren_kennnummern.json kopieren: dort eingefügt, kennt der nächste Bau diese Waren von Anfang an','Copy in the format of waren_kennnummern.json: pasted there, the next build knows these commodities from the start')}">${T(`gemerkte Waren-Kennnummern kopieren (${n})`,`copy remembered commodity ids (${n})`)}</button>`:'';}
const lgBox=()=>$l('inbox');
lgBox().addEventListener('click',e=>{const b=e.target.closest('button'); if(!b||b.disabled) return;
  if(b.dataset.lgt){const x=pending().find(y=>y.k===b.dataset.lgt); if(x) lgTake([x],false,true); return;}
  if(b.dataset.lgx){const x=pending().find(y=>y.k===b.dataset.lgx); if(!x) return; const wn=WA[lgState(x).w]?.n||x.name||''; snap(); S.lg.done[x.k]='x'; delete ED[x.k];
    commit(T(`Aus dem Log verworfen: ${x.buy?'Kauf':'Verkauf'} ${nf(x.scu)} SCU ${wn}`,`Dropped from the log: ${x.buy?'buy':'sale'} ${nf(x.scu)} SCU ${wn}`)); return;}
  const a=b.dataset.lg;
  if(a==='on'){snap(); S.lg.on=new Date().toISOString(); S.lg.ion=new Date(Date.now()-864e5).toISOString(); S.lg.iv=2; delete S.lg.nul; commit(T('Abgleich mit dem Game.log eingeschaltet: Käufe und Verkäufe ab jetzt','Log matching turned on: buys and sales from now on'));}
  else if(a==='off'){snap(); S.lg.on=null; S.lg.auto=false; commit(T('Abgleich mit dem Game.log ausgeschaltet','Log matching turned off'));}
  else if(a==='all') lgTake(pending(),false);
  else if(a==='gcopy'){const m=gmap(), o={}; for(const g of Object.keys(m).sort()) o[g]={n:m[g].n,s:m[g].s||'wahl',t:String(m[g].t||'').slice(0,10)};
    // Format of waren_kennnummern.json ("kennnummern"): paste the lines there and the next build knows them.
    navigator.clipboard?.writeText(Object.keys(o).map(g=>`  ${JSON.stringify(g)}: ${JSON.stringify(o[g])},`).join('\n')+'\n').then(()=>toast(T(`${Object.keys(o).length} Kennnummern kopiert.`,`${Object.keys(o).length} ids copied.`)),()=>toast(T('Kopieren nicht möglich.','Copying not possible.')));}
  else if(a==='drop'){const list=pending(); if(!list.length) return; snap(); for(const x of list){S.lg.done[x.k]='x'; delete ED[x.k];}
    commit(T(`Aus dem Log verworfen: ${list.length} ${list.length===1?'Vorschlag':'Vorschläge'}`,`Dropped from the log: ${list.length} ${list.length===1?'suggestion':'suggestions'}`));}});
lgBox().addEventListener('change',e=>{const t=e.target;
  if(t.matches('[data-lga]')){S.lg.auto=t.checked; save(); if(!lgAuto()) renderInbox(); return;}
  if(t.matches('[data-lgsz]')){S.lg.sz=t.checked; save(); if(!lgAuto()) renderInbox(); return;}
  const k=t.dataset.lgw||t.dataset.lgl||t.dataset.lgb; if(!k) return; const d=ED[k]||(ED[k]={});
  if(t.dataset.lgw) d.w=t.value===''?null:+t.value; else if(t.dataset.lgl) d.loc=t.value||null; else d.box=t.value;
  renderInbox();});
// New trades from the sessions tab: same page (event) or another tab (storage).
document.addEventListener('sc:logtrades',()=>{if(!lgAuto()) renderInbox();});
window.addEventListener('storage',e=>{if(e.key===TKEY&&!lgAuto()) renderInbox();});

/* ---------- events ---------- */
const view=document.getElementById('view-ledger');
// Jump to "All commodities" of the trade planner (here: the own page; in the cockpit: its "Routes & commodities"
// tool, root = the tool's shadow root): filters cleared, search set to the commodity, its row opened with all
// buy and sell places. Returns false if the view is not there.
// Name under which "All commodities" lists a ledger commodity: only commodities with trade prices (M.px, from the
// same star-head data) get a link; the others would land on an empty list. Without price data: the name itself.
let PXN=null;
function wareLinkName(n){if(!n) return ''; const px=M.px&&M.px.n; if(!px) return n;
  if(!PXN) PXN=new Map(px.map(x=>[String(x).toLowerCase(),x])); return PXN.get(n.toLowerCase())||'';}
async function waresJump(root,name){const q=root.querySelector('#wQ'); if(!q) return false;
  const tab=root.querySelector('.tab[data-view="wares"]'); if(tab&&tab.getAttribute('aria-selected')!=='true') tab.click();
  for(const id of ['wTyp','wKs','wVs','wLeg']){const el=root.querySelector('#'+id), v=id==='wLeg'?'all':''; if(el&&el.value!==v){el.value=v; el.dispatchEvent(new Event('change',{bubbles:true}));}}
  q.value=name; q.dispatchEvent(new Event('input',{bubbles:true}));
  const lc=name.toLowerCase(), row=()=>[...root.querySelectorAll('#wares tr.row')].find(r=>(r.querySelector('td b')?.textContent||'').trim().toLowerCase()===lc);
  // The search redraws the table after 130 ms; wait for that, then for the row (at most about 0.7 s).
  await new Promise(r=>setTimeout(r,180)); for(let i=0;i<10&&!row();i++) await new Promise(r=>setTimeout(r,50));
  const r=row(); if(r&&r.getAttribute('aria-expanded')!=='true') r.click();
  const t=row()||root.querySelector('#wares'); if(t) t.scrollIntoView({block:'start',behavior:'smooth'});
  return true;}
view.addEventListener('click',e=>{const wl=e.target.closest('[data-wares]');
  // A commodity's name (and "all sell places"): all its buy and sell places in "All commodities".
  if(wl){if(typeof openWares==='function') openWares(wl.dataset.wares); else waresJump(document,wl.dataset.wares); return;}
  const cw=e.target.closest('[data-clearw]'); if(cw){clearWare(S.sel,cw.dataset.clearw); return;}
  const a=e.target.closest('[data-act]'); if(a){({in:openIn,clearloc:openClearLoc,addship:()=>openShip(false),editship:()=>openShip(true),home:()=>setHome(S.sel),unhome:()=>setHome(null),fav:()=>setFav(S.sel,true),unfav:()=>setFav(S.sel,false)})[a.dataset.act](); return;}
  const c=e.target.closest('.lb-chip'); if(c){openMove(+c.dataset.i); return;}
  // Only buttons open a place: the forms of a place carry data-loc too, and a click into their
  // select or input must not redraw the view (the open choice would close at once).
  const l=e.target.closest('button[data-loc]'); if(l) select(l.dataset.loc);});
// Notes: every keystroke lands in the state; saving and the marks in the lists follow after a short pause.
let memoTimer=0;
function memoFlush(){clearTimeout(memoTimer); memoTimer=0; save(); renderShips(); renderPlaces();
  const st=$l('memostat'); if(st) st.textContent=T('Gespeichert ✓','Saved ✓');}
view.addEventListener('input',e=>{const t=e.target; if(t.id!=='lb-memo') return; const k=t.dataset.key;
  if(t.value.trim()) S.notes[k]=t.value; else delete S.notes[k];
  const st=$l('memostat'); if(st) st.textContent=T('Speichert …','Saving …');
  clearTimeout(memoTimer); memoTimer=setTimeout(memoFlush,500);});
view.addEventListener('focusout',e=>{if(e.target.id==='lb-memo'&&memoTimer) memoFlush();});
// Reminders at a place or ship: tick off, add a free one. The cockpit redraws the ledger after each change.
view.addEventListener('change',e=>{if(e.target.id==='lb-iqf'){IQF=+e.target.value||0; render(); $l('iqf')?.focus(); return;}}); 
view.addEventListener('change',e=>{const c=e.target.closest('input[data-merk]'); if(c&&window.SCData){SCData.toggle(c.dataset.merk,true); render();}});
view.addEventListener('submit',e=>{const f=e.target.closest('.lb-merkadd'); if(!f||!window.SCData) return; e.preventDefault();
  const i=f.querySelector('input'), loc=f.dataset.loc;
  if(SCData.add(i.value,loc[0]==='s'?{ship:loc.slice(2)}:{loc})){render(); $l('mid').querySelector('.lb-merkadd input')?.focus({preventScroll:true});} else i.focus();});
window.addEventListener('pagehide',()=>{if(memoTimer) memoFlush();});
$l('addship').addEventListener('click',()=>openShip(false));
$l('undo').addEventListener('click',undo);
$l('json').addEventListener('click',exportJson);
// To the phone: ships and cargo as a link / QR code (handy_seite.py); the phone takes it over as its ledger.
$l('handy').addEventListener('click',()=>{if(!S.ships.length&&!S.stock.length&&!S.items.length){toast(T('Das Logbuch ist leer.','The ledger is empty.')); return;}
  HY.share('lb',handyData(),T('Fracht-Logbuch aufs Handy','Cargo ledger to the phone'),T(`${S.ships.length} Schiffe und ${S.stock.length} Frachtposten, Stand jetzt. Das Handy übernimmt sie als sein Logbuch (Rückgängig möglich).`,`${S.ships.length} ships and ${S.stock.length} cargo posts, as of now. The phone takes them over as its ledger (undo possible).`));});
$l('xlsx').addEventListener('click',exportXlsx);
$l('imp').addEventListener('click',()=>$l('file').click());
$l('file').addEventListener('change',e=>{const f=e.target.files[0]; if(f) importJson(f); e.target.value='';});
for(const id of ['q','sys','only']) $l(id).addEventListener(id==='q'?'input':'change',renderPlaces);
$l('fq').addEventListener('input',renderFound);
$l('store').addEventListener('click',openStore);
$l('wipe').addEventListener('click',openWipe);
$l('storeinfo').addEventListener('click',e=>{const b=e.target.closest('[data-fs]'); if(!b) return; const a=b.dataset.fs;
  if(a==='re') fsReconnect(); else if(a==='over'){writeFile(true);} else if(a==='load'){(async()=>{try{const {o,mod}=await readFile(FH); FLAST=mod; if(o){snap(true); applyData(o); log(T(`Aus Datei geladen: ${FH.name}`,`Loaded from file: ${FH.name}`)); try{localStorage.setItem(KEY,JSON.stringify(S));}catch(x){}} FSTATE=''; render(); storeInfo();}catch(x){FSTATE='err'; storeInfo();}})();}});
$l('dbtn').addEventListener('click',e=>{const b=e.target.closest('[data-b]'); if(b&&dlgAct) dlgAct(b.dataset.b);});
// Step buttons beside a number field of a dialog (+1, +5, +10, +50): add to what the field holds; the input
// event lets the dialog refresh its value line and warnings.
$l('db').addEventListener('click',e=>{const b=e.target.closest('[data-step]'), f=b&&$l(b.dataset.for); if(!f) return;
  f.value=Math.max(0,Math.max(0,Math.floor(+f.value||0))+(e.altKey?-1:1)*(+b.dataset.step)); f.dispatchEvent(new Event('input',{bubbles:true}));});
// While Alt is held the step buttons read −1, −5 … and subtract (never below 0); the click itself goes by
// e.altKey. preventDefault keeps a lone Alt from moving the focus to the browser menu.
function stepSign(minus){$l('db').querySelectorAll('[data-step]').forEach(b=>{b.textContent=(minus?'−':'+')+b.dataset.step; b.classList.toggle('minus',minus);});}
for(const ev of ['keydown','keyup']) $l('dlg').addEventListener(ev,e=>{if(e.key!=='Alt'||!$l('db').querySelector('[data-step]')) return; e.preventDefault(); stepSign(ev==='keydown');});
window.addEventListener('blur',()=>stepSign(false));
$l('form').addEventListener('submit',e=>{e.preventDefault(); if(dlgAct) dlgAct(dlgOk?.[0]?.id);});
// Drag a post chip onto a ship or place; the drop opens the move dialog with that target.
view.addEventListener('dragstart',e=>{const c=e.target.closest('.lb-chip'); if(!c) return; e.dataTransfer.setData('text/plain',c.dataset.i); e.dataTransfer.effectAllowed='move';});
view.addEventListener('dragover',e=>{const t=e.target.closest('.lb-ship,.lb-place'); if(!t) return; e.preventDefault(); view.querySelectorAll('.drop').forEach(x=>x!==t&&x.classList.remove('drop')); t.classList.add('drop');});
view.addEventListener('dragleave',e=>{const t=e.target.closest('.lb-ship,.lb-place'); if(t&&!t.contains(e.relatedTarget)) t.classList.remove('drop');});
view.addEventListener('drop',e=>{const t=e.target.closest('.lb-ship,.lb-place'); view.querySelectorAll('.drop').forEach(x=>x.classList.remove('drop')); if(!t) return; e.preventDefault();
  const i=+e.dataTransfer.getData('text/plain'); if(!Number.isNaN(i)) openMove(i,t.dataset.loc);});
document.addEventListener('keydown',e=>{if(view.classList.contains('hide')||$l('dlg').open) return;
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z'&&!/INPUT|SELECT|TEXTAREA/.test(document.activeElement?.tagName||'')){e.preventDefault(); undo();}});

// Items: view switch, form, list actions, jumps. The middle column is drawn anew, so these listen on the panel.
$l('mode').addEventListener('click',e=>{const b=e.target.closest('button[data-mode]'); if(b) mode(b.dataset.mode);});
view.addEventListener('submit',e=>{if(e.target.id==='lb-iform'){e.preventDefault(); itemSubmit();}
  if(e.target.classList.contains('lb-parkadd')){e.preventDefault(); const s=$l('parksel'); if(s&&s.value) park(s.value,e.target.dataset.loc);}});
view.addEventListener('change',e=>{const s=e.target.closest('select[data-park]'); if(s) park(s.dataset.park,s.value||null);
  const il=e.target.closest('select[data-iloc]'); if(il){(IED[il.dataset.iloc]=IED[il.dataset.iloc]||{}).l=il.value||null; render(); return;}
  const iq=e.target.closest('input[data-ipq]'); if(iq){const ed=IED[iq.dataset.ipq]=IED[iq.dataset.ipq]||{}; (ed.q=ed.q||[])[+iq.dataset.i]=Math.max(1,Math.floor(+iq.value||1)); return;}
  const ic=e.target.closest('select[data-icr]'); if(ic){const ed=IED[ic.dataset.icr]=IED[ic.dataset.icr]||{}; (ed.cr=ed.cr||{})[ic.dataset.c+'|'+ic.dataset.i]=ic.value; render(); return;}
  const ip=e.target.closest('select[data-ipick]'); if(ip){const ed=IED[ip.dataset.ipick]=IED[ip.dataset.ipick]||{}; (ed.p=ed.p||[])[+ip.dataset.i]=ip.value; render(); return;}
  const iv=e.target.closest('select[data-iinvsel]'); if(iv){(IED[iv.dataset.iinvsel]=IED[iv.dataset.iinvsel]||{}).s=iv.value||null; return;}  // only a choice until “Remember”
  const wp=e.target.closest('[data-wpre]'); if(wp){wPreset(wp.dataset.wpre); wAfter(`[data-wpre="${wp.dataset.wpre}"]`); return;}
  const wu=e.target.closest('[data-wua]'); if(wu){wUa(wu.dataset.wart2,wu.dataset.wua,wu.checked); wAfter(`[data-wua="${CSS.escape(wu.dataset.wua)}"][data-wart2="${CSS.escape(wu.dataset.wart2)}"]`); return;}
  const wa=e.target.closest('[data-wart]'); if(wa){wArt(wa.dataset.wart,wa.checked); wAfter(`[data-wart="${CSS.escape(wa.dataset.wart)}"]`); return;}
  if(e.target.matches('[data-wwik]')){wWikSet(e.target.checked); wAfter('[data-wwik]'); return;}
  if(e.target.matches('[data-ilga]')){S.lg.auto=e.target.checked; save(); if(!iAuto()&&!lgAuto()) render();}});
view.addEventListener('input',e=>{
  if(e.target.id==='lb-in'&&e.target.closest('#lb-iform')){itemSuggest(e.target.value);
    // The quality field follows the item: bands for a resource, values for a craftable ship part, else free text (what is typed stays).
    const box=$l('iqbox'), cur=$l('iq'), want=qualKind(e.target.value);
    if(box&&cur&&box.dataset.kind!==want){const q=want==='text'&&box.dataset.kind==='text'?cur.value:''; box.dataset.kind=want; box.innerHTML=qualField(e.target.value,q);}
    return;}
  if(e.target.matches('[data-cv],[data-cs]')){craftInput(e.target); return;}
  if(e.target.id!=='lb-isq') return; ISQ=e.target.value; const b=$l('ibox'); if(b) b.innerHTML=S.sel?placeTable(S.sel):itemOverview();});
view.addEventListener('click',e=>{const t=e.target;
  if(t.closest('#lb-icancel')){IEDIT=null; IKEEP=false; render(); return;}
  if(t.closest('[data-csame]')){craftInput(t.closest('[data-csame]')); return;}
  const cr=t.closest('[data-icraft]'); if(cr){itemEdit(+cr.dataset.icraft,true); return;}
  const ed=t.closest('[data-iedit]'); if(ed){itemEdit(+ed.dataset.iedit); return;}
  const dl=t.closest('[data-idel]'); if(dl){itemDel(+dl.dataset.idel); return;}
  const up=t.closest('[data-unpark]'); if(up){park(up.dataset.unpark,null); return;}
  const g=t.closest('[data-grp]'); if(g){IGRP=g.dataset.grp; render(); return;}
  const so=t.closest('[data-isort]'); if(so){const k=so.dataset.isort; ISORT=ISORT.k===k?{k,d:-ISORT.d}:{k,d:k==='n'?1:-1};
    try{localStorage.setItem(ISKEY,JSON.stringify(ISORT));}catch(e){} render(); view.querySelector(`[data-isort="${k}"]`)?.focus(); return;}
  const gf=t.closest('[data-igf]'); if(gf){const a=gf.dataset.igf, u=gf.dataset.igu; gfToggle(a,u); render(); [...view.querySelectorAll('[data-igf]')].find(b=>b.dataset.igf===a&&b.dataset.igu===u)?.focus(); return;}
  // Inventory log box (ipick selects: see the change listener): take over, drop, remember a storage number, confirm what was there before.
  const dd=t.closest('[data-idest]'); if(dd){const e=iPending().find(x=>x.k===dd.dataset.k); if(!e) return; (IED[e.k]=IED[e.k]||{}).dest=dd.dataset.idest;
    if(!iState(e).need.length) iTake([e],false); else render(); return;}
  const it=t.closest('[data-itake]'); if(it&&!it.disabled){const e=iPending().find(x=>x.k===it.dataset.itake); if(e) iTake([e],false); return;}
  const id=t.closest('[data-idrop]'); if(id){const e=iPending().find(x=>x.k===id.dataset.idrop); if(!e) return; snap(); S.lg.done[e.k]='x'; delete IED[e.k];
    commit(T(`Aus dem Log verworfen: ${e.it.map(([c,n])=>`${n}× ${clsName(c)}`).join(', ')}`,`Dropped from the log: ${e.it.map(([c,n])=>`${n}× ${clsName(c)}`).join(', ')}`)); return;}
  const iv=t.closest('[data-iinv]'); if(iv){const e=iPending().find(x=>x.k===iv.dataset.iinv), s=view.querySelector(`[data-iinvsel="${CSS.escape(iv.dataset.iinv)}"]`);
    if(!e||!s||!s.value) return; snap(); S.lg.inv[e.inv]=s.value; if(!iAuto()) commit(T(`Lager Nr. ${e.inv} gemerkt: ${locName(s.value)}`,`Storage no. ${e.inv} remembered: ${locName(s.value)}`)); return;}
  if(t.closest('[data-wopen]')){WOPEN=!WOPEN; render(); wAfter('[data-wopen]'); return;}
  const wx=t.closest('[data-wexp]'); if(wx){const a=wx.dataset.wexp; if(WEXP.has(a)) WEXP.delete(a); else WEXP.add(a); render(); wAfter(`[data-wexp="${CSS.escape(a)}"]`); return;}
  const ok=t.closest('[data-iok]'); if(ok){(IED[ok.dataset.iok]=IED[ok.dataset.iok]||{}).ok=true; render(); return;}
  const il=t.closest('[data-ilg]'); if(il){const a=il.dataset.ilg;
    if(a==='on'){snap(); S.lg.on=new Date().toISOString(); S.lg.ion=new Date(Date.now()-864e5).toISOString(); S.lg.iv=2; delete S.lg.nul; commit(T('Abgleich mit dem Game.log eingeschaltet: Fracht ab jetzt, Inventar ab den letzten 24 Stunden','Log matching turned on: cargo from now on, inventory from the last 24 hours'));}
    else if(a==='on0'){snap(); const t=new Date().toISOString(); S.lg.on=t; S.lg.ion=new Date(Date.now()-864e5).toISOString(); S.lg.iv=2; S.lg.nul=t; commit(T('Abgleich mit dem Game.log eingeschaltet, ab jetzt: Älteres übersprungen (Nullpunkt, zurücknehmbar)','Log matching turned on from now: older skipped (zero point, can be taken back)'));}
    else if(a==='nul') openNul();
    else if(a==='nul0'){if(!S.lg.nul) return; const n=iSkipped(S.lg.nul); snap(); delete S.lg.nul; commit(T(`Nullpunkt zurückgenommen${n?`: ${n} ${n===1?'Ereignis erscheint':'Ereignisse erscheinen'} wieder`:''}`,`Zero point taken back${n?`: ${n} ${n===1?'event appears':'events appear'} again`:''}`));}
    else if(a==='all') iTake(iShown(),false);
    else if(a==='drop'){const list=iShown(); if(!list.length) return; snap(); for(const e of list){S.lg.done[e.k]='x'; delete IED[e.k];}
      commit(T(`Aus dem Log verworfen: ${list.length} ${list.length===1?'Bewegung':'Bewegungen'}`,`Dropped from the log: ${list.length} ${list.length===1?'movement':'movements'}`));}
    return;}
  if(t.closest('[data-iall]')){S.sel=null; IEDIT=null; IKEEP=false; save(); render(); return;}
  const m2=t.closest('[data-mode2]'); if(m2){mode(m2.dataset.mode2); return;}
  const go=t.closest('[data-goloc]'); if(go){IEDIT=null; IKEEP=false; select(go.dataset.goloc);}});

// Top of the view tabs of the trade planner page (0 where the ledger runs without that page).
const tabsTop=()=>{const t=document.querySelector('.tabs'); return t?t.offsetTop-8:0;};
load(); if(pullFleet()) save(); else pushFleet(); fsInit(); mode('cargo'); lgAuto(); setTimeout(pubInv,2000);
// Another tab (trade planner or cockpit) saved the ledger: take its state over instead of overwriting it
// with the older one here on the next save. The selection of this tab stays.
window.addEventListener('storage',e=>{if(e.key!==KEY||$l('dlg').open||document.activeElement?.id==='lb-memo') return;
  const sel=S.sel; load(); S.sel=sel; UNDO.length=0; render();});
// Another tab (e.g. the component planner) changed the fleet: take it over and redraw.
if(window.SCFleet) SCFleet.onChange(()=>{if(pullFleet()){save(); render();}});
// Open a place in the ledger (used by the sessions tab).
function openLoc(loc){S.sel=loc; save(); mode('cargo'); showView('ledger'); window.scrollTo({top:tabsTop(),behavior:'smooth'});}
// Take over fleet changes made in this page by another module (cockpit: component planner).
function sync(){if(pullFleet()) save();}
// ships: ledger ships with model name and cargo on board (the sessions tab names them after a loss).
return {render, openLoc, sync, mode, findItem, waresJump, places:M.places, learnPlaces, ships:()=>S.ships.map(s=>({id:s.id,n:s.n,m:SH[s.t]?.n||'',scu:used('s:'+s.id)})), handyData, fromHandy, shopPlace, _state:()=>S, _lgState:lgState, _parseBoxes:parseBoxes, _sheets:ledgerSheets, _xlsx:xlsx, _pack:pack};
})();
""".replace("/*__EINZELSTUECKE__*/", ES_JS)
