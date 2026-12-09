# Servants of the Apocalypse: Apocalypse's Horsemen (8 Dec 2026). Read on Jarvis Protocol: Apocalypse's Leadership,
# the five Horsemen cards (/api/horsemen_cards) and each character's assignableToHorsemen list.
#   Apocalypse's Horsemen (Leadership): Apocalypse takes Master of the Horsemen; then Death, Famine, Pestilence and War may
#   each be assigned to an eligible Servants character in the squad; no character takes more than one card, and each card
#   exists once, so a squad has at most one of each Horseman.
# Tools: Roster Roulette fills Servants rosters towards covering all four Horsemen (each at least twice in the ten) and
# picks squads with more Horsemen; Game Day's squad builder for a locked Servants roster prefers squads with more
# Horsemen, and its squad checks list who takes which card; character cards say which Horsemen a character can be.
# Who takes which card when several could: most cards first, then a judgment-call preference from the model's numbers
# (Death and War: damage; Pestilence: control and toughness, as Consuming Blight works within Range 2; Famine: mobility
# and Extract, as Vanish into Dust is a Place and Famine scores with no enemy within Range 3).
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
_rows = {x['slug']: x for x in _json.load(open('/home/claude/chars/field_rows.json')) if not x['is_form']}
HZ_SLUGS = {
 'Death': ['archangel', 'cassandra-nova', 'gambit', 'honey-badger', 'iceman', 'psylocke', 'toad', 'wolverine'],
 'Famine': ['cassandra-nova', 'deadpool', 'gambit', 'iceman', 'magik', 'mister-sinister', 'psylocke', 'the-blob'],
 'Pestilence': ['archangel', 'beast', 'cable', 'colossus', 'mister-sinister', 'sabretooth', 'the-blob', 'toad'],
 'War': ['beast', 'cable', 'colossus', 'deadpool', 'honey-badger', 'magik', 'sabretooth', 'wolverine']}
HZ = {h: [_rows[s]['name'] for s in v] for h, v in HZ_SLUGS.items()}
HZ_SLUGMAP = {_rows[x]['name']: x for v in HZ_SLUGS.values() for x in v}; HZ_SLUGMAP[_rows['apocalypse']['name']] = 'apocalypse'
HZ_MASTER = ('Master of the Horsemen (Apocalypse, with his Leadership): once per turn in his activation he may use the active superpower of any '
             'assigned Horsemen card (paying Power). The card gains 1 Evolution token each Cleanup Phase (up to 6); a defending Horseman may spend '
             'up to 3 to reroll that many dice, once per turn; Horsemen may spend Evolution as Power on their own card’s superpower.')
def _pref(x, h):
    g = lambda k: (x.get(k) or 0) / 100
    return round({'Death': g('damage_real_pct'), 'War': g('damage_real_pct'),
                  'Pestilence': (g('control_pct') + g('tough_real_pct')) / 2,
                  'Famine': (g('mobility_pct') + g('obj_extract_pct')) / 2}[h], 2)
HZ_PREF = {}
for h, v in HZ_SLUGS.items():
    for s in v: HZ_PREF.setdefault(_rows[s]['name'], {})[h] = _pref(_rows[s], h)
HZ_CARDS = {
 'Death': 'Created to End (2 Power or Evolution): its next attack this turn adds a die per damage on the defender, up to 3. Feeds 3 Evolution when it Dazes or KOs a character, or is Dazed or KO’d.',
 'Famine': 'Vanish Into Dust (2): an enemy within Range 2 loses 1 Power, then it Places within Range 2. Feeds 1 Evolution when it ends an activation with no enemy within Range 3.',
 'Pestilence': 'Consuming Blight (3): each enemy within Range 2 gains Poison, Root or Slow, or suffers 1 damage if it already has one. Feeds 1 Evolution per enemy it gave a condition that activation.',
 'War': 'Fury (2): its next attack this turn, within Range 2, turns a die into a hit for each critical or wild. Feeds 1 Evolution the first time each turn it deals damage, and the first time it suffers damage.'}
