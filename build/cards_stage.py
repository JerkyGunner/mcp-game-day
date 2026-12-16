# ---------- Game Day: Characters tab, one card per character (8 Dec 2026) ----------
# Runs after roles_stage.py (build.py execs it). Sources:
#   /home/claude/chars/field_rows.json   model numbers, job, traits (every character and form)
#   /home/claude/chars/focus.json        the hand-written cards (Inhumans, Wakanda, splashes, Uncanny X-Men, Avengers, Onslaught's Grip): strengths, weaknesses, Power rule, verdict
#   /home/claude/chars/field/jarvis_cards.txt  attacks and superpowers from Jarvis Protocol (read 8 Dec 2026)
# The other characters' strengths and weaknesses are generated from the numbers, and say so on the card.
import json, re
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()
ROWS = json.load(open('/home/claude/chars/field_rows.json'))
FOC = json.load(open('/home/claude/chars/focus.json')); FOC = FOC['rows'] if isinstance(FOC, dict) else FOC
FOC = {r['slug']: r for r in FOC}
ALLY_RETAL = {'ghost-rider', 'gwenom'}

def ordn(n):
    n = int(round(n)); s = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'); return f'{n}{s}'

# ----- Jarvis card text: "slug|front|injured changes|second form|second slug"; each side "attacks#powers" -----
TYPE = {'P': 'Physical', 'E': 'Energy', 'M': 'Mystic'}
PT = {'a': 'active', 'r': 'reactive', 'i': 'innate', 'l': 'Leadership'}
def atk(x):
    name, t, rng, dice, cost = x.rsplit('/', 4)
    r = ('Beam ' + rng[1:]) if rng.startswith('B') else ('Area ' + rng[1:]) if rng.startswith('A') else 'Range ' + rng
    return {'n': name, 't': TYPE.get(t, t), 'r': r, 'd': dice, 'c': int(cost) if cost.isdigit() else cost}
def pw(x):
    name, t, cost = x.rsplit('/', 2)
    c = '' if cost in ('', '0') else ('X' if cost == 'X' else ('variable' if cost == '100' else cost))
    return {'n': name, 't': PT.get(t, t), 'c': c}
def parts(s):
    # split on ';' but keep names that contain ';' (M.O.D.O.K.'s "Genius Requires Sacrifice; YOUR Sacrifice...")
    out = []
    for x in s.split(';'):
        if out and '/' not in out[-1]: out[-1] += ';' + x
        else: out.append(x)
    return [x for x in out if x]
def side(s):
    if not s or s == '#': return None
    a, p = (s.split('#', 1) + [''])[:2]
    return {'a': [atk(x) for x in parts(a)], 'p': [pw(x) for x in parts(p)]}
JV = {}
for line in open('/home/claude/chars/field/jarvis_cards.txt', encoding='utf-8').read().strip().split('\n'):
    slug, f, inj, s2, s2slug = line.split('|')
    ia, ip, la, lp = (inj.split('#') + ['', '', '', ''])[:4]
    JV[slug] = {'f': side(f), 'inj': {'a': [atk(x) for x in parts(ia)], 'p': [pw(x) for x in parts(ip)],
                'la': [x.rsplit('/', 4)[0] for x in parts(la)], 'lp': [x.rsplit('/', 2)[0] for x in parts(lp)]},
                's2': side(s2)}

def keywords(card):
    """Rulebook keyword superpowers (Flight, Stealth, Immunity, Healing Factor...) from the innate list."""
    out = []
    for p in (card or {}).get('p', []):
        if p['t'] != 'innate': continue
        for part in re.split(r',\s*(?![^\[]*\])', p['n']):
            part = part.strip()
            if re.match(r'^(Flight|Stealth|Wall ?[Cc]rawler|Peerless|Reserve|Immun(e|ity)|Healing Factor|Gem Bearer|Martial Artist|Phasing)', part):
                out.append(part.replace('Wallcrawler', 'Wall Crawler').replace('Immune [', 'Immunity ['))
    return out

