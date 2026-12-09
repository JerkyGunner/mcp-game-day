import json,sys
gd=open('/home/claude/combine/gameday.html',encoding='utf-8').read()
cr=open('/home/claude/combine/crisis.html',encoding='utf-8').read()
def R(src,old,new,count=1):
    n=src.count(old)
    if n!=count: sys.exit(f'expected {count} got {n}: {old[:80]!r}')
    return src.replace(old,new)
# ---------- Crisis Roller: send-to-Game-Day button ----------
cr=R(cr,'<button id="copyTxt" type="button">Copy as text</button>',
 '<button id="copyTxt" type="button">Copy as text</button>\n    <button id="toGD" type="button" class="send" hidden>Play this in Game Day</button>')
cr=R(cr,'.hint{color:var(--mute);font-size:14px}',
 '.hint{color:var(--mute);font-size:14px}\n.send{background:var(--ink);color:var(--bg);border-color:var(--ink)}')
cr=R(cr,"document.addEventListener('keydown',e=>{if(e.key===' '",
 "if(window.parent!==window){$('toGD').hidden=false;$('toGD').onclick=()=>{window.parent.postMessage({type:'mcp-play-mission',s:st.s,e:st.e,t:st.t,at:new Date().toISOString()},'*');say('Sent to Game Day.')}}\n"
 "document.addEventListener('keydown',e=>{if(e.key===' '")
# ---------- Game Day: tabs ----------
gd=R(gd,'#rrFrame{display:block;','#rrFrame,#crFrame{display:block;')
gd=R(gd,'<button type="button" class="apptab" data-tab="rr" aria-selected="false">Roster Roulette</button></nav>',
 '<button type="button" class="apptab" data-tab="rr" aria-selected="false">Roster Roulette</button><button type="button" class="apptab" data-tab="cr" aria-selected="false">Crisis Roller</button></nav>')
gd=R(gd,'<div id="rrView" hidden><iframe id="rrFrame" title="Roster Roulette"></iframe></div>',
 '<div id="rrView" hidden><iframe id="rrFrame" title="Roster Roulette" allow="clipboard-write"></iframe></div>\n<div id="crView" hidden><iframe id="crFrame" title="Crisis Roller" allow="clipboard-write"></iframe></div>')
gd=R(gd,"  document.getElementById('rrView').hidden = t !== 'rr';\n",
 "  document.getElementById('rrView').hidden = t !== 'rr';\n  document.getElementById('crView').hidden = t !== 'cr';\n")
gd=R(gd,"  if(t === 'rr'){ const fr = document.getElementById('rrFrame'); if(!fr.getAttribute('srcdoc')) fr.setAttribute('srcdoc', RR_SRC); }\n",
 "  if(t === 'rr'){ const fr = document.getElementById('rrFrame'); if(!fr.getAttribute('srcdoc')) fr.setAttribute('srcdoc', RR_SRC); }\n  if(t === 'cr'){ const fr = document.getElementById('crFrame'); if(!fr.getAttribute('srcdoc')) fr.setAttribute('srcdoc', CR_SRC); }\n")