HZ_JS = r'''
/* Servants of the Apocalypse: Apocalypse's Horsemen (8 Dec 2026, read on Jarvis Protocol). With Apocalypse leading, each of
   Death, Famine, Pestilence and War may go to one eligible character in the squad; no one takes two. hzAssign gives the
   assignment with the most Horsemen, then the best fit (a judgment-call preference from the model's numbers). */
const HZ = __HZ__, HZ_PREF = __PREF__, HZ_CARDS = __CARDS__, HZ_ORDER = ['Death', 'Famine', 'Pestilence', 'War'];
const HZ_NORM = s => String(s).toLowerCase().replace(/[‘’']/g, '').replace(/[^a-z0-9]/g, '');
const HZ_BY = new Map(); Object.entries(HZ).forEach(([h, ns]) => ns.forEach(n => { const k = HZ_NORM(n); HZ_BY.set(k, (HZ_BY.get(k) || []).concat(h)); }));
const HZ_PREFN = new Map(Object.entries(HZ_PREF).map(([n, v]) => [HZ_NORM(n), v]));
const HZ_AFF = 'Servants of the Apocalypse';
function hzOf(name){ return HZ_BY.get(HZ_NORM(name)) || []; }
function hzAssign(names){
  const cands = names.map(n => ({n, h: hzOf(n), p: HZ_PREFN.get(HZ_NORM(n)) || {}})).filter(c => c.h.length);
  let best = {k: 0, s: -1, a: {}};
  const used = new Set(), a = {};
  (function rec(hi, k, s){
    if(hi === 4){ if(k > best.k || (k === best.k && s > best.s)) best = {k, s, a: {...a}}; return; }
    const h = HZ_ORDER[hi];
    if(k + (4 - hi) < best.k) return;
    cands.forEach((c, ci) => { if(!used.has(ci) && c.h.includes(h)){ used.add(ci); a[h] = c.n; rec(hi + 1, k + 1, s + (c.p[h] || 0)); delete a[h]; used.delete(ci); } });
    rec(hi + 1, k, s);
  })(0, 0, 0);
  return best;
}
function hzLine(names){
  const b = hzAssign(names), got = HZ_ORDER.filter(h => b.a[h]), miss = HZ_ORDER.filter(h => !b.a[h]);
  return {k: b.k, a: b.a, miss, text: got.length ? got.map(h => `${h}: ${b.a[h]}`).join(' · ') : 'none'};
}
'''.replace('__HZ__', _json.dumps(HZ, ensure_ascii=False)).replace('__PREF__', _json.dumps(HZ_PREF, ensure_ascii=False)).replace('__CARDS__', _json.dumps(HZ_CARDS, ensure_ascii=False))

# ---- Game Day ----
HZ_GD_JS = r'''
/* Horsemen loadouts (8 Dec 2026): each eligible character with each card, and Apocalypse with Master of the Horsemen, run
   through the duel as its own card (like the Infinity Gems; GEM_LO holds them). Evolution tokens are a pool apart from Power,
   spent on the card's superpower and on defence rerolls. With Apocalypse leading Servants, the squad's assigned Horsemen and
   Apocalypse use those numbers, jobs and traits everywhere in Game Day (set in render, from hzAssign). */
const HZ_SLUG = new Map(Object.entries(__SLUGS__).map(([n, x]) => [HZ_NORM(n), x])), HZ_MASTER = __MASTER__;
let HZ_CUR = null;
function hzSetSquad(names){
  const b = hzAssign(names), m = new Map();
  Object.entries(b.a).forEach(([h, n]) => { const x = HZ_SLUG.get(HZ_NORM(n)); if(x && GEM_LO[x + '+hz-' + h.toLowerCase()]) m.set(HZ_NORM(n), [x + '+hz-' + h.toLowerCase(), h]); });
  if(b.k && GEM_LO['apocalypse+master']) m.set('apocalypse', ['apocalypse+master', 'Master of the Horsemen']);
  return m;
}
function hzLoFor(name){ const v = HZ_CUR && HZ_CUR.get(HZ_NORM(name)); return v ? GEM_LO[v[0]] || null : null; }
function hzCardOf(name){ const v = HZ_CUR && HZ_CUR.get(HZ_NORM(name)); return v ? v[1] : null; }
'''.replace('__SLUGS__', _json.dumps(HZ_SLUGMAP, ensure_ascii=False)).replace('__MASTER__', _json.dumps(HZ_MASTER, ensure_ascii=False))
k = gd.index('function genScore(s, ids){')
gd = gd[:k] + HZ_JS + HZ_GD_JS + '\n' + gd[k:]
# gems first; with none, the character's Horsemen card (or Apocalypse's Master of the Horsemen) in the squad being played
gd = R(gd, "function gemLoFor(name){ const b = GEM_BEARERS.get(OC_NORM(name)); if(!b) return null; const key = gemKey(b, gemPickFor(name)); return key ? GEM_LO[key] : null; }",
          "function gemLoFor(name){ const b = GEM_BEARERS.get(OC_NORM(name)); const key = b ? gemKey(b, gemPickFor(name)) : null; return key ? GEM_LO[key] : (typeof hzLoFor === 'function' ? hzLoFor(name) : null); }")
