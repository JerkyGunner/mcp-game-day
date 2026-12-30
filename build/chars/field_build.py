"""Field-wide numbers for the comparison page: every character and alternate form, with rules and Power.

Inputs: field/cards.txt and field/field.json (field/fieldsim.py), metrics.py's exact dice maths, characters.json (base rows).
Toughness is expected hits to knock out against a 6-dice attack. The stats-only figure is exact (metrics.exp_dmg);
the duel's gain over stats-only (always-on rules, realistic Power, all-in Power) is applied to it, so every figure
stays on one scale. Percentiles compare each card with the 239 base cards at the same Threat (thin bands borrow ±1).
"""
import json, sys
sys.path.insert(0, 'field')
from metrics import exp_dmg
import fieldsim as FS

SIM = json.load(open('field/field.json'))
BURST = json.load(open('field/field_burst.json'))   # healing cards, run with no healing between activations
# Infinity Gem loadouts (8 Dec 2026): fieldsim's "slug+gem[+gem]" cards, run separately (field_gems.json, field_burst_gems.json).
# They are ranked against the base cards at their new Threat but never join the comparison pools, and go to field_gem_rows.json.
SIM.update(json.load(open('field/field_gems.json'))); BURST.update(json.load(open('field/field_burst_gems.json')))
GEM_NAME = {'hz-death': 'the Death card', 'hz-famine': 'the Famine card', 'hz-pestilence': 'the Pestilence card', 'hz-war': 'the War card',
            'master': 'Master of the Horsemen', 'mind': 'Mind Gem', 'power': 'Power Gem', 'reality': 'Reality Gem', 'soul': 'Soul Gem', 'space': 'Space Gem', 'time': 'Time Gem', 'bonded-soul': 'Bonded Soul'}
BASE = {r['slug']: r for r in json.load(open('characters.json'))['rows']}
FORM_LABEL = {'tiny': 'Tiny', 'binary': 'Binary', 'diamond': 'Diamond', 'possessed': 'Possessed', 'embiggened': 'Embiggened'}
TYPES = {'P': 'Physical', 'E': 'Energy', 'M': 'Mystic'}
CNAME = {'S': 'Shock', 'I': 'Incinerate', 'B': 'Bleed', 'X': 'Hex', 'G': 'Stagger', 'T': 'Stun', 'P': 'Poison', 'R': 'Root', 'J': 'Judgment', 'L': 'Slow'}
# superpowers that inflict conditions (Jarvis Protocol, 7 Dec 2026), for the list of what each card can inflict; Leaderships left out
SP_INFLICT = {'abomination': 'P', 'apocalypse': 'BSLI', 'bastion': 'R', 'baron-strucker': 'P', 'cassandra-nova': 'RL', 'cosmic-ghost-rider': 'I',
              'dormammu': 'XI', 'electro': 'S', 'groot': 'R', 'iceman': 'L', 'jack-o-lantern': 'I', 'man-thing': 'I', 'mister-sinister': 'R',
              'omega-red': 'P', 'namor-the-submariner': 'G', 'prime-sentinel-1': 'R', 'prime-sentinel-2': 'R', 'pyro': 'RLI', 'ronan-the-accuser': 'J',
              'red-hulk': 'I', 'scarlet-witch': 'J', 'thor-prince-of-asgard': 'G', 'werewolf-by-night': 'LR'}
def inflicts(card):
    got = set(SP_INFLICT.get(card['slug'], '') if not card['form'] else '')
    for sd in ('H', 'I'):
        for effs in card[sd].get('cond', {}).values():
            for e in effs: got |= set(e[2])
    return ', '.join(CNAME[c] for c in 'GSIBXTPRJL' if c in got)

def analytic(card):
    noinj = any('noinj' in c for c in card['H']['codes'])
    out = {}
    for t in 'PEM':
        v = card['H']['st'] / exp_dmg(6, card['H'][t])
        if not noinj: v += card['I']['st'] / exp_dmg(6, card['I'][t])
        out[t] = v
    return out

