"""Power-aware duel simulation for the 28 Inhumans, Wakanda and splash characters.

Each game: the character is attacked by a plain 6-dice attacker (one type: Physical, Energy or Mystic),
twice a round, until it is knocked out. Its own activation falls between the two attacks.
Round: Power Phase (+1, plus card extras) -> enemy attack -> its activation (one attack) -> enemy attack -> Cleanup.
Rules (Core Rulebook): +1 Power per damage suffered from an enemy effect (max 10 Power); excess damage is ignored;
a Healthy character reduced to 0 is Dazed (no activation, can't be targeted) and flips to Injured at Cleanup;
an Injured character reduced to 0 is KO'd. Criticals add one die each, once per roll; failures can't be rerolled
unless a card says so; the same die is rerolled once per ability.

Variants:
  stats    - stats and stamina only
  always   - plus always-on card rules
  real     - plus Power rules, keeping enough Power for one spender attack a round
  allin    - plus Power rules, every Power into survival (free attack only)
Output: attacks to knock out (mean), per attack type; sustained damage per activation against 3 defence dice.
"""
import json, numpy as np

rng = np.random.default_rng(11)
NG = 20000                 # games per case
ENEMY = 6                  # enemy attack dice
ATT = np.array([1, 1, 1, 1, 0, 0, 0, 0], bool)   # 0 crit, 1 wild, 2-3 hit, 4 block, 5 failure, 6-7 blank
DEF = np.array([1, 1, 0, 0, 1, 0, 0, 0], bool)
DEF_BL = DEF.copy(); DEF_BL[[6, 7]] = True
DEF_FA = DEF.copy(); DEF_FA[5] = True
ATT_FA = ATT.copy(); ATT_FA[5] = True


def roll(n):
    """n: int array of dice per game. Returns faces (N, 2*max) with -1 for no die."""
    m = max(int(n.max()), 1)
    f = rng.integers(0, 8, size=(len(n), m))
    f = np.where(np.arange(m)[None, :] < n[:, None], f, -1)
    crit = (f == 0).sum(1)
    ex = rng.integers(0, 8, size=(len(n), m))
    ex = np.where(np.arange(m)[None, :] < crit[:, None], ex, -1)
    return np.concatenate([f, ex], 1)


def count(f, table):
    return np.where(f >= 0, table[np.clip(f, 0, 7)], False).sum(1)


def count2(f, table_a, table_b, use_b):
    a = count(f, table_a); b = count(f, table_b)
    return np.where(use_b, b, a)


def reroll(f, table, k, allow_fail=False, want_success=False):
    """Reroll up to k (array or int) dice per game. want_success=False: reroll non-successes (own dice).
    want_success=True: reroll successes (an enemy's dice)."""
    k = np.broadcast_to(np.asarray(k), (f.shape[0],))
    ok = np.where(f >= 0, table[np.clip(f, 0, 7)], False)
    can = (f >= 0) & (ok if want_success else ~ok)
    if not allow_fail:
        can &= f != 5
    pick = can & (np.cumsum(can, 1) <= k[:, None])
    new = rng.integers(0, 8, size=f.shape)
    return np.where(pick, new, f), pick.sum(1)


# ---------- characters ----------
def S(p, e, m, st, *_):
    return dict(P=p, E=e, M=m, st=st)

def parse_stats(s):
    p, e, m, st, *_ = map(int, s.split(','))
    return dict(P=p, E=e, M=m, st=st)

D = json.load(open('chars.json'))
BY = {r[0]: r for r in D['rows']}

