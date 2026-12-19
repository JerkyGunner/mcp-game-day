# Attack and Defence meters (8 Dec 2026): two small bars on every character card (Characters tab), on their characters'
# lines and on your squad list. Bar length = percentile among characters of the same Threat; colour = fifth of the field.
# Attack = damage an activation spending Power realistically (damage_real_pct). Defence = attacks to knock out with card
# rules and Power (tough_real_pct, the toughness percentile printed everywhere else); for self-healers the bar is solid up to
# the before-healing figure (tough_burst_pct) and paler beyond it.
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()

M_CSS = '''
:root{--m1:#b0261d;--m2:#c4620c;--m3:#a07e00;--m4:#5f8f22;--m5:#2c7546}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--m1:#f08a80;--m2:#f0a55a;--m3:#e0c04a;--m4:#a5cf6a;--m5:#71c592}}
:root[data-theme="dark"]{--m1:#f08a80;--m2:#f0a55a;--m3:#e0c04a;--m4:#a5cf6a;--m5:#71c592}
.apm{display:inline-flex;gap:12px;align-items:center;flex-wrap:wrap;vertical-align:middle}
.apm .m{display:inline-flex;gap:5px;align-items:center;font-size:12px;color:var(--muted);cursor:help}
.apm .m b{font-weight:600;min-width:3.6em}
.apm .bar{position:relative;display:inline-block;width:72px;height:8px;border-radius:4px;background:var(--line);overflow:hidden}
.apm .bar i{position:absolute;left:0;top:0;bottom:0;border-radius:4px}
.apm .bar i.heal{opacity:.4}
.apm .bar::after{content:"";position:absolute;left:50%;top:0;bottom:0;width:1px;background:var(--surface);opacity:.9}
.apm .pc{font-variant-numeric:tabular-nums;min-width:2.2em}
.sqroles .apm,.ocrole + .apm{margin:2px 0}
'''

M_JS = r'''
/* Attack and Defence meters (8 Dec 2026). a = damage percentile, d = toughness before healing, dh = counting healing
   (self-healers only), among characters of the same Threat ("Threat 6+" for gem loadouts at 7+). */
function apBand(p){ return p >= 80 ? 5 : p >= 60 ? 4 : p >= 40 ? 3 : p >= 20 ? 2 : 1; }
function apOrd(n){ n = Math.round(n); const s = (n % 100 >= 11 && n % 100 <= 13) ? 'th' : ({1:'st',2:'nd',3:'rd'}[n % 10] || 'th'); return n + s; }
function apMeter(a, d, dPre, grp){
  /* d = toughness percentile with card rules and Power (the figure printed elsewhere); dPre = before any healing, for self-healers */
  if(a == null || d == null) return '';
  const word = ['', 'very low', 'low', 'middling', 'high', 'very high'];
  const heal = dPre != null && dPre <= d - 5;
  const solid = heal ? dPre : d;
  const bar = (p, full) => `<span class="bar"><i style="width:${Math.max(3, p)}%;background:var(--m${apBand(full)})"></i>${full > p ? `<i class="heal" style="left:${p}%;width:${full - p}%;background:var(--m${apBand(full)})"></i>` : ''}</span>`;
  const at = `Attack: damage an activation, ${apOrd(a)} percentile among ${grp} (${word[apBand(a)]}).`;
  const df = `Defence: attacks it takes to knock out, ${apOrd(d)} percentile among ${grp} (${word[apBand(d)]})` + (heal ? `; it relies on healing for part of that: ${apOrd(dPre)} before it can heal (the solid part of the bar).` : '.');
  return `<span class="apm"><span class="m" title="${at}" aria-label="${at}"><b>Attack</b>${bar(a, a)}<span class="pc">${Math.round(a)}</span></span>`
       + `<span class="m" title="${df}" aria-label="${df}"><b>Defence</b>${bar(solid, d)}<span class="pc">${Math.round(d)}</span></span></span>`;
}
function apLegend(){
  return `<p class="note">Attack and Defence bars: how a character compares with others of the same Threat (a full bar is the best at its Threat; the tick marks the middle). Attack is damage an activation; Defence is how many attacks it takes to knock out; for self-healers the paler end of the bar is the part that depends on healing, which a focused round can deny. Colours run red (bottom fifth) through amber to green (top fifth). Hover or tap a bar for its number.</p>`;
}
'''