CLOSE_P = {'shang-chi': 0.75, 'iron-fist': 0.75}   # rules that work within Range 3; everything else Range 2 (0.43)
rows = []
for card in FS.CARDS:
    k = card['key']; r = SIM[k]; an = analytic(card)
    # Close-range defence (Martial Artist and the like, Stealth): the share of attacks made from within the rule's range.
    # Stealth: attackers must be within Range 3, so half are taken as within Range 2. Other rules (7 Dec 2026, after the
    # Longshanks check showed they were judged only at range): an attacker stands at its free attack's full range half the
    # time and anywhere within it otherwise; over the field's free-attack ranges that puts 43% of attacks within Range 2
    # and 75% within Range 3.
    pc = 0.5 if card.get('stealth') else CLOSE_P.get(card['base_slug'] if 'base_slug' in card else card['slug'], 0.43)
    for v in ('always', 'real', 'allin'):
        if 'avg_close' in r[v]:
            r[v]['tough'] = {t: (1 - pc) * r[v]['tough'][t] + pc * r[v]['close'][t] for t in 'PEM'}
            r[v]['avg'] = (1 - pc) * r[v]['avg'] + pc * r[v]['avg_close']
    a_avg = sum(an.values()) / 3
    def scale(v, t=None):
        if t: return an[t] * r[v]['tough'][t] / r['stats']['tough'][t]
        return a_avg * r[v]['avg'] / r['stats']['avg']
    if k in BURST:
        bb = BURST[k]
        bavg = (1 - pc) * bb['avg'] + pc * bb['avg_close'] if 'avg_close' in bb else bb['avg']
        burst = a_avg * bavg / r['stats']['avg']
    else:
        burst = scale('real')
    real_t = {t: scale('real', t) for t in 'PEM'}
    weakest = min(real_t, key=real_t.get)
    b = BASE[card['slug']]
    def close(v):
        if 'avg_close' not in r[v]: return None
        return a_avg * r[v]['avg_close'] / r['stats']['avg']
    atks = [FS.parse_atk(a) for a in card['H']['atks']]
    free = max((a['dice'] for a in atks if a['cost'] == 0), default=0)
    sp = [a for a in atks if a['cost'] > 0]
    spb = max(sp, key=lambda a: a['dice']) if sp else None
    row = dict(
        slug=k, base_slug=card['slug'], form=FORM_LABEL.get(card['form'], ''),
        name=card['name'] + (f" ({FORM_LABEL[card['form']]})" if card['form'] else ''),
        threat=card['threat'], affiliations=b['affiliations'], leads=b['leads'], group=b['group'] if not card['form'] else '',
        physical=card['H']['P'], energy=card['H']['E'], mystic=card['H']['M'],
        stamina_healthy=card['H']['st'], stamina_injured=0 if any('noinj' in c for c in card['H']['codes']) else card['I']['st'],
        speed=b['speed'], size=b['size'], roles=b['roles'],
        free_dice=free, spender_dice=spb['dice'] if spb else 0, spender_cost=spb['cost'] if spb else 0, free_reach=b['free_reach'] if not card['form'] else '',
        tough_stats=round(a_avg, 1), tough_rules=round(scale('always'), 1), tough_real=round(scale('real'), 1), tough_allin=round(scale('allin'), 1),
        tough_burst=round(burst, 1), heals=k in BURST,
        tough_real_close=round(close('real'), 1) if close('real') else None,
        tough_rules_close=round(close('always'), 1) if close('always') else None,
        tough_allin_close=round(close('allin'), 1) if close('allin') else None,
        weakest_to=TYPES[weakest], weakest_real=round(real_t[weakest], 1),
        damage_free=round(r['always']['dpa'], 2), damage_real=round(r['real']['dpa'], 2), spender_share=round(100 * r['real']['spend_rate']),
        damage_extra=round(r['real'].get('extra', 0), 2),
        conds_real=round(r['real'].get('conds', 0) + r['real'].get('conds_other', 0), 2), conds_dice=round(r['real'].get('conds', 0), 2),
        inflicts=inflicts(card),
        zone=any(FS.parse_code(c) and FS.parse_code(c)['k'] in FS.ZONE for c in card['H']['codes']),
        retaliate=any(FS.parse_code(c) and FS.parse_code(c)['k'] in FS.RETAL for c in card['H']['codes']),
        rules='; '.join(sorted(set(card['H']['codes']) | set(card['I']['codes']))),
        is_form=bool(card['form']), stealth=bool(card.get('stealth')),
        healing=max([FS.parse_code(c)['n'] for c in card['H']['codes'] if FS.parse_code(c) and FS.parse_code(c)['k'] == 'hf'] or [0]),
    )
    if card.get('gems'):
        row.update(is_gem=True, gems=list(card['gems']), gem_base=card['slug'],
                   name=card['name'] + ' with ' + ' and '.join(GEM_NAME[g] for g in card['gems']), group='')
    rows.append(row)

def pct(vals, v):
    lo = sum(1 for x in vals if x < v); eq = sum(1 for x in vals if x == v)
    return round(100 * (lo + 0.5 * eq) / len(vals))
base_rows = [x for x in rows if not x['is_form'] and not x.get('is_gem') and x['slug'] not in FS.NEW_CARDS]   # new cards are ranked against the field but don't join it yet (30 Dec 2026)
by_t = {}
for x in base_rows: by_t.setdefault(x['threat'], []).append(x)
def peers_for(t, gem=False):
    # thin bands borrow ±1. Gem loadouts at Threat 7+ (up to 9, dearer than any card) are compared with every Threat 6+ card
    # (17), the same pool a Threat 7 card gets; the Threat 8 band alone (2 cards, 5 with ±1) is too thin to rank against.
    if gem and t >= 7: return [y for y in base_rows if y['threat'] >= 6]
    p = by_t.get(t, [])
    if len(p) < 5: p = [y for y in base_rows if abs(y['threat'] - t) <= 1]
    return p
# Thin Threat bands (fewer than 20 cards: now Threats 2, 6, 7, 8 and gem loadouts above 8) are ranked against a
# value-for-Threat curve instead of their few peers (20 Dec 2026, change 66 in character-model.md; method in curve.py).
from curve import Curve
CURVE = Curve(base_rows, lambda r, m: r['stamina_healthy'] + r['stamina_injured'] if m == 'stamina' else r.get(m))
ON_CURVE = lambda x: CURVE.thin(x['threat']) and not x.get('is_gem')   # gem loadouts keep their pools (Threat 9 is past every card)
def rank(x, m, peers, v=None, pool=None):
    if ON_CURVE(x): return CURVE.pct(m, x, v)
    v = x[m] if v is None else v
    if v is None: return None
    vals = [y[m] for y in peers if y[m] is not None] if pool is None else pool
    return pct(vals, v)
for x in rows:
    x['rank_method'] = 'curve' if ON_CURVE(x) else 'threat'
    peers = peers_for(x['threat'], x.get('is_gem'))
    x['peers'] = len(peers)
    for m in ('conds_real', 'tough_stats', 'tough_rules', 'tough_real', 'tough_burst', 'tough_allin', 'damage_free', 'damage_real', 'weakest_real'):
        x[m + '_pct'] = rank(x, m, peers)