# ----- generated strengths and weaknesses -----
def gen(r):
    T = r['threat']; peers = f"Threat {T}s"
    st, wk = [], []
    tr, tb = r['tough_real_pct'], r['tough_burst_pct']
    if tr >= 70:
        st.append((tr, f"Hard to knock out: {r['tough_real']} attacks spending Power realistically, {ordn(tr)} percentile of {peers}"
                   + (f" (it heals: {r['tough_burst']} if focused down before it can, {ordn(tb)})" if r['heals'] and tb < tr - 10 else '') + '.'))
    dp = r['damage_real_pct']
    if dp >= 70:
        st.append((dp, f"Hits hard: {r['damage_real']:.1f} damage an activation spending Power, {ordn(dp)} percentile"
                   + (f"; its {r['spender_dice']}-dice spender costs {r['spender_cost']} Power" if r['spender_cost'] and r['spender_share'] >= 50 else '') + '.'))
    ep, sp = r['obj_extract_pct'], r['obj_secure_pct']
    if ep is not None and ep >= 70 and not r['no_extract']:
        st.append((ep, f"Good with Extract tokens: {ordn(ep)} percentile for Extract ({ordn(r['carry_pct'])} for moving while carrying)"
                   + (f"; {r['obj_tricks']}" if r['obj_tricks'] else '') + '.'))
    elif r['obj_tricks']:
        st.append((72, f"Objective tricks: {r['obj_tricks']}."))
    if sp is not None and sp >= 70 and not r['no_secure']:
        st.append((sp, f"Holds Secure points: {ordn(sp)} percentile for Secure."))
    cp = r['control_pct']
    if cp >= 70:
        st.append((cp, f"Moves or hampers enemies: {ordn(cp)} percentile for control" + (f"; inflicts {r['inflicts']}" if r['inflicts'] else '') + '.'))
    elif r['inflicts'] and r['conds_real_pct'] >= 70:
        st.append((r['conds_real_pct'], f"Spreads conditions: {r['inflicts']}, {r['conds_real']:.1f} an activation ({ordn(r['conds_real_pct'])} percentile)."))
    if r['support'] >= 2 or r.get('support_pct', 0) >= 80:
        st.append((max(70, r.get('support_pct', 70)), f"Helps allies: {r['support']:g} support points from its superpowers (most characters have 0 or 1)."))
    if r['mobility_pct'] >= 80 and not any('Extract tokens' in x[1] for x in st):
        st.append((r['mobility_pct'], f"Quick: {ordn(r['mobility_pct'])} percentile for mobility across the field ({r['speed']} speed)."))
    if r['guard']:
        st.append((75, f"Protects allies: {r['guard']}."))
    if r['retaliate'] or r['slug'] in ALLY_RETAL:
        st.append((71, 'Hits back when it is attacked' + (', or when a nearby ally is' if r['slug'] in ALLY_RETAL else '') + '.'))
    if r['zone']:
        st.append((71, 'Punishes enemies that move or end near it.'))
    if r['free_range'] >= 5:
        st.append((70, f"Range {r['free_range']} free attack: it can fight from the back."))

    if tr <= 30:
        wk.append((100 - tr, f"Easy to knock out: {r['tough_real']} attacks, {ordn(tr)} percentile of {peers}."))
    elif r['heals'] and tb <= 30:
        wk.append((100 - tb, f"Relies on healing: {r['tough_burst']} attacks if focused down in one round ({ordn(tb)} percentile)."))
    if dp <= 30:
        wk.append((100 - dp, f"Low damage: {r['damage_real']:.1f} an activation, {ordn(dp)} percentile."))
    if r['speed'] == 'Short' or r['mobility_pct'] <= 20:
        wk.append((100 - r['mobility_pct'], f"Slow: {r['speed']} speed, {ordn(r['mobility_pct'])} percentile for mobility."))
    lo = min(r['physical'], r['energy'], r['mystic'])
    if lo <= 2 or r['weakest_real_pct'] <= 25:
        wk.append((100 - r['weakest_real_pct'], f"{r['weakest_to']} is its weak side (defence {dict(Physical=r['physical'], Energy=r['energy'], Mystic=r['mystic'])[r['weakest_to']]}): "
                   f"{r['weakest_real']} attacks to knock out against it, {ordn(r['weakest_real_pct'])} percentile."))
    if r['no_extract']: wk.append((90, "Can't carry Extract tokens."))
    if r['no_secure']: wk.append((90, "Can't contest Secure points."))
    if r['carry_risk']: wk.append((70, 'Drops tokens when it is hurt.'))
    if r['spender_cost'] and r['spender_cost'] >= 5 and r['spender_share'] >= 60:
        wk.append((68, f"Its damage leans on a {r['spender_cost']}-Power spender ({r['spender_share']}% of its damage)."))
    if r['free_range'] <= 2 and r['mobility_pct'] <= 50:
        wk.append((66, f"Short reach: Range {r['free_range']} free attack and {r['speed']} speed."))

    nums = [('toughness', tr), ('damage', dp), ('Extract', ep), ('Secure', sp), ('control', cp), ('mobility', r['mobility_pct'])]
    nums = [x for x in nums if x[1] is not None]
    if not st:
        k, v = max(nums, key=lambda x: x[1]); st.append((v, f"No standout number; its best is {k} ({ordn(v)} percentile)."))
    if not wk:
        k, v = min(nums, key=lambda x: x[1]); wk.append((100 - v, f"No glaring weakness; its lowest number is {k} ({ordn(v)} percentile)."))
    st = [x[1] for x in sorted(st, key=lambda x: -x[0])[:4]]
    wk = [x[1] for x in sorted(wk, key=lambda x: -x[0])[:3]]
    return st, wk

