import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
rep("""  // 4d. Change 65:""", """  // 4c'. Change 66: Enablers work through nearby allies (Lockjaw gains Power only near one), so one left alone in a lane swaps
  //      jobs with someone else whenever that brings it closer to allies and neither fits its job worse than before.
  //      Distance is across the table (left to right), from where each job sends them; a guard counts where its ward is.
  { const jx = j => j.targets && j.targets.length ? j.targets.reduce((t, o) => t + o.X, 0) / j.targets.length : LANE_X[j.lane];
    const isEn = k => { const ro = ocRole(A.chars[k].n); return !!(ro && ro.jobs && ro.jobs.includes('Enabler')); };
    const gap = (e, list) => Math.min(99, ...list.filter(q => q !== e).map(q => Math.abs(jx(q.job) - jx(e.job))));
    for(let pass = 0; pass < 6; pass++){
      let best = null;
      plan.filter(e => isEn(e.k) && !['guard', 'fight'].includes(e.job.kind)).forEach(e => {
        const g0 = gap(e, plan); if(g0 <= 4) return;
        plan.filter(b => b !== e && !['guard', 'fight'].includes(b.job.kind)).forEach(b => {
          if(jobFit(e.k, b.job) < jobFit(e.k, e.job) || jobFit(b.k, e.job) < jobFit(b.k, b.job)) return;
          if(!canDo(e.k, b.job) || !canDo(b.k, e.job)) return;
          const t = e.job; e.job = b.job; b.job = t; const g1 = gap(e, plan); b.job = e.job; e.job = t;
          if(g1 < g0 - 1 && (!best || g1 < best.g)) best = {e, b, g: g1}; }); });
      if(!best) break;
      const t = best.e.job; best.e.job = best.b.job; best.b.job = t;
    }
    // Still alone: say so on its line, naming the nearest ally to work beside.
    plan.filter(e => isEn(e.k) && !['guard', 'fight'].includes(e.job.kind) && gap(e, plan) > 4).forEach(e => {
      const nb = plan.filter(q => q !== e).sort((a, b) => Math.abs(jx(a.job) - jx(e.job)) - Math.abs(jx(b.job) - jx(e.job)))[0];
      if(nb) e.job = {...e.job, near: A.chars[nb.k].n}; });
  }
  // 4d. Change 65:""")
rep("""  return j.shoot ? `${base}; from there, shoot at""", """  const nr = j.near ? `; as an Enabler it works through nearby allies, so finish each move close to ${esc(j.near)}` : '';
  return j.shoot ? `${base}${nr}; from there, shoot at""")
rep("""${j.shootWhy ? ` <span class="note">(${esc(j.shootWhy)})</span>` : ''}` : base;""", """${j.shootWhy ? ` <span class="note">(${esc(j.shootWhy)})</span>` : ''}` : base + nr;""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