# ---------- objective play (7 Dec 2026): field/objdata.txt, read from every card ----------
OBJ = {}
for line in open('field/objdata.txt', encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    sl, spd, extra, size, fr, mr, _, tags = line.rstrip('\n').split(',')
    OBJ[sl] = dict(speed=spd, extra=float(extra), size=int(size), free_rng=int(fr), max_rng=int(mr), tags=set(tags.split('+')) - {''})
MOVE_FIX = {'quicksilver': 1.1, 'speed': 1.1, 'electro': 0.0, 'gwenpool': 0.0}   # these movement powers make it drop objective tokens
CARRY_RISK = {'spider-ham', 'supergiant', 'green-goblin', 'wolverine', 'jubilee'}   # drop objective tokens when damaged (Green Goblin's Unstable Psyche and
#   Wolverine's Wild Rage: Injured, they can't interact with or hold objective tokens; Jarvis Protocol, read 8 Dec 2026)
NOT_STEALER = {'toad', 'multiple-man', 'sin', 'spider-man'}   # Jarvis tags them, but they only move tokens from allies (or not at all)
TRICKS = {'stealToken': 'steals tokens', 'forceDrop': 'makes enemies drop tokens', 'freeInteracts': 'free interacts',
          'interactsReroll': 'rerolls interacts', 'longArm': 'interacts from range', 'doubleContest': 'counts double on objectives',
          'extraVP': 'extra VP'}
for x in rows:
    o = OBJ[x['base_slug']]
    if x['base_slug'] in NOT_STEALER: o['tags'] -= {'stealToken', 'forceDrop'}
    x['mobility'] = round({'S': 1, 'M': 1.5, 'L': 2}[o['speed']] + min(1.5, MOVE_FIX.get(x['base_slug'], o['extra'])) + 0.15 * bool({'flight', 'wallCrawler'} & o['tags']), 2)
    x['free_range'], x['max_range'] = o['free_rng'], o['max_rng']
    x['obj_tricks'] = ', '.join(v for k, v in TRICKS.items() if k in o['tags'])
    x['no_extract'], x['no_secure'] = 'noExtract' in o['tags'], 'noSecure' in o['tags']
    x['carry_risk'] = x['base_slug'] in CARRY_RISK
    if {'space', 'hz-famine'} & set(x.get('gems', ())):   # Space Gem / Famine's Vanish Into Dust: place itself Range 2 for 2 Power, once a turn
        x['mobility'] = round(x['mobility'] + 0.5, 2)
CARRY = {}
for line in open('field/objcarry.txt', encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    for kv in line.strip().split(';'):
        k, v = kv.split(','); CARRY[k] = float(v)
CARRY_FIX = {'quicksilver': 0.0, 'speed': 0.0, 'electro': 0.0, 'gwenpool': 0.0}   # those powers make it drop tokens
METR = {c['slug']: c for c in json.load(open('metrics.json'))['chars']}
for x in rows:
    o = OBJ[x['base_slug']]
    x['mobility_carry'] = round({'S': 1, 'M': 1.5, 'L': 2}[o['speed']] + min(1.5, CARRY_FIX.get(x['base_slug'], CARRY.get(x['base_slug'], 0))) + 0.15 * bool({'flight', 'wallCrawler'} & o['tags']), 2)
    x['spender_range'] = METR.get(x['base_slug'], {}).get('spRng', 0)
    if {'space', 'hz-famine'} & set(x.get('gems', ())): x['mobility_carry'] = round(x['mobility_carry'] + 0.5, 2)
mob_all = [y['mobility'] for y in base_rows]
car_all = [y['mobility_carry'] for y in base_rows]
for x in rows:
    x['mobility_pct'] = pct(mob_all, x['mobility']); x['carry_pct'] = pct(car_all, x['mobility_carry'])
    same = [y['stamina_healthy'] + y['stamina_injured'] for y in base_rows if y['threat'] == x['threat']] \
        or [y['stamina_healthy'] + y['stamina_injured'] for y in peers_for(x['threat'], x.get('is_gem'))]
    x['stamina_pct'] = rank(x, 'stamina', None, x['stamina_healthy'] + x['stamina_injured'], same)
# Objective scores (7 Dec 2026, after the Longshanks check): how well it scores, judged against same-Threat characters.
# Extract: mobility while carrying (standardised) + 1 for stealing tokens or making enemies drop them, + 0.7 for free or
#   rerolled interacts or interacting from range, + 0.3 for passing tokens, - 0.5 if it drops tokens when hurt.
# Secure: staying power (realistic toughness, standardised) + 0.3 for Size 3+, + 0.5 if it can't be pushed or thrown,
#   + 1 for counting double on objectives or extra VP. Survival didn't help the Extract score against what players take,
#   and pushing enemies off points didn't help the Secure score, so neither is in.
OPP = json.load(open('field/oppchars.json'))
def _z(vals):
    m = sum(vals) / len(vals); sd = (sum((v - m) ** 2 for v in vals) / len(vals)) ** 0.5
    return lambda v: (v - m) / sd
zc = _z([y['mobility_carry'] for y in base_rows]); zt = _z([y['tough_real'] for y in base_rows])
GRUNT_OBJ = {'elektra': (0.5, 0), 'shadowland-daredevil': (0.5, 0), 'nick-fury': (0.6, 0), 'multiple-man': (0.3, 0.2),
             'red-skull-master-of-hydra': (0, 0.5)}
for x in rows:
    tg = OBJ[x['base_slug']]['tags']; fl = OPP.get(x['base_slug'], {}).get('flags', [])
    e = zc(x['mobility_carry']) + 1.0 * bool({'stealToken', 'forceDrop'} & tg) + 0.7 * bool({'freeInteracts', 'interactsReroll', 'longArm'} & tg) \
        + 0.3 * bool({'batonPass', 'giveToken'} & tg) - 0.5 * x['carry_risk']
    sc = zt(x['tough_real']) + 0.3 * (x['size'] >= 3) + 0.5 * ('np' in fl) + 1.0 * bool({'doubleContest', 'extraVP'} & tg)
    sc += 0.3 * (x['base_slug'] == 'deadpool')   # All Right, Now it's Serious...: Injured, he still contests as if Healthy
    # Grunts (8 Dec 2026): a second body on objectives. Hand Ninjas (Elektra, Shadowland Daredevil) and S.H.I.E.L.D. Agents
    # (Nick Fury) interact with Extract tokens for free and can carry them (Ninja Vanish passes a token; Call in the Cavalry
    # arrives within Range 3 and interacts at once); Multiple Man Duplicates interact for free but only beside another ally;
    # Hydra Troopers interact with Secure tokens for free and come back every Red Skull activation. Judgment-call weights.
    e += GRUNT_OBJ.get(x['base_slug'], (0, 0))[0]; sc += GRUNT_OBJ.get(x['base_slug'], (0, 0))[1]
    x['obj_extract'] = None if x['no_extract'] else round(e, 2)
    x['obj_secure'] = None if x['no_secure'] else round(sc, 2)
for x in rows:
    peers = peers_for(x['threat'], x.get('is_gem'))
    for m in ('obj_extract', 'obj_secure'):
        x[m + '_pct'] = rank(x, m, peers)
# Control and Support scores (7 Dec 2026), from Jarvis Protocol's card tags (field/jarvistags.txt), percentiles within Threat.
# Control: push 1, throw an enemy 1 (+0.5 if it can throw Size 4+), place an enemy 1, pull (magnet) 0.5, move an enemy
#   (forcedMove) 1, collide 0.3; skip an activation 1, drain Power 0.7, cut Power gain 0.5, force rerolls or blunt
#   criticals 0.3, traps 0.3; plus half the conditions it inflicts an activation (standardised).
# Support: 1 per superpower whose text helps allied characters (field/supporttext.txt; Leaderships and Bodyguard/Taunt
#   redirects left out), + 0.5 each for healing, placing or advancing allies or pulling them out of attacks, + 0.25 each for
#   cleansing, protecting or Mystic-shielding allies (Jarvis tags).
TG = {}
for line in open('field/jarvistags.txt', encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    for e in line.strip().split(';'):
        k, v = e.split(':'); TG[k] = set(t for t in v.split(',') if t)
zcond = _z([y['conds_real'] for y in base_rows])
def control_score(x):
    t = TG.get(x['base_slug'], set())
    thr = any(a.startswith('throwCharacter') for a in t); big = bool({'throwCharacter4', 'throwCharacter5', 'throwCharacterAll'} & t)
    d = 1.0 * ('push' in t) + 1.0 * thr + 0.5 * big + 1.0 * ('placeEnemy' in t) + 0.5 * ('magnet' in t) + 1.0 * ('forcedMove' in t) + 0.3 * ('collide' in t)
    lock = 1.0 * ('skipActivation' in t) + 0.7 * ('powerDrain' in t) + 0.5 * ('powerCut' in t) + 0.3 * bool({'forceOpposingReroll', 'critNerf'} & t) + 0.3 * ('trap' in t)
    g_ = x.get('gems', ())
    gem = 1.0 * ('mind' in g_) + 1.0 * ('hz-pestilence' in g_) + 0.7 * ('hz-famine' in g_) + 0.5 * ('master' in g_)
    # Mind Gem: advance an enemy Short; Pestilence: Poison, Root or Slow on every enemy within Range 2; Famine: an enemy loses
    # 1 Power; Master of the Horsemen: Apocalypse may use Consuming Blight or Vanish Into Dust instead of boosting an attack
    return round(d + lock + gem + 0.5 * zcond(x['conds_real']), 2)
ST = {}
for line in open('field/supporttext.txt', encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    for e in line.strip().split(';'):
        k, v = e.split(':'); ST[k] = int(v)
def support_score(x):
    t = TG.get(x['base_slug'], set())
    g = x.get('gems', ())
    gem = 0.5 * ('space' in g and 'placeOtherAllied' not in t) + 0.25 * ('bonded-soul' in g) + 1.0 * ('master' in g)   # Master: the Horsemen's Evolution tokens   # Space: place an ally; Bonded Soul: allies within 4 keep their Power
    return round(ST.get(x['base_slug'], 0) + 0.5 * len({'healOtherAllied', 'placeOtherAllied', 'advanceOtherAllied', 'savior'} & t)
                 + 0.25 * len({'cleanseOtherAllied', 'protector', 'mysticGuard'} & t) + gem, 2)
for x in rows:
    x['control'], x['support'] = control_score(x), support_score(x)
    t = TG.get(x['base_slug'], set())
    x['guard'] = 'Bodyguard' if 'bodyguardMinder' in t else 'Taunt' if 'bodyguardTaunt' in t else ''
for x in rows:
    peers = peers_for(x['threat'], x.get('is_gem'))
    x['control_pct'] = rank(x, 'control', peers); x['support_pct'] = rank(x, 'support', peers)
# a character with two forms is judged for damage on its better form
FORM_D = {}
for y in rows:
    if y['is_form']: FORM_D[y['base_slug']] = max(FORM_D.get(y['base_slug'], 0), y['damage_real_pct'])

def obj_roles(r, out, notes):
    """Objective roles from the data: Extract Runner (mobility, field-wide), Extract Stealer and Pay to Flip (card tricks),
    Secure Specialist (staying power) and Backpoint Sitter (range, damage, toughness)."""
    o = OBJ[r['base_slug']]; tg = o['tags']; mp = r['carry_pct']; tp = r['tough_real_pct']
    tricks = bool({'stealToken', 'forceDrop', 'freeInteracts', 'longArm', 'interactsReroll'} & tg)
    if 'Extract Runner' in out:
        if r['no_extract']: del out['Extract Runner']; notes.append("drop Extract Runner (can't carry Extract tokens)")
        elif mp < 50 and not tricks: del out['Extract Runner']; notes.append(f'drop Extract Runner ({ordn(mp)} percentile mobility while carrying)')
        elif (mp < 65 or r['carry_risk']) and out['Extract Runner'] == 'Extract Runner':
            out['Extract Runner'] = 'Extract Runner (weak)'; notes.append(f"Extract Runner (weak) ({ordn(mp)} percentile mobility while carrying" + (', drops tokens when hurt)' if r['carry_risk'] else ')'))
    elif mp >= 80 and not r['no_extract'] and r['threat'] <= 4:   # big pieces are rarely the ones carrying tokens
        role = 'Extract Runner (weak)' if r['carry_risk'] else 'Extract Runner'
        out['Extract Runner'] = role; notes.append(f'add {role} ({ordn(mp)} percentile mobility while carrying)')
    if {'stealToken', 'forceDrop'} & tg and 'Extract Stealer' not in out and not r['no_extract']:
        out['Extract Stealer'] = 'Extract Stealer'; notes.append('add Extract Stealer (' + ('steals tokens' if 'stealToken' in tg else 'makes enemies drop tokens') + ')')
    if {'freeInteracts', 'interactsReroll'} & tg and 'Pay to Flip Specialist' not in out:
        out['Pay to Flip Specialist'] = 'Pay to Flip Specialist'; notes.append('add Pay to Flip Specialist (' + ('free interacts' if 'freeInteracts' in tg else 'rerolls interacts') + ')')
    if 'Secure Specialist' in out:
        if r['no_secure']: del out['Secure Specialist']; notes.append("drop Secure Specialist (can't contest Secure objectives)")
        elif tp < 35 and out['Secure Specialist'] == 'Secure Specialist' and not ({'doubleContest', 'extraVP'} & tg):
            out['Secure Specialist'] = 'Secure Specialist (weak)'; notes.append(f'Secure Specialist (weak) ({ordn(tp)} percentile staying power)')
    elif {'doubleContest', 'extraVP'} & tg and not r['no_secure']:
        out['Secure Specialist'] = 'Secure Specialist'; notes.append('add Secure Specialist (' + ('counts double on objectives' if 'doubleContest' in tg else 'extra VP') + ')')
    fr, mr = o['free_rng'], o['max_rng']
    if 'Backpoint Sitter' in out:
        if mr <= 3: del out['Backpoint Sitter']; notes.append(f'drop Backpoint Sitter (longest attack Range {mr})')
        elif (fr < 4 or tp < 25) and out['Backpoint Sitter'] == 'Backpoint Sitter':
            out['Backpoint Sitter'] = 'Backpoint Sitter (weak)'
            notes.append('Backpoint Sitter (weak) (' + (f'free attack only Range {fr}' if fr < 4 else f'{ordn(tp)} percentile toughness') + ')')
    elif (fr >= 4 and r['damage_real_pct'] >= 75 and tp >= 40 and r['threat'] <= 4   # a Threat 5+ piece is wasted sitting at the back
          and (r['spender_range'] >= 4 or not r['spender_range'])                         # its damage comes from range, not a melee spender
          and 'Brawler' not in out and r['base_slug'] not in FS.CHARGE and r['slug'] not in FS.CHARGE):   # and nothing pulls it forward
        out['Backpoint Sitter'] = 'Backpoint Sitter'; notes.append(f"add Backpoint Sitter (Range {fr} free attack, {ordn(r['damage_real_pct'])} percentile damage)")

def play_roles(r, out, notes):
    """Control, Support, Bodyguard/Taunt and Brawler from the card tags and the numbers (7 Dec 2026)."""
    cp, sp = r['control_pct'], r['support']; fight = (r['tough_real_pct'] + r['damage_real_pct']) / 2
    if 'Control' in out:
        if cp < 20 and out['Control'] == 'Control': out['Control'] = 'Control (weak)'; notes.append(f'Control (weak) ({ordn(cp)} percentile control)')
    elif cp >= 85:
        out['Control'] = 'Control'; notes.append(f'add Control ({ordn(cp)} percentile control)')
    if 'Support' in out:
        if sp == 0 and out['Support'] == 'Support': out['Support'] = 'Support (weak)'; notes.append('Support (weak) (no rule that helps allies)')
    elif sp >= 2.5:
        out['Support'] = 'Support'; notes.append(f'add Support ({sp:g} points of ally help)')
    g = r['guard']
    if g and g not in out:
        out[g] = g; notes.append(f'add {g} (' + ('takes attacks for allies' if g == 'Bodyguard' else 'draws attacks to itself') + ')')
    for gr in ('Bodyguard', 'Taunt'):
        if gr in out and out[gr] == gr and r['tough_burst_pct'] < 35:
            out[gr] = gr + ' (weak)'; notes.append(f"{gr} (weak) ({ordn(r['tough_burst_pct'])} percentile burst toughness)")
    if 'Brawler' in out and out['Brawler'] == 'Brawler' and fight < 35:
        out['Brawler'] = 'Brawler (weak)'; notes.append(f'Brawler (weak) (toughness and damage average the {ordn(round(fight))} percentile)')

def ordn(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"

def auto_roles(r):
    """Roles suggested from the numbers: Tank/Durable, Damage Dealer, objective roles, Sustainer, Zone Denier, Retaliator; at most 4."""
    cur = [x for x in r['roles'].split(', ') if x and x != 'Not rated']
    base = lambda x: x.split(' (')[0]
    out = {base(x): x for x in cur}
    tp, bp, dp, notes = r['tough_real_pct'], r['tough_burst_pct'], r['damage_real_pct'], []
    dpj = max(dp, FORM_D.get(r['slug'], 0)) if not r['is_form'] else dp   # two-form characters: the better form
    dwhat = 'damage' + (' in its other form' if dpj > dp else '')
    # Tank: a hard-to-kill piece that also stands in front (a front-line role, Size 3+, or lots of stamina for its Threat);
    # one that is hard to kill only through tricks and rerolls is Durable instead
    front = bool({'Brawler', 'Bodyguard', 'Taunt', 'Secure Specialist'} & set(map(base, cur))) or r['size'] >= 3 or r['stamina_pct'] >= 60
    if 'Tank' in out:
        if bp < 50: del out['Tank']; notes.append(f'drop Tank ({ordn(bp)} percentile burst toughness)')
        elif bp < 65 and out['Tank'] == 'Tank': out['Tank'] = 'Tank (weak)'; notes.append(f'Tank (weak) ({ordn(bp)} percentile burst toughness)')
    elif bp >= 80:
        role = 'Tank' if front else 'Durable'
        out[role] = role; notes.append(f'add {role} ({ordn(bp)} percentile burst toughness' + ('' if front else ', but no front-line presence') + ')')
    # Damage Dealer: never removed by the numbers (range, area attacks and set-up aren't all modelled), only marked weak
    if 'Damage Dealer' in out:
        if dpj < 55 and out['Damage Dealer'] == 'Damage Dealer': out['Damage Dealer'] = 'Damage Dealer (weak)'; notes.append(f'Damage Dealer (weak) ({ordn(dpj)} percentile {dwhat})')
    elif dpj >= 80:
        out['Damage Dealer'] = 'Damage Dealer'; notes.append(f'add Damage Dealer ({ordn(dpj)} percentile {dwhat})')
    obj_roles(r, out, notes)
    play_roles(r, out, notes)
    sus = r['heals'] and tp >= 65 and tp - bp >= 10
    if sus and 'Sustainer' not in out:
        out['Sustainer'] = 'Sustainer'; notes.append(f'add Sustainer (heals; staying power {ordn(tp)}, burst {ordn(bp)} percentile)')
    for role, flag, why in (('Zone Denier', r['zone'], 'punishes enemies that move near it'), ('Retaliator', r['retaliate'], 'hits back when attacked')):
        if flag and role not in out:
            out[role] = role; notes.append(f'add {role} ({why})')
    r['_flags'] = dict(out)   # every role before the cap, for jobs and traits
    # at most 4 roles: Game Day's own roles first (weak ones last), then the strongest additions
    if len(out) > 4:
        def score(k):
            v = out[k]; weak = v.endswith('(weak)') or '(' in v
            if k in map(base, cur): return (0 if not weak else 2, 0)
            sc = {'Tank': bp, 'Durable': bp, 'Damage Dealer': dpj, 'Extract Runner': mp_, 'Backpoint Sitter': dp, 'Sustainer': tp, 'Control': r['control_pct'], 'Support': 50 + 10 * r['support']}.get(k, 70)
            return (1 if not weak else 3, -sc)
        mp_ = r['carry_pct']
        keep = sorted(out, key=score)[:4]
        dropped = [out[k] for k in out if k not in keep]
        notes.append('kept to 4 roles (left out ' + ', '.join(dropped) + ')')
        out = {k: out[k] for k in out if k in keep}
    rated = bool(cur)
    r['roles_auto'] = ', '.join(out.values()) or '—'
    r['role_change_auto'] = 'Change' if notes and rated else ('Check' if not rated else 'Fits')
    lead = ('Change: ' + '; '.join(notes) + '.') if notes and rated else ('Not rated in Game Day' + (': ' + '; '.join(notes) if notes else '') + '.') if not rated else 'Fits.'
    r['verdict_auto'] = lead + f" Toughness {ordn(tp)}" + (f" (burst {ordn(bp)})" if r['heals'] else '') + f" and damage {ordn(dp)} percentile " + (f"for a Threat {r['threat']} (value curve)" if r.get('rank_method') == 'curve' else f"of Threat {r['threat']}") + ", with rules and Power."
for x in rows: auto_roles(x)

# ---------- Jobs and traits (8 Dec 2026) ----------
# Job = what the character is for on the table: one fight job (Frontline, Striker, Enabler) for everyone, and an
# objective job (Thief, Runner, Holder, Backline) where it has one. Traits = how it does things, as many as apply.
# Built on the roles above (SG Protocol's community roles, adjusted from the cards and the numbers), so expert
# judgement carries over, with the numbers deciding between jobs.
FIGHT = ('Frontline', 'Striker', 'Enabler', 'Controller')   # Enabler split 16 Dec 2026: Enabler helps allies, Controller hinders enemies
# the 28 characters read card by card (build_data.py FOCUS): their hand-judged roles stand in for the community roles
def _hand_roles():
    src = open('build_data.py', encoding='utf-8').read(); i = src.index('FOCUS = {'); j = src.index('\n}\n', i)
    ns = {}; exec(src[i:j + 3], {}, ns)
    # only the 28 whose roles were judged by hand (7-8 Dec); later hand-written summaries (Uncanny X-Men, 16 Dec) keep the community roles and the numbers' jobs
    import re as _re
    later = {s for name in ('UXM', 'AVG', 'ONS') for s in _re.findall(r"'([a-z0-9-]+)'", _re.search(r"^%s = \[(.*?)\]" % name, src, _re.M).group(1))} | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^NEAR = \{(.*?)\}", src, _re.M).group(1))) | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^CAB = \{(.*?)\}", src, _re.M).group(1))) | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^DEF = \{(.*?)\}", src, _re.M).group(1))) | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^CRS = \{(.*?)\}", src, _re.M).group(1))) | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^GOG = \{(.*?)\}", src, _re.M).group(1))) | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^WEB = \{(.*?)\}", src, _re.M).group(1))) | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^B4 = \{(.*?)\}", src, _re.M).group(1))) | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^LAST = \{(.*?)\}", src, _re.M).group(1))) | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^YNG = \{(.*?)\}", src, _re.M).group(1)))
    return {k: v[0] for k, v in ns['FOCUS'].items() if k not in later}
