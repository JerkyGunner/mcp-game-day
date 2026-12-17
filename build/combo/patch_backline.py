import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
rep("const DEP_ORDER = {hold: 1, contest: 2, support: 3, guard: 3, run: 4, pressure: 5, fight: 5};",
    "const DEP_ORDER = {hold: 1, contest: 2, support: 3, guard: 3, backline: 3, run: 4, pressure: 5, fight: 5};")
# merge count: a guard that is also fight-focused was counted twice
rep("const nGuard = Math.min(d.squad.filter(k => { const ro = ocRole(A.chars[k].n); return k !== d.leader && ro && ro.has('Bodyguard', 'Taunt'); }).length",
    "const nGuard = Math.min(d.squad.filter(k => { const ro = ocRole(A.chars[k].n); return k !== d.leader && depFocus(A.chars[k].n) !== 'fight' && ro && ro.has('Bodyguard', 'Taunt'); }).length")
# fit for backline
rep("plan.push({k, job: j, fit: j.kind === 'guard' ? 1 : score(k, j.kind)});",
    "plan.push({k, job: j, fit: (j.kind === 'guard' || j.kind === 'backline') ? 1 : score(k, j.kind)});")
# helper after isGuard
rep("  const isGuard = k => {", """  // Backline (change 58): holds a point at the back and attacks from Range 4 or more, so it is never sent onto their side.
  const isBack = k => { const ro = ocRole(A.chars[k].n); return !!(ro && ro.jobs && ro.jobs.includes('Backline')); };
  const backJob = lane => ({kind: 'backline', lane, w: 1, targets: []});
  const isGuard = k => {""")
# 4b: backline fighters only take a middle point, never pressure their side
rep("      const ptJ = open.find(j => (j.kind === 'pressure' || j.kind === 'contest') && j.lane === best.f.lane && j.targets.length);",
    "      const ptJ = open.find(j => (j.kind === 'contest' || (j.kind === 'pressure' && !isBack(k))) && j.lane === best.f.lane && j.targets.length);")
# 4c
rep("    take(best.k, j.kind === 'pressure' && !fit ? {kind: 'support', lane: 1, w: 1, targets: []} : j);",
    "    take(best.k, j.kind === 'pressure' && isBack(best.k) ? backJob(j.lane) : j.kind === 'pressure' && !fit ? {kind: 'support', lane: 1, w: 1, targets: []} : j);\n    if(j.kind === 'pressure' && isBack(best.k) && j.targets.length) open.push(j);")
# 3: a backline specialist never takes a pressure job (far point)
rep("      if(!((isSec(k) && secJob(j)) || (isRun(k) && j.kind === 'run'))) return;",
    "      if(!((isSec(k) && secJob(j)) || (isRun(k) && j.kind === 'run'))) return;\n      if(j.kind === 'pressure' && isBack(k)) return;")
# text
rep("  if(j.kind === 'guard') return `Guard",
    "  if(j.kind === 'backline') return `Stay back on your side, ${LANES[j.lane]}, and attack from Range 4 or more; ready to take over a point or token if its holder falls`;\n  if(j.kind === 'guard') return `Guard")
open(out, 'w', encoding='utf-8').write(s); print('ok')
