# =============================================================================
# Autor:          Robert Seebauer
# Repository:     https://github.com/Jaegerfeld/StarCitizen-Handels-Planer
# KI-Unterstützung: Erstellt mit Unterstützung von Claude (Anthropic)
# Erstellt:       16.12.2026
# Lizenz:         BSD-3-Clause (siehe LICENSE)
#
# Fachliche Funktion:
#   Gecraftete Schiffsteile als Einzelstücke im Inventar. Ihre Werte hängen von
#   der Qualität des Materials auf jedem Platz des Bauplans ab. Das Spiel zeigt
#   am fertigen Teil nur die Endwerte (grün), keine Qualität; aus ihnen rechnet
#   das Formular die Qualität je Platz zurück. Gespeichert wird allein die
#   Qualität, im vorhandenen Qualitätsfeld: "664/616/616" in der Reihenfolge der
#   Plätze, "900" = auf jedem Platz 900. Stücke mit gleicher Qualität sind
#   austauschbar und zählen als Stückzahl.
#   Ein Stück, das laut Log das Lager verlässt, bleibt als „eingebaut oder
#   dabei“ (o:1) stehen, damit seine Werte nicht verloren gehen.
#   Wo ein Stück eingesetzt ist, schreibt nur der Komponenten-Planer
#   (scsk_kp.sit); hier wird es angezeigt.
#   Daten: qualitaet_spiel.json, Kopie aus dem Repo StarCitizen-Bauplan-Planer,
#   dort je Patch neu gebaut; sie reist im Gegenstands-Katalog mit (KAT.quali).
#   Das Skript läuft innerhalb des Logbuchs (logbuch_seite.py, Marke
#   __EINZELSTUECKE__) und nutzt dessen Funktionen.
# =============================================================================
"""Crafted ship parts as single pieces of the inventory (styles and script, part of the ledger page)."""

ES_CSS = r"""
  #view-ledger .lb-craft{grid-column:1/-1;border:1px solid var(--line);border-radius:10px;padding:8px 12px 12px;margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px 12px;align-items:end;min-width:0}
  #view-ledger .lb-craft legend{font-weight:700;padding:0 6px}
  #view-ledger .lb-craft p,#view-ledger .lb-craft details{grid-column:1/-1;margin:0}
  #view-ledger .lb-craft p.note{font-size:13px}
  #view-ledger .lb-craft .lb-f small{display:block;color:var(--muted);font-weight:400}
  #view-ledger .lb-craft summary{cursor:pointer;min-height:32px;display:flex;align-items:center;color:var(--accent)}
  #view-ledger .lb-craft summary::before{content:"▸";margin-right:6px}
  #view-ledger .lb-craft details[open] summary::before{content:"▾"}
  #view-ledger .lb-cslots{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px 12px;align-items:end}
  #view-ledger .lb-cslots .btn{min-height:38px}
  #view-ledger .lb-cres{font-size:14px;min-height:1.4em}
  #view-ledger .lb-cres.bad{outline:none;color:var(--bad)}
  #view-ledger .lb-check{grid-column:1/-1;display:flex;gap:8px;align-items:center;min-height:32px}
  #view-ledger .lb-iform .lb-check input{width:auto;min-height:0}
  #view-ledger .lb-cval{display:block;font-size:12.5px;color:var(--muted);margin-top:2px}
  #view-ledger .lb-cval b{color:var(--ink)}
"""