# Option: (name, cost, dice, extra) ; extra keys: rr (own rerolls), rrany (reroll any non-failure), fs (failures succeed),
# gain ('dmg' or int), cap (max damage), side ('h'/'i'), flaw (Karnak: add failures of both rolls), finisher (BP CoB),
# twin (Crystal: second attack dice), fury (Usurper: + damage on card), noweak (can't take Karnak's +3)
O = lambda name, cost, dice, **k: dict(name=name, cost=cost, dice=dice, **k)
SPEC = {
 'black-bolt': dict(rr=1, def_paid=dict(kind='bonus', cost=2, n=2), pp=1,
    opts=[O('Energy Bolt', 0, 6, rr=1, gain='dmg'), O('Master Punch', 3, 7, rr=1), O('Whisper', 6, 10, rr=1, side='i')]),
 'king-black-bolt': dict(rr=1, dr=1, pp=1,
    opts=[O('Sonic Blast', 0, 5, rr=1, gain=1), O('Sonic Blast + Increase the Volume', 3, 7, rr=1, gain=1),
          O('Wrath of the Midnight King', 4, 8, rr=1), O('Wrath + Increase the Volume', 7, 10, rr=1)]),
 'maximus-the-mad': dict(rr=1, def_paid=dict(kind='enemy_rr', cost=2, n=2),
    opts=[O('Brain Freeze', 0, 5, rr=1, gain='dmg'), O('Neuro-Annihilation', 5, 9, rr=1)]),
 'medusa': dict(rr=1, opts=[O('Braid Bash', 0, 5, rr=1, gain='dmg'), O('Split Ends', 6, 7, rr=1)]),
 'gorgon': dict(rr=1, opts=[O('Mace Strike', 0, 5, rr=1, gain='dmg'), O('God Crusher', 4, 8, rr=1)]),
 'karnak': dict(rr=1, ma=True, weakness=True, meditate=True,
    opts=[O('Shattering Strike', 0, 5, rr=1, gain='dmg'), O('Let Me Show You Your Flaw', 4, 7, rr=1, flaw=True)]),
 'crystal': dict(rr=1, opts=[O('Earth-Shaker', 0, 5, rr=1, gain=1), O('Earth-Shaker + Elemental Onslaught', 4, 5, rr=1, gain=2, twin=4)]),
 'lockjaw': dict(rr=1, act_gain=3, opts=[O('Bite', 0, 4, rr=1, gain='dmg')]),
 'ms-marvel': dict(rr=1, opts=[O('Morpho-Punch', 0, 4, rr=1, gain=1)]),
 'quicksilver': dict(rrPE=2, opts=[O('Supersonic Strike', 0, 4, gain='dmg'), O('Spender', 2, 6)]),
 'beast': dict(def_paid=dict(kind='buy_rr', cost=1, n=3), fail_gain=True,
    opts=[O('Acrobatic Strike', 0, 5, gain='dmg'), O('Animalistic Freestyle', 4, 6)]),
 'ronan-the-accuser': dict(opts=[O('Strike', 0, 5, gain='dmg'), O('Kree Justice', 4, 8)]),
 'black-panther': dict(blanksPE_h=True, def_paid=dict(kind='bonus', cost=2, n=2, side='i', types='PE'),
    opts=[O('Strike', 0, 5, gain='dmg'), O('Strike + Mantle', 2, 5, rrany=True, gain='dmg')]
         + [O(f'Kinetic Burst ({3+x})', 3 + x, 6 + x) for x in range(4)]
         + [O(f'Kinetic Burst ({3+x}) + Mantle', 5 + x, 6 + x, rrany=True) for x in range(4)]),
 'king-tchalla': dict(pr=1, opts=[O('Vibranium Spear', 0, 6, rr=2, gain='dmg'), O('Vibranium Spear + Bound', 3, 6, rr=4, gain='dmg'),
    O('Spender', 4, 8)]),
 'killmonger-usurper': dict(opts=[O('Vibranium Weapons', 0, 5, gain='dmg'), O("K'Liluna's Fury", 3, 6, fury=True)]),
 'killmonger': dict(opts=[O('Vibranium Weapons', 0, 5, gain='dmg'), O('Black Ops Strike', 3, 7)]),
 'mbaku': dict(opts=[O('Knobkerrie', 0, 5, gain='dmg'), O('Wrath of the Jabari', 4, 8)]),
 'okoye': dict(rr=1, ma=True, opts=[O('Strike', 0, 4, gain='dmg'), O('Spender', 4, 5)]),
 'shuri': dict(fail_gain=True, opts=[O('Panther Gauntlets', 0, 6, gain=1, cap=1), O('Spender', 4, 7)]),
 'black-panther-chosen-of-bast': dict(opts=[O('Panther Strike', 0, 5, gain='dmg'), O('Spirit Predator', 4, 7, finisher=True)]),
 'storm': dict(opts=[O('Lightning Bolt', 0, 4, gain='dmg'), O('Lightning Bolt + Eye of the Storm', 2, 6, gain='dmg'),
    O('Hurricane', 4, 6), O('Hurricane + Eye of the Storm', 6, 8)]),
 'toad': dict(opts=[O('Tongue Lash', 0, 4, gain='dmg'), O('Spender', 2, 5)]),
 'ghost-spider': dict(opts=[O('Spider Technique', 0, 4, gain='dmg'), O('Freestyle Beatdown', 3, 6)]),
 'ultimate-spider-man': dict(rr=2, rrfail=True, opts=[O('Swinging Strike', 0, 5, gain='dmg'), O('Swinging Strike + Web Swing', 2, 7, gain='dmg'),
    O('Mastered Venom Blast', 4, 8)]),
 'blue-marvel': dict(fs=True, fail_gain=True, def_paid=dict(kind='rr_all', cost=3),
    opts=[O('Anti-Matter Blast', 0, 6, fs=True, gain='dmg'), O('Let Loose', 5, 8, fs=True)]),
 'angela': dict(pp=1, opts=[O('Xiphos', 0, 6, gain='dmg'), O("Heven's Wrath (v Threat 4)", 4, 9)]),
 'omega-sentinel': dict(omega=True, opts=[O('Dynamistic Bio-Blast', 0, 5, gain='dmg'), O('Engineered Extermination', 4, 7)]),
 'hulkbuster': dict(dr_h=1, pp_h=1, rrPE_i=2, hulk=True,
    opts=[O('Heavy Repulsor Blast', 0, 6, gain='dmg', side='h'), O('Meteor Punch', 3, 8, side='h'),
          O('Rapid Repulsor Blast', 0, 4, gain=1, side='i')]),
}