def injury(jv):
    """What changes on the Injured side: a short list, or the whole side when most of the card changes (Hulkbuster's backup suit)."""
    f, inj = jv.get('f'), jv.get('inj')
    if not f or not inj or not (inj['a'] or inj['p'] or inj['la'] or inj['lp']): return {}
    if len(inj['a']) + len(inj['p']) >= 4 and len(inj['la']) + len(inj['lp']) >= 4:
        return {'injside': {'a': [a for a in f['a'] if a['n'] not in inj['la']] + inj['a'], 'p': [p for p in f['p'] if p['n'] not in inj['lp']] + inj['p']}}
    out, lost = [], set(inj['la'] + inj['lp'])
    cost = lambda c: 'Power varies' if c == 'variable' else (f'{c} Power' if c else 'free')
    for a in inj['a']:
        out.append((f"{a['n']} becomes {a['t']}, {a['r']}, {a['d']} dice" + (f", {a['c']} Power" if a['c'] else '')) if a['n'] in lost else
                   f"adds {a['n']} ({a['t']}, {a['r']}, {a['d']} dice" + (f", {a['c']} Power" if a['c'] else '') + ')')
    for p in inj['p']:
        out.append((f"{p['n']} costs {cost(p['c'])}" if p['c'] else f"{p['n']} is free") if p['n'] in lost and p['t'] != 'innate' else
                   (f"{p['n']} becomes innate" if p['n'] in lost else f"adds {p['n']}" + (f" ({cost(p['c'])})" if p['c'] else '')))
    added = {x['n'] for x in inj['a'] + inj['p']}
    out += [f'loses {n}' for n in inj['la'] + inj['lp'] if n not in added]
    return {'injl': out}

def numbers(r):
    return {k: r[k] for k in ('tough_stats', 'tough_rules', 'tough_real', 'tough_allin', 'tough_burst', 'heals', 'damage_free', 'damage_real',
            'damage_extra', 'tough_stats_pct', 'tough_real_pct', 'tough_burst_pct', 'damage_real_pct', 'inflicts', 'conds_real', 'mobility_pct',
            'carry_pct', 'obj_extract_pct', 'obj_secure_pct', 'control_pct', 'support')}