# squad building uses base numbers; then the squad's Horsemen loadouts apply to everything shown
gd = R(gd, "  const d = derive();\n  const ok = sum(d.squad)===d.threat", """  HZ_CUR = null;
  const d = derive();
  if(LN_NORM(A.name) === LN_NORM(HZ_AFF) && A.chars[d.leader] && HZ_NORM(A.chars[d.leader].n) === 'apocalypse') HZ_CUR = hzSetSquad(d.squad.map(k => A.chars[k].n));
  const ok = sum(d.squad)===d.threat""")
gd = R(gd, """  sc += s.reduce((t, k) => t + (A.chars[k].fit || 0), 0) / 100;
  return sc;
}""", """  sc += s.reduce((t, k) => t + (A.chars[k].fit || 0), 0) / 100;
  if(LN_NORM(A.name) === LN_NORM(HZ_AFF) && s.some(k => HZ_NORM(A.chars[k].n) === 'apocalypse'))
    sc += 100 * hzAssign(s.map(k => A.chars[k].n)).k;   /* Horsemen first: the most Horsemen cards in use wins, then roles and fit */
  return sc;
}""")
gd = R(gd, """  A.squadRules.forEach(r=>{ if(match(r.when, ctx)) out.push([r.level, fillText(r.text, r.when, ctx)]); });
  return out;
}""", """  A.squadRules.forEach(r=>{ if(match(r.when, ctx)) out.push([r.level, fillText(r.text, r.when, ctx)]); });
  if(LN_NORM(A.name) === LN_NORM(HZ_AFF) && A.chars[leader] && HZ_NORM(A.chars[leader].n) === 'apocalypse'){
    const L = hzLine(squad.map(k => A.chars[k].n));
    if(L.k === 4) out.push(['good', `All four Horsemen: ${L.text}. Their jobs, traits and numbers here include their Horsemen cards, and Apocalypse’s include Master of the Horsemen.`]);
    else out.push([L.k >= 2 ? 'warn' : 'bad', `${L.k} of 4 Horsemen (${L.text}). No one here can take ${L.miss.join(' or ')}: ${L.miss.map(h => `${h} needs ${HZ[h].join(', ')}`).join('; ')}.`]);
  }
  return out;
}""")

# ---- Characters tab: which Horsemen a character can be ----
gd = R(gd, "      ${GRUNT_INFO[c.s] ? `<dt>Grunt</dt>",
          "      ${hzOf(c.n).length ? `<dt>Horseman</dt><dd>With Apocalypse leading Servants of the Apocalypse it can take ${hzOf(c.n).map(h => `<span class=\"jt\" tabindex=\"0\" data-tip=\"${jtEsc(HZ_CARDS[h])}\">${h}</span>`).join(' or ')} (one card each, one of each Horseman per squad).</dd>` : ''}\n      ${GRUNT_INFO[c.s] ? `<dt>Grunt</dt>")
gd = R(gd, "const CH = {q: '', aff: '', t: '', job: '', hand: false, built: false, gems: {}, only: null};",
          "const CH = {q: '', aff: '', t: '', job: '', hand: false, built: false, gems: {}, only: null, hz: {}};")
