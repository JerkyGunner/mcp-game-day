# ---------- Game Day: Infinity Gems (8 Dec 2026) ----------
# Runs after cards_stage.py (same globals: FIELD, KEYFIX, METR, norm, gen, numbers, R). Sources:
#   /home/claude/chars/field_gem_rows.json   every legal gem loadout of the 12 bearers, from the duel (field/fieldsim.py)
# Gem card text: Jarvis Protocol (read 8 Dec 2026). Rulebook Appendix C: a gem adds its Threat; the bearer gains 1 more Power
# each Power Phase per gem; one of each gem per roster. Thanos and Adam Warlock may carry 2 (Being of Immeasurable Power).
import json
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
GROWS = json.load(open('/home/claude/chars/field_gem_rows.json'))

GEM_INFO = {   # paraphrased from the gem cards
    'mind': {'n': 'Mind Gem', 't': 1, 'x': 'Once a turn, 2 Power: advance an enemy within Range 3 a Short move.'},
    'power': {'n': 'Power Gem', 't': 1, 'x': 'Gains 2 extra Power each Power Phase instead of 1.'},
    'reality': {'n': 'Reality Gem', 't': 1, 'x': '1 Power, after rolling attack, defence or dodge dice: one failure counts as a critical (so it adds a die).'},
    'soul': {'n': 'Soul Gem', 't': 1, 'x': 'Gains 1 Power after an enemy within Range 4 uses an active or reactive superpower.'},
    'space': {'n': 'Space Gem', 't': 1, 'x': 'Once a turn, 2 Power: place itself or an ally within Range 3 up to Range 2 away.'},
    'time': {'n': 'Time Gem', 't': 1, 'x': '2 Power, when attacking, after modifying dice: both sides reroll every die.'},
    'bonded-soul': {'n': 'Bonded Soul', 't': 0, 'x': 'When a non-Grunt character is Dazed or KO’d: gain 1 Power, heal 1 or remove a condition. It and allies within Range 4 can’t lose Power to enemy effects.'},
}
BEARERS = {'adam-warlock': ['bonded-soul', 'mind', 'power', 'reality', 'space', 'time'], 'black-swan': ['power'],
           'corvus-glaive': ['reality', 'time'], 'doctor-strange': ['soul', 'time'], 'ebony-maw': ['mind', 'space'],
           'loki-god-of-mischief': ['mind', 'space'], 'moondragon': ['mind'], 'namor-the-submariner': ['time'],
           'ronan-the-accuser': ['power'], 'star-lord': ['power'], 'supergiant': ['soul'],
           'thanos-the-mad-titan': ['mind', 'power', 'reality', 'soul', 'space', 'time']}
TWO = {'thanos-the-mad-titan', 'adam-warlock'}; FREE = {'thanos-the-mad-titan'}

# Game Day's own name for each bearer (the key its roles and numbers use)
m = re.search(r'const CHAR_NUMS = (\{.*?\});\n', gd); GD_NAMES = list(json.loads(m.group(1)).keys())
keyof = {norm(k): k for k in GD_NAMES}
BYS = {r['slug']: r for r in FIELD}
GB = {}
for slug, g in BEARERS.items():
    r = BYS[slug]; key = KEYFIX.get(slug) or keyof.get(norm(METR.get(slug, r['name']))) or r['name']
    GB[key] = {'s': slug, 'g': g, 'two': slug in TWO, 'free': slug in FREE, 'card': r['name']}
LO = {}
for r in GROWS:
    st_, wk_ = gen(r)
    LO[r['slug']] = {'t': r['threat'], 'j': r['job'] + (' · ' + r['traits'] if r['traits'] else ''), 'why': r['job_why'], 'st': st_, 'wk': wk_,
                     'num': dict(numbers(r), gem7=r['threat'] >= 7), 'n': r['name'],
                     'cn': [r['tough_real_pct'], r['damage_real_pct'], r['weakest_to'][0], r['tough_real'], r['damage_real'], r['damage_extra'], r['threat'],
                            int(r['zone']), int(r['retaliate']), r['tough_burst_pct'], int(r['heals']), r['conds_real'], r['inflicts'], r['mobility_pct'],
                            r['carry_pct'], r['obj_tricks'], r['obj_extract_pct'], r['obj_secure_pct'], r['control_pct'], r['support']]}
print('gems stage:', len(GB), 'bearers,', len(LO), 'loadouts')