gd=R(gd,'/* ===================== APP TABS: Game Day and Roster Roulette =====================','/* ===================== APP TABS: Game Day, Roster Roulette and Crisis Roller =====================')
# ---------- Game Day: rolled mission ----------
gd=R(gd,"theirPick:null, mine:'si', threat:null, leader:null, squad:null};","theirPick:null, mine:'si', threat:null, leader:null, squad:null, rolled:null};")
gd=R(gd,"function derive(){\n",
"""/* A mission sent from the Crisis Roller tab: both crises and the Threat are fixed. */
function rolledOk(){ const r = st.rolled; return r && CRISES[r.s] && CRISES[r.e] && CRISES[r.s].type==='S' && CRISES[r.e].type==='E' && Number.isInteger(r.t) && r.t>=15 && r.t<=20 ? r : null; }
function derive(){
  const R = rolledOk();
  if(R){
    const mine = R.s, theirs = R.e, ids = [mine, theirs], threat = R.t;
    const sig = leaderSignals(threat, ids);
    const leader = leaderIds().includes(st.leader) ? st.leader : sig.rec;
    const rs = recSquad(threat, leader, mine, theirs);
    const squad = sortSq(st.squad || rs.squad);
    return {theirsRec:theirs, theirs, mine, ids, cands:[threat], youChoose:false, tRec:null, threat, sig, leader, rs, squad, custom:!!st.squad, rolled:R};
  }
""")
gd=R(gd,"""  document.getElementById('s2').innerHTML = st.prio ? mineHtml : theirsHtml;
  document.getElementById('s3').innerHTML = st.prio ? theirsHtml : mineHtml;
""","""  if(d.rolled){
    const r = d.rolled, when = r.at && !isNaN(new Date(r.at)) ? new Date(r.at).toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}) : '';
    document.getElementById('s2').innerHTML = `
      <h2><span class="num">2</span>Rolled mission</h2>
      <div class="advice"><b>${esc(CRISES[r.s].n)}</b> and <b>${esc(CRISES[r.e].n)}</b> at Threat ${r.t}, sent from the Crisis Roller${when ? ` (${esc(when)})` : ''}. Both crises and the Threat are set, so there’s nothing to pick.</div>
      <div class="row"><button type="button" class="linkbtn" data-act="openCR">Roll another</button><span class="note">·</span><button type="button" class="linkbtn" data-act="unroll">Go back to drawing crises</button></div>`;
    document.getElementById('s3').innerHTML = `
      <h2><span class="num">3</span>The two crises</h2>
      <div class="opts">${[r.s, r.e].map(k=>{ const c=cd(k); return `<div class="opt"><span class="top"><span class="name">${esc(c.n)}</span></span>
        <span class="meta">${c.type==='S'?'Secure':'Extraction'} · Threat ${c.t} · ${rec2(c)}</span><span>${verdPill(k)}</span></div>`; }).join('')}</div>`;
  } else {
    document.getElementById('s2').innerHTML = st.prio ? mineHtml : theirsHtml;
    document.getElementById('s3').innerHTML = st.prio ? theirsHtml : mineHtml;
  }
""")
gd=R(gd,"${d.cands.length===1 ? `Both cards are","${d.rolled ? `Rolled at Threat ${d.threat}, so there’s no choice.` : d.cands.length===1 ? `Both cards are")
gd=R(gd,"${k===d.mine?'your card':'their card'}","${d.rolled?'rolled mission':k===d.mine?'your card':'their card'}")
gd=R(gd,'    <div class="field"><span class="label">Do you have priority?</span>',
 """    ${st.casual && !d.rolled ? `<p class="note">Want a random mission? <button type="button" class="linkbtn" data-act="openCR">Roll one on the Crisis Roller</button> and send it here.</p>` : ''}
    <div class="field"><span class="label">Do you have priority?</span>""")
gd=R(gd,"  else if(act==='openRR'){ showTab('rr'); return; }\n",
 "  else if(act==='openRR'){ showTab('rr'); return; }\n  else if(act==='openCR'){ showTab('cr'); return; }\n  else if(act==='unroll'){ st.rolled=null; clearFrom(1); }\n")
gd=R(gd,"  if(act==='aff'){ st = {...DEFAULT, aff:s.value, oppLeaders:[]}; }","  if(act==='aff'){ st = {...DEFAULT, aff:s.value, oppLeaders:[], rolled:st.rolled, casual:st.casual}; }")
gd=R(gd,"st = {...DEFAULT, aff: 'locked', opp: st.opp, casual: st.casual, prio: st.prio};","st = {...DEFAULT, aff: 'locked', opp: st.opp, casual: st.casual, prio: st.prio, rolled: st.rolled};")
gd=R(gd,"""window.addEventListener('message', e => {
  const fr = document.getElementById('rrFrame');""","""window.addEventListener('message', e => {
  const fr = document.getElementById('crFrame');
  if(!fr || e.source !== fr.contentWindow) return;
  const m = e.data;
  if(!m || m.type !== 'mcp-play-mission') return;
  st.rolled = {s:String(m.s), e:String(m.e), t:Number(m.t), at:String(m.at || '')};
  if(!rolledOk()){ st.rolled = null; return; }
  st.casual = true; clearFrom(1);
  showTab('gd'); render();
});
window.addEventListener('message', e => {
  const fr = document.getElementById('rrFrame');""")