gd = R(gd, """  const gb = GEM_BY_SLUG.get(c0.s), gcur = gb ? (CH.gems[c0.s] || []) : [], gkey = gb ? gemKey(gb, gcur) : null, lo = gkey ? GEM_LO[gkey] : null;""",
          """  const gb = GEM_BY_SLUG.get(c0.s), gcur = gb ? (CH.gems[c0.s] || []) : [], gkey = gb ? gemKey(gb, gcur) : null, lo0 = gkey ? GEM_LO[gkey] : null;
  /* Horsemen: pick a card (or Apocalypse's Master of the Horsemen) to see that loadout's numbers */
  const hzs = hzOf(c0.n), hzk = CH.hz[c0.s] || '', hlo = !lo0 && hzk ? GEM_LO[c0.s + '+' + hzk] || null : null, lo = lo0 || hlo;
  const hzName = hzk === 'master' ? 'Master of the Horsemen' : hzk ? 'the ' + hzk.slice(3, 4).toUpperCase() + hzk.slice(4) + ' card' : '';
  const loName = lo0 ? gemNames(gcur) : hzName;
  const hzUi = hzs.length ? `<div class="gempick"><span class="note">As a Horseman:</span> <select data-chhz="${c0.s}" aria-label="Horsemen card"><option value="">No Horsemen card</option>${hzs.map(h => `<option value="hz-${h.toLowerCase()}"${hzk === 'hz-' + h.toLowerCase() ? ' selected' : ''}>${h}</option>`).join('')}</select></div>`
      + (hlo ? `<ul class="gemfx"><li><b>${jtEsc(hzk.slice(3, 4).toUpperCase() + hzk.slice(4))}</b>: ${jtEsc(HZ_CARDS[hzk.slice(3, 4).toUpperCase() + hzk.slice(4)])}</li><li>Paid with Evolution tokens (a pool apart from Power, from Master of the Horsemen and the card), which also buy defence rerolls.</li></ul>` : '')
    : HZ_NORM(c0.n) === 'apocalypse' ? `<label class="gempick"><input type="checkbox" data-chhz="apocalypse" value="master"${hzk === 'master' ? ' checked' : ''}> With Master of the Horsemen (he leads Servants with at least one Horseman)</label>`
      + (hlo ? `<ul class="gemfx"><li>${jtEsc(HZ_MASTER)}</li></ul>` : '') : '';""")
gd = R(gd, "  const c = lo ? Object.assign({}, c0, {t: lo.t, j: lo.j, why: lo.why, st: lo.st, wk: lo.wk, num: lo.num, hand: 0, vd: '', pr: '', forms: []}) : c0;\n  const gemUi = gb ?",
          "  const c = lo ? Object.assign({}, c0, {t: lo.t, j: lo.j, why: lo.why, st: lo.st, wk: lo.wk, num: lo.num, hand: 0, vd: '', pr: '', forms: []}) : c0;\n  const gemUi = hzUi + (gb ?")
gd = R(gd, "(lo ? `<ul class=\"gemfx\">${gemEffects(gcur, gb)}</ul>` : '') : '';\n  const ro = jtParse(c.j, true)",
          "(lo0 ? `<ul class=\"gemfx\">${gemEffects(gcur, gb)}</ul>` : '') : '');\n  const ro = jtParse(c.j, true)")
gd = R(gd, "${lo ? ' <span class=\"note\">with ' + jtEsc(gemNames(gcur)) + '</span>' : ''}", "${lo ? ' <span class=\"note\">with ' + jtEsc(loName) + '</span>' : ''}")
gd = R(gd, "${lo ? ' · with gems' : ''}</span>", "${lo ? ' · with ' + (lo0 ? 'gems' : jtEsc(hzName)) : ''}</span>")
gd = R(gd, "  else if(s.dataset && s.dataset.chgem){", "  else if(s.dataset && s.dataset.chhz){ CH.hz = {...CH.hz, [s.dataset.chhz]: s.type === 'checkbox' ? (s.checked ? s.value : '') : s.value}; chRender(); }\n  else if(s.dataset && s.dataset.chgem){")
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)

# ---- Roster Roulette ----
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
k = gd.index('const RR_SRC = '); e = gd.index('\n', k)
rr = _json.loads(gd[k + len('const RR_SRC = '):e].rstrip(';'))
kr = rr.index('function fill(aff, kept) {')
rr = rr[:kr] + HZ_JS + '\n' + rr[kr:]
# fill: lean towards characters that add a Horseman the roster has fewer than two of
a = "  const fitOf = c => { const f = fitScore(aff, c); return f === null ? (inAff(c, aff) ? FLOOR : SPLASH_FLOOR) : f; };\n  while (roster.length < 10) {\n"
assert rr.count(a) == 1
rr = rr.replace(a, """  const fit0 = c => { const f = fitScore(aff, c); return f === null ? (inAff(c, aff) ? FLOOR : SPLASH_FLOOR) : f; };
  let fitOf = fit0;
  while (roster.length < 10) {
    if (aff === HZ_AFF) {   /* Horsemen: +15 for each Horseman it can take that the roster has fewer than two of */
      const cov = {}; HZ_ORDER.forEach(h => cov[h] = 0); roster.forEach(s => hzOf(s.name).forEach(h => cov[h]++));
      fitOf = c => fit0(c) + 15 * hzOf(c.name).filter(h => cov[h] < 2).length;
    }
""")
# squads: more Horsemen wins (with Apocalypse in the squad)
a = "    const o = out[thr]; o.count++;\n    const avg = score / size; /* average fit, so wide squads don't win just by having more characters */\n    if (avg > o.bestScore) { o.bestScore = avg; o.best = m; }"
assert rr.count(a) == 1
rr = rr.replace(a, """    const o = out[thr]; o.count++;
    let avg = score / size; /* average fit, so wide squads don't win just by having more characters */
    if (aff === HZ_AFF) {   /* Horsemen first: the squad with the most Horsemen cards in use wins, then the best average fit */
      const nm = cs.filter((c, i) => m & (1 << i)).map(c => c.name);
      if (nm.some(x => HZ_NORM(x) === 'apocalypse')) avg += 1000 * hzAssign(nm).k;
    }
    if (avg > o.bestScore) { o.bestScore = avg; o.best = m; }""")