GEM_JS = r'''
/* ===================== INFINITY GEMS (8 Dec 2026) =====================
   Each legal loadout of the 12 bearers was run through the duel as its own card (extra Power, Reality and Time on the dice,
   Soul and Bonded Soul as Power and healing; Mind and Space in control, mobility and support) and ranked against characters
   at its new Threat. Choosing gems changes a character's Threat, job, traits and numbers everywhere in Game Day. */
const GEM_INFO = __INFO__;
const GEM_LO = __LO__;
const GEM_BEARERS = new Map(Object.entries(__GB__).map(([n, v]) => [OC_NORM(n), Object.assign(v, {gdn: n})]));
const GEM_BY_SLUG = new Map([...GEM_BEARERS.values()].map(b => [b.s, b]));
function gemCanon(b, gems){ return b.g.filter(x => (gems || []).includes(x)); }
function gemKey(b, gems){ const g = gemCanon(b, gems); return g.length ? b.s + '+' + g.join('+') : null; }
function gemCost(gems){ return (gems || []).reduce((t, g) => t + ((GEM_INFO[g] || {}).t || 0), 0); }
function gemNames(gems){ return (gems || []).map(g => GEM_INFO[g].n).join(' and '); }
/* Gems on a character, by name: your roster's (st.gems, by roster key) first, then theirs (st.oppGems, by name). */
function gemPickFor(name){
  const k = OC_NORM(name);
  if(typeof A !== 'undefined' && A && st.gems) for(const [ck, g] of Object.entries(st.gems)) if(A.chars[ck] && OC_NORM(A.chars[ck].n) === k && g && g.length) return g;
  return ((st.oppGems || {})[k]) || [];
}
function gemLoFor(name){ const b = GEM_BEARERS.get(OC_NORM(name)); if(!b) return null; const key = gemKey(b, gemPickFor(name)); return key ? GEM_LO[key] : null; }
function charT(k){ return A.chars[k].t + gemCost((st.gems || {})[k]); }
/* A picker: one select per gem slot. used = gems already taken by other characters (one of each per roster). */
function gemSelects(b, cur, used, attr){
  const slots = b.two ? 2 : 1, out = [];
  for(let i = 0; i < slots; i++){
    const mine = cur[i] || '';
    const opts = ['<option value="">' + (i ? 'No second gem' : 'No gem') + '</option>'].concat(b.g.map(g => {
      const taken = (used.includes(g) || cur.some((x, j) => j !== i && x === g)) && g !== mine;
      return `<option value="${g}"${g === mine ? ' selected' : ''}${taken ? ' disabled' : ''}>${GEM_INFO[g].n} (+${GEM_INFO[g].t} Threat)${taken ? ' · taken' : ''}</option>`;
    }));
    if(i && !cur[0]) break;
    out.push(`<select ${attr} data-slot="${i}" aria-label="${i ? 'Second' : 'First'} Infinity Gem">${opts.join('')}</select>`);
  }
  return out.join(' ');
}
function gemEffects(gems, b){
  return (gems || []).map(g => `<li><b>${GEM_INFO[g].n}</b>: ${jtEsc(GEM_INFO[g].x)}</li>`).join('')
    + ((gems || []).length ? `<li>Every gem: 1 extra Power each Power Phase.${b && b.free ? ' Thanos with Death’s Agenda (Black Order) uses gem superpowers without paying Power; his numbers assume it.' : ''}</li>` : '');
}
function gemSetSlot(arr, slot, v){
  const a = (arr || []).slice(); if(v) a[slot] = v; else a.splice(slot, slot ? 1 : 2);
  return a.filter(Boolean).filter((x, i, s) => s.indexOf(x) === i);
}
/* Step 6: gems for your roster's bearers */
function gemRosterHtml(){
  const ks = A.order.filter(k => GEM_BEARERS.has(OC_NORM(A.chars[k].n)));
  if(!ks.length) return '';
  const all = ks.flatMap(k => (st.gems || {})[k] || []);
  return `<div class="field gems"><span class="label">Infinity Gems (chosen with your roster; one of each gem per roster)</span>
    ${ks.map(k => { const b = GEM_BEARERS.get(OC_NORM(A.chars[k].n)), cur = (st.gems || {})[k] || [], lo = gemLoFor(A.chars[k].n);
      return `<div class="gemrow"><b>${esc(A.chars[k].n)}</b> ${gemSelects(b, cur, all.filter(g => !cur.includes(g)), `data-gem="${k}"`)}
        ${lo ? `<span class="note">Threat ${lo.t} · ${jtHtml(jtParse(lo.j, true))}</span><ul class="gemfx">${gemEffects(cur, b)}</ul>` : ''}</div>`; }).join('')}
  </div>`;
}
document.addEventListener('change', e => {
  const s = e.target;
  if(s.dataset && s.dataset.gem){ st.gems = {...(st.gems || {}), [s.dataset.gem]: gemSetSlot((st.gems || {})[s.dataset.gem], +s.dataset.slot, s.value)}; save(); render(); }
  else if(s.dataset && s.dataset.oppgem){ const k = OC_NORM(s.dataset.oppgem); st.oppGems = {...(st.oppGems || {}), [k]: gemSetSlot((st.oppGems || {})[k], +s.dataset.slot, s.value)}; save(); render(); }
  else if(s.dataset && s.dataset.chgem){ CH.gems = {...CH.gems, [s.dataset.chgem]: gemSetSlot(CH.gems[s.dataset.chgem], +s.dataset.slot, s.value)}; chRender(); }
});
'''

