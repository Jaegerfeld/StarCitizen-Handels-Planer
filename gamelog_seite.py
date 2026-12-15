# =============================================================================
# Datei:   gamelog_seite.py
# Autor:   Robert Seebauer / Claude
# Version: 1.1.0
# Datum:   2026-12-15
# Zweck:   Reiter „Game.log“: zeigt den Inhalt der Spiel-Logs zum Durchsehen.
#   Nimmt die Dateien, die der Reiter „Sitzungen“ schon gelesen hat (SZ.files),
#   also Game.log und logbackups. Suche, Filter nach Fehlern und Kategorie,
#   Zeile im Zusammenhang zeigen, kopieren, live mitlesen. Gezeichnet werden
#   nur die sichtbaren Zeilen, damit auch Logs mit 29 MB flüssig bleiben.
#   Die Seite liest nur auf dem eigenen Rechner und sendet nichts.
#   Eigenständiges Modul, auch im Spieler-Cockpit (Bereich Pilot) eingebaut.
# =============================================================================
"""HTML, CSS and JS fragments of the "Game.log" tab, inserted by the page builder."""

#: Tab button, placed after the sessions tab.
GL_TAB = ('    <button class="tab" role="tab" data-view="gamelog" aria-selected="false">'
          '<span>Game.log</span></button>\n')

#: Panel markup.
GL_HTML = r"""
  <!-- Raw view of the game logs -->
  <section class="panel hide" id="view-gamelog">
    <div class="gl-empty" id="gl-empty" hidden></div>
    <div id="gl-main" hidden>
      <div class="gl-bar">
        <label class="gl-wide"><span class="de">Datei</span><span class="en">File</span><select id="gl-file"></select></label>
        <label class="gl-wide"><span class="de">Suchen</span><span class="en">Search</span><input type="search" id="gl-q" autocomplete="off" spellcheck="false"></label>
        <label><span class="de">Stufe</span><span class="en">Level</span><select id="gl-lv"></select></label>
        <label class="gl-wide"><span class="de">Kategorie</span><span class="en">Category</span><select id="gl-cat"></select></label>
      </div>
      <div class="gl-bar gl-acts">
        <span id="gl-count" role="status"></span>
        <button type="button" class="btn" id="gl-clear" hidden><span class="de">Filter aufheben</span><span class="en">Clear filters</span></button>
        <button type="button" class="btn" id="gl-top">↑ <span class="de">Anfang</span><span class="en">Start</span></button>
        <button type="button" class="btn" id="gl-end">↓ <span class="de">Ende</span><span class="en">End</span></button>
        <label class="gl-live" id="gl-livebox"><input type="checkbox" id="gl-live"> <span class="de">Live mitlesen</span><span class="en">Follow live</span></label>
        <button type="button" class="btn" id="gl-stream" aria-pressed="false"></button>
      </div>
      <div class="gl-view" id="gl-view" tabindex="0" role="listbox" aria-label="Game.log"><div class="gl-pad" id="gl-pad"><div id="gl-rows"></div></div></div>
      <div class="gl-det" id="gl-det" hidden>
        <div class="gl-deth"><b id="gl-dett"></b><button type="button" class="btn" id="gl-ctx"><span class="de">Im Zusammenhang zeigen</span><span class="en">Show in context</span></button><button type="button" class="btn" id="gl-copy"></button></div>
        <pre id="gl-dettxt"></pre>
      </div>
      <p class="gl-note"><span class="de">Uhrzeiten in deiner Ortszeit. Die Seite liest nur auf deinem Rechner und sendet nichts. Das Log enthält deinen Spielernamen und Server-Adressen: Denk daran, wenn du Zeilen oder Screenshots weitergibst.</span><span class="en">Times in your local time. The page reads on your computer only and sends nothing. The log holds your player name and server addresses: keep that in mind when you pass on lines or screenshots.</span></p>
      <p class="gl-note" id="gl-snote" hidden><span class="de">🎥 <b>Streamer-Modus an:</b> Adressen, Shard, Kennungen und Namen sind ersetzt, auch beim Kopieren. Die Seite erkennt Namen nur dort, wo das Log sie als Spielernamen kennzeichnet. Sieh kurz nach, bevor du das Log auf Sendung zeigst.</span><span class="en">🎥 <b>Streamer mode on:</b> addresses, shard, ids and names are replaced, also when copying. The page recognises names only where the log marks them as player names. Take a quick look before you show the log on air.</span></p>
    </div>
  </section>
"""

