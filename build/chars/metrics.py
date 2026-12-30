"""Comparable measures for every MCP character, from Jarvis Protocol card data (read 7 Dec 2026).

Dice (Core Rulebook): 8 faces = critical, wild, hit x2, block, failure, blank x2.
Attack success = critical, wild or hit (4/8). Defence success = critical, wild or block (3/8).
Each critical adds one extra die; extra dice don't add more ("once per roll").
Damage = attack successes - defence successes, minimum 0.
"""
import json, math, statistics as stt
from functools import lru_cache

D = json.load(open('chars.json'))
ROWS, TAGS = D['rows'], D['tags']
ROLES = json.load(open('roles.json'))
# Game Day names that differ from the card names (7 Dec 2026 fix: these six showed as Not rated)
ROLE_SLUG = {'captain-america': 'Captain America (Steve Rogers)', 'captain-america-sam-wilson': 'Captain America (Sam Wilson)',
             'spider-man': 'Spider-Man (Peter Parker)', 'spider-man-miles-morales': 'Spider-Man (Miles Morales)'}
_nrm = lambda x: x.replace('‘', "'").replace('’', "'")
ROLES_N = {_nrm(k): v for k, v in ROLES.items()}

def binom(n, k): return math.comb(n, k)

@lru_cache(None)
def succ_pmf(n, p_succ):
    """Successes from n dice where crit (1/8) is a success and adds 1 extra die (no further extras)."""
    pc = 1 / 8
    po = p_succ - pc            # other successes
    pf = 1 - p_succ
    pmf = {}
    for c in range(n + 1):
        for o in range(n - c + 1):
            f = n - c - o
            pr = math.factorial(n) / (math.factorial(c) * math.factorial(o) * math.factorial(f)) * pc**c * po**o * pf**f
            # c extra dice, each success with p_succ
            for x in range(c + 1):
                q = binom(c, x) * p_succ**x * (1 - p_succ)**(c - x)
                s = c + o + x
                pmf[s] = pmf.get(s, 0) + pr * q
    return tuple(sorted(pmf.items()))

@lru_cache(None)
def exp_dmg(att, dfn, reduce=0):
    a = succ_pmf(att, 4 / 8)
    d = succ_pmf(dfn, 3 / 8) if dfn > 0 else ((0, 1.0),)
    e = 0.0
    for sa, pa in a:
        for sd, pd in d:
            dm = sa - sd
            if dm > 0 and reduce: dm = max(1, dm - reduce)
            if dm > 0: e += pa * pd * dm
    return e

def parse_side(s):
    if not s: return None
    v = s.split(',')
    try:
        return dict(P=int(v[0]), E=int(v[1]), M=int(v[2]), st=int(v[3]), sp=int(v[4]), sz=int(v[5]))
    except ValueError:
        return None

def parse_attacks(s):
    out = []
    for tok in s.split():
        parts = tok.split(':')
        side, typ = parts[0][0], parts[0][1]
        rng, st, cost = parts[1], int(parts[2]), int(parts[3])
        form = len(parts) > 4
        kind = 'beam' if rng.startswith('B') else 'area' if rng.startswith('A') else 'single'
        r = int(rng.lstrip('BA'))
        out.append(dict(side=side, type=typ, rng=r, kind=kind, str=st, cost=cost, form=form))
    return out

REF = 6  # reference attack: 6 dice, about the middle of free (5) and spender (7-8) attacks

GROUPS = {
    'mobility': ['flight', 'placeSelf', 'extraMove', 'charge', 'pounce', 'wallCrawler', 'pursuit', 'hitAndRun', 'speedBuff', 'retreat', 'stealthShadow'],
    'control': ['push', 'throwCharacter2', 'throwCharacter3', 'throwCharacter4', 'throwCharacter5', 'throwCharacterAll', 'throwEverything2', 'throwEverything3',
                'throwEverything4', 'placeEnemy', 'forcedMove', 'magnet', 'slow', 'stun', 'stagger', 'root', 'shock', 'hex', 'skipActivation', 'powerDrain',
                'powerCut', 'judgment', 'trap', 'inhibition', 'damping', 'defNerf', 'atkNerf', 'critNerf', 'shakeNerf', 'healNerf', 'costIncrease'],
    'support': ['healOtherAllied', 'cleanseOtherAllied', 'defBuff', 'atkBuff', 'placeOtherAllied', 'advanceOtherAllied', 'rerollSource', 'batonPass',
                'giveToken', 'freeSuperpower', 'costReduction', 'speedBuff', 'martialArtistBuff'],
    'guard': ['bodyguardMinder', 'bodyguardTaunt', 'bodyguardReversed', 'protector', 'savior', 'mysticGuard'],
    'objective': ['stealToken', 'interactsReroll', 'freeInteracts', 'doubleContest', 'extraVP', 'forceDrop', 'giveToken'],
    'durable': ['hardskin', 'defReroll', 'defMod', 'dodgeReroll', 'dodgeBuff', 'stealth', 'stealthShadow', 'healSelf', 'healingFactor1', 'healingFactor2',
                'healingFactor3', 'deathSave', 'cover', 'absorb', 'deflection', 'martialArtist', 'blanks', 'failuresReroll', 'blocks', 'defBuffSelf', 'counter'],
    'damage': ['atkReroll', 'atkMod', 'pierce', 'noDefMod', 'explosive', 'propagate', 'rapidFire', 'extraAtk', 'bleed', 'incinerate', 'poison', 'chipDamage',
               'unmissable', 'noCover', 'noLos', 'skinPiercer', 'counterAttack', 'collide', 'area', 'beam'],
    'power': ['powerGen', 'greaterPowerPhase', 'greaterPowerPhaseRollDependent', 'gainer', 'reserve'],
    'limits': ['noExtract', 'noSecure', 'selfHarm', 'friendlyFire', 'aimless', 'still'],
}
NOT_SELF_TAGS = {'speedBuff'}