# What changes when the card flips to its Injured side (Jarvis Protocol, both sides read 8 Dec 2026; paraphrased). Shown on the card.
INJ_NOTES = {
 'apocalypse': 'Immune to every special condition (Healthy: Bleed, Incinerate and Stun only).',
 'black-bolt': 'Gains Whisper (Beam 4, 10 dice, 6 Power; Stuns, and Staggers on a wild). Loses A King Serves His People, so he can no longer take attacks for allies.',
 'black-panther': 'Vibranium Armor becomes +2 defence dice for 2 Power against Physical and Energy (Healthy: blanks count against them, free).',
 'bob-agent-of-hydra': 'But HOW!?: if he hasn’t activated this round he is Dazed instead of KO’d, stays Injured and loses 3 Power. If he is ever your last character, you lose.',
 'captain-america': 'I Can Do This All Day: blanks count as successes on every defence roll.',
 'captain-america-first-avenger': 'I Can Do This All Day: blanks count as successes on every defence roll.',
 'colossus': 'Bozhe Moi becomes free: blanks count against Physical and Energy (Healthy: +2 defence dice for 2 Power).',
 'daredevil': 'Gains Devil of Hell’s Kitchen (2 Power: an extra free attack, 1 damage to himself if it rolls a failure). Loses Man Without Fear.',
 'deadpool': 'Maximum Effort! (7 dice, 4 Power; on a wild he advances and damages everyone near him) replaces Duodenum Poke. He still contests objectives as if Healthy.',
 'green-goblin': 'Defence 3/3/5 instead of 4/3/3. Pumpkin Bombs 6 dice, Night of the Goblin 3 Power. Glider Ram replaces Hit and Run and Trick or Treat. Unstable Psyche: rolls 5 dice for extra Power each round, but he can’t interact with or hold objective tokens.',
 'hela-queen-of-hel': 'Queen of Hel: with three Captured Soul tokens she removes all her damage instead of being KO’d. Loses Death’s Embrace.',
 'hulkbuster': 'Becomes the backup Iron Man suit: Physical and Energy defence 2, 6 stamina, Size 2, Flight. For 10 Power it can bring a fresh Hulkbuster back.',
 'iron-man': 'Gains Unibeam (Beam 5, 6 dice, 4 Power; ignores line of sight and cover).',
 'juggernaut': 'Loses his Helmet: Mystic defence drops from 5 to 2 and enemy mystic effects can move him. Gains Avatar of Cyttorak (throw a character or terrain).',
 'loki-god-of-mischief': 'God of Mischief also stops enemies within Range 4 rolling extra dice for criticals.',
 'modok': 'Loses Psionic Force Field (attackers’ wilds no longer turn into blanks).',
 'modok-scientist-supreme': 'Passing an attack to an ally within Range 2 costs no Power (2 Power while Healthy).',
 'phoenix': 'Becomes the Dark Phoenix side: Size 4, 13 stamina, Short speed, new attacks. Phoenix tokens build up, and at 5 she explodes and is KO’d.',
 'sentinel-mk4': 'Plasma Leak (Range 2) replaces Plasma Blast. Gains 1 Power after activating instead of 2.',
 'sentinel-prime-mk4': 'Power Matrix becomes Overloading Power Core: 5 dice for Power each round, but 1 damage to itself when any fails.',
 'shadowland-daredevil': 'Defence 3/3/4 instead of 4/3/3. Demon’s Devastation becomes Mystic and, with There is Only the Beast (3 Power), an Area 2 attack.',
 'shang-chi': 'Dim Mak (Mystic, 10 dice, 5 Power) replaces Rising Phoenix Kick. His reactive powers change: heal or push with his strike, and pull attackers to him.',
 'silver-sable': 'Protect the Asset! (shoots an enemy that attacks an ally carrying a token) replaces Want My Help? Pay Up.',
 'squirrel-girl': 'Guardian Squirrel: once, with Tippy-Toe, she survives being KO’d (removes 1 damage and may be placed).',
 'thanos-the-mad-titan': 'Loses Cosmic Portal.',
 'weapon-x': 'Berserker Rage becomes an Area 2 attack. When KO’d he explodes (5 dice: damage to everyone within Range 2).',
 'wolverine': 'Wild Rage: +1 attack die for each damage on him, but he can’t interact with or hold objective tokens. Also immune to Stagger.',
}
BASE = {}
for r in ROWS:
    if r['form']: continue
    jv = JV.get(r['base_slug'], {})
    f = FOC.get(r['slug'])
    st, wk = gen(r)
    c = {'s': r['slug'], 'n': r['name'], 't': r['threat'], 'af': r['affiliations'], 'ld': r['leads'],
         'j': r['job'] + (' · ' + r['traits'] if r['traits'] else ''), 'why': r['job_why'],
         'stat': f"{r['physical']}/{r['energy']}/{r['mystic']} defence · {r['stamina_healthy']}/{r['stamina_injured']} stamina · {r['speed']} speed · Size {r['size']}",
         'num': numbers(r), 'card': jv.get('f'), 's2': jv.get('s2'), 'kw': keywords(jv.get('f'))}
    c.update(injury(jv))
    if r['slug'] in INJ_NOTES: c['inj_note'] = INJ_NOTES[r['slug']]
    if f:
        c.update(hand=1, st=f['strengths'], wk=f['weaknesses'], pr=f.get('power_rule', ''), vd=f.get('verdict', ''))
    else:
        c.update(hand=0, st=st, wk=wk)
    BASE[r['slug']] = c