#: Styles, scoped to the log panel.
GL_CSS = r"""
  #view-gamelog [hidden]{display:none!important}
  #view-gamelog .gl-bar{display:flex;gap:10px 12px;flex-wrap:wrap;align-items:flex-end;margin:0 0 10px}
  #view-gamelog .gl-bar label{display:flex;flex-direction:column;gap:3px;font-size:13px;color:var(--muted);flex:0 1 150px;min-width:0}
  #view-gamelog .gl-bar label.gl-wide{flex:1 1 230px}
  #view-gamelog .gl-bar select,#view-gamelog .gl-bar input[type=search]{font:inherit;font-size:15px;min-height:44px;width:100%;min-width:0;box-sizing:border-box;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:var(--panel2);color:var(--ink)}
  #view-gamelog .gl-acts{align-items:center} #view-gamelog .btn{min-height:44px}
  #view-gamelog .btn[aria-pressed=true]{border-color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent);font-weight:700}
  #view-gamelog #gl-count{font-size:14px;color:var(--ink);flex:1 1 200px}
  #view-gamelog .gl-bar label.gl-live{flex:0 0 auto;flex-direction:row;align-items:center;gap:8px;min-height:44px;font-size:14px;color:var(--ink);cursor:pointer}
  #view-gamelog .gl-live input{width:20px;height:20px}
  #view-gamelog .gl-view{height:min(62vh,680px);min-height:260px;overflow:auto;border:1px solid var(--line);border-radius:8px;background:var(--panel2)}
  #view-gamelog .gl-view:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
  #view-gamelog .gl-pad{position:relative;min-width:100%} #view-gamelog #gl-rows{position:absolute;left:0;right:0;top:0}
  #view-gamelog .gl-r{display:flex;gap:10px;height:24px;line-height:24px;padding:0 10px;font-family:ui-monospace,Consolas,monospace;font-size:13px;white-space:pre;overflow:hidden;cursor:pointer;color:var(--ink);border-left:3px solid transparent}
  #view-gamelog .gl-r:hover{background:var(--panel)} #view-gamelog .gl-r.err{border-left-color:var(--bad)}
  #view-gamelog .gl-r.sel{background:var(--panel);box-shadow:inset 0 0 0 1px var(--accent)}
  #view-gamelog .gl-r i{font-style:normal;color:var(--muted);flex:0 0 auto} #view-gamelog .gl-r b{color:var(--bad);flex:0 0 auto}
  #view-gamelog .gl-r span{overflow:hidden;text-overflow:ellipsis;min-width:0}
  #view-gamelog mark{background:var(--accent);color:var(--bg);border-radius:2px}
  #view-gamelog .gl-det{border:1px solid var(--line);border-radius:8px;margin-top:10px;padding:10px 12px;background:var(--panel)}
  #view-gamelog .gl-deth{display:flex;gap:10px;flex-wrap:wrap;align-items:center} #view-gamelog .gl-deth b{flex:1 1 200px;font-size:14px}
  #view-gamelog .gl-det pre{margin:8px 0 0;font-family:ui-monospace,Consolas,monospace;font-size:13px;white-space:pre-wrap;overflow-wrap:anywhere;max-height:240px;overflow:auto}
  #view-gamelog .gl-note{color:var(--muted);font-size:13px;margin:10px 0 0}
  #view-gamelog .gl-empty{padding:14px 2px} #view-gamelog .gl-empty p{margin:0 0 12px;max-width:70ch}
  #view-gamelog .gl-empty .btn{background:var(--accent);border-color:var(--accent);color:var(--bg)}
"""