def R(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:80]); return s.replace(a, b)

i = gd.index('</style>'); gd = gd[:i] + M_CSS + gd[i:]
k = gd.index('function charNums(name){'); gd = gd[:k] + M_JS + '\n' + gd[k:]

# Characters tab cards (gem loadouts use their own numbers, c.num)
gd = R(gd, """    <div class="jt-line">${jtHtml(ro)}</div>\n    <span class="src""",
          """    <div class="jt-line">${jtHtml(ro)}</div>\n    <div>${apMeter(c.num.damage_real_pct, c.num.tough_real_pct, c.num.heals ? c.num.tough_burst_pct : null, c.num.gem7 ? 'Threat 6+ cards' : 'Threat ' + c.t + 's')}</div>\n    <span class="src""")
gd = R(gd, "  document.getElementById('chLegend').innerHTML = jtLegend(false);",
          "  document.getElementById('chLegend').innerHTML = apLegend() + jtLegend(false);")
for f in ('damage_real_pct', 'tough_burst_pct', 'tough_real_pct', 'heals'):
    assert f in gd

# Their characters: under the job line
gd = R(gd, """<span class="src">${ro.src === 'j' ? 'job and traits, Dec 2026' : ro.src === 's' ? 'SG Protocol, May 2025' : ro.src === 'm' ? 'SG Protocol, adjusted Dec 2026' : ro.src === 'c' ? 'character analysis, Dec 2026' : 'our read'}</span></p>${numLine(name)}`;""",
          """<span class="src">${ro.src === 'j' ? 'job and traits, Dec 2026' : ro.src === 's' ? 'SG Protocol, May 2025' : ro.src === 'm' ? 'SG Protocol, adjusted Dec 2026' : ro.src === 'c' ? 'character analysis, Dec 2026' : 'our read'}</span></p>${apLine(name)}${numLine(name)}`;""")
gd = R(gd, "function numLine(name){", """function apLine(name){ const n = charNums(name); if(!n) return '';
  return `<div class="apm-row">${apMeter(n.dp, n.tp, n.heals ? n.bp : null, gemLoFor(name) && n.t >= 7 ? 'Threat 6+ cards' : 'Threat ' + n.t + 's')}</div>`; }
function numLine(name){""")

# Your squad list: a bar line under each character
gd = R(gd, """· toughness ${ordn(n.tp)}, damage ${ordn(n.dp)}` : ''}</span>""",
          """· toughness ${ordn(n.tp)}, damage ${ordn(n.dp)}` : ''}</span>${n ? `<br>${apMeter(n.dp, n.tp, n.heals ? n.bp : null, gemLoFor(c.n) && n.t >= 7 ? 'Threat 6+ cards' : 'Threat ' + n.t + 's')}` : ''}""")
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('meters stage: Game Day', len(gd))

# Summary labels (8 Dec 2026): every card's rules, both sides, were read and coded into the numbers; what differs is whether
# the written summary (strengths, weaknesses, In short, Power rule) was written by hand or picked from the numbers.
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
gd = R(gd, "The 28 Inhumans, Wakanda and splash cards were read by hand; the rest are generated from the numbers, so read them as a quick guide.",
          "Every card's rules, Healthy and Injured sides, were read on Jarvis Protocol and coded into the numbers. The written summaries differ: the 220 summaries for Inhumans, Wakanda, Uncanny X-Men, Avengers, Asgard, Black Order, Brotherhood, Cabal, Criminal Syndicate, Defenders, Guardians of the Galaxy, Sentinels, Web Warriors, Onslaught's Grip, the splashes, and Dark Dimension, Legion of the Lost, Mighty Avengers, New Mutants, Thralls of Dracula, Weapon X, X-Factor and unaffiliated characters were written by hand; the rest pick their strengths and weaknesses from the numbers, so read them as a quick guide.")