# embed CR
crs=json.dumps(cr,ensure_ascii=False).replace('<','\\u003c')
i=gd.index('const RR_SRC'); j=gd.index('\n',i)
gd=gd[:j+1]+'/* Crisis Roller runs in its own frame too (its full page is embedded here) and posts\n   {type:\'mcp-play-mission\', s, e, t, at} when you send a mission to Game Day. */\nconst CR_SRC = '+crs+';\n'+gd[j+1:]
open('/home/claude/combine/index.html','w',encoding='utf-8').write(gd)
print('built',len(gd))
# ---------- Game Day: Deployment step ----------
gd=open('/home/claude/combine/index.html',encoding='utf-8').read()
maps=json.load(open('/home/claude/combine/jarvis_maps.json'))
def val(s):
    side,parts=s.split('_',1)
    v=sum(2*int(p[1:]) for p in parts.split('+'))
    return side,v
conv={}
for L,pts in maps.items():
    out=[]
    for a,b in pts:
        p={}
        for s in (a,b):
            side,v=val(s)
            if side=='T': p['y']=v
            elif side=='B': p['y']=36-v
            elif side=='L': p['x']=v
            else: p['x']=36-v
        out.append([p['x'],p['y']])
    conv[L]=out
cmap=json.load(open('/home/claude/combine/cmap.json'))
js=open('/home/claude/combine/deploy.js',encoding='utf-8').read().replace('__MAPS__',json.dumps(conv,separators=(',',':'))).replace('__CMAP__',json.dumps(cmap,separators=(',',':')))
css="""
.dwrap{display:grid;gap:6px;justify-items:center}
.dmap{width:100%;max-width:380px;height:auto;display:block}
.dBoard{fill:var(--bg);stroke:var(--line);stroke-width:.15}
.dTheirs{fill:var(--bad-soft)}.dYours{fill:var(--accent-soft)}
.dMid{stroke:var(--muted);stroke-width:.12;stroke-dasharray:.6 .5}.dLane{stroke:var(--line);stroke-width:.1}
.dtS{fill:var(--ink)}.dtE{fill:var(--accent)}
.dLine{stroke:var(--muted);stroke-width:.14;stroke-dasharray:.5 .4}
.dPair{stroke:var(--accent);stroke-width:.4}
.dMark{fill:var(--surface);stroke:var(--ink);stroke-width:.18}.dMark.lead{stroke:var(--accent);stroke-width:.35}
.dNum{font:700 1.5px var(--body);fill:var(--ink);text-anchor:middle}
.dEdge{font:600 1.4px var(--body);fill:var(--muted);text-anchor:middle}
.dkey{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;color:var(--muted)}.dkey span{display:inline-flex;align-items:center;gap:5px}
.dk{width:14px;height:14px}
.dplan{margin:0;padding-left:0;list-style:none;display:grid;gap:6px;font-size:14px}
.dplan li{border:1px solid var(--line);border-radius:8px;padding:8px 10px;background:var(--bg)}
"""
gd=R(gd,'</style>\n</head>',css+'</style>\n</head>')
gd=R(gd,'  <section class="step" id="s7"></section>\n','  <section class="step" id="s7"></section>\n  <section class="step" id="s8d"></section>\n')
gd=R(gd,'<h2><span class="num">8</span>Crisis and matchup notes</h2>','<h2><span class="num">9</span>Crisis and matchup notes</h2>')
gd=R(gd,'<h2><span class="num">9</span>Their leaders and characters</h2>','<h2><span class="num">10</span>Their leaders and characters</h2>')
gd=R(gd,'  // 8 Notes\n','  // 8 Deployment\n  document.getElementById(\'s8d\').innerHTML = deployHtml(d);\n\n  // 9 Notes\n')
gd=R(gd,'\nfunction render(){\n','\n'+js+'\nfunction render(){\n')
open('/home/claude/combine/index.html','w',encoding='utf-8').write(gd)
print('deployment added',len(gd))
# ---------- Game Day: minimisable steps ----------
gd=open('/home/claude/combine/index.html',encoding='utf-8').read()
gd=R(gd,'</style>\n</head>','''.step h2 .stog{margin-left:auto;align-self:center;flex:none;display:inline-flex;align-items:center;justify-content:center;min-width:44px;min-height:36px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--muted);font:600 13px var(--body);padding:0 10px;cursor:pointer}
.step h2 .stog:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.step.min{padding-block:10px;gap:0}
.step.min > :not(h2){display:none}
.step.min h2{font-size:19px;color:var(--muted)}
.steptools{display:flex;gap:6px 12px;flex-wrap:wrap;font-size:13.5px}
</style>
</head>''')
gd=R(gd,'    <p id="fignote"></p>\n','    <p id="fignote"></p>\n    <div class="steptools"><button type="button" class="linkbtn" id="minAll">Minimise all steps</button><button type="button" class="linkbtn" id="maxAll">Show all steps</button></div>\n')
gd=R(gd,"""  document.getElementById('foot').textContent = `Source: ${A.source} Card text is not reproduced; check the card when in doubt.`;
  save();
}
""","""  document.getElementById('foot').textContent = `Source: ${A.source} Card text is not reproduced; check the card when in doubt.`;
  stepToggles();
  save();
}

/* ---------- Minimising steps: which ones are closed is remembered in this browser ---------- */
let MIN_STEPS;
try { MIN_STEPS = new Set(JSON.parse(localStorage.getItem('mcp-gameday-min') || '[]')); } catch(e){ MIN_STEPS = new Set(); }
function saveMin(){ try { localStorage.setItem('mcp-gameday-min', JSON.stringify([...MIN_STEPS])); } catch(e){} }
function stepToggles(){
  document.querySelectorAll('#gdView .step').forEach(sec => {
    const h = sec.querySelector('h2'); if(!h) return;
    const closed = MIN_STEPS.has(sec.id);
    sec.classList.toggle('min', closed);
    let b = h.querySelector('.stog');
    if(!b){ b = document.createElement('button'); b.type = 'button'; b.className = 'stog'; h.appendChild(b); }
    b.textContent = closed ? 'Show' : 'Hide';
    b.setAttribute('aria-expanded', String(!closed));
    b.setAttribute('aria-label', (closed ? 'Show ' : 'Hide ') + h.textContent.replace(/(Show|Hide)$/, '').trim());
  });
}
document.addEventListener('click', e => {
  const b = e.target.closest('.stog');
  if(b){ const id = b.closest('.step').id; MIN_STEPS.has(id) ? MIN_STEPS.delete(id) : MIN_STEPS.add(id); saveMin(); stepToggles(); return; }
  if(e.target.closest('#minAll')){ document.querySelectorAll('#gdView .step').forEach(s => MIN_STEPS.add(s.id)); saveMin(); stepToggles(); }
  else if(e.target.closest('#maxAll')){ MIN_STEPS.clear(); saveMin(); stepToggles(); }
});
""")
open('/home/claude/combine/index.html','w',encoding='utf-8').write(gd)
print('minimise added',len(gd))
exec(open('/home/claude/analysis_stage.py',encoding='utf-8').read())
exec(open('/home/claude/roles_stage.py',encoding='utf-8').read())
exec(open('/home/claude/cards_stage.py',encoding='utf-8').read())
exec(open('/home/claude/gems_stage.py',encoding='utf-8').read())
exec(open('/home/claude/meters_stage.py',encoding='utf-8').read())
exec(open('/home/claude/horsemen_stage.py',encoding='utf-8').read())
exec(open('/home/claude/leader_stage.py',encoding='utf-8').read())