for r in ROWS:   # second forms: their own numbers, shown on the base card
    if r['form'] and r['base_slug'] in BASE:
        BASE[r['base_slug']].setdefault('forms', []).append({'n': r['name'], 'j': r['job'] + (' · ' + r['traits'] if r['traits'] else ''), 'num': numbers(r)})
CARDS = sorted(BASE.values(), key=lambda c: c['n'])
print('cards stage:', len(CARDS), 'cards,', sum(c['hand'] for c in CARDS), 'read by hand')

CH_CSS = '''
#chView .wrap{max-width:1200px}
.chbar{display:flex;flex-wrap:wrap;gap:8px;align-items:end;margin:8px 0 4px}
.chbar label{display:grid;gap:2px;font-size:12px;color:var(--muted)}
.chbar input,.chbar select{font:inherit;font-size:14px;padding:6px 8px;border:1px solid var(--line);border-radius:8px;background:var(--surface);color:var(--ink);min-width:150px}
.chbar .chk{display:flex;gap:6px;align-items:center;font-size:14px;color:var(--ink);padding-bottom:8px}
.chbar .chk input{min-width:0;width:auto;padding:0}
.chgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px;margin-top:10px}
.chc{border:1px solid var(--line);border-top:3px solid var(--accent);border-radius:10px;background:var(--surface);padding:12px 14px;display:grid;gap:6px;align-content:start}
.chc h3{margin:0;font-size:16px}.chc .sub{font-size:13px;color:var(--muted)}
.chc .jt-line{font-size:14px}
.chc dl{margin:0;display:grid;gap:2px}.chc dt{font-size:12px;color:var(--muted);margin-top:6px}.chc dd{margin:0;font-size:14px;line-height:1.4}
.chc ul{margin:0;padding-left:18px}.chc li{margin:1px 0}
.chc .src{font-size:11px;letter-spacing:.03em;text-transform:uppercase;border:1px solid var(--line);border-radius:999px;padding:1px 7px;color:var(--muted);justify-self:start}
.chc .src.hand{color:var(--good);border-color:var(--good)}
.chc details summary{cursor:pointer;font-size:13px;color:var(--muted)}
.chc .cardtxt{font-size:13px;line-height:1.45}
.chc.flash{outline:3px solid var(--accent);outline-offset:2px}
.cardlink{font:inherit;font-size:12px;background:none;border:none;color:var(--accent);cursor:pointer;padding:0;text-decoration:underline}
'''