gd = R(gd, '<input id="chHand" type="checkbox"> Read by hand only', '<input id="chHand" type="checkbox"> Hand-written summaries only')
gd = R(gd, "title=\"${c.hand ? 'Strengths, weaknesses and Power rule written from the full card text' : 'Strengths and weaknesses picked from the model’s numbers; not read by hand'}\">${c.hand ? 'Read by hand' : 'Generated from the numbers'}",
          "title=\"${c.hand ? 'Card rules coded into the numbers; strengths, weaknesses and Power rule written by hand from the full card text' : 'Card rules coded into the numbers; strengths and weaknesses picked automatically from those numbers'}\">${c.hand ? 'Hand-written summary' : 'Summary from the numbers'}")
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('meters stage: summary labels')

# ---------- Characters tab: Random character button (8 Dec 2026) ----------
# Picks one character from those matching the current filters (search, affiliation, Threat, job or trait, hand-written)
# and shows just that card; "Another" picks again, "Show all" goes back to the filtered list. Changing a filter clears it.
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
gd = R(gd, '<input id="chHand" type="checkbox"> Hand-written summaries only</label>',
          '<input id="chHand" type="checkbox"> Hand-written summaries only</label>\n    <button type="button" class="chrand" id="chRand" title="Show one random character from those matching your filters">Random character</button>')
i = gd.index('</style>'); gd = gd[:i] + '''
.chrand{font:inherit;font-size:14px;font-weight:600;padding:7px 14px;border:1px solid var(--accent);border-radius:8px;background:var(--surface);color:var(--accent);cursor:pointer;align-self:end;margin-bottom:4px;min-height:36px}
.chrand:hover{background:var(--accent-soft)}.chrand:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#chCount .linkbtn{font:inherit;background:none;border:none;color:var(--accent);text-decoration:underline;cursor:pointer;padding:0 2px}
''' + gd[i:]
gd = R(gd, "const CH = {q: '', aff: '', t: '', job: '', hand: false, built: false, gems: {}};",
          "const CH = {q: '', aff: '', t: '', job: '', hand: false, built: false, gems: {}, only: null};")
gd = R(gd, """function chRender(){
  const q = CH.q.trim().toLowerCase(), list = CH_CARDS.filter(c =>
    (!q || chText(c).includes(q)) && (!CH.aff || c.af.split(', ').includes(CH.aff)) && (!CH.t || String(c.t) === CH.t)
    && (!CH.job || jtParse(c.j, true).jobs.concat(jtParse(c.j, true).traits).includes(CH.job)) && (!CH.hand || c.hand));
  document.getElementById('chGrid').innerHTML = list.map(chCardHtml).join('') || '<p class="note">No character matches.</p>';
  document.getElementById('chCount').textContent = `${list.length} of ${CH_CARDS.length} characters` + (list.length ? '' : '.');
}""", """function chList(){
  const q = CH.q.trim().toLowerCase();
  return CH_CARDS.filter(c =>
    (!q || chText(c).includes(q)) && (!CH.aff || c.af.split(', ').includes(CH.aff)) && (!CH.t || String(c.t) === CH.t)
    && (!CH.job || jtParse(c.j, true).jobs.concat(jtParse(c.j, true).traits).includes(CH.job)) && (!CH.hand || c.hand));
}
function chRender(){
  const all = chList(), pick = CH.only ? all.find(c => c.s === CH.only) : null, list = pick ? [pick] : all;
  if(!pick) CH.only = null;
  document.getElementById('chGrid').innerHTML = list.map(chCardHtml).join('') || '<p class="note">No character matches.</p>';
  document.getElementById('chCount').innerHTML = pick
    ? `Random pick from ${all.length} matching character${all.length === 1 ? '' : 's'}: <b>${jtEsc(pick.n)}</b>. <button type="button" class="linkbtn" data-chrand="again">Another</button> · <button type="button" class="linkbtn" data-chrand="all">Show all</button>`
    : `${list.length} of ${CH_CARDS.length} characters` + (list.length ? '' : '.');
}
function chRandom(){
  const all = chList(); if(!all.length){ CH.only = null; chRender(); return; }
  const pool = all.length > 1 ? all.filter(c => c.s !== CH.only) : all;
  CH.only = pool[Math.floor(Math.random() * pool.length)].s; chRender();
  const el = document.getElementById('ch-' + CH.only); if(el) el.scrollIntoView({block: 'nearest'});
}
document.addEventListener('click', e => {
  const b = e.target.closest('#chRand, [data-chrand]'); if(!b) return;
  if(b.dataset.chrand === 'all'){ CH.only = null; chRender(); } else chRandom();
});""")
for fld in ('q', 'aff', 't', 'job', 'hand'):
    a = f"e => {{ CH.{fld} = "
    gd = R(gd, a, f"e => {{ CH.only = null; CH.{fld} = ")
