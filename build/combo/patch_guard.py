import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
rep("""  guards.forEach((g, gi) => {
    const cover = gi === 0 && lead ? plan.find(p => p.k === lead)
      : [...plan].filter(p => p.job.kind !== 'guard' && p.k !== lead).sort((a, b) => A.chars[b.k].t - A.chars[a.k].t)[0];""",
"""  // Who a guard covers (change 62): the most exposed character that stays put (on a point, staying back or supporting), since a
  // guard can't keep up with a runner. Exposed = their best attack beats its matching defence by the most dice (their
  // characters entered), Fragile counting as 1 more. With nobody clearly exposed (under 3 dice) or no opponents entered: the
  // leader if it stays put, otherwise the most expensive character that does. Only if nobody stays put: the leader, then Threat.
  const stays = p => ['hold', 'contest', 'backline', 'support'].includes(p.job.kind);
  const expo = k => { let w = null; foes.forEach(f => { const m = mu(k, f); if(m.worst && (!w || m.worst.edge > w.edge)) w = {edge: m.worst.edge, by: f.r[0], dice: m.worst.dice, ty: OC_TY[m.worst.ty]}; });
    const ro = ocRole(A.chars[k].n); if(w && ro && ro.traits && ro.traits.includes('Fragile')) w.edge += 1; return w; };
  const covered = new Set();
  guards.forEach((g, gi) => {
    const pool = plan.filter(p => p.job.kind !== 'guard' && !covered.has(p.k));
    const still = pool.filter(stays);
    const ex = still.map(p => ({p, e: expo(p.k)})).filter(x => x.e && x.e.edge >= 3).sort((a, b) => b.e.edge - a.e.edge || (b.p.k === lead) - (a.p.k === lead) || A.chars[b.p.k].t - A.chars[a.p.k].t)[0];
    const byRank = list => [...list].sort((a, b) => (b.k === lead) - (a.k === lead) || A.chars[b.k].t - A.chars[a.k].t)[0];
    const cover = ex ? ex.p : byRank(still) || byRank(pool);
    const why = ex ? `${ex.e.by}’s ${ex.e.dice}-dice ${ex.e.ty} attack is ${ex.e.edge} dice over its ${ex.e.ty} defence` : '';
    if(cover) covered.add(cover.k);""")
rep("""    plan.splice(plan.indexOf(cover) + 1, 0, {k: g, job: {kind: 'guard', lane: cover.job.lane, w: 0, targets: cover.job.targets, of: cover.k, ofJob: cover.job}, fit: 1});""",
"""    plan.splice(plan.indexOf(cover) + 1, 0, {k: g, job: {kind: 'guard', lane: cover.job.lane, w: 0, targets: cover.job.targets, of: cover.k, ofJob: cover.job, why}, fit: 1});""")
rep("""  if(j.kind === 'guard') return `Guard ${esc(A.chars[j.of].n)}: deploy beside them and go where they go, close enough for the guard ability to cover them`;""",
"""  if(j.kind === 'guard') return `Guard ${esc(A.chars[j.of].n)}${j.why ? ` <span class="note">(most exposed: ${esc(j.why)})</span>` : ''}: deploy beside them and go where they go, close enough for the guard ability to cover them`;""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