# ---------- own attacks: damage distributions against 3 defence dice ----------
NO = 200000
def opt_pmf(o, extra_dice=0):
    n = np.full(NO, o['dice'] + extra_dice)
    a = roll(n)
    tab = ATT_FA if o.get('fs') else ATT
    if o.get('rrany'):
        a, _ = reroll(a, tab, 99)
    elif o.get('rr'):
        a, _ = reroll(a, tab, o['rr'])
    d = roll(np.full(NO, 3))
    sa, sd = count(a, tab), count(d, DEF)
    if o.get('flaw'):
        sa = sa + (a == 5).sum(1) + (d == 5).sum(1)
    dm = np.maximum(sa - sd, 0)
    if o.get('finisher'):     # wild and hit: free Panther Strike with any rerolls
        trig = (a == 1).any(1) & ((a == 2) | (a == 3)).any(1)
        a2 = roll(np.full(NO, 5)); a2, _ = reroll(a2, ATT, 99); d2 = roll(np.full(NO, 3))
        dm = dm + np.where(trig, np.maximum(count(a2, ATT) - count(d2, DEF), 0), 0)
    if o.get('twin'):
        a2 = roll(np.full(NO, o['twin'])); a2, _ = reroll(a2, ATT, o.get('rr', 0)); d2 = roll(np.full(NO, 3))
        dm = dm + np.maximum(count(a2, ATT) - count(d2, DEF), 0)
    if o.get('cap'):
        dm = np.minimum(dm, o['cap'])
    pmf = np.bincount(dm, minlength=1) / NO
    pfail = ((a == 5).any(1)).mean()
    return pmf, pfail

for s, sp in SPEC.items():
    for o in sp['opts']:
        o['pmf'], o['pfail'] = opt_pmf(o)
        o['exp'] = float((np.arange(len(o['pmf'])) * o['pmf']).sum())
        if sp.get('weakness'):
            o['pmf_w'], _ = opt_pmf(o, 3)
            o['exp_w'] = float((np.arange(len(o['pmf_w'])) * o['pmf_w']).sum())
        if o.get('fury'):
            o['fury_pmf'] = {k: opt_pmf(o, k)[0] for k in range(0, 9)}
            o['fury_exp'] = {k: float((np.arange(len(v)) * v).sum()) for k, v in o['fury_pmf'].items()}