HAND = _hand_roles()
# hit back when a nearby ALLY is attacked (card text, Jarvis Protocol, read 8 Dec 2026): Wicked's Judgement, Pick on Someone Your Own Size
ALLY_RETAL = {'ghost-rider', 'gwenom'}
# share of a card's damage that comes from Range 3+ attacks (every attack on Jarvis, free and spender; the duel's free/spender split,
# each split across its attacks by dice). Settles cards that qualify for both Backline and Frontline (change 68, 20 Dec 2026, Matthew)
def _atk_list():
    import re as _re
    out = {}
    for l in open('field/jarvis_cards.txt', encoding='utf-8'):
        s, rest = l.rstrip('\n').split('|', 1); at = []
        for x in rest.split('#')[0].split(';'):
            p = x.split('/')
            if len(p) >= 5: at.append((int(_re.sub(r'\D', '', p[2]) or 0), int(p[3]), int(p[4] or 0)))
        out[s] = at
    return out
ATKS = _atk_list()
def far_share(r):
    at = ATKS.get(r.get('gem_base') or r.get('base_slug') or r['slug'], [])
    fr = [a for a in at if a[2] == 0]; sp = [a for a in at if a[2] > 0]
    ss = (r.get('spender_share') or 0) / 100
    if not sp: ss = 0
    if not fr: ss = 1
    tot = far = 0
    for grp, w in ((fr, 1 - ss), (sp, ss)):
        D = sum(a[1] for a in grp)
        for a in grp: f = w * a[1] / D; tot += f; far += f * (a[0] >= 3)
    return far / tot if tot else None