CH_HTML = '''<div id="chView" hidden><main class="wrap">
  <header><h1>Characters</h1>
    <p class="note">Every character on one card: what it is for (job and traits), strengths, weaknesses, the model's numbers and what is on its card. The 28 Inhumans, Wakanda and splash cards were read by hand; the rest are generated from the numbers, so read them as a quick guide.</p></header>
  <div class="chbar">
    <label>Search<input id="chQ" type="search" placeholder="Name, power or affiliation" autocomplete="off"></label>
    <label>Affiliation<select id="chAff"></select></label>
    <label>Threat<select id="chT"><option value="">Any</option><option>2</option><option>3</option><option>4</option><option>5</option><option>6</option><option>7</option></select></label>
    <label>Job or trait<select id="chJob"></select></label>
    <label class="chk"><input id="chHand" type="checkbox"> Read by hand only</label>
  </div>
  <p class="note" id="chCount" aria-live="polite"></p>
  <div id="chLegend"></div>
  <div class="chgrid" id="chGrid"></div>
</main></div>
'''

CH_JS = r'''
/* ===================== CHARACTERS TAB (8 Dec 2026) ===================== */
const CH_CARDS = __CARDS__;
const CH_JOBCOL = {Runner:'#d97706', Thief:'#b45309', Holder:'#2563eb', Backline:'#7c3aed', Frontline:'#059669', Striker:'#dc2626', Enabler:'#0891b2'};
function chOrd(n){ n = Math.round(n); const s = (n % 100 >= 11 && n % 100 <= 13) ? 'th' : ({1:'st',2:'nd',3:'rd'}[n % 10] || 'th'); return n + s; }
function chNumbers(x, t){
  const s = [];
  s.push(`${x.tough_stats} attacks to knock out on stats, ${x.tough_rules} with always-on rules, ${x.tough_real} spending Power realistically` + (x.tough_allin > x.tough_real + 0.05 ? `, ${x.tough_allin} all-in` : '') + (x.heals && x.tough_burst < x.tough_real - 0.05 ? ` (${x.tough_burst} before it can heal)` : '') + '.');
  s.push(`Damage an activation: ${x.damage_free.toFixed(1)} free, ${x.damage_real.toFixed(1)} spending Power` + (x.damage_extra ? ` (${x.damage_extra.toFixed(1)} of it outside attacks)` : '') + '.');
  s.push(`Among Threat ${t}s: ${chOrd(x.tough_stats_pct)} percentile for toughness on stats, ${chOrd(x.tough_real_pct)} with rules and Power, ${chOrd(x.damage_real_pct)} for damage` + (x.control_pct != null ? `, ${chOrd(x.control_pct)} for control` : '') + (x.obj_extract_pct != null ? `, ${chOrd(x.obj_extract_pct)} for Extract` : '') + (x.obj_secure_pct != null ? `, ${chOrd(x.obj_secure_pct)} for Secure` : '') + `; ${chOrd(x.mobility_pct)} for mobility across the field.`);
  if(x.inflicts) s.push(`Inflicts ${x.inflicts}` + (x.conds_real ? `, ${x.conds_real.toFixed(1)} conditions an activation.` : '.'));
  return s.join(' ');
}
function chAtk(a){ return `${jtEsc(a.n)} (${a.t}, ${a.r}, ${a.d} dice${a.c ? ', ' + a.c + ' Power' : ''})`; }
function chPw(p){ return `${jtEsc(p.n)}` + (p.c ? ` (${p.c === 'variable' ? 'Power varies' : p.c + ' Power'})` : ''); }
function chSide(sd){
  if(!sd) return '';
  const by = t => sd.p.filter(p => p.t === t), out = [];
  const end = x => /[.!?)]$/.test(x) ? x : x + '.';
  if(sd.a.length) out.push(`<b>Attacks:</b> ${end(sd.a.map(chAtk).join('; '))}`);
  const L = by('Leadership'); if(L.length) out.push(`<b>Leadership:</b> ${end(L.map(p => jtEsc(p.n)).join('; '))}`);
  [['active', 'Active'], ['reactive', 'Reactive'], ['innate', 'Innate']].forEach(([t, lab]) => { const P = by(t); if(P.length) out.push(`<b>${lab}:</b> ${end(P.map(chPw).join('; '))}`); });
  return out.join('<br>');
}
function chCardHtml(c){
  const ro = jtParse(c.j, true), firstJob = ro.jobs.find(j => CH_JOBCOL[j]);
  const list = v => Array.isArray(v) ? `<ul>${v.map(x => `<li>${jtEsc(x)}</li>`).join('')}</ul>` : jtEsc(v);
  const inj = c.injside ? `<br><b>Injured side:</b><br>${chSide(c.injside)}` : c.injl ? `<br><b>Injured side:</b> ${c.injl.map(jtEsc).join('; ')}.` : '';
  const s2 = c.s2 ? `<br><b>Second form:</b><br>${chSide(c.s2)}` : '';
  const forms = (c.forms || []).map(f => `<br><b>${jtEsc(f.n)}</b> (${jtHtml(jtParse(f.j, true))}): ${chNumbers(f.num, c.t)}`).join('');
  return `<article class="chc" id="ch-${c.s}" style="border-top-color:${CH_JOBCOL[firstJob] || 'var(--line)'}">
    <h3>${jtEsc(c.n)} · Threat ${c.t}</h3>
    <div class="sub">${jtEsc(c.af)}${c.ld ? ` · leads ${jtEsc(c.ld)}` : ''}</div>
    <div class="sub">${jtEsc(c.stat)}${c.kw.length ? ' · ' + c.kw.map(jtEsc).join(', ') : ''}</div>
    <div class="jt-line">${jtHtml(ro)}</div>
    <span class="src${c.hand ? ' hand' : ''}" title="${c.hand ? 'Strengths, weaknesses and Power rule written from the full card text' : 'Strengths and weaknesses picked from the model’s numbers; not read by hand'}">${c.hand ? 'Read by hand' : 'Generated from the numbers'}</span>
    <dl>
      ${c.vd ? `<dt>In short</dt><dd>${jtEsc(c.vd)}</dd>` : ''}
      <dt>Strengths</dt><dd>${list(c.st)}</dd>
      <dt>Weaknesses</dt><dd>${list(c.wk)}</dd>
      ${c.inj_note ? `<dt>When Injured</dt><dd>${jtEsc(c.inj_note)}</dd>` : ''}
      ${c.pr ? `<dt>Power rule</dt><dd>${jtEsc(c.pr)}</dd>` : ''}
    </dl>
    <details><summary>Numbers</summary><div class="cardtxt">${chNumbers(c.num, c.t)}${forms}</div></details>
    <details><summary>On the card (Jarvis Protocol)</summary><div class="cardtxt">${chSide(c.card)}${inj}${s2}</div></details>
    <details><summary>Why this job</summary><div class="cardtxt">${jtEsc(c.why)}</div></details>
  </article>`;
}
const CH = {q: '', aff: '', t: '', job: '', hand: false, built: false};
function chText(c){ return [c.n, c.af, c.ld, c.j, ...(c.card ? c.card.p.map(p => p.n).concat(c.card.a.map(a => a.n)) : [])].join(' ').toLowerCase(); }
function chRender(){
  const q = CH.q.trim().toLowerCase(), list = CH_CARDS.filter(c =>
    (!q || chText(c).includes(q)) && (!CH.aff || c.af.split(', ').includes(CH.aff)) && (!CH.t || String(c.t) === CH.t)
    && (!CH.job || jtParse(c.j, true).jobs.concat(jtParse(c.j, true).traits).includes(CH.job)) && (!CH.hand || c.hand));
  document.getElementById('chGrid').innerHTML = list.map(chCardHtml).join('') || '<p class="note">No character matches.</p>';
  document.getElementById('chCount').textContent = `${list.length} of ${CH_CARDS.length} characters` + (list.length ? '' : '.');
}
function chBuild(){
  if(CH.built) return; CH.built = true;
  const affs = [...new Set(CH_CARDS.flatMap(c => c.af.split(', ')).filter(Boolean))].sort();
  const sel = document.getElementById('chAff'); sel.innerHTML = '<option value="">Any</option>' + affs.map(a => `<option>${jtEsc(a)}</option>`).join('');
  const js = document.getElementById('chJob'); js.innerHTML = '<option value="">Any</option>' + JT_DESC.map(g => `<optgroup label="${jtEsc(g[0])}">${g[1].map(([n]) => `<option>${jtEsc(n)}</option>`).join('')}</optgroup>`).join('');
  document.getElementById('chLegend').innerHTML = jtLegend(false);
  const on = (id, ev, f) => document.getElementById(id).addEventListener(ev, f);
  on('chQ', 'input', e => { CH.q = e.target.value; chRender(); });
  on('chAff', 'change', e => { CH.aff = e.target.value; chRender(); });
  on('chT', 'change', e => { CH.t = e.target.value; chRender(); });
  on('chJob', 'change', e => { CH.job = e.target.value; chRender(); });
  on('chHand', 'change', e => { CH.hand = e.target.checked; chRender(); });
  chRender();
}
/* Open the Characters tab at one character's card (used by "Card" links in Game Day). */
function chOpen(name){
  const k = OC_NORM(name), c = CH_CARDS.find(x => OC_NORM(x.n) === k);
  showTab('ch'); if(!c) return;
  CH.q = ''; CH.aff = ''; CH.t = ''; CH.job = ''; CH.hand = false;
  ['chQ', 'chAff', 'chT', 'chJob'].forEach(id => document.getElementById(id).value = ''); document.getElementById('chHand').checked = false;
  chRender();
  const el = document.getElementById('ch-' + c.s);
  if(el){ el.scrollIntoView({block: 'start'}); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 1600); }
}
document.addEventListener('click', e => { const b = e.target.closest('[data-chcard]'); if(b){ e.preventDefault(); chOpen(b.dataset.chcard); } });
'''