gd = R(gd, "  CH.q = ''; CH.aff = ''; CH.t = ''; CH.job = ''; CH.hand = false;\n", "  CH.q = ''; CH.aff = ''; CH.t = ''; CH.job = ''; CH.hand = false; CH.only = null;\n")
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('meters stage: random character button')

# ---------- Roster Roulette: Attack and Defence bars on each roster row (8 Dec 2026) ----------
import json as _json
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
k = gd.index('const RR_SRC = '); e = gd.index('\n', k)
rr = _json.loads(gd[k + len('const RR_SRC = '):e].rstrip(';'))
_rows = [x for x in _json.load(open('/home/claude/chars/field_rows.json')) if not x['is_form']]
_gems = _json.load(open('/home/claude/chars/field_gem_rows.json'))
AP = {x['name']: [x['damage_real_pct'], x['tough_real_pct'], x['tough_burst_pct'] if x['heals'] else None, x['threat']] for x in _rows}
# also under Roulette's own names (same name matching as its jobs: roles_stage's KEYFIX / METR / norm)
_, _, _rroles = roles_block(rr)
_keyof = {norm(k): k for k in _rroles}
for x in _rows:
    _key = KEYFIX.get(x['slug']) or _keyof.get(norm(METR.get(x['slug'], x['name'])))
    if _key: AP[_key] = AP[x['name']]
