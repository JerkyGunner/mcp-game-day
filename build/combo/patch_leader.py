import sys
s = open(sys.argv[1], encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:80])
    s = s.replace(a, b)
# Change 70: a leader with no objective gets a reserve job near the allies most likely to need replacing, not "the centre".
rep("""  plan.forEach(p => { if(p.job.kind === 'backline' && !isBack(p.k)) p.job = {kind: 'support', lane: 1, w: 1, targets: [], self: p.k === lead}; });""",
"""  plan.forEach(p => { if(p.job.kind === 'backline' && !isBack(p.k)) p.job = {kind: 'support', lane: 1, w: 1, targets: [], self: p.k === lead}; });
  // Change 70 (Matthew: Black Panther doesn't need the centre, his Leadership has no range). Rulebook p. 7: a Leadership works
  // for the whole squad while its character is on the battlefield, at any distance. So a leader with no objective of their own
  // stays in reserve behind the ally whose job is most likely to need taking over (a carrier first, then a point on your side),
  // out of the fight, rather than in the centre.
  plan.forEach(p => { if(p.job.kind !== 'support' || !p.job.self) return;
    const zr = {far: 3, mid: 2, near: 1};
    const cand = plan.filter(q => q !== p && q.job.targets && q.job.targets.length && ['run', 'hold', 'contest'].includes(q.job.kind))
      .map(q => ({q, v: (q.job.kind === 'run' ? 2 : 0) + Math.max(...q.job.targets.map(t => zr[t.zone] || 1)) + A.chars[q.k].t * .01}))
      .sort((a, b) => b.v - a.v);
    if(!cand.length) return;
    const q = cand[0].q, t = [...q.job.targets].sort((a, b) => a.D - b.D)[0];
    p.job = {...p.job, reserve: true, behind: A.chars[q.k].n, atX: t.X, lane: t.X < 12 ? 0 : t.X > 24 ? 2 : 1}; });""")
rep("""  plan.forEach(p => { p.fit = p.job.kind === 'backline' ? 1 : jobFit(p.k, p.job); });""",
"""  plan.forEach(p => { p.fit = p.job.kind === 'backline' || p.job.reserve ? 1 : jobFit(p.k, p.job); });""")
rep("""  if(j.self) return `Support from the centre, where your Leadership reaches the most allies; ready to take over a point or token if its holder falls`;
  return `Support from the centre, near ${esc(leaderName)}`;""",
"""  if(j.reserve) return `No objective of your own: stay in reserve ${depPos(j.atX)}, in cover behind ${esc(j.behind)}, and take over their job if they fall. Your Leadership works at any range but only while you're on the battlefield (rulebook p. 7), so stay out of fights you don't need`;
  if(j.self) return `No objective of your own: stay in reserve on your side, ready to take over a point or token if its holder falls. Your Leadership works at any range but only while you're on the battlefield (rulebook p. 7), so stay out of fights you don't need`;
  return `Support from the centre, close to the allies on objectives; ready to take over a point or token if its holder falls`;""")
rep("""  const want = P.plan.map(p => { const t = [...p.job.targets].sort((a, b) => a.D - b.D)[0]; return t ? t.X : LANE_X[p.job.lane]; });""",
"""  const want = P.plan.map(p => { const t = [...p.job.targets].sort((a, b) => a.D - b.D)[0]; return t ? t.X : p.job.atX != null ? p.job.atX : LANE_X[p.job.lane]; });""")
rep("""and the leader never pressures their side or runs a far token.""",
"""and the leader never pressures their side or runs a far token, because a Leadership only works while its character is on the battlefield (rulebook p. 7). It has no range, so a leader with nothing else to do waits in reserve behind the ally most likely to need replacing, not in the centre.""")
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('ok')
