import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (c, a[:90]); s = s.replace(a, b)
# Change 71 (Matthew: leaders don't need to stay in reserve, they should play according to their job/role).
# The leader is no longer planned first or kept off their side: they go through the same job-fit steps as everyone else.
rep("d.squad.filter(k => k !== d.leader && depFocus(A.chars[k].n) === 'fight')", "d.squad.filter(k => depFocus(A.chars[k].n) === 'fight')")
rep("return k !== d.leader && depFocus(A.chars[k].n) !== 'fight' && ro", "return depFocus(A.chars[k].n) !== 'fight' && ro")
rep("d.squad.filter(k => k === d.leader || objJob(k))", "d.squad.filter(k => objJob(k))")
i = s.index("  if(lead){\n    const opts = open.filter(j => j.kind === 'contest' || j.kind === 'hold');")
j = s.index("take(lead, j); left = left.filter(k => k !== lead);\n  }\n", i) + len("take(lead, j); left = left.filter(k => k !== lead);\n  }\n")
s = s[:i] + "  // Change 71: the leader has no special step; they take the job their roles fit, like everyone else.\n" + s[j:]
rep("  // 1. The leader takes a near or middle job, never the far point or a run on their own.\n", "  // 1. (Change 71: no leader step any more; a Leadership works at any range, rulebook p. 7.)\n")
rep("    if(k === lead && (j.kind === 'pressure' || (j.kind === 'run' && j.targets.some(t => t.zone === 'far')))) return false;\n", "")
# drop change 70's reserve job
i = s.index("  // Change 70 (Matthew: Black Panther doesn't need the centre")
j = s.index("lane: t.X < 12 ? 0 : t.X > 24 ? 2 : 1}; });\n", i) + len("lane: t.X < 12 ? 0 : t.X > 24 ? 2 : 1}; });\n")
s = s[:i] + s[j:]
rep("p.job = {kind: 'support', lane: 1, w: 1, targets: [], self: p.k === lead}; });", "p.job = {kind: 'support', lane: 1, w: 1, targets: []}; });")
rep(" and the leader never pressures their side or runs a far token, because a Leadership only works while its character is on the battlefield (rulebook p. 7). It has no range, so a leader with nothing else to do waits in reserve behind the ally most likely to need replacing, not in the centre.",
    ". The leader is planned by their jobs like everyone else: a Leadership works at any range (rulebook p. 7), so it doesn't tie them to a spot.")
open(sys.argv[2], 'w', encoding='utf-8').write(s); print('ok')
s = open(sys.argv[2], encoding='utf-8').read()
old = "  plan.forEach(p => { if(p.job.kind === 'backline' && !isBack(p.k)) p.job = {kind: 'support', lane: 1, w: 1, targets: []}; });"
assert s.count(old) == 1
s = s.replace(old, """  // A non-Backliner left on "stay back" after the swaps (it gave its point to a Backliner) takes an open pressure job if it is
  // built for one (a Striker), otherwise supports.
  plan.forEach(p => { if(p.job.kind !== 'backline' || isBack(p.k)) return;
    const pj = open.filter(o => o.kind === 'pressure' && o.targets.length && canDo(p.k, o)).sort((a, b) => b.w - a.w)[0];
    if(pj && jobFit(p.k, pj) >= 2){ p.job = pj; open.splice(open.indexOf(pj), 1); }
    else p.job = {kind: 'support', lane: 1, w: 1, targets: []}; });""")
open(sys.argv[2], 'w', encoding='utf-8').write(s); print('ok2')
