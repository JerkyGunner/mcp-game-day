import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
# Backliners don't go into the fight step; they keep to objective/stay-back jobs and get a target to shoot at instead.
rep("""    [...fighters].sort((a, b) => score(b, 'fight') - score(a, 'fight')).forEach(k => {""",
"""    // Change 65: a Backliner never joins this step (it holds or stays back and shoots; see the target line added at the end).
    // Each fighter's pick weighs how much better it does than the best of your other characters against that opponent, so a
    // target someone else handles better is left to them, and the opponent's target priority counts more (0.3 a point, was 0.15).
    const bestOther = (k, f) => Math.max(0, ...d.squad.filter(o => o !== k).map(o => mu(o, f).s));
    [...fighters].filter(k => !isBack(k)).sort((a, b) => score(b, 'fight') - score(a, 'fight')).forEach(k => {""")
rep("""        const v = m.s - 2 * (drawn.get(f.r[0]) || 0) + .15 * f.pri""",
"""        const v = m.s - .5 * Math.max(0, bestOther(k, f) - m.s) - 2 * (drawn.get(f.r[0]) || 0) + .3 * f.pri""")
# Target line for Backliners (and anyone holding or staying back) when their characters are entered.
rep("""  plan.forEach(p => { p.fit = p.job.kind === 'backline' ? 1 : jobFit(p.k, p.job); });""",
"""  // 4d. Change 65: with their characters entered, each Backliner gets a target to shoot at from where it stands: the opponent
  //     it matches best (after the swap pass, so the target stays with the character), weighed against your other characters and by target priority, preferring one not already drawn.
  if(foes.length) plan.forEach(p => { if(!isBack(p.k) || p.job.kind === 'fight') return;
    const drawnBy = new Set(plan.filter(q => q.job.kind === 'fight').map(q => q.job.foe));
    const bo = f => Math.max(0, ...d.squad.filter(o => o !== p.k).map(o => mu(o, f).s));
    let best = null; foes.forEach(f => { const m = mu(p.k, f), v = m.s - .5 * Math.max(0, bo(f) - m.s) + .3 * f.pri - (drawnBy.has(f.r[0]) ? 1 : 0);
      if(!best || v > best.v) best = {v, f, m}; });
    if(best) p.job = {...p.job, shoot: best.f.r[0], shootWhy: best.m.why[0] || ''}; });
  plan.forEach(p => { p.fit = p.job.kind === 'backline' ? 1 : jobFit(p.k, p.job); });""")
# Job text: append the target line.
rep("""function depJobText(j, leaderName){""", """function depJobText(j, leaderName){
  const base = depJobText0(j, leaderName);
  return j.shoot ? `${base}; from there, shoot at ${esc(j.shoot)}${j.shootWhy ? ` <span class="note">(${esc(j.shootWhy)})</span>` : ''}` : base;
}
function depJobText0(j, leaderName){""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
