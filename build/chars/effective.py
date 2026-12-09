"""Toughness and damage with each card's always-on dice rules (Monte Carlo, 400k rolls per case).

Faces: 0 critical, 1 wild, 2-3 hit, 4 block, 5 failure, 6-7 blank.
Order (Core Rulebook attack sequence): roll, resolve criticals (1 extra die each, once), then modify (rerolls).
Rerolls never touch failures unless the card says so; rerolled criticals add no dice.
"""
import json, numpy as np
rng = np.random.default_rng(7)
N = 400_000
ATT = np.array([1, 1, 1, 1, 0, 0, 0, 0], bool)
DEF = np.array([1, 1, 0, 0, 1, 0, 0, 0], bool)

def roll(n, succ, rerolls=0, reroll_fail=False):
    if n <= 0: return np.zeros(N)
    f = rng.integers(0, 8, size=(N, n))
    crit = (f == 0).sum(1)
    ex = rng.integers(0, 8, size=(N, n))           # up to n extra dice
    mask = np.arange(n)[None, :] < crit[:, None]
    allf = np.concatenate([f, np.where(mask, ex, -1)], 1)   # -1 = no die
    ok = np.where(allf >= 0, succ[np.clip(allf, 0, 7)], False)
    if rerolls:
        can = (allf >= 0) & ~ok & ((allf != 5) | reroll_fail)
        # reroll up to k eligible dice
        order = np.cumsum(can, 1)
        pick = can & (order <= rerolls)
        new = rng.integers(0, 8, size=allf.shape)
        ok = np.where(pick, succ[new], ok)
    return ok.sum(1)

def edmg(att, dfn, a_succ=ATT, a_rr=0, d_succ=DEF, d_rr=0, d_rrfail=False, dr=0, d_bonus=0):
    a = roll(att, a_succ, a_rr)
    d = roll(dfn + d_bonus, d_succ, d_rr, d_rrfail)
    dm = np.maximum(a - d, 0)
    if dr: dm = np.where(dm > 0, np.maximum(1, dm - dr), 0)
    return dm.mean()

with_blanks = DEF.copy(); with_blanks[[6, 7]] = True
with_fail = DEF.copy(); with_fail[5] = True
att_fail = ATT.copy(); att_fail[5] = True

# Always-on defensive rules per character and side ('h' healthy, 'i' injured). types: which attack types it applies to.
R = lambda **k: k
MODS = {
  'black-bolt': R(rr=1), 'king-black-bolt': R(rr=1, dr=1), 'maximus-the-mad': R(rr=1), 'medusa': R(rr=1), 'gorgon': R(rr=1),
  'karnak': R(rr=1, blanksPE_close=True), 'crystal': R(rr=1), 'lockjaw': R(rr=1), 'ms-marvel': R(rr=1),
  'quicksilver': R(rrPE=2), 'okoye': R(rr=1, blanksPE_close=True), 'ultimate-spider-man': R(rr=2, rrfail=True),
  'blue-marvel': R(failsucc=True), 'black-panther': R(blanksPE_h=True),
  'omega-sentinel': R(plus2_one=True), 'hulkbuster': R(dr_h=1, rrPE_i=2),
}
ATT_MODS = {  # always-on attack rules for the free attack
  'black-bolt': 1, 'king-black-bolt': 1, 'maximus-the-mad': 1, 'medusa': 1, 'gorgon': 1, 'karnak': 1, 'crystal': 1, 'lockjaw': 1, 'ms-marvel': 1,
}
REF = 6
M = json.load(open('metrics.json'))
focus = ['black-bolt','king-black-bolt','maximus-the-mad','medusa','gorgon','karnak','crystal','lockjaw','ms-marvel','quicksilver','beast','ronan-the-accuser',
         'black-panther','king-tchalla','killmonger-usurper','killmonger','mbaku','okoye','shuri','black-panther-chosen-of-bast','storm',
         'toad','ghost-spider','ultimate-spider-man','blue-marvel','angela','omega-sentinel','hulkbuster']
by = {c['slug']: c for c in M['chars']}
out = {}
for s in focus:
    c = by[s]; m = MODS.get(s, {})
    res = {}
    for close in (False, True):
        tt = {}
        for t in 'PEM':
            hits = 0
            for side in 'hi':
                dfn = c[t] if side == 'h' else c['i' + t]
                st = c['stH'] if side == 'h' else c['stI']
                succ = DEF; rr = m.get('rr', 0); rrf = m.get('rrfail', False); dr = m.get('dr', 0); bonus = 0
                if m.get('failsucc'): succ = with_fail
                if t in 'PE':
                    if m.get('rrPE'): rr = m['rrPE']
                    if side == 'i' and m.get('rrPE_i'): rr = m['rrPE_i']
                    if close and m.get('blanksPE_close'): succ = with_blanks
                    if side == 'h' and m.get('blanksPE_h'): succ = with_blanks
                if side == 'h' and m.get('dr_h'): dr = m['dr_h']
                if m.get('plus2_one') and t in 'PE': bonus = 2   # one chosen type at a time
                e = edmg(REF, dfn, d_succ=succ, d_rr=rr, d_rrfail=rrf, dr=dr, d_bonus=bonus)
                hits += st / e
            tt[t] = hits
        res['close' if close else 'range'] = tt
    raw = {t: c['tough' + t] for t in 'PEM'}
    # free attack with always-on rerolls / failure rule, against 3 defence dice
    ar = ATT_MODS.get(s, 0)
    asucc = att_fail if s == 'blue-marvel' else ATT
    free_eff = edmg(c['freeStr'], 3, a_succ=asucc, a_rr=ar) if c['freeStr'] else 0
    sp_eff = edmg(c['spStr'], 3, a_succ=asucc, a_rr=ar) if c['spStr'] else 0
    out[s] = dict(raw=raw, eff=res, free_raw=c['freeDmg'], free_eff=free_eff, sp_raw=c['spDmg'], sp_eff=sp_eff)
    print(f"{c['name'][:22]:22} T{c['threat']} raw P{raw['P']:.1f} E{raw['E']:.1f} M{raw['M']:.1f} | eff(range) P{res['range']['P']:.1f} E{res['range']['E']:.1f} M{res['range']['M']:.1f}"
          f" | close P{res['close']['P']:.1f} E{res['close']['E']:.1f} | free {c['freeDmg']:.2f}->{free_eff:.2f} sp {c['spDmg']:.2f}->{sp_eff:.2f}")
json.dump(out, open('effective.json', 'w'))