#: Behaviour. Runs after the sessions script (uses SZ.files, SZ.sources, SZ.reload, SZ.start, SZ.status).
GL_JS = r"""
/* ---------- raw view of the game logs ---------- */
const GL=(function(){
const T=(de,en)=>(document.documentElement.getAttribute('lang')||'de').slice(0,2)==='en'?en:de;
const loc=()=>T('de-DE','en-GB'), nf=n=>n.toLocaleString(loc());
// In the cockpit the view can be detached: look elements up in its own root then.
const ROOT=()=>(typeof SZ_NODE==='function'&&SZ_NODE())||document;
const $g=id=>ROOT().querySelector('#gl-'+id);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const RH=24;
// FILE: chosen file. LINES: its lines. LV: 1 = error. CAT: index into CATS. HITS: line numbers shown (null = all).
let FILE=null, SIZE=0, REST='', LINES=[], LV=[], CAT=[], CATS=[''], CIDX=new Map([['',0]]), HITS=null, SEL=-1, JOB=0, ERR='', LOADING=false, POLL=false;
// <time> [Level] <Category> text. The level can be followed by a flag such as [SPAM 12] before the category.
const HEAD=/^<\d{4}-\d\d-\d\dT[^>]+> (?:\[([A-Za-z ]+)\] )?(?:\[[^\]]*\] )?(?:<([^>]{1,120})>+)?/;
function reset(){LINES=[]; LV=[]; CAT=[]; CATS=['']; CIDX=new Map([['',0]]); HITS=null; SEL=-1; REST=''; SIZE=0;}
// Take in text; a line without a time continues the one before it and keeps its level and category.
function add(text,last){learn(text); const a=(REST+text).split('\n'); REST=last?'':a.pop(); const from=LINES.length;
  for(let s of a){if(s.endsWith('\r')) s=s.slice(0,-1); const m=HEAD.exec(s), n=LINES.length;
    if(m){let k=m[2]||(m[1]&&m[1]!=='Notice'&&m[1]!=='Error'?`[${m[1]}]`:''), i=CIDX.get(k); if(i===undefined){i=CATS.length; CATS.push(k); CIDX.set(k,i);} LV.push(m[1]==='Error'?1:0); CAT.push(i);}
    else if(!s) continue; else{LV.push(n?LV[n-1]:0); CAT.push(n?CAT[n-1]:0);}
    LINES.push(s);}
  return from;}

/* ---------- streamer mode: replace names, addresses and ids before a line reaches the page ---------- */
// Names are collected from the places where the log marks them, then replaced everywhere. They stay known when another
// file is opened. NAMES: players (own and others), PC and Windows user. IDS: character and account numbers.
const NAMES=new Set(), IDS=new Set(); let NRX=null, IRX=null;
const FIND=[/nickname[=:][ ]*"?([^",\]\s]{2,40})/g, /\b(?:Player|User|handle) ?\[([^\],\s]{2,40})(?:, ?(\d{6,}))?\]/g, /\bPlayer: ([^\[\s]{2,40})\[(\d{6,})?/g, /\[ [^:\]\n]{1,60} : ([^\]\n]{2,40}?) \]/g,
  /<AccountLoginCharacterStatus_Character>[^\n]*? geid (?<a>\d+) - accountId (?<b>\d+) - name (\S+)/g, /Hostname> Name: ([^,\n]+), Hostname: [^\[\n]*/g, /\busername (\S+) signedIn/g,
  // Numbers of players (also friends) and of the game session.
  /\b(?:player|playerid|playergeid|entityid) ?(?:id: )?[=[]?\[?(\d{6,})/gi, /@session: +'([0-9a-f-]{36})'/g, /\(Local: ([0-9a-f-]{36})/g];
const safe=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
function learn(text){const n=NAMES.size+IDS.size;
  for(const r of FIND) for(const m of text.matchAll(r)){if(m.groups){IDS.add(m.groups.a); IDS.add(m.groups.b); NAMES.add(m[3]); continue;}
    const v=m[1].trim(); if(/^(?:\d{6,}|[0-9a-f-]{36})$/.test(v)&&!/nickname/.test(m[0])) IDS.add(v); else if(v&&!/^(null|unknown|invalid|none|player)$/i.test(v)) NAMES.add(v); if(m[2]) IDS.add(m[2]);}
  if(NAMES.size+IDS.size!==n){const by=s=>[...s].sort((a,b)=>b.length-a.length).map(safe).join('|');
    NRX=NAMES.size?new RegExp(`(?<![A-Za-z0-9])(?:${by(NAMES)})(?![A-Za-z0-9])`,'g'):null; IRX=IDS.size?new RegExp(by(IDS),'g'):null;}}
function mask(s){if(!STREAM.on()) return s; const X=T('‹Name›','‹name›'), I=T('‹Kennung›','‹id›'), A=T('‹Adresse›','‹address›');
  if(NRX) s=s.replace(NRX,X); if(IRX) s=s.replace(IRX,I);
  return s.replace(/(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?![\d.]*\d)/g,A).replace(/(?<![\w:])[0-9a-f]{1,4}(?::[0-9a-f]{0,4}){2,7}(?![\w:])/gi,m=>(m.includes('::')&&/\d/.test(m))||m.split(':').length>4?A:m)
    .replace(/\b(shard(?:id)?\[)[^\]]+/gi,'$1‹Shard›').replace(/\b[a-z]+_[a-z]{2,4}\d[a-z]?_\d{5,}_\d+\b/g,'‹Shard›')
    .replace(/\b(session ?(?:id)?|node_?id)(\W{1,12})[0-9a-f][0-9a-f-]{15,}/gi,(m,a,b)=>a+b+I).replace(/(users[\\/]+)[^\\/"\s]+/gi,'$1'+X).replace(/[\w.+-]+@[\w-]+\.[\w.]+/g,A);}

/* ---------- filter ---------- */
const flt=()=>({q:$g('q').value.trim(), lv:$g('lv').value==='err', cat:$g('cat').value});
const hasF=f=>!!(f.q||f.lv||f.cat);
const rx=q=>new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'i');
function scan(from){const f=flt(); if(!hasF(f)){HITS=null; return;}
  const r=f.q?rx(f.q):null, c=f.cat?CIDX.get(f.cat):-1; if(!from||!HITS) {HITS=[]; from=0;}
  for(let i=from;i<LINES.length;i++) if((!f.lv||LV[i])&&(c===-1||CAT[i]===c)&&(!r||(r.test(LINES[i])&&(!STREAM.on()||r.test(mask(LINES[i])))))) HITS.push(i);}
const count=()=>HITS?HITS.length:LINES.length, at=p=>HITS?HITS[p]:p;
function posOf(line){if(!HITS) return line; let a=0,b=HITS.length; while(a<b){const m=(a+b)>>1; if(HITS[m]<line) a=m+1; else b=m;} return a;}

/* ---------- drawing: only the visible rows ---------- */
const tm=s=>{const m=/^<(\d{4}-[^>]+)>/.exec(s), d=m?new Date(m[1]):null; return d&&!isNaN(d)?d:null;};
const hms=d=>d.toLocaleTimeString(loc(),{hour:'2-digit',minute:'2-digit',second:'2-digit'});
const body=s=>s.replace(/^<\d{4}-[^>]+> ?/,'').replace(/^\[(Notice|Error)\] /,'');
function hi(s){const q=$g('q').value.trim(); if(!q) return esc(s); const r=new RegExp(rx(q).source,'ig'); let o='',p=0,m; while((m=r.exec(s))){o+=esc(s.slice(p,m.index))+'<mark>'+esc(m[0])+'</mark>'; p=m.index+m[0].length;} return o+esc(s.slice(p));}
function rows(){const v=$g('view'), n=count(), h=v.clientHeight||500, a=Math.max(0,Math.floor(v.scrollTop/RH)-10), b=Math.min(n,Math.ceil((v.scrollTop+h)/RH)+10); let o='';
  $g('pad').style.height=n*RH+'px'; $g('rows').style.top=a*RH+'px';
  for(let p=a;p<b;p++){const i=at(p), s=LINES[i], d=tm(s);
    o+=`<div class="gl-r${LV[i]?' err':''}${i===SEL?' sel':''}" role="option" id="gl-l${i}" aria-selected="${i===SEL}" data-i="${i}"><i>${d?hms(d):'        '}</i>${LV[i]?`<b>${T('Fehler','Error')}</b>`:''}<span>${hi(mask(body(s)).slice(0,600))}</span></div>`;}
  $g('rows').innerHTML=o; if(SEL>=0) v.setAttribute('aria-activedescendant','gl-l'+SEL); else v.removeAttribute('aria-activedescendant');}
function counts(){const f=flt(), n=count();
  $g('count').textContent=LOADING?T('Lese Datei …','Reading file …'):ERR?ERR:hasF(f)?(n?T(`${nf(n)} von ${nf(LINES.length)} Zeilen`,`${nf(n)} of ${nf(LINES.length)} lines`):T(`Keine Zeile passt (${nf(LINES.length)} im Log).`,`No line matches (${nf(LINES.length)} in the log).`)):T(`${nf(LINES.length)} Zeilen`,`${nf(LINES.length)} lines`);
  $g('clear').hidden=!hasF(f);}
// Choices with the number of lines behind each; the current choice survives.
function selects(){const lv=$g('lv'), c=$g('cat'), a=lv.value, b=c.value, e=LV.reduce((x,y)=>x+y,0), by=new Array(CATS.length).fill(0); CAT.forEach(i=>by[i]++);
  lv.innerHTML=`<option value="">${T('Alle','All')}</option><option value="err">${T('Nur Fehler','Errors only')} (${nf(e)})</option>`; lv.value=a;
  const k=CATS.map((n,i)=>[n,by[i]]).filter(x=>x[0]).sort((x,y)=>y[1]-x[1]||x[0].localeCompare(y[0]));
  if(b&&!CIDX.has(b)) k.unshift([b,0]);
  c.innerHTML=`<option value="">${T('Alle','All')} (${nf(k.length)})</option>`+k.map(([n,x])=>`<option value="${esc(n)}">${esc(mask(n))} (${nf(x)})</option>`).join(''); c.value=b;}
function detail(){const d=$g('det'); if(SEL<0||SEL>=LINES.length){d.hidden=true; return;} d.hidden=false;
  const s=LINES[SEL], t=tm(s); $g('dett').textContent=T(`Zeile ${nf(SEL+1)}`,`Line ${nf(SEL+1)}`)+(t?' · '+t.toLocaleString(loc()):''); $g('dettxt').textContent=mask(s); $g('ctx').hidden=!HITS; $g('copy').textContent=T('Zeile kopieren','Copy line');}
function scrollTo(p,mid){const v=$g('view'), y=p*RH; if(mid) v.scrollTop=y-v.clientHeight/2+RH; else if(y<v.scrollTop) v.scrollTop=y; else if(y+RH>v.scrollTop+v.clientHeight) v.scrollTop=y+RH-v.clientHeight;}
function toEnd(){const v=$g('view'); rows(); v.scrollTop=v.scrollHeight; rows();}
function redraw(){counts(); rows(); detail();}
// A new filter keeps the selected line in view if it still matches, otherwise it starts at the top.
function refilter(){scan(0); counts(); const p=SEL>=0?posOf(SEL):-1, ok=p>=0&&at(p)===SEL; if(!ok) SEL=-1; rows(); if(ok) scrollTo(p,true); else $g('view').scrollTop=0; redraw();}
function select(i){SEL=i; scrollTo(posOf(i)); redraw();}

/* ---------- files ---------- */
const files=()=>typeof SZ!=='undefined'&&SZ.files?SZ.files():[];
const isLive=f=>!!f&&/^Game/i.test(f.name)&&!/Build/i.test(f.name);
const label=f=>`${isLive(f)?f.name+T(' (aktuell)',' (current)'):T('Sicherung','Backup')} · ${new Date(f.lastModified).toLocaleString(loc(),{dateStyle:'short',timeStyle:'short'})} · ${(f.size/1048576).toLocaleString(loc(),{maximumFractionDigits:1})} MB`;
function fileList(){const s=$g('file'), L=files(); s.innerHTML=L.map(f=>`<option value="${esc(f.name)}">${esc(label(f))}</option>`).join(''); if(FILE) s.value=FILE.name;}
// The game writes while we read: take a fresh snapshot of the file when its handle is known.
async function fresh(f){return f._h?await f._h.getFile():f;}
async function open(f,keep){const job=++JOB; FILE=f; ERR=''; LOADING=true; if(!keep) reset(); $g('live').checked=keep&&$g('live').checked; $g('livebox').hidden=!(f._h&&isLive(f)); redraw();
  try{const g=await fresh(f), t=await g.text(); if(job!==JOB) return; reset(); SIZE=g.size; add(t,!f._h);}
  catch(e){if(job!==JOB) return; reset(); ERR=T('⚠ Datei nicht lesbar. Das Spiel schreibt gerade hinein oder sie wurde verschoben: Lies im Reiter „Sitzungen“ den Ordner neu ein.','⚠ File not readable. The game is writing to it or it was moved: read the folder again in the “Sessions” tab.');}
  LOADING=false; selects(); scan(0); $g('view').scrollTop=0; redraw();}
// Follow live: read only what was added since the last look. A smaller file means the game started anew.
async function poll(){if(POLL||LOADING||!FILE||!FILE._h||!shown()||document.hidden||!$g('live').checked) return; POLL=true; const job=JOB;
  try{const g=await fresh(FILE); if(job!==JOB) return;
    if(g.size<SIZE){await open(FILE,true); toEnd();}
    else if(g.size>SIZE){const t=await g.slice(SIZE).text(); if(job!==JOB) return; const v=$g('view'), end=v.scrollTop+v.clientHeight>=v.scrollHeight-2*RH; SIZE=g.size; const from=add(t,false);
      scan(from); if(document.activeElement!==$g('cat')&&document.activeElement!==$g('lv')) selects(); redraw(); if(end) toEnd();}
    ERR='';}
  catch(e){ERR=T('⚠ Gerade nicht lesbar, nächster Versuch in 3 Sekunden.','⚠ Not readable right now, next try in 3 seconds.'); counts();}
  finally{POLL=false;}}
setInterval(poll,3000);

/* ---------- panel ---------- */
const shown=()=>{const p=ROOT().querySelector('#view-gamelog'); return !!p&&p.isConnected&&!p.classList.contains('hide');};
function render(){if(typeof SZ==='undefined') return; STREAM.btn($g('stream')); $g('snote').hidden=!STREAM.on(); SZ.start(); const L=files(), E=$g('empty'); E.hidden=!!L.length; $g('main').hidden=!L.length;
  if(!L.length){const d=SZ.sources().dir, ask=d&&!d.perm, st=SZ.status();
    E.innerHTML=`<p>${ask?T(`Der Ordner „${esc(d.name)}“ ist gemerkt. Der Browser braucht einmal deine Erlaubnis.`,`The folder “${esc(d.name)}” is remembered. The browser needs your permission once.`)
      :T('Hier siehst du den Inhalt der Spiel-Logs: das aktuelle <b>Game.log</b> und die Sicherungen aus <b>logbackups</b>. Wähle dafür einmal den Log-Ordner von Star Citizen (LIVE oder PTU). Er gilt auch für den Reiter „Sitzungen“.','Here you see the content of the game logs: the current <b>Game.log</b> and the copies in <b>logbackups</b>. Choose the Star Citizen log folder once (LIVE or PTU). It also serves the “Sessions” tab.')}</p>
      <button type="button" class="btn" data-load>${ask?T('🔓 Zugriff erlauben','🔓 Allow access'):T('📁 Log-Ordner laden …','📁 Load log folder …')}</button>${st?`<p role="status">${esc(st)}</p>`:''}`; return;}
  $g('q').placeholder=T('z. B. Auftrag oder Quantum','e.g. contract or quantum'); const old=FILE&&L.find(f=>f.name===FILE.name);
  if(!old){fileList(); $g('file').value=L[0].name; open(L[0]);}
  else{const anew=old!==FILE&&(old.size!==FILE.size||old.lastModified!==FILE.lastModified); const nolive=!$g('live').checked; fileList(); FILE=old; selects(); redraw();
    if(anew&&nolive&&!LOADING){const v=$g('view'), y=v.scrollTop, s=SEL; open(old,true).then(()=>{SEL=s<LINES.length?s:-1; v.scrollTop=y; redraw();});}}}
let timer=0;
$g('stream').addEventListener('click',()=>STREAM.set(!STREAM.on()));
// Never leave unmasked lines standing, also while the tab is hidden.
document.addEventListener('sc:streamer',()=>{STREAM.btn($g('stream')); $g('snote').hidden=!STREAM.on(); if(LINES.length){selects(); refilter();}});
$g('q').addEventListener('input',()=>{clearTimeout(timer); timer=setTimeout(refilter,150);});
$g('lv').addEventListener('change',refilter); $g('cat').addEventListener('change',refilter);
$g('file').addEventListener('change',e=>{const f=files().find(x=>x.name===e.target.value); if(f) open(f);});
$g('view').addEventListener('scroll',()=>requestAnimationFrame(rows),{passive:true});
$g('rows').addEventListener('click',e=>{const r=e.target.closest('[data-i]'); if(r) select(+r.dataset.i);});
$g('view').addEventListener('keydown',e=>{const n=count(), page=Math.max(1,Math.floor($g('view').clientHeight/RH)-1), p=SEL>=0?posOf(SEL):-1;
  const q={ArrowDown:p+1,ArrowUp:p-1,PageDown:p+page,PageUp:p-page,Home:0,End:n-1}[e.key]; if(q===undefined||!n) return; e.preventDefault(); select(at(Math.max(0,Math.min(n-1,q))));});
function unfilter(){$g('q').value=''; $g('lv').value=''; $g('cat').value=''; refilter();}
$g('clear').addEventListener('click',unfilter); $g('ctx').addEventListener('click',()=>{unfilter(); $g('view').focus({preventScroll:true});});
$g('top').addEventListener('click',()=>{$g('view').scrollTop=0; rows();}); $g('end').addEventListener('click',toEnd);
$g('live').addEventListener('change',async e=>{if(e.target.checked){await poll(); toEnd();}});
$g('copy').addEventListener('click',async e=>{const b=e.currentTarget; try{await navigator.clipboard.writeText(mask(LINES[SEL])); b.textContent=T('kopiert ✓','copied ✓');}catch(x){b.textContent=T('Kopieren nicht möglich','Copying not possible');} setTimeout(()=>{b.textContent=T('Zeile kopieren','Copy line');},1600);});
$g('empty').addEventListener('click',e=>{if(e.target.closest('[data-load]')) SZ.reload();});
// The sessions tab has (re)read the folder: take over its files.
document.addEventListener('sz:loaded',()=>{if(shown()) render();});
new ResizeObserver(()=>{if(shown()&&LINES.length) rows();}).observe($g('view'));
return {render, _state:()=>({n:LINES.length,hits:HITS&&HITS.length,sel:SEL,size:SIZE,err:ERR,loading:LOADING}), _poll:poll, _mask:mask};
})();
"""