def jobs_traits(r):
    f = r.pop('_flags')
    hk = r['slug']   # hand roles were judged at the card's own Threat, so a gem loadout (new Threat) uses the numbers
    if hk in HAND:
        f = {x.split(' (')[0]: x for x in HAND[hk].split(', ')}
        f = {k: (v if v.endswith('(weak)') else k) for k, v in f.items()}   # 'Tank (close range)' counts as a full fit
    full = {k for k, v in f.items() if '(' not in v}; has = lambda *ks: any(k in full for k in ks)
    tp, bp, dp, cp, sp = r['tough_real_pct'], r['tough_burst_pct'], r['damage_real_pct'], r['control_pct'], r['support']
    dpj = max(dp, FORM_D.get(r['slug'], 0)) if not r['is_form'] else dp
    why = []
    weak = lambda *ks: any(k in f and k not in full for k in ks)
    # objective job
    cand = {}
    if has('Extract Stealer', 'Pay to Flip Specialist'): cand['Thief'] = 101
    # a weak community fit still counts, at a lower score, so a slow runner is still a runner
    ok = lambda k: has(k) or weak(k); lo = lambda k: 1 if has(k) else 0.8
    if ok('Extract Runner') and not r.get('no_extract'): cand['Runner'] = lo('Extract Runner') * (r['obj_extract_pct'] if r['obj_extract_pct'] is not None else 50)
    # the data alone also makes a runner: Extract 80th+ for its Threat and able to carry (any Threat; the old flag stopped at 4).
    # Scored like a weak fit, so a community-rated runner still wins a tie (8 Dec 2026, after Ghost Rider: Extract 96th, no job for it)
    elif not r.get('no_extract') and (r['obj_extract_pct'] or 0) >= 80 and not (ok('Secure Specialist') or ok('Backpoint Sitter')):
        cand['Runner'] = 0.8 * r['obj_extract_pct']   # only where the roles give it no point-holding job; applies to the 28 hand-reviewed cards too (16 Dec 2026: hand roles had hidden Lockjaw, King T'Challa and Killmonger, Usurper as runners)
    if ok('Secure Specialist') and not r.get('no_secure'): cand['Holder'] = lo('Secure Specialist') * (r['obj_secure_pct'] if r['obj_secure_pct'] is not None else 50)
    if ok('Backpoint Sitter'): cand['Backline'] = lo('Backpoint Sitter') * (dpj + (r['obj_secure_pct'] or 0)) / 2
    # Thief is about tokens it takes rather than how it plays, so it sits beside the best other objective job (Namor: Runner, Thief)
    rest = {k: v for k, v in cand.items() if k != 'Thief'}
    objs = (['Thief'] if 'Thief' in cand else []) + ([max(rest, key=rest.get)] if rest else [])
    objs = [o for o in ('Runner', 'Holder', 'Backline', 'Thief') if o in objs]
    obj = objs[0] if objs else None
    # fight job: the strongest of standing in front, killing things, helping allies (Enabler) and hindering enemies (Controller), each lifted when the card's
    # community roles say so (+25, +12 for a weak fit); standing in front needs front-line presence (as for Tank)
    front = has('Brawler', 'Bodyguard', 'Taunt', 'Secure Specialist', 'Tank') or r['size'] >= 3 or r['stamina_pct'] >= 60
    sup = min(100, 40 + 15 * sp) if sp > 0 else 0
    sc = {'Frontline': bp * (1 if front else 0.6) + 25 * has('Tank', 'Bodyguard', 'Taunt', 'Brawler') + 12 * weak('Tank', 'Bodyguard', 'Taunt', 'Brawler'),
          'Striker': dpj + 25 * has('Damage Dealer', 'Glass Cannon') + 12 * weak('Damage Dealer') + 10 * has('Brawler'),
          'Enabler': sup + 25 * has('Support') + 10 * weak('Support'), 'Controller': 0.8 * cp + 15 * has('Control') + 8 * weak('Control')}
    fight = max(FIGHT, key=lambda k: (sc[k], -FIGHT.index(k)))
    if obj and sc[fight] < 70: fight = None   # a pure objective piece: no fight job forced on it
    # Backline and Frontline pull a card two ways: where it qualifies for both, its attack ranges decide (change 68). At least half its
    # damage from Range 3+ keeps Backline and takes the next best fight job; otherwise it keeps Frontline and loses Backline.
    if 'Backline' in objs and fight == 'Frontline':
        fs = far_share(r)
        if fs is not None and fs >= 0.5:
            fight = max([k for k in FIGHT if k != 'Frontline'], key=lambda k: (sc[k], -FIGHT.index(k)))
            why.append(f"Range: {round(100 * fs)}% of its damage from Range 3+, so Backline rather than Frontline.")
        else:
            rest.pop('Backline', None)
            objs = (['Thief'] if 'Thief' in cand else []) + ([max(rest, key=rest.get)] if rest else [])
            objs = [o for o in ('Runner', 'Holder', 'Backline', 'Thief') if o in objs]
            obj = objs[0] if objs else None
            why.append(f"Range: only {round(100 * (fs or 0))}% of its damage from Range 3+, so Frontline rather than Backline.")
    if obj and fight and sc[fight] < 70: fight = None
    r['job'] = ', '.join(objs + ([fight] if fight else []))
    t = []
    if bp >= 75 or has('Tank', 'Durable'): t.append('Tough')
    if bp <= 15 or has('Glass Cannon'): t.append('Fragile')
    if 'Sustainer' in full: t.append('Heals')
    if dpj >= 75: t.append('Hits hard')
    if cp >= 75: t.append('Controls')
    if sp >= 2.5 or has('Support'): t.append('Supports')
    if has('Bodyguard', 'Taunt') or weak('Bodyguard', 'Taunt'): t.append('Guards')   # a weak guard still has the power (14 Dec, She-Hulk)
    if r['retaliate'] or 'Retaliator' in full or (r.get('gem_base') or r['slug']) in ALLY_RETAL: t.append('Retaliates')
    if r['zone'] or 'Zone Denier' in full: t.append('Zones')
    if has('Grunt Parent'): t.append('Grunts')
    r['traits'] = ', '.join(t)
    ow = {'Thief': lambda: 'steals tokens or makes interacting cheap', 'Runner': lambda: f"Extract {ordn(r['obj_extract_pct'])} percentile" + ('' if ok('Extract Runner') else ' (from the data; no community runner role)'),
          'Holder': lambda: f"Secure {ordn(r['obj_secure_pct'])} percentile" if r['obj_secure_pct'] is not None else 'Secure Specialist', 'Backline': lambda: f"Range 4+ attacks, damage {ordn(dpj)} percentile"}
    r['job_why'] = ''.join(f"{o}: " + ow[o]() + '. ' for o in objs) \
        + (f"{fight}: " if fight else 'No fight job: ') + f"front {round(sc['Frontline'])}, strike {round(sc['Striker'])}, enable {round(sc['Enabler'])}, control {round(sc['Controller'])} (percentile score, +25 when its community roles say so; control counts at 0.8, +15 for a Control role; 70 needed beside an objective job)." + ''.join(' ' + w for w in why)