AP_LO = {x['slug']: [x['damage_real_pct'], x['tough_real_pct'], x['tough_burst_pct'] if x['heals'] else None, x['threat']] for x in _gems}
RR_AP_JS = r'''
/* Attack and Defence bars (8 Dec 2026), as in Game Day: damage and toughness percentiles among the same Threat
   ("Threat 6+" for gem loadouts at 7+); self-healers' bars are solid to the before-healing figure, paler beyond. */
const AP_DATA = __AP__, AP_LO = __APLO__;
const AP_MAP = new Map(Object.entries(AP_DATA).map(([n, v]) => [RL_NORM(n), v]));
function apBand(p){ return p >= 80 ? 5 : p >= 60 ? 4 : p >= 40 ? 3 : p >= 20 ? 2 : 1; }
function apOrd(n){ n = Math.round(n); const s = (n % 100 >= 11 && n % 100 <= 13) ? 'th' : ({1:'st',2:'nd',3:'rd'}[n % 10] || 'th'); return n + s; }
function apMeter(a, d, dPre, grp){
  if(a == null || d == null) return '';
  const word = ['', 'very low', 'low', 'middling', 'high', 'very high'];
  const heal = dPre != null && dPre <= d - 5, solid = heal ? dPre : d;
  const bar = (p, full) => `<span class="bar"><i style="width:${Math.max(3, p)}%;background:var(--m${apBand(full)})"></i>${full > p ? `<i class="heal" style="left:${p}%;width:${full - p}%;background:var(--m${apBand(full)})"></i>` : ''}</span>`;
  const at = `Attack: damage an activation, ${apOrd(a)} percentile among ${grp} (${word[apBand(a)]}).`;
  const df = `Defence: attacks it takes to knock out, ${apOrd(d)} percentile among ${grp} (${word[apBand(d)]})` + (heal ? `; it relies on healing for part of that: ${apOrd(dPre)} before it can heal (the solid part of the bar).` : '.');
  return `<span class="apm"><span class="m" title="${at}" aria-label="${at}"><b>Attack</b>${bar(a, a)}<span class="pc">${Math.round(a)}</span></span>`
       + `<span class="m" title="${df}" aria-label="${df}"><b>Defence</b>${bar(solid, d)}<span class="pc">${Math.round(d)}</span></span></span>`;
}
function rrAp(name){
  const g = RR_GEMS.get(RL_NORM(name)), b = g && GEM_BEARERS.get(RL_NORM(name)), key = b && gemKey(b, g);
  const v = (key && AP_LO[key]) || AP_MAP.get(RL_NORM(name)); if(!v) return '';
  return `<div class="aprow">${apMeter(v[0], v[1], v[2], key && v[3] >= 7 ? 'Threat 6+ cards' : 'Threat ' + v[3] + 's')}</div>`;
}
'''.replace('__AP__', _json.dumps(AP, ensure_ascii=False, separators=(',', ':'))).replace('__APLO__', _json.dumps(AP_LO, separators=(',', ':')))
RR_AP_CSS = '''
:root{--m1:#b0261d;--m2:#c4620c;--m3:#a07e00;--m4:#5f8f22;--m5:#2c7546}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--m1:#f08a80;--m2:#f0a55a;--m3:#e0c04a;--m4:#a5cf6a;--m5:#71c592}}
:root[data-theme="dark"]{--m1:#f08a80;--m2:#f0a55a;--m3:#e0c04a;--m4:#a5cf6a;--m5:#71c592}
.aprow{margin-top:3px}
.apm{display:inline-flex;gap:12px;align-items:center;flex-wrap:wrap;vertical-align:middle}
.apm .m{display:inline-flex;gap:5px;align-items:center;font-size:12px;color:var(--muted);cursor:help}
.apm .m b{font-weight:600;min-width:3.6em}
.apm .bar{position:relative;display:inline-block;width:64px;height:8px;border-radius:4px;background:var(--line);overflow:hidden}
.apm .bar i{position:absolute;left:0;top:0;bottom:0;border-radius:4px}
.apm .bar i.heal{opacity:.4}
.apm .bar::after{content:"";position:absolute;left:50%;top:0;bottom:0;width:1px;background:var(--panel);opacity:.9}
.apm .pc{font-variant-numeric:tabular-nums;min-width:2.2em}
'''
i = rr.index('</style>'); rr = rr[:i] + RR_AP_CSS + rr[i:]
a = "/* Infinity Gems (8 Dec 2026): a bearer in the roster may take gems"
assert rr.count(a) == 1
k2 = rr.index(a)
# after the gem block's definitions: put the bar code just before the render function, where RR_GEMS and gemKey exist
kr = rr.index('function render(res) {')
rr = rr[:kr] + RR_AP_JS + '\n' + rr[kr:]
assert rr.count('${rrGemSelects(i, s)}</td>') == 1
rr = rr.replace('${rrGemSelects(i, s)}</td>', '${rrAp(c.name)}${rrGemSelects(i, s)}</td>')
# a one-line key under the roster table
t = rr.index('</table>', rr.index('<th>Character</th><th>Threat</th>'))
rr = rr[:t + len('</table>')] + '<p class="hint" style="margin:6px 0 0">Attack and Defence bars: each character against others of the same Threat (full bar = best at its Threat, the tick marks the middle; red bottom fifth to green top fifth). Hover or tap a bar for its number.</p>' + rr[t + len('</table>'):]
k = gd.index('const RR_SRC = '); e = gd.index('\n', k)
gd = gd[:k] + 'const RR_SRC = ' + _json.dumps(rr).replace('<', '\\u003c') + ';' + gd[e:]
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('meters stage: Roulette bars', len(AP), 'characters,', len(AP_LO), 'gem loadouts')

# ---------- "Spends Power on" replaces "Power rule" (8 Dec 2026) on every card ----------
# Hand cards keep the hand note on what the model assumes ("In the model"); every card lists what costs Power on its card,
# both sides and any second Form ("On the card").
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
gd = R(gd, "      ${c.pr ? `<dt>Power rule</dt><dd>${jtEsc(c.pr)}</dd>` : ''}\n", "      ${chSpend(c)}\n")
gd = R(gd, "strengths, weaknesses and Power rule written by hand from the full card text", "strengths, weaknesses and the Power note written by hand from the full card text")
gd = R(gd, "function chCardHtml(c0){", """function chSpend(c){
  const pw = x => x === 'variable' ? 'Power varies' : x + ' Power';
  const paid = (sd, form) => sd ? sd.a.filter(a => +a.c > 0 || a.c === 'X').map(a => `${a.n} (attack, ${pw(a.c)}${form})`)
    .concat(sd.p.filter(p => p.c && p.c !== '0' && p.t !== 'Leadership').map(p => `${p.n} (${p.t}, ${pw(p.c)}${form})`)) : [];
  const list = [...new Set(paid(c.card, '').concat(paid(c.injside, ', Injured')).concat(paid(c.s2, ', other Form')))];
  const card = list.length ? list.map(jtEsc).join('; ') + '.' : 'nothing: every attack and superpower on its card is free.';
  return `<dt>Spends Power on</dt><dd>${c.pr ? `<b>In the model:</b> ${jtEsc(c.pr)}.<br>` : ''}<b>On the card:</b> ${card}</dd>`;
}
function chCardHtml(c0){""")
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('meters stage: Spends Power on')

