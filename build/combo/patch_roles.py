import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
rep("""  plan.sort((a, b) => DEP_ORDER[a.job.kind] - DEP_ORDER[b.job.kind] || a.job.lane - b.job.lane);
  guards.forEach(""", """  // 5. Jobs respected as far as possible (change 59): swap two characters' jobs whenever that suits their jobs better overall.
  //    2 = one of its jobs, 1 = can do it, 0 = not built for it, -1 = against its job (a Backline sent onto their side).
  //    The leader keeps its point; guards and matchup fights stay; tokens only go to characters who can carry them, fast enough.
  const jobFit = (k, j) => { const ro = ocRole(A.chars[k].n), J = new Set(ro && ro.jobs || []), h = (...x) => x.some(y => J.has(y));
    if(j.kind === 'run') return h('Runner', 'Thief') ? 2 : 0;
    if(j.kind === 'hold' || j.kind === 'contest'){
      const v = j.kind === 'hold' ? (h('Holder', 'Backline') ? 2 : h('Frontline') ? 1 : 0) : (h('Holder', 'Frontline') ? 2 : h('Backline', 'Striker') ? 1 : 0);
      return j.grab && h('Runner', 'Thief') ? Math.max(v, 2) : v; }
    if(j.kind === 'pressure') return h('Backline') ? -1 : h('Striker') ? 2 : h('Holder', 'Frontline') ? 1 : 0;
    if(j.kind === 'support') return h('Enabler', 'Controller') ? 2 : h('Backline') ? 1 : 0;
    if(j.kind === 'backline') return h('Backline') ? 2 : 0;
    return 1; };
  const canDo = (k, j) => { const n = charNums(A.chars[k].n);
    if(j.kind === 'run' && n && n.ex === null) return false;
    if((j.kind === 'hold' || j.kind === 'contest') && n && n.se === null) return false;
    return !j.grab || canGrab(k, j); };
  for(let pass = 0, again = true; again && pass < 30; pass++){ again = false;
    const sw = plan.filter(p => p.k !== lead && !['guard', 'fight'].includes(p.job.kind));
    for(let i = 0; i < sw.length && !again; i++) for(let j = i + 1; j < sw.length && !again; j++){
      const a = sw[i], b = sw[j];
      const now = jobFit(a.k, a.job) + jobFit(b.k, b.job), alt = jobFit(a.k, b.job) + jobFit(b.k, a.job);
      if(alt > now && jobFit(a.k, b.job) >= 0 && jobFit(b.k, a.job) >= 0 && canDo(a.k, b.job) && canDo(b.k, a.job)){
        const t = a.job; a.job = b.job; b.job = t; a.fit = score(a.k, a.job.kind); b.fit = score(b.k, b.job.kind); again = true; }
    }
  }
  plan.forEach(p => { if(p.job.grab) p.fit = Math.max(p.fit, score(p.k, 'run')); });
  plan.sort((a, b) => DEP_ORDER[a.job.kind] - DEP_ORDER[b.job.kind] || a.job.lane - b.job.lane);
  guards.forEach(""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