chars = []
for r in ROWS:
    slug, name, threat, base, grunt, aff, hs, is_, ats, pws, tg = r
    h, i = parse_side(hs), parse_side(is_)
    if grunt or not threat or not h: continue
    tags = [TAGS[int(x)] for x in tg.split('.') if x != '']
    atk = parse_attacks(ats)
    hatk = [a for a in atk if a['side'] == 'h'] or atk
    i = i or h
    tough = {}
    for t in 'PEM':
        hits = h['st'] / max(exp_dmg(REF, h[t]), 1e-9) + i['st'] / max(exp_dmg(REF, i[t]), 1e-9)
        tough[t] = hits
    tough['avg'] = stt.mean(tough[t] for t in 'PEM')
    tough['worst'] = min(tough[t] for t in 'PEM')
    free = [a for a in hatk if a['cost'] == 0]
    spend = [a for a in hatk if a['cost'] > 0]
    bf = max(free, key=lambda a: a['str'], default=None)
    bs = max(spend, key=lambda a: a['str'], default=None)
    VSDEF = 3
    c = dict(
        slug=slug, name=name, threat=threat, base=base, aff=[a.rstrip('*') for a in aff.split('|') if a], leader=[a.rstrip('*') for a in aff.split('|') if a.endswith('*')],
        P=h['P'], E=h['E'], M=h['M'], stH=h['st'], stI=i['st'], hp=h['st'] + i['st'], speed=h['sp'], size=h['sz'],
        iP=i['P'], iE=i['E'], iM=i['M'],
        toughP=tough['P'], toughE=tough['E'], toughM=tough['M'], tough=tough['avg'], toughWorst=tough['worst'],
        weakType=min('PEM', key=lambda t: tough[t]), strongType=max('PEM', key=lambda t: tough[t]),
        freeStr=bf['str'] if bf else 0, freeRng=bf['rng'] if bf else 0, freeType=bf['type'] if bf else '', freeKind=bf['kind'] if bf else '',
        freeDmg=exp_dmg(bf['str'], VSDEF) if bf else 0,
        spStr=bs['str'] if bs else 0, spCost=bs['cost'] if bs else 0, spRng=bs['rng'] if bs else 0, spType=bs['type'] if bs else '', spKind=bs['kind'] if bs else '',
        spDmg=exp_dmg(bs['str'], VSDEF) if bs else 0,
        maxRng=max((a['rng'] for a in hatk if a['kind'] == 'single'), default=0),
        atkTypes=''.join(sorted(set(a['type'] for a in hatk))),
        nAtk=len(hatk), tags=tags,
        roles=(ROLES.get(ROLE_SLUG.get(slug, name)) or ROLES_N.get(_nrm(name), ['']))[0],
    )
    for g, lst in GROUPS.items():
        c[g] = sorted(set(t for t in tags if t in lst))
    c['nPowers'] = len([p for p in pws.split() if p.startswith('h')])
    chars.append(c)

# Threat-peer percentiles (0 = lowest, 100 = highest among same-Threat characters)
def pct(vals, v):
    lo = sum(1 for x in vals if x < v); eq = sum(1 for x in vals if x == v)
    return round(100 * (lo + 0.5 * eq) / len(vals))

METRICS = ['tough', 'toughWorst', 'hp', 'freeDmg', 'spDmg', 'maxRng', 'speed']
by_t = {}
NEW_CARDS = {'hulkling', 'speed', 'wiccan'}   # ranked against the field, not part of it yet (30 Dec 2026)
for c in chars:
    if c['slug'] not in NEW_CARDS: by_t.setdefault(c['threat'], []).append(c)
for c in chars:
    peers = by_t[c['threat']]
    if len(peers) < 5:  # thin Threat bands borrow their neighbours
        peers = [x for x in chars if x['slug'] not in NEW_CARDS and abs(x['threat'] - c['threat']) <= 1]
    c['peerN'] = len(peers)
    for m in METRICS:
        c['pct_' + m] = pct([x[m] for x in peers], c[m])
    for g in ['mobility', 'control', 'support', 'durable', 'damage', 'objective']:
        c['pct_' + g] = pct([len(x[g]) for x in peers], len(c[g]))

# Threat baselines
base = {}
for t, lst in sorted(by_t.items()):
    base[t] = dict(n=len(lst), **{m: round(stt.mean(x[m] for x in lst), 2) for m in ['P', 'E', 'M', 'hp', 'tough', 'freeStr', 'freeDmg', 'spStr', 'spDmg', 'maxRng', 'speed']})

json.dump(dict(chars=chars, base=base, ref=REF), open('metrics.json', 'w'), ensure_ascii=False, indent=0)
print(len(chars), 'characters')
for t, b in base.items(): print(t, b)
