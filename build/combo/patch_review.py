import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
# 1. One job-fit rule for the whole planner.
rep("function depPairs(objs){", r'''/* How well a character's jobs suit a deployment job (change 64: one rule for every step of the planner, the swap pass and the
   "nobody built for this" note). 2 = one of its jobs, 1 = can do it, 0 = not built for it, -1 = against its job. */
function depJobFit(name, j){
  const ro = ocRole(name), J = new Set(ro && ro.jobs || []), h = (...x) => x.some(y => J.has(y));
  const ptf = j.targets && j.targets[0] && PTF.has(j.targets[0].k);
  if(j.kind === 'run') return h('Runner', 'Thief') ? 2 : 0;
  if(j.kind === 'hold' || j.kind === 'contest'){
    let v = j.kind === 'hold' ? (h('Holder', 'Backline') ? 2 : h('Frontline') ? 1 : 0) : (h('Holder', 'Frontline') ? 2 : h('Backline', 'Striker') ? 1 : 0);
    if(ptf && h('Thief')) v = Math.max(v, 1);  // Thieves interact cheaply: useful on pay-to-flip points
    return j.grab && h('Runner', 'Thief') ? Math.max(v, 1) : v; }
  if(j.kind === 'pressure') return h('Backline') ? -1 : h('Striker') ? 2 : (j.targets && j.targets.length && h('Holder')) ? 2 : h('Holder', 'Frontline') ? 1 : 0;
  if(j.kind === 'fight') return h('Striker', 'Frontline') ? 2 : h('Controller') ? 1 : 0;
  if(j.kind === 'support') return h('Enabler', 'Controller') ? 2 : h('Backline') ? 1 : 0;
  if(j.kind === 'backline') return h('Backline') ? 2 : 0;
  return 1;
}
function depPairs(objs){''')
# 2. score() built on the job fit; the old role weights only break ties.
rep("""    let s = ro ? Math.max(0, ...ro.list.map(r => DEP_SCORE[kind][r] || 0)) : 0;""",
"""    let s = 2 * depJobFit(A.chars[k].n, {kind, targets: [{}]}) + (ro ? Math.max(0, ...ro.list.map(r => DEP_SCORE[kind][r] || 0)) : 0) / 5;""")
# 3. swap pass uses the same rule.
i = s.index("  const jobFit = (k, j) => { const ro = ocRole(A.chars[k].n), J = new Set(ro && ro.jobs || [])")
j = s.index("  const canDo = (k, j) =>", i)
s = s[:i] + "  const jobFit = (k, j) => depJobFit(A.chars[k].n, j);\n" + s[j:]
# 4. fit shown = job fit.
rep("""  plan.forEach(p => { if(p.job.grab) p.fit = Math.max(p.fit, score(p.k, 'run')); });""",
"""  plan.forEach(p => { p.fit = p.job.kind === 'backline' ? 1 : jobFit(p.k, p.job); });""")
# 5. pure guards by job, not legacy role names.
rep("""  const busyRole = k => { const ro = ocRole(A.chars[k].n); return ro && ro.has('Damage Dealer', 'Extract Runner', 'Secure Specialist') ? 1 : 0; };""",
"""  const busyRole = k => { const ro = ocRole(A.chars[k].n); return ro && ro.jobs && ro.jobs.some(j => ['Striker', 'Runner', 'Thief', 'Holder', 'Backline'].includes(j)) ? 1 : 0; };""")
# 6. one exposure threshold (4 dice, as in the matchups and hold-back).
rep("""    const pool = plan.filter(p => p.job.kind !== 'guard' && !covered.has(p.k)), gb = band(g);
    const rate = p => { const e = expo(p.k), ex = e && e.edge >= 3 ? e.edge : 0""",
"""    const pool = plan.filter(p => p.job.kind !== 'guard' && !covered.has(p.k)), gb = band(g);
    const rate = p => { const e = expo(p.k), ex = e && e.edge >= 4 ? e.edge : 0""")
# 7. explanation matches what the planner does.
rep("""    <p class="note"><b>Scenario</b> characters take points and tokens first; <b>Fight</b> characters fight over middle points or go after a good matchup, taking a point or token on the way, and only hold your points or run tokens when nobody else can; <b>Both</b> lean toward a point in a lane with a good matchup. From each character’s jobs and the character analysis.</p>""",
"""    <p class="note">Jobs decide who does what: Runners and Thieves run tokens, Holders and Backliners hold your points, Holders and Frontliners take the middle, Strikers pressure and fight, Enablers and Controllers support; Backliners never go onto their side, and the leader never pressures their side or runs a far token. Two characters swap jobs whenever both then fit better. The <b>Scenario</b>/<b>Fight</b>/<b>Both</b> label is a character’s main strength from the character analysis: it breaks ties (Fight characters go after matchups when their characters are entered), not the job itself.</p>""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
s = open(out, encoding='utf-8').read()
old = "    let spare = need - Math.max(0, d.squad.length - nFight - nGuard);"
assert s.count(old) == 1
s = s.replace(old, """    // Change 64: who is free for objectives is decided by jobs, like the rest of the planner: the leader and anyone with an
    // objective job (Runner, Thief, Holder, Backline) who isn't kept back as a guard.
    const objJob = k => { const ro = ocRole(A.chars[k].n); return !!(ro && ro.jobs && ro.jobs.some(j => ['Runner', 'Thief', 'Holder', 'Backline'].includes(j))); };
    const nObj = d.squad.filter(k => k === d.leader || objJob(k)).length;
    let spare = need - nObj;""")
open(out, 'w', encoding='utf-8').write(s); print('ok2')