# ---------- Grunt line on the seven Parent cards (8 Dec 2026, read on Jarvis Protocol) ----------
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
GRUNT_INFO = {
 'elektra': 'Hand Ninjas (defence 1/1/2, 2 stamina, Medium): Ninja Weapons 4 dice (Bleed on two wilds); free Extract interacts, can carry and pass tokens (Ninja Vanish), can’t contest Secure. Back into play after her Ancient Throwing Blades; within Range 2 of her target they add 2 dice to Impale.',
 'shadowland-daredevil': 'Hand Ninjas (defence 1/1/2, 2 stamina, Medium): Ninja Weapons 4 dice (Bleed on two wilds); free Extract interacts, can carry and pass tokens (Ninja Vanish), can’t contest Secure. Back into play after his Coordinated Strike; within Range 2 of his target they add 2 dice to Demon’s Devastation.',
 'red-skull-master-of-hydra': 'Hydra Troopers (defence 1/2/2, 2 stamina, Short): Hydra Energy Weapons 4 dice; Hydra Assault (move, reroll any attack dice, then KO’d); free Secure interacts, can’t touch Extract tokens. Back into play, Staggered, every time he activates without them.',
 'multiple-man': 'Multiple Man Duplicates (defence 2/2/1, 2 stamina, Medium): Dogpile 4 dice (Slow on a wild); free interacts but only beside another allied character, and drop tokens away from him. A new one whenever he suffers damage; he gains Power when it deals or suffers damage; Duplicate Reabsorption swaps a token to him and heals him 3.',
 'sandman': 'Sand Constructs, up to two (defence 1/1/1, 2 stamina, Size 3, Short): Sand Slap 4 dice and a push; can’t do objectives; KO’d away from him. He suffers 2 damage to make another; each one within Range 2 of his target adds 2 dice to Punchin’ Your Ticket; Reabsorb places him beside one.',
 'nick-fury': 'S.H.I.E.L.D. Agents (defence 1/1/1, 2 stamina, Medium): Pistols 4 dice (Range 3), a reroll near him; free Extract interacts, can’t contest Secure. Call in the Cavalry (2 Power) brings them back within Range 3 to interact at once; Lead from the Front gives them a bonus attack; he gains Power when they deal or suffer damage.',
 'ultron-metal-tyrant': 'Ultron Drones (defence 2/2/2, 3 stamina, Flight): Energy Blast 4 dice (Range 3); can’t do objectives; when removed they deal 1 damage to enemies within Range 2 and give him Power. A new one when an allied effect destroys terrain (his own terrain throws).'}
gd = R(gd, "      ${c.inj_note ? `<dt>When Injured</dt><dd>${jtEsc(c.inj_note)}</dd>` : ''}",
          "      ${c.inj_note ? `<dt>When Injured</dt><dd>${jtEsc(c.inj_note)}</dd>` : ''}\n      ${GRUNT_INFO[c.s] ? `<dt>Grunt</dt><dd>${jtEsc(GRUNT_INFO[c.s])} Counted in its numbers: the Grunt’s attack most turns, and some enemy attacks spent on the Grunt instead of on it.</dd>` : ''}")
k = gd.index('function chSpend(c){')
gd = gd[:k] + 'const GRUNT_INFO = ' + _json.dumps(GRUNT_INFO, ensure_ascii=False) + ';\n' + gd[k:]
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('meters stage: Grunt lines')
