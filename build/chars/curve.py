"""Value-for-Threat ranks for thin Threat bands (20 Dec 2026, Matthew approved).

Within-Threat percentiles are noisy where a Threat has few cards (Threat 2: 11, 6: 12, 7: 3, 8: 2), so for bands with
fewer than THIN cards each score is judged against a curve of "typical score at this Threat" instead:
  1. trend: a smooth line through every base card's score against Threat (power law on the log scale for toughness,
     damage and stamina, which grow with Threat and spread out as they grow; a straight line for the objective, control,
     Secure and control scores, which are already standardised and can be negative). Support, conditions and Extract
     don't rise with Threat, so they get no curve: the raw score is ranked field-wide (FLAT);
  2. typical score at Threat t = (n_t x the band's own median + K x the trend) / (n_t + K): a band with many cards keeps
     its own centre, a thin one leans on the line (Threat 7 with 3 cards is 3/8 its own median, 5/8 the line);
  3. beat or miss = score - typical (log ratio for the log-scale scores);
  4. the rank is that beat or miss as a percentile among every base card's beat or miss, field-wide.
Order within a Threat is unchanged; what changes is how far apart the ranks sit, and that one odd card no longer moves
every other card's rank. Threats 3-5 (THIN or more cards) keep within-Threat percentiles.
"""
import math, os, statistics
THIN = 20          # bands with fewer base cards than this use the curve
K = 5              # weight of the trend line, in cards
OFF = os.environ.get('CURVE') == '0'   # CURVE=0 rebuilds with the old within-Threat ranks (for comparisons)
FLAT = {'support', 'conds_real', 'obj_extract'}   # don't rise with Threat (band medians 0 / ~0.6 / -0.29 at every Threat): no curve, raw field-wide rank
LOG = {'tough_stats', 'tough_rules', 'tough_real', 'tough_burst', 'tough_allin', 'damage_free', 'damage_real', 'weakest_real', 'stamina'}

def _tf(m, v): return math.log(max(v, 0.05)) if m in LOG else v
def _ols(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs); b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return my - b * mx, b

class Curve:
    def __init__(self, base_rows, get):
        """base_rows: the comparison pool (base cards only); get(row, metric) -> score or None."""
        self.rows, self.get, self.cache = base_rows, get, {}
        self.n = {}
        for r in base_rows: self.n[r['threat']] = self.n.get(r['threat'], 0) + 1
    def thin(self, t): return not OFF and self.n.get(t, 0) < THIN
    def _fit(self, m):
        if m in self.cache: return self.cache[m]
        pts = [(r['threat'], _tf(m, v)) for r in self.rows if (v := self.get(r, m)) is not None]
        a, b = (0.0, 0.0) if m in FLAT else _ols([math.log(t) if m in LOG else t for t, _ in pts], [y for _, y in pts])
        trend = lambda t: a + b * (math.log(t) if m in LOG else t)
        band = {}
        for t, y in pts: band.setdefault(t, []).append(y)
        typ = {t: 0.0 if m in FLAT else (len(ys) * statistics.median(ys) + K * trend(t)) / (len(ys) + K) for t, ys in band.items()}
        typical = lambda t: typ.get(t, trend(t))
        res = sorted(y - typical(t) for t, y in pts)
        self.cache[m] = (typical, res, trend)
        return self.cache[m]
    def typical(self, m, t):
        typ = self._fit(m)[0](t); return math.exp(typ) if m in LOG else typ
    def pct(self, m, row, v=None):
        v = self.get(row, m) if v is None else v
        if v is None: return None
        typical, res, _ = self._fit(m)
        d = _tf(m, v) - typical(row['threat'])
        lo = sum(1 for x in res if x < d - 1e-9); eq = sum(1 for x in res if abs(x - d) <= 1e-9)
        return round(100 * (lo + 0.5 * eq) / len(res))