for x in rows: jobs_traits(x)
# 24 Dec 2026: self-movement corrections for The Wrecking Crew, Sabretooth, Apex Predator, The Orb, Tigra and Werewolf by Night move
# the field by a point, which tipped these across a cut-off with nothing on their own cards changed. Their jobs and traits stay as
# they were; delete an entry when that character's own card data changes.
JOB_HOLD = {'agent-venom': ('Runner, Striker', 'Fragile, Hits hard'), 'hulk': ('Striker', 'Controls'), 'rescue': ('Runner, Enabler', 'Tough, Supports'),
            'squirrel-girl': ('Striker', 'Tough, Controls'), 'venom': ('Holder, Striker', 'Hits hard, Controls, Retaliates')}
for x in rows:
    if x['slug'] in JOB_HOLD and (x['job'], x['traits']) != JOB_HOLD[x['slug']]:
        x['job'], x['traits'] = JOB_HOLD[x['slug']]; x['job_why'] += ' Within a point of the cut-off, so its job and traits are kept.'

gem_rows = [x for x in rows if x.get('is_gem')]; rows = [x for x in rows if not x.get('is_gem')]
json.dump(rows, open('field_rows.json', 'w'), ensure_ascii=False)
json.dump(gem_rows, open('field_gem_rows.json', 'w'), ensure_ascii=False)
print(len(rows), 'rows;', len(base_rows), 'base;', len(gem_rows), 'gem loadouts')