GEM_CSS = '''
.gems .gemrow{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin:6px 0}
.gems select,.oc select,.chc select{width:auto;max-width:100%;font:inherit;font-size:13px;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--ink)}
.gemfx{margin:2px 0 0;padding-left:18px;font-size:13px;flex-basis:100%}
.gempick{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:13px}
'''

i = gd.index('</style>'); gd = gd[:i] + GEM_CSS + gd[i:]
js = (GEM_JS.replace('__INFO__', json.dumps(GEM_INFO, ensure_ascii=False))
            .replace('__LO__', json.dumps(LO, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c'))
            .replace('__GB__', json.dumps(GB, ensure_ascii=False)))
# in the first script, right after OC_NORM: Game Day's first render (same script) already needs charT and the pickers
k = gd.index('\n', gd.index('const OC_NORM')) + 1
gd = gd[:k] + js + '\n' + gd[k:]

# jobs, traits and numbers follow the gems chosen
gd = R(gd, "function ocRole(name){\n  const v = ROLE_MAP.get(OC_NORM(name)); return v ? jtRole(v) : null;\n}",
          "function ocRole(name){\n  const lo = typeof gemLoFor === 'function' ? gemLoFor(name) : null; if(lo){ const r = jtRole([lo.j, 'j']); r.gem = true; return r; }\n  const v = ROLE_MAP.get(OC_NORM(name)); return v ? jtRole(v) : null;\n}")
gd = R(gd, "function charNums(name){ const v = NUM_MAP.get(OC_NORM(name));",
          "function charNums(name){ const lo = typeof gemLoFor === 'function' ? gemLoFor(name) : null; const v = lo ? lo.cn : NUM_MAP.get(OC_NORM(name));")

# loadouts at Threat 7+ are ranked against every Threat 6+ card (none costs 8 or 9): say so instead of "Among Threat 8s"
gd = R(gd, "return `<p class=\"note ocnums\">Among Threat ${n.t}s:", "return `<p class=\"note ocnums\">${gemLoFor(name) && n.t >= 7 ? 'Among Threat 6+ cards (with gems it costs ' + n.t + ')' : 'Among Threat ' + n.t + 's'}:")
gd = R(gd, "  s.push(`Among Threat ${t}s: ${chOrd(x.tough_stats_pct)}", "  s.push(`${x.gem7 ? `Among Threat 6+ cards (with gems it costs ${t})` : `Among Threat ${t}s`}: ${chOrd(x.tough_stats_pct)}")
# Threat with gems: squad totals, chips and the squad line
gd = R(gd, "const sum = a => a.reduce((t,k)=>t+A.chars[k].t,0);", "const sum = a => a.reduce((t,k)=>t+charT(k),0);")
gd = R(gd, '<span class="unit${A.chars[k].aff?\'\':\' splash\'}">${esc(A.chars[k].n)}<span class="t">${A.chars[k].t}</span></span>',
          '<span class="unit${A.chars[k].aff?\'\':\' splash\'}">${esc(A.chars[k].n)}${(st.gems||{})[k]&&st.gems[k].length?` <span class="note">+ ${esc(gemNames(st.gems[k]))}</span>`:\'\'}<span class="t">${charT(k)}</span></span>')
gd = R(gd, 'data-act="toggle" data-v="${k}" aria-pressed="${d.squad.includes(k)}">${esc(A.chars[k].n)}<span class="t">${A.chars[k].t}</span></button>`).join(\'\')}</div></div>',
          'data-act="toggle" data-v="${k}" aria-pressed="${d.squad.includes(k)}">${esc(A.chars[k].n)}<span class="t">${charT(k)}</span></button>`).join(\'\')}</div></div>\n    ${gemRosterHtml()}')
# their characters: a gem picker on each bearer's card
gd = R(gd, "    ${ocRoleLine(r[0])}\n    ${tags ? `<div class=\"ftags\">${tags}</div>` : ''}",
          "    ${ocRoleLine(r[0])}\n    ${(() => { const b = GEM_BEARERS.get(OC_NORM(r[0])); if(!b) return ''; const cur = (st.oppGems || {})[OC_NORM(r[0])] || [];"
          " const used = Object.entries(st.oppGems || {}).filter(([n]) => n !== OC_NORM(r[0])).flatMap(([, g]) => g || []);"
          " return `<div class=\"gempick\"><span class=\"note\">Their Infinity Gem${b.two ? 's' : ''}:</span> ${gemSelects(b, cur, used, `data-oppgem=\"${esc(r[0])}\"`)}${cur.length ? `<span class=\"note\">Threat ${r[1] + gemCost(cur)}</span>` : ''}</div>` + (cur.length ? `<ul class=\"gemfx\">${gemEffects(cur, b)}</ul>` : ''); })()}\n    ${tags ? `<div class=\"ftags\">${tags}</div>` : ''}")
# Characters tab: pick gems on a bearer's card to see that loadout
gd = R(gd, "function chCardHtml(c){\n", """function chCardHtml(c0){
  const gb = GEM_BY_SLUG.get(c0.s), gcur = gb ? (CH.gems[c0.s] || []) : [], gkey = gb ? gemKey(gb, gcur) : null, lo = gkey ? GEM_LO[gkey] : null;
  const c = lo ? Object.assign({}, c0, {t: lo.t, j: lo.j, why: lo.why, st: lo.st, wk: lo.wk, num: lo.num, hand: 0, vd: '', pr: '', forms: []}) : c0;
  const gemUi = gb ? `<div class="gempick"><span class="note">Infinity Gem${gb.two ? 's' : ''}:</span> ${gemSelects(gb, gcur, [], `data-chgem="${c0.s}"`)}</div>` + (lo ? `<ul class="gemfx">${gemEffects(gcur, gb)}</ul>` : '') : '';
""")
gd = R(gd, """    <div class="jt-line">${jtHtml(ro)}</div>""", """    ${gemUi}
    <div class="jt-line">${jtHtml(ro)}</div>""")
gd = R(gd, """    <h3>${jtEsc(c.n)} · Threat ${c.t}</h3>""", """    <h3>${jtEsc(c.n)} · Threat ${c.t}${lo ? ' <span class="note">with ' + jtEsc(gemNames(gcur)) + '</span>' : ''}</h3>""")
gd = R(gd, "const CH = {q: '', aff: '', t: '', job: '', hand: false, built: false};", "const CH = {q: '', aff: '', t: '', job: '', hand: false, built: false, gems: {}};")
gd = R(gd, """    <span class="src${c.hand ? ' hand' : ''}" title="${c.hand ? 'Strengths, weaknesses and Power rule written from the full card text' : 'Strengths and weaknesses picked from the model’s numbers; not read by hand'}">${c.hand ? 'Read by hand' : 'Generated from the numbers'}</span>""",
          """    <span class="src${c.hand ? ' hand' : ''}" title="${c.hand ? 'Strengths, weaknesses and Power rule written from the full card text' : 'Strengths and weaknesses picked from the model’s numbers; not read by hand'}">${c.hand ? 'Read by hand' : 'Generated from the numbers'}${lo ? ' · with gems' : ''}</span>""")
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('gems stage: Game Day', len(gd))

# ---------- Roster Roulette: gems on the roster's bearers; Threat sums and jobs follow them; sent to Game Day on lock ----------
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
k = gd.index('const RR_SRC = '); e = gd.index('\n', k)
rr = json.loads(gd[k + len('const RR_SRC = '):e].rstrip(';'))
LO_RR = {kk: {'t': v['t'], 'j': v['j']} for kk, v in LO.items()}
RR_GEM_JS = r'''
/* Infinity Gems (8 Dec 2026): a bearer in the roster may take gems (one of each per roster). Its Threat, job and traits follow. */
const GEM_INFO = __INFO__;
const GEM_LO = __LO__;
const GEM_BEARERS = new Map(Object.entries(__GB__).map(([n, v]) => [RL_NORM(n), v]));
let RR_GEMS = new Map();
function gemCost(gems){ return (gems || []).reduce((t, g) => t + ((GEM_INFO[g] || {}).t || 0), 0); }
function gemKey(b, gems){ const g = b.g.filter(x => (gems || []).includes(x)); return g.length ? b.s + '+' + g.join('+') : null; }
function gemNames(gems){ return (gems || []).map(g => GEM_INFO[g].n).join(' and '); }
function gemSetSlot(arr, slot, v){ const a = (arr || []).slice(); if(v) a[slot] = v; else a.splice(slot, slot ? 1 : 2); return a.filter(Boolean).filter((x, i, s) => s.indexOf(x) === i); }
/* a roster entry as a character, with its gems' Threat added */
function rc(s){ const c = BY_NAME.get(s.name), g = (s && s.gems) || []; return g.length ? Object.assign(Object.create(c), {threat: c.threat + gemCost(g), gems: g}) : c; }
function rrGemSelects(i, s){
  const b = GEM_BEARERS.get(RL_NORM(s.name)); if(!b) return '';
  const cur = s.gems || [], used = state.roster.filter((x, j) => j !== i).flatMap(x => x.gems || []), slots = b.two ? 2 : 1, out = [];
  for(let k = 0; k < slots; k++){
    if(k && !cur[0]) break;
    const mine = cur[k] || '';
    out.push(`<select class="gemsel" data-rrgem="${i}" data-slot="${k}" aria-label="Infinity Gem for ${esc(s.name)}"><option value="">${k ? 'No second gem' : 'No gem'}</option>${b.g.map(g => {
      const taken = (used.includes(g) || cur.some((x, j) => j !== k && x === g)) && g !== mine;
      return `<option value="${g}"${g === mine ? ' selected' : ''}${taken ? ' disabled' : ''}>${GEM_INFO[g].n} (+${GEM_INFO[g].t})${taken ? ' · taken' : ''}</option>`; }).join('')}</select>`);
  }
  return `<span class="gempick">Gem${b.two ? 's' : ''}: ${out.join(' ')}</span>`;
}
document.addEventListener('change', e => {
  const s = e.target; if(!(s.dataset && s.dataset.rrgem)) return;
  const row = state.roster[+s.dataset.rrgem]; if(!row) return;
  row.gems = gemSetSlot(row.gems, +s.dataset.slot, s.value); render();
});
'''
RR_GEM_CSS = '.gempick{display:block;margin-top:3px;font-size:12px;color:var(--mute,#888)}.gempick .gemsel{width:auto;display:inline-block;font:inherit;font-size:12px;padding:2px 4px;border-radius:6px;margin:2px 4px 0 0}\n'
def RRp(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:80]); return s.replace(a, b)
i = rr.index('</style>'); rr = rr[:i] + RR_GEM_CSS + rr[i:]
rr = RRp(rr, "function rlRole(name) {\n  const v = ROLE_MAP.get(RL_NORM(name)); return v ? jtRole(v) : null;\n}",
         "function rlRole(name) {\n  const g = RR_GEMS.get(RL_NORM(name)), b = g && GEM_BEARERS.get(RL_NORM(name)), lo = b && GEM_LO[gemKey(b, g)];\n  if(lo) return jtRole([lo.j, 'j']);\n  const v = ROLE_MAP.get(RL_NORM(name)); return v ? jtRole(v) : null;\n}"
         + RR_GEM_JS.replace('__INFO__', json.dumps(GEM_INFO, ensure_ascii=False)).replace('__LO__', json.dumps(LO_RR, ensure_ascii=False, separators=(',', ':'))).replace('__GB__', json.dumps(GB, ensure_ascii=False)))
rr = RRp(rr, "function squads(aff, roster) {\n  const cs = roster.map(s => BY_NAME.get(s.name));", "function squads(aff, roster) {\n  const cs = roster.map(rc);")
rr = RRp(rr, "function render(res) {\n  const aff = state.aff;", "function render(res) {\n  const aff = state.aff;\n  RR_GEMS = new Map(state.roster.filter(s => s.gems && s.gems.length).map(s => [RL_NORM(s.name), s.gems]));")
rr = RRp(rr, "state.roster.map(s => BY_NAME.get(s.name))", "state.roster.map(rc)", 2)
rr = RRp(rr, "    return `<tr><td class=\"name\">${esc(c.name)}${sub.length || jobHtml ? `<small>${esc(sub.join(\" · \"))}${sub.length && jobHtml ? \" · \" : \"\"}${jobHtml}</small>` : \"\"}</td>\n      <td><span class=\"thr\">${c.threat}</span></td>",
         "    return `<tr><td class=\"name\">${esc(c.name)}${sub.length || jobHtml ? `<small>${esc(sub.join(\" · \"))}${sub.length && jobHtml ? \" · \" : \"\"}${jobHtml}</small>` : \"\"}${rrGemSelects(i, s)}</td>\n      <td><span class=\"thr\">${rc(s).threat}</span></td>")
rr = RRp(rr, "state.roster.map(s => { const c = BY_NAME.get(s.name); return `${c.name} (${c.threat})",
         "state.roster.map(s => { const c = rc(s); return `${c.name}${c.gems ? ' with ' + gemNames(c.gems) : ''} (${c.threat})")
rr = RRp(rr, "return { n: c.name, t: c.threat, aff: inAff(c, aff), ae: c.ae, lead,", "return { n: c.name, t: c.threat, gems: s.gems || [], aff: inAff(c, aff), ae: c.ae, lead,")
gd = gd[:k] + 'const RR_SRC = ' + json.dumps(rr).replace('<', '\\u003c') + ';' + gd[e:]
# Game Day: a locked roster brings its gems
gd = R(gd, "lead: !!r.lead, via: r.via ? String(r.via) : '', drawn: r.role === 'leader'};",
          "lead: !!r.lead, via: r.via ? String(r.via) : '', drawn: r.role === 'leader',\n      gems: Array.isArray(r.gems) ? r.gems.filter(g => GEM_INFO[g]) : []};")
gd = R(gd, "function charT(k){ return A.chars[k].t + gemCost((st.gems || {})[k]); }",
          "function myGems(k){ return (st.gems && k in st.gems) ? st.gems[k] : ((A.chars[k] && A.chars[k].gems) || []); }\nfunction charT(k){ return A.chars[k].t + gemCost(myGems(k)); }")
gd = R(gd, "  if(typeof A !== 'undefined' && A && st.gems) for(const [ck, g] of Object.entries(st.gems)) if(A.chars[ck] && OC_NORM(A.chars[ck].n) === k && g && g.length) return g;",
          "  if(typeof A !== 'undefined' && A) for(const ck of Object.keys(A.chars)) if(OC_NORM(A.chars[ck].n) === k){ const g = myGems(ck); if(g.length) return g; }")
gd = R(gd, "  const all = ks.flatMap(k => (st.gems || {})[k] || []);", "  const all = ks.flatMap(k => myGems(k));")
gd = R(gd, "const b = GEM_BEARERS.get(OC_NORM(A.chars[k].n)), cur = (st.gems || {})[k] || [], lo = gemLoFor(A.chars[k].n);",
          "const b = GEM_BEARERS.get(OC_NORM(A.chars[k].n)), cur = myGems(k), lo = gemLoFor(A.chars[k].n);")
gd = R(gd, "if(s.dataset && s.dataset.gem){ st.gems = {...(st.gems || {}), [s.dataset.gem]: gemSetSlot((st.gems || {})[s.dataset.gem], +s.dataset.slot, s.value)}; save(); render(); }",
          "if(s.dataset && s.dataset.gem){ st.gems = {...(st.gems || {}), [s.dataset.gem]: gemSetSlot(myGems(s.dataset.gem), +s.dataset.slot, s.value)}; save(); render(); }")
gd = R(gd, "${(st.gems||{})[k]&&st.gems[k].length?` <span class=\"note\">+ ${esc(gemNames(st.gems[k]))}</span>`:''}", "${myGems(k).length?` <span class=\"note\">+ ${esc(gemNames(myGems(k)))}</span>`:''}")
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('gems stage: Roulette and lock done', len(gd))