def R(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:80]); return s.replace(a, b)

i = gd.index('</style>'); gd = gd[:i] + CH_CSS + gd[i:]
gd = R(gd, '<button type="button" class="apptab" data-tab="cr" aria-selected="false">Crisis Roller</button></nav>',
          '<button type="button" class="apptab" data-tab="cr" aria-selected="false">Crisis Roller</button><button type="button" class="apptab" data-tab="ch" aria-selected="false">Characters</button></nav>')
gd = R(gd, '<div id="crView" hidden><iframe id="crFrame" title="Crisis Roller" allow="clipboard-write"></iframe></div>\n',
          '<div id="crView" hidden><iframe id="crFrame" title="Crisis Roller" allow="clipboard-write"></iframe></div>\n' + CH_HTML)
gd = R(gd, "  document.getElementById('crView').hidden = t !== 'cr';\n",
          "  document.getElementById('crView').hidden = t !== 'cr';\n  document.getElementById('chView').hidden = t !== 'ch';\n  if(t === 'ch') chBuild();\n")
cards_js = json.dumps(CARDS, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
k = gd.index('function showTab(t){')
gd = gd[:k] + CH_JS.replace('__CARDS__', cards_js) + '\n' + gd[k:]

# "Card" links: their characters (card by card) and your squad list
gd = R(gd, '<p class="note ocrole"><b>${jtHtml(ro)}</b>', '<p class="note ocrole"><b>${jtHtml(ro)}</b> <button type="button" class="cardlink" data-chcard="${esc(name)}">Card</button>')
gd = R(gd, "return `<li><b>${esc(c.n)}</b> <span class=\"note\">${ro ? jtHtml(ro) + esc(src(ro)) : 'no role yet'}",
          "return `<li><b>${esc(c.n)}</b> <button type=\"button\" class=\"cardlink\" data-chcard=\"${esc(c.n)}\">Card</button> <span class=\"note\">${ro ? jtHtml(ro) + esc(src(ro)) : 'no role yet'}")
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('cards stage: Game Day', len(gd))