ES_JS = r"""
/* ---------- crafted ship parts as single pieces (since 1.82.0, einzelstuecke_seite.py) ---------- */
// KAT.quali (qualitaet_spiel.json): muster = patterns, each a list of material slots [name, [[property, "x" factor | "+"
// points, [[from, to, at from, at to], …]], …]]; teile = class (lower case) -> [pattern, [material per slot], {property: normal value}].
const CQ0=500, lc=s=>String(s||'').toLowerCase();
const cPart=k=>{const q=KAT&&KAT.quali, t=q&&q.teile[lc(k)]; return t?{slots:q.muster[t[0]],mats:t[1],base:t[2]}:null;};
// Name and unit as the game shows them at the part; weapon damage is shown as a change in percent.
const CPROP={gpp_health_maxhealth:['Integrität','Integrity',''],gpp_shield_maxhealth:['Max. Schildstärke','Max. Shield Strength',''],
  gpp_itemresource_coolantgeneration:['Kühlleistung','Coolant Rating',''],gpp_itemresource_powergeneration:['Leistungsstufen','Power Pips',''],
  gpp_quantum_speed:['Quantum-Geschwindigkeit','Quantum Speed',' Mm/s'],gpp_quantum_fuelrequirement:['Quantum-Verbrauch','Quantum Fuel Burn',' /km'],
  gpp_radar_minaimassistdistance:['Min. Zielhilfe-Reichweite','Min. Assist Distance',' m'],gpp_radar_maxaimassistdistance:['Max. Zielhilfe-Reichweite','Max. Assist Distance',' m'],
  gpp_weapon_damage:['Aufprallenergie / Laserleistung','Impact Force / Laser Power',' %'],gpp_weapon_tractor_force:['Strahlstärke','Beam Force',''],
  gpp_weapon_tractor_maxdist:['Max. Distanz','Max. Distance',' m'],gpp_weapon_tractor_fullstrengthdist:['Distanz für volle Stärke','Full Strength Dist.',' m'],
  gpp_weapon_tractor_maxvolume:['Max. Volumen','Max. Volume',''],gpp_weapon_hullscraping_speed:['Geschwindigkeit','Speed',''],
  gpp_weapon_hullscraping_radius:['Radius','Radius',''],gpp_weapon_hullscraping_efficiency:['Effizienz','Efficiency','']};
const cName=p=>CPROP[p]?T(CPROP[p][0],CPROP[p][1]):p, cPct=p=>p==='gpp_weapon_damage';
const cNum=v=>Number(v).toLocaleString(L()==='en'?'en-US':'de-DE',{minimumFractionDigits:2,maximumFractionDigits:2});
const cTxt=(p,v)=>(cPct(p)&&v>0?'+':'')+cNum(v)+(CPROP[p]?CPROP[p][2]:'');
const cProps=pt=>[...new Set(pt.slots.flatMap(([,e])=>e.map(x=>x[0])))];
// Quality per slot from the quality field: "664/616/616", "900" or "Q 900" (every slot); null for anything else.
function cList(pt,q){const m=/^q?\s*(\d{1,4}(?:\s*\/\s*\d{1,4})*)$/i.exec(String(q||'').trim()); if(!pt||!m) return null;
  let a=m[1].split('/').map(Number); if(a.length===1) a=pt.slots.map(()=>a[0]);
  return a.length===pt.slots.length&&a.every(n=>n>=1&&n<=1000)?a:null;}
// The one way to write it: equal slots as one number, normal quality as nothing.
const cStr=a=>a.every(n=>n===a[0])?(a[0]===CQ0?'':String(a[0])):a.join('/');
const cOf=y=>y&&y.k&&y.q?cList(cPart(y.k),y.q):null;
// Single piece: told by the quality alone while the catalogue is missing.
const isCr=y=>!!(y.q&&y.k&&!/^res:/i.test(y.k)&&/^q?\s*\d{1,4}(\s*\/\s*\d{1,4})*$/i.test(y.q)&&(!KAT||cOf(y)));
const cKey=y=>{const a=cOf(y); return a?cStr(a):isCr(y)?y.q:'';};
const cAt=(rs,q)=>{const [a,b,x,y]=rs.find(r=>r[0]<=q&&q<=r[1])||rs[rs.length-1]; return b>a?x+(y-x)*(q-a)/(b-a):x;};
// Value of a property as the game shows it. The changes of two slots on one value add up (Fabricator, 4.10.3: shield WEB).
function cVal(pt,a,p){let f=1, add=0; pt.slots.forEach(([,e],i)=>{for(const [n,kind,rs] of e) if(n===p){const v=cAt(rs,a[i]); if(kind==='+') add+=v; else f+=v-1;}});
  return cPct(p)?(f-1)*100:(pt.base[p]||0)*f+add;}
const cIsPts=(pt,p)=>pt.slots.some(([,e])=>e.some(x=>x[0]===p&&x[1]==='+'));
// How close a value must be: two decimals as shown, plus the step between two whole qualities.
const cTol=(pt,p)=>cIsPts(pt,p)?.4:cPct(p)?.06:Math.max(.006,(pt.base[p]||0)*.0007);
// Lowest and highest value any quality gives.
function cRange(pt,p){const n=pt.slots.length, lo=[], hi=[]; for(let i=0;i<n;i++){let best=null; for(const q of [1,CQ0,1000]){const a=Array(n).fill(CQ0); a[i]=q; const v=cVal(pt,a,p);
      if(!best) best={lo:[v,q],hi:[v,q]}; if(v<best.lo[0]) best.lo=[v,q]; if(v>best.hi[0]) best.hi=[v,q];} lo.push(best.lo[1]); hi.push(best.hi[1]);}
  return [cVal(pt,lo,p),cVal(pt,hi,p)];}
// Values as typed -> quality per slot. Slots that raise the same values get the same quality (only their sum is known, and the
// result is the same); slots without a typed value stay normal. Searched in turns until nothing changes, nearest to normal first.
// Returns {a, off: properties whose value no quality explains}.
const CSCAN=(()=>{const o=[CQ0]; for(let d=1;d<=500;d++){o.push(CQ0+d); if(CQ0-d>=1) o.push(CQ0-d);} return o;})();
function cSolve(pt,given){const ps=Object.keys(given), a=pt.slots.map(()=>CQ0);
  // Errors count by how exactly the game shows the value, so a coarse one (0.15) does not outweigh the others.
  const err=()=>ps.reduce((s,p)=>{const d=(cVal(pt,a,p)-given[p])/cTol(pt,p); return s+d*d;},0);
  const run=gs=>{for(let t=0;t<40;t++){let ch=false; for(const g of gs){const old=a[g[0]]; let best=err(), bq=null;
        for(const q of CSCAN){for(const i of g) a[i]=q; const e=err(); if(e<best-1e-13){best=e; bq=q;}}
        for(const i of g) a[i]=bq??old; if(bq!=null) ch=true;} if(!ch) break;}};
  const act=pt.slots.map(([,e],i)=>i).filter(i=>pt.slots[i][1].some(x=>given[x[0]]!=null)), gr={};
  for(const i of act){const k=pt.slots[i][1].map(x=>x[0]).sort().join(); (gr[k]=gr[k]||[]).push(i);}
  const off=()=>ps.filter(p=>Math.abs(cVal(pt,a,p)-given[p])>cTol(pt,p));
  run(Object.values(gr));
  // Slots sharing a value with others can get stuck half way: try again one by one, from several starting points.
  if(off().length){let top=[err(),[...a]]; for(const q0 of [null,CQ0,1000,1,750,250]){if(q0) for(const i of act) a[i]=q0; run(act.map(i=>[i])); const e=err(); if(e<top[0]) top=[e,[...a]]; if(!off().length) break;}
    top[1].forEach((q,i)=>{a[i]=q;});}
  return {a,off:off()};}
// A typed value: "2259,56", "2.259,56", "2259.56", "+4,6 %" all work; with one separator the reading nearer to the normal value counts.
function cParse(s,base,pct){const t=String(s||'').trim(); if(!t) return null; const rel=/%/.test(t)&&!pct, c=t.replace(/[^\d.,+-]/g,''), neg=/^-/.test(c), d=c.replace(/[+-]/g,''); if(!/\d/.test(d)) return NaN;
  const seps=d.replace(/\d/g,''); let cand;
  if(!seps) cand=[+d]; else if(new Set(seps).size===2){const i=Math.max(d.lastIndexOf(','),d.lastIndexOf('.')); cand=[+(d.slice(0,i).replace(/[.,]/g,'')+'.'+d.slice(i+1))];}
  else if(seps.length>1) cand=[+d.replace(/[.,]/g,'')]; else{cand=[+d.replace(',','.')]; if(/[.,]\d{3}$/.test(d)&&!pct&&!rel) cand.push(+d.replace(/[.,]/g,''));}
  const v=cand.sort((x,y)=>Math.abs(x-(base||0))-Math.abs(y-(base||0)))[0]*(neg?-1:1);
  return rel?(base||0)*(1+v/100):v;}
// Quality in words: equal neighbours together.
function cWords(pt,a){if(a.every(n=>n===a[0])) return T(`Q ${a[0]} auf jedem Platz`,`Q ${a[0]} in every slot`);
  const by=new Map(); pt.slots.forEach(([n],i)=>{if(!by.has(a[i])) by.set(a[i],[]); by.get(a[i]).push(n);}); return [...by].map(([q,n])=>`${n.join(' + ')} Q ${q}`).join(' · ');}
const cVals=(pt,a)=>cProps(pt).filter(p=>Math.abs(cVal(pt,a,p)-(cPct(p)?0:pt.base[p]||0))>.004).map(p=>`${cName(p)} <b>${cTxt(p,cVal(pt,a,p))}</b>`).join(' · ');

/* form: the green values, or the quality per slot; both write the hidden quality field */
let ISPLIT=false;   // the form takes pieces off a stack (data-icraft) instead of changing the whole entry
function craftField(k,q){const pt=cPart(k), a=cList(pt,q)||null, ps=cProps(pt), has=a&&cStr(a);
  return `<fieldset class="lb-craft" data-ck="${esc(k)}"><legend>🛠 ${T('Gecraftet? Werte am Teil','Crafted? Values of the part')}</legend>
    <p class="note">${T('Tipp die grünen Zahlen ab, die das Spiel unten am Teil zeigt. Was dort nicht steht, lass leer. Gekaufte Teile: alles leer.','Type the green numbers the game shows at the bottom of the part. Leave empty what is not listed there. Bought parts: leave everything empty.')}</p>
    ${ps.map(p=>`<label class="lb-f">${cName(p)}<small>${cPct(p)?T('Änderung in %, normal 0','change in %, normal 0'):T('normal','normal')+' '+cTxt(p,pt.base[p]||0)}</small><input data-cv="${p}" inputmode="decimal" autocomplete="off" maxlength="16" value="${has?cTxt(p,cVal(pt,a,p)).replace(/[^\d.,+-]/g,''):''}"></label>`).join('')}
    <p class="lb-cres" id="lb-cres" role="status">${has?cFound(pt,a):''}</p>
    <details><summary>${T('Lieber die Qualität je Materialplatz eintragen','Enter the quality per material slot instead')}</summary><div class="lb-cslots">
      ${pt.slots.map(([n],i)=>`<label class="lb-f">${esc(n)}<small>${esc(pt.mats[i])}</small><input data-cs="${i}" inputmode="numeric" autocomplete="off" maxlength="5" placeholder="${CQ0}" value="${has?a[i]:''}"></label>`).join('')}
      <button type="button" class="btn" data-csame>${T('Ersten Wert für alle','First value for all')}</button></div></details>
    <input type="hidden" id="lb-iq" value="${esc(q||'')}"></fieldset>`;}
const cFound=(pt,a)=>`✓ ${T('Erkannt','Recognised')}: ${esc(cWords(pt,a))}`;
function craftInput(t){const f=t.closest('.lb-craft'); if(!f) return; const pt=cPart(f.dataset.ck), out=$l('cres'), iq=$l('iq'); if(!pt) return;
  const vs=[...f.querySelectorAll('[data-cv]')], ss=[...f.querySelectorAll('[data-cs]')]; let a, bad='';
  for(const i of [...vs,...ss]){i.classList.remove('bad'); i.removeAttribute('aria-invalid');}
  const fail=(i,m)=>{i.classList.add('bad'); i.setAttribute('aria-invalid','true'); bad=bad||m;};
  if(t.matches('[data-cs]')||t.matches('[data-csame]')){
    if(t.matches('[data-csame]')) for(const i of ss) i.value=ss[0].value;
    a=ss.map(i=>{const s=i.value.trim(); if(!s) return CQ0; const n=parseInt(s.replace(/\D+/g,''),10); if(!(n>=1&&n<=1000)){fail(i,T('Die Qualität liegt zwischen 1 und 1000.','The quality lies between 1 and 1000.')); return CQ0;} return n;});
    if(!bad){const any=ss.some(i=>i.value.trim()); for(const i of vs) i.value=any?cTxt(i.dataset.cv,cVal(pt,a,i.dataset.cv)).replace(/[^\d.,+-]/g,''):'';}
  } else {const given={}; for(const i of vs){const p=i.dataset.cv, v=cParse(i.value,pt.base[p],cPct(p)); if(v==null) continue; const [lo,hi]=cRange(pt,p), x=cTol(pt,p);
      if(!(v>=lo-x&&v<=hi+x)) fail(i,T(`${cName(p)}: Möglich sind ${cTxt(p,lo)} bis ${cTxt(p,hi)}.`,`${cName(p)}: ${cTxt(p,lo)} to ${cTxt(p,hi)} is possible.`)); else given[p]=v;}
    const r=cSolve(pt,given); a=r.a;
    if(!bad&&r.off.length) for(const p of r.off) fail(vs.find(i=>i.dataset.cv===p),T('Diese Werte passen nicht zusammen. Prüf die Zahlen am Teil.','These values do not go together. Check the numbers at the part.'));
    if(!bad) ss.forEach((i,n)=>{i.value=Object.keys(given).length?a[n]:'';});}
  const q=bad?'':cStr(a); iq.value=q; iq.dataset.bad=bad; out.classList.toggle('bad',!!bad); out.innerHTML=bad?'⚠ '+esc(bad):q?cFound(pt,a):'';}

/* where the pieces are fitted: written by the component planner (scsk_kp.sit = {ship: {slot: [class, quality, slot DE, slot EN]}}) */
let SIT=null;
function sitRead(){SIT=new Map(); let o=null; try{o=JSON.parse(localStorage.getItem('scsk_kp')||'null');}catch(e){} const fl=fleetAll();
  for(const id in o&&o.sit||{}){const f=fl.find(x=>x.id===id); if(!f) continue; for(const s of Object.values(o.sit[id]||{})) if(Array.isArray(s)){const k=lc(s[0])+'|'+s[1]; if(!SIT.has(k)) SIT.set(k,[]); SIT.get(k).push(`${fleetName(f)} · ${T(s[2],s[3])}`);}}}
const sitOf=y=>(SIT||sitRead(),SIT.get(lc(y.k)+'|'+cKey(y))||[]);
// Quality cell of the tables: for a single piece its values, where it is fitted and whether it is out of the storage.
function craftCell(y){const pt=cPart(y.k), a=cOf(y); if(!a) return ''; const sit=sitOf(y);
  return `<span class="lb-iq" title="${esc(cWords(pt,a))}">🛠 Q ${esc(cStr(a)||CQ0)}</span><span class="lb-cval">${cVals(pt,a)}</span>${y.o?`<span class="lb-cval">🔧 ${T('nicht im Lager: eingebaut oder dabei','not in storage: fitted or carried')}</span>`:''}${sit.length?`<span class="lb-cval">🚀 ${T('eingesetzt in','fitted in')}: ${esc(sit.join(', '))}</span>`:''}`;}
const craftBtn=r=>!r.x.q&&(cPart(r.x.k)||cPart(kByName(r.x.n)?.[0]))?`<button type="button" class="btn" data-icraft="${r.i}" aria-label="${esc(T('Gecraftet, Werte eintragen','Crafted, enter values')+': '+r.x.n)}">🛠 ${T('Gecraftet','Crafted')}</button>`:'';

/* moves from the log: which piece was it? */
// Pieces of a class at a place, by quality ('' = bought or without values): key -> count.
function cKinds(l,c){const m=new Map(); for(const y of S.items) if(y.l===l&&!y.o&&lc(y.k)===lc(c)) m.set(cKey(y),(m.get(cKey(y))||0)+y.c); return m;}
const cOut=c=>S.items.filter(y=>y.o&&lc(y.k)===lc(c));
const cLbl=(c,q)=>{const pt=cPart(c), a=cList(pt,q); return q?`Q ${q}${a?' · '+cVals(pt,a).replace(/<\/?b>/g,''):''}`:T('ohne eingetragene Werte','without entered values');};
// Questions of an event: per piece the choices. Out: several different pieces lie there and not all leave. In: single pieces are out.
function cAsk(e,l){if(!l||e.kind!=='out'&&e.kind!=='in') return []; const r=[];
  for(const [c,n] of e.kind==='out'?iAll(e):e.it){
    if(e.kind==='out'){const m=cKinds(l,c), tot=[...m.values()].reduce((a,b)=>a+b,0); if(m.size<2||n>=tot) continue;
      for(let i=0;i<n;i++) r.push({c,i,opts:[...m].map(([q,k])=>[q||'-',`${cLbl(c,q)}${k>1?` (${k}×)`:''}`])});}
    else{const os=cOut(c), tot=os.reduce((a,y)=>a+y.c,0); for(let i=0;i<Math.min(n,tot);i++) r.push({c,i,opts:[...os.map(y=>[cKey(y),cLbl(c,cKey(y))]),['-',T('ein anderes Stück','another piece')]].filter((o,j,all)=>all.findIndex(x=>x[0]===o[0])===j)});}}
  return r;}
const cPick=(e,c,i)=>((IED[e.k]||{}).cr||{})[lc(c)+'|'+i]||'';
// More pieces of one kind picked than lie there.
function cOver(e,l){const by={}; for(const a of cAsk(e,l)){const v=cPick(e,a.c,a.i); if(v) (by[lc(a.c)]=by[lc(a.c)]||{})[v]=((by[lc(a.c)]||{})[v]||0)+1;}
  return Object.entries(by).some(([c,m])=>Object.entries(m).some(([v,n])=>{if(e.kind==='in') return v!=='-'&&n>cOut(c).filter(y=>cKey(y)===v).reduce((a,y)=>a+y.c,0); return n>(cKinds(l,c).get(v==='-'?'':v)||0);}));}
const cOpen=(e,l)=>cAsk(e,l).some(a=>!cPick(e,a.c,a.i))||cOver(e,l);
function cAskHtml(e,l){const ask=cAsk(e,l); if(!ask.length) return '';
  return `<p class="lb-need">${e.kind==='out'?T('Welches Stück war es? Hier liegen verschiedene. Ein gecraftetes bleibt mit seinen Werten als „eingebaut oder dabei“ im Inventar.','Which piece was it? Different ones lie here. A crafted one stays in the inventory with its values as “fitted or carried”.')
      :T('Kommt ein gecraftetes Stück zurück, das als „eingebaut oder dabei“ geführt wird?','Is a crafted piece coming back that is listed as “fitted or carried”?')}${cOver(e,l)?' <b>'+T('So viele davon gibt es nicht.','There are not that many of them.')+'</b>':''}</p>`
    +ask.map(a=>`<label>${esc(clsName(a.c))}${ask.length>1?` ${a.i+1}`:''}<select data-icr="${esc(e.k)}" data-c="${esc(lc(a.c))}" data-i="${a.i}"><option value="">${T('bitte wählen','please choose')}</option>${a.opts.map(([v,t])=>`<option value="${esc(v)}"${cPick(e,a.c,a.i)===v?' selected':''}>${esc(t)}</option>`).join('')}</select></label>`).join('');}
// Put pieces into a storage (l) or mark them as out of it (o), joined with an equal entry.
function cPut(y,n,l,o){const z=S.items.find(z=>z.l===l&&!z.o===!o&&lc(z.k)===lc(y.k)&&cKey(z)===cKey(y)&&isCr(z)); if(z) z.c+=n; else{const w={...y,c:n,l}; if(o) w.o=1; else delete w.o; S.items.push(w);}}
// Take n pieces of a class out of a storage: the picked ones first, then bought ones, crafted ones last; crafted ones stay listed.
function takeOff(l,c,n,e){let rest=n; const here=()=>S.items.filter(y=>y.l===l&&!y.o&&y.c>0&&lc(y.k)===lc(c));
  const off=(y,d)=>{y.c-=d; rest-=d; if(isCr(y)) cPut(y,d,l,true);};
  if(e) for(let i=0;i<n&&rest;i++){const v=cPick(e,c,i); if(!v) continue; const y=here().find(y=>cKey(y)===(v==='-'?'':v)); if(y) off(y,1);}
  for(const y of here().sort((a,b)=>isCr(a)-isCr(b))){const d=Math.min(y.c,rest); if(d>0) off(y,d); if(!rest) break;}}
// Crafted pieces that came back: from "out" to the storage. Returns the rest of the event's items.
function cBack(e,l){return e.it.map(([c,n])=>{let k=0; for(const a of cAsk(e,l).filter(a=>lc(a.c)===lc(c)).map(a=>cPick(e,c,a.i))){if(!a||a==='-') continue;
    const y=cOut(c).find(y=>cKey(y)===a&&y.c>0); if(!y) continue; y.c--; k++; cPut(y,1,l,false);} return [c,n-k];}).filter(p=>p[1]>0);}
// In the cockpit the inventory may not be on the page right now; it reads the labels anew when it is shown.
const sitNew=()=>{SIT=null; if(MODE==='items'&&$l('mid')) render();};
window.addEventListener('sc:einbau',sitNew);
window.addEventListener('storage',e=>{if(e.key==='scsk_kp') sitNew();});
"""