def sample(pmf, n):
    return rng.choice(len(pmf), size=n, p=pmf)


# ---------- the duel ----------
def duel(slug, t, variant, close=False):
    sp = SPEC[slug]; row = BY[slug]
    H, I = parse_stats(row[6]), parse_stats(row[7])
    rules = variant != 'stats'
    paid = variant in ('real', 'allin')
    N = NG
    side = np.zeros(N, int)              # 0 healthy, 1 injured
    stam = np.full(N, H['st'])
    dmg_on = np.zeros(N, int)            # damage tokens on the current side
    pw = np.zeros(N, int)
    alive = np.ones(N, bool)
    hits = np.zeros(N, int)              # attacks received
    weak = np.zeros(N, bool)             # Karnak's Weakness token is on an enemy
    weak_on = np.zeros(N, int)           # which of the two attacking enemies holds it
    omega_cov = np.full(N, 'P')          # Omega Sentinel's Nano-Shift
    out_dmg = np.zeros(N); acts = np.zeros(N); spends = np.zeros(N)
    opts = sp['opts']
    main = min((o['cost'] for o in opts if o['cost'] > 0 and o['name'] != 'Strike + Mantle'
                and 'Increase' not in o['name'] and 'Eye' not in o['name'] and 'Bound' not in o['name'] and 'Web Swing' not in o['name']), default=0)
    pp_extra = (sp.get('pp', 0) + sp.get('pr', 0)) if rules else 0

    def reserve(before_act):
        if variant != 'real':
            return 0
        r = main if before_act else main - 1 - pp_extra
        return max(0, r)

    def defend(mask, before_act):
        idx = np.where(mask & alive)[0]
        if len(idx) == 0:
            return np.zeros(0, bool)
        sd = side[idx]
        base = np.array([H[t], I[t]])[sd]
        bonus = np.zeros(len(idx), int)
        p = pw[idx].copy()
        res = reserve(before_act)
        dp = sp.get('def_paid') if (rules and paid) else None
        # pre-roll paid dice
        if dp and dp['kind'] == 'bonus':
            ok = (p - dp['cost'] >= res)
            if dp.get('side') == 'i': ok &= sd == 1
            if 'types' in dp and t not in dp['types']: ok &= False
            bonus += np.where(ok, dp['n'], 0); p -= np.where(ok, dp['cost'], 0)
        if rules and sp.get('omega') and t in 'PE':
            cov = omega_cov[idx]
            need = cov != t
            if paid:
                sw = need & (p - 2 >= res)
                p -= np.where(sw, 2, 0); cov = np.where(sw, t, cov); omega_cov[idx] = cov
            bonus += np.where(cov == t, 2, 0)
        attacker = rng.integers(0, 2, len(idx))      # two enemies share the attacks
        if rules and sp.get('weakness'):
            w = weak[idx] & (weak_on[idx] == attacker); bonus += np.where(w, 3, 0); weak[idx] &= ~w
        a = roll(np.full(len(idx), ENEMY))
        d = roll(base + bonus)
        # defender tables
        tabA = DEF; tabB = DEF; useB = np.zeros(len(idx), bool)
        if rules:
            if sp.get('fs'): tabA = DEF_FA; tabB = DEF_FA
            if t in 'PE' and ((sp.get('ma') and close) or sp.get('blanksPE_h')):
                tabB = DEF_BL
                useB = np.ones(len(idx), bool) if sp.get('ma') else (sd == 0)
            rr = sp.get('rr', 0); rrf = sp.get('rrfail', False)
            if t in 'PE' and sp.get('rrPE'): rr = sp['rrPE']
            if rr:
                d, _ = reroll(d, tabA, rr, rrf)
            if t in 'PE' and sp.get('rrPE_i'):
                d2, _ = reroll(d, tabA, 2); d = np.where((sd == 1)[:, None], d2, d)
        sa = count(a, ATT)
        sdd = count2(d, tabA, tabB, useB)
        # post-roll paid
        if dp and dp['kind'] in ('buy_rr', 'rr_all', 'enemy_rr'):
            need = sa > sdd
            if dp['kind'] == 'buy_rr':
                k = np.where(need, np.clip(p - res, 0, dp['n']), 0)
                d, used = reroll(d, tabA, k); p -= used
            elif dp['kind'] == 'rr_all':
                ok = need & (p - dp['cost'] >= res)
                d2, _ = reroll(d, tabA, 99, True); d = np.where(ok[:, None], d2, d); p -= np.where(ok, dp['cost'], 0)
            else:
                ok = need & (p - dp['cost'] >= res) & (rng.random(len(idx)) < 0.5)   # attacker within Range 3 half the time
                a2, _ = reroll(a, ATT, dp['n'], want_success=True); a = np.where(ok[:, None], a2, a); p -= np.where(ok, dp['cost'], 0)
                sa = count(a, ATT)
            sdd = count2(d, tabA, tabB, useB)
        dm = np.maximum(sa - sdd, 0)
        if rules:
            dr = sp.get('dr', 0) + np.where(sd == 0, sp.get('dr_h', 0), 0)
            dm = np.where((dm > 0) & (dr > 0), np.maximum(1, dm - dr), dm)
        suf = np.minimum(dm, stam[idx])
        stam[idx] -= suf; dmg_on[idx] += suf
        p = p + suf
        if rules and sp.get('fail_gain'):
            p += (d == 5).any(1)
        # Karnak places Weakness after the attack
        if rules and paid and sp.get('weakness'):
            pl = (~weak[idx] | (weak_on[idx] != attacker)) & (p - 2 >= res)   # place or move it onto this attacker
            weak[idx] |= pl; weak_on[idx] = np.where(pl, attacker, weak_on[idx]); p -= np.where(pl, 2, 0)
        pw[idx] = np.minimum(p, 10)
        hits[idx] += 1
        down = stam[idx] == 0
        ko = down & (sd == 1)
        alive[idx[ko]] = False
        dazed = np.zeros(N, bool); dazed[idx[down & (sd == 0)]] = True
        return dazed

    rounds = 0
    while alive.any() and rounds < 40:
        rounds += 1
        pw[alive] = np.minimum(pw[alive] + 1 + (pp_extra if rules else 0)
                               + (np.where(side[alive] == 0, sp.get('pp_h', 0), 0) if rules else 0), 10)
        if rules and sp.get('omega'):
            omega_cov[:] = 'P'
        up = alive.copy()                                # not dazed this round
        dz = defend(up, True)
        if len(dz): up &= ~dz
        # activation
        act = up & alive
        ai = np.where(act)[0]
        if len(ai):
            p = pw[ai].copy()
            if rules and sp.get('act_gain'): p += sp['act_gain']
            sd = side[ai]
            # Hulkbuster rebuild (Injured Iron Man, 10 Power): new Hulkbuster, no attack this activation
            reb = np.zeros(len(ai), bool)
            if rules and paid and sp.get('hulk'):
                reb = (sd == 1) & (p >= 10)
                side[ai[reb]] = 0; stam[ai[reb]] = H['st']; dmg_on[ai[reb]] = 0; p = np.where(reb, 0, p)
            # Karnak Meditate (an action: he attacks and meditates, no move)
            if rules and sp.get('meditate') and paid:
                if variant == 'allin':
                    p += 2
                else:
                    sp_cost = main
                    med = (p < sp_cost) & (p + 2 >= sp_cost)
                    p += np.where(med, 2, 0)
            n = len(ai)
            tgt = rng.integers(0, 2, n)
            w = ((weak[ai] & (weak_on[ai] == tgt)) if (rules and sp.get('weakness')) else np.zeros(n, bool))
            dk = np.minimum(dmg_on[ai], 8)
            EV = np.full((n, len(opts)), -1e9)
            for k, o in enumerate(opts):
                okside = np.ones(n, bool) if o.get('side') is None else (sd == 'hi'.index(o['side']))
                if not rules or variant != 'real':
                    afford = np.full(n, o['cost'] == 0)
                else:
                    afford = p >= o['cost']
                if o.get('fury'):
                    ev = np.array([o['fury_exp'][x] for x in range(9)])[dk]
                elif sp.get('weakness') and rules:
                    ev = np.where(w, o['exp_w'], o['exp'])
                else:
                    ev = np.full(n, o['exp'])
                EV[:, k] = np.where(okside & afford & ~reb, ev, -1e9)
            choice = EV.argmax(1)
            dealt = np.zeros(n); gain = np.zeros(n); usedsp = np.zeros(n, bool)
            for k, o in enumerate(opts):
                m = (choice == k) & ~reb
                c = m.sum()
                if not c: continue
                if o.get('fury'):
                    x = np.zeros(c, int)
                    for kk in np.unique(dk[m]):
                        mm = dk[m] == kk
                        x[mm] = sample(o['fury_pmf'][kk], mm.sum())
                elif sp.get('weakness') and rules:
                    ww = w[m]
                    x = np.where(ww, sample(o['pmf_w'], c), sample(o['pmf'], c))
                else:
                    x = sample(o['pmf'], c)
                dealt[m] = x
                g = o.get('gain', 0)
                gain[m] = x if g == 'dmg' else g
                if rules and sp.get('fail_gain'):
                    gain[m] += rng.random(c) < o['pfail']
                p[m] -= o['cost']; usedsp[m] = o['cost'] > 0
            if rules and sp.get('weakness'):
                weak[ai] = weak[ai] & ~(w & ~reb)
                if paid:
                    pl = ~reb & (~weak[ai] | (weak_on[ai] != tgt)) & (p + gain - 2 >= reserve(False))
                    weak[ai] |= pl; weak_on[ai] = np.where(pl, tgt, weak_on[ai]); p -= np.where(pl, 2, 0)
            pw[ai] = np.minimum(p + gain, 10)
            out_dmg[ai] += dealt; acts[ai] += ~reb; spends[ai] += usedsp
        dz2 = defend(up & alive, False)
        # cleanup: dazed flip
        dazed_now = alive & (side == 0) & (stam == 0)
        di = np.where(dazed_now)[0]
        side[di] = 1; stam[di] = I['st']; dmg_on[di] = 0
        if rules and sp.get('hulk'):
            pw[di] = 0
    return hits.mean(), out_dmg.sum() / max(acts.sum(), 1), spends.sum() / max(acts.sum(), 1)