a = """      squad = `<span class="squadlist">${names.join(", ")}</span>`;"""
assert rr.count(a) == 1
rr = rr.replace(a, """      squad = `<span class="squadlist">${names.join(", ")}</span>`;
      if (aff === HZ_AFF) {
        const nm = cs.filter((c, i) => o.best & (1 << i)).map(c => c.name);
        if (nm.some(x => HZ_NORM(x) === 'apocalypse')) { const L = hzLine(nm); squad += `<br><small class="${L.k === 4 ? "squad-ok" : "hint"}">Horsemen ${L.k}/4: ${esc(L.text)}${L.miss.length ? ` · missing ${esc(L.miss.join(", "))}` : ""}</small>`; }
      }""")
a = """    ${fieldOf(aff) ? `<span class="pill ${fieldOf(aff).n < 30 ? "warn" : ""}">Data:"""
assert rr.count(a) == 1
rr = rr.replace(a, """    ${aff === HZ_AFF ? (() => { const cov = HZ_ORDER.map(h => [h, cs.filter(c => hzOf(c.name).includes(h)).length]); const miss = hzLine(cs.map(c => c.name)).miss;
        return `<span class="pill ${miss.length ? "bad" : cov.some(x => x[1] < 2) ? "warn" : "good"}" title="Characters in the roster who can take each Horseman card: ${cov.map(x => x[0] + " " + x[1]).join(", ")}">${miss.length ? "No carrier for " + miss.join(", ") : "All four Horsemen covered"}</span>`; })() : ""}
    ${fieldOf(aff) ? `<span class="pill ${fieldOf(aff).n < 30 ? "warn" : ""}">Data:""")
# roster rows: which Horsemen each can be
a = """    if (lead && s.role !== "leader") sub.push("can also lead" + (c.affs[aff] !== "printed Leadership" ? ` (${c.affs[aff]})` : ""));"""
assert rr.count(a) == 1
rr = rr.replace(a, a + """\n    if (aff === HZ_AFF && hzOf(c.name).length) sub.push("Horseman: " + hzOf(c.name).join(" or "));""")
# a Servants roster must have a carrier for every Horseman (four different characters, one per card): the fill retries
# until it does, like the full-Threat check
a = "const passes = (aff, roster) => { const { out } = squads(aff, roster); return Object.values(out).every(o => o.count > 0); };"
assert rr.count(a) == 1
rr = rr.replace(a, "const passes = (aff, roster) => { if (aff === HZ_AFF && hzAssign(roster.map(s => s.name)).k < 4) return false; const { out } = squads(aff, roster); return Object.values(out).every(o => o.count > 0); };")
a = "  if (res && !res.ok) warn += `<div class=\"badbox\" style=\"margin-top:8px\">After ${res.tries} tries the fill still couldn't make every Threat from 16 to 20 work around the kept characters. Open a kept slot or allow more splashes.</div>`;"
assert rr.count(a) == 1, 'badbox'
rr = rr.replace(a, "  if (res && !res.ok) warn += `<div class=\"badbox\" style=\"margin-top:8px\">After ${res.tries} tries the fill still couldn't ${aff === HZ_AFF && hzAssign(state.roster.map(s => s.name)).k < 4 ? `give every Horseman (Death, Famine, Pestilence and War) its own character, or ` : ''}make every Threat from 16 to 20 work around the kept characters. Open a kept slot${aff === HZ_AFF ? ', mark more Horsemen-eligible characters as available' : ''} or allow more splashes.</div>`;")
gd = gd[:k] + 'const RR_SRC = ' + _json.dumps(rr).replace('<', '\\u003c') + ';' + gd[e:]
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('horsemen stage: Game Day and Roulette')
