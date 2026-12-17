import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
# Source crises are planned differently (change 68).
rep("""      const zw = {near: 8.5, mid: 8.3, far: 3};
      [...t].sort((a, b) => a.D - b.D).forEach((o, i) => jobs.push({kind: 'run', one: true, lane: o.lane, w: zw[o.zone] - i * .05 - (i >= cap ? 5 : 0), targets: [o]}));""",
"""      // Change 68: on source crises (Jailbreak, Evidence, Sentinel Schematics, Surprise Assault) the tokens leave the game every
      // Cleanup, so a carrier has to be at a source every round: sources on your side and in the middle are worth a character
      // each; one on their side means living on their side all game, so it ranks low.
      const srcK = !!(COMBO_EXT[k] && COMBO_EXT[k].src);
      const zw = srcK ? {near: 8.6, mid: 8.2, far: 2} : {near: 8.5, mid: 8.3, far: 3};
      [...t].sort((a, b) => a.D - b.D).forEach((o, i) => jobs.push({kind: 'run', one: true, src: srcK, lane: o.lane, w: zw[o.zone] - i * .05 - (i >= cap ? 5 : 0), targets: [o]}));""")
# A source carrier is a stationary job: it suits Holders as much as Runners (a Backliner on a source on your side too).
rep("""  if(j.kind === 'run') return h('Runner', 'Thief') ? 2 : 0;""",
"""  if(j.kind === 'run' && j.src){ const z = j.targets && j.targets[0] && j.targets[0].zone;
    return h('Runner', 'Thief', 'Holder') ? 2 : h('Backline') ? (z === 'near' ? 2 : z === 'far' ? -1 : 1) : h('Frontline') ? 1 : 0; }
  if(j.kind === 'run') return h('Runner', 'Thief') ? 2 : 0;""")
# Tight pairs: a point and a source close enough to contest both from one spot.
rep("""    const block = !!ce.block || (ce.edge && !offEdge) || o.k === 'dl' || PTF.has(o.k);""",
"""    // Change 68: on a source crisis, a point and a source this close can both be contested from one spot (within Range 1 of
    // each), so one character holds the point and takes a new token from the source every round for 1 Power and no moves.
    // That also keeps a Prisoner on Jailbreak (it is only dropped away from a Cell).
    const tight = !!ce.src && dist <= COMBO_IN.R1 + (o.k === 'ld' ? COMBO_IN.R2 : COMBO_IN.R1) + 2 * COMBO_IN.base;
    const block = !!ce.block || (ce.edge && !offEdge && !tight) || o.k === 'dl' || PTF.has(o.k);""")
rep("""    out.push({t, o, dist, need, block, r1, src: !!ce.src});""", """    out.push({t, o, dist, need, block, r1, src: !!ce.src, tight});""")
rep("""      if(spare <= 0 || usedT.has(p.t) || usedO.has(p.o)) return;""",
"""      if((spare <= 0 && !p.tight) || usedT.has(p.t) || usedO.has(p.o)) return;""")
# Pairs: tight ones first.
rep("""    pairs.filter(p => !p.block).forEach(p => {""", """    [...pairs.filter(p => !p.block && p.tight), ...pairs.filter(p => !p.block && !p.tight)].forEach(p => {""")
# Job text for a tight pair.
rep("""  const grab = !g ? '' : `, picking up""", """  const srcName = g && gk && gk[2] ? gk[2] : 'source';
  const grab = !g ? '' : j.pair && j.pair.tight ? `, standing between it and the ${esc(srcName)} ${depPos(g.X)} so it contests both; take a new ${gk ? esc(gk[0] === 'Evidence' ? 'Evidence token' : gk[0]) : 'token'} from the ${esc(srcName)} each round (1 Power, no move needed)` : `, picking up""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
s = open(out, encoding='utf-8').read()
def rep2(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
# Staying back is a Backliner's fallback, not its job: holding a point suits it better (2 vs 1).
rep2("""  if(j.kind === 'backline') return h('Backline') ? 2 : 0;""", """  if(j.kind === 'backline') return h('Backline') ? 1 : 0;""")
# A point paired with a source right beside it is stationary: no Runner bonus.
rep2("""    return j.grab && h('Runner', 'Thief') ? Math.max(v, 1) : v; }""", """    return j.grab && !(j.pair && j.pair.tight) && h('Runner', 'Thief') ? Math.max(v, 1) : v; }""")
# A non-Backliner left with "stay back" supports from the centre instead.
rep2("""  plan.forEach(p => { p.fit = p.job.kind === 'backline' ? 1 : jobFit(p.k, p.job); });""",
"""  plan.forEach(p => { if(p.job.kind === 'backline' && !isBack(p.k)) p.job = {kind: 'support', lane: 1, w: 1, targets: []}; });
  plan.forEach(p => { p.fit = p.job.kind === 'backline' ? 1 : jobFit(p.k, p.job); });""")
open(out, 'w', encoding='utf-8').write(s); print('ok3')
s = open(out, encoding='utf-8').read()
old = "ro.list.map(r => DEP_SCORE[kind][r] || 0)"
assert s.count(old) == 1; s = s.replace(old, "ro.list.map(r => (DEP_SCORE[kind] || {})[r] || 0)")
open(out, 'w', encoding='utf-8').write(s); print('ok4')
s = open(out, encoding='utf-8').read()
old = "  plan.forEach(p => { if(p.job.kind === 'backline' && !isBack(p.k)) p.job = {kind: 'support', lane: 1, w: 1, targets: []}; });"
assert s.count(old) == 1
s = s.replace(old, "  plan.forEach(p => { if(p.job.kind === 'backline' && !isBack(p.k)) p.job = {kind: 'support', lane: 1, w: 1, targets: [], self: p.k === lead}; });")
old = "  return `Support from the centre, near ${esc(leaderName)}`;"
assert s.count(old) == 1
s = s.replace(old, "  if(j.self) return `Support from the centre, where your Leadership reaches the most allies; ready to take over a point or token if its holder falls`;\n" + old)
open(out, 'w', encoding='utf-8').write(s); print('ok5')