if __name__ == '__main__':
    import sys
    only = sys.argv[1:] or list(SPEC)
    res = {}
    for s in only:
        r = {}
        for v in ('stats', 'always', 'real', 'allin'):
            tt = {}; dd = []; ss = []
            for t in 'PEM':
                h, dpa, spr = duel(s, t, v)
                tt[t] = h; dd.append(dpa); ss.append(spr)
            r[v] = dict(tough=tt, avg=sum(tt.values()) / 3, dpa=sum(dd) / 3, spend_rate=sum(ss) / 3)
            if SPEC[s].get('ma') and v != 'stats':
                tc = {t: duel(s, t, v, close=True)[0] for t in 'PEM'}
                r[v]['close'] = tc; r[v]['avg_close'] = sum(tc.values()) / 3
        res[s] = r
        print(f"{s:30} stats {r['stats']['avg']:5.2f} always {r['always']['avg']:5.2f} real {r['real']['avg']:5.2f} allin {r['allin']['avg']:5.2f}"
              f" | dpa free {r['always']['dpa']:.2f} real {r['real']['dpa']:.2f} (spender {r['real']['spend_rate']:.0%})"
              + (f" | close {r['always']['avg_close']:.2f}/{r['real']['avg_close']:.2f}/{r['allin']['avg_close']:.2f}" if 'avg_close' in r['always'] else ''), flush=True)
    json.dump(res, open('sim.json' if not sys.argv[1:] else 'sim_part.json', 'w'), indent=1)
