import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
rep("""  const stays = p => ['hold', 'contest', 'backline', 'support'].includes(p.job.kind);""",
"""  // Change 63: guard and ward should fight at the same distance. Close = its hardest-hitting attack reaches Range 3 or less and
  // it isn't a Backliner; ranged otherwise. A close guard (Okoye) goes with a close fighter, not a Backliner it can't stay beside.
  const band = k => { const ro = ocRole(A.chars[k].n); if(ro && ro.jobs && ro.jobs.includes('Backline')) return 'far';
    const c = (typeof CH_CARDS !== 'undefined' ? CH_CARDS : []).find(x => OC_NORM(x.n) === OC_NORM(A.chars[k].n));
    const at = c && c.card && c.card.a || []; if(!at.length) return 'close';
    const top = [...at].sort((a, b) => (+b.d || 0) - (+a.d || 0))[0], m = /(\\d+)/.exec(top.r || '');
    return m && +m[1] <= 3 ? 'close' : 'far'; };
  const fighter = k => { const ro = ocRole(A.chars[k].n); return !!(ro && ro.jobs && ro.jobs.some(j => j === 'Striker' || j === 'Frontline')); };
  const stays = p => ['hold', 'contest', 'backline', 'support'].includes(p.job.kind);""")
rep("""    const pool = plan.filter(p => p.job.kind !== 'guard' && !covered.has(p.k));
    const still = pool.filter(stays);
    const ex = still.map(p => ({p, e: expo(p.k)})).filter(x => x.e && x.e.edge >= 3).sort((a, b) => b.e.edge - a.e.edge || (b.p.k === lead) - (a.p.k === lead) || A.chars[b.p.k].t - A.chars[a.p.k].t)[0];
    const byRank = list => [...list].sort((a, b) => (b.k === lead) - (a.k === lead) || A.chars[b.k].t - A.chars[a.k].t)[0];
    const cover = ex ? ex.p : byRank(still) || byRank(pool);
    const why = ex ? `${ex.e.by}’s ${ex.e.dice}-dice ${ex.e.ty} attack is ${ex.e.edge} dice over its ${ex.e.ty} defence` : '';""",
"""    const pool = plan.filter(p => p.job.kind !== 'guard' && !covered.has(p.k)), gb = band(g);
    const rate = p => { const e = expo(p.k), ex = e && e.edge >= 3 ? e.edge : 0, same = band(p.k) === gb;
      return {p, e: ex ? e : null, same, v: ex + (same ? 3 : -3) + (fighter(p.k) && gb === 'close' ? 2 : 0) + (stays(p) ? 1 : 0) + (p.k === lead ? 1 : 0) + A.chars[p.k].t * .01}; };
    const best = pool.map(rate).sort((a, b) => b.v - a.v)[0];
    const cover = best && best.p;
    const why = best ? [best.e ? `most exposed: ${best.e.by}’s ${best.e.dice}-dice ${best.e.ty} attack is ${best.e.edge} dice over its ${best.e.ty} defence` : '', best.same ? (gb === 'close' ? 'both fight up close' : 'both fight at range') : ''].filter(Boolean).join('; ') : '';""")
rep("""${j.why ? ` <span class="note">(most exposed: ${esc(j.why)})</span>` : ''}""", """${j.why ? ` <span class="note">(${esc(j.why)})</span>` : ''}""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
