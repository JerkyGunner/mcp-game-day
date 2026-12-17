import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
helper = r'''/* Counter-deployment (change 61): a character with an obvious weakness to one of their characters goes down late, so they
   can't place that character to punish it. Obvious = their best attack beats its matching defence by 4 dice or more (the same
   test as "its X-dice attack hits your Y" in the matchups). Without their characters entered, Fragile characters go late. */
function depExposure(d, P){
  return P.plan.map(p => { const n = A.chars[p.k].n;
    if(P.foes.length){ let w = null;
      P.foes.forEach(f => { const m = muPair(n, OC.get(OC_NORM(n)), f.r); if(m.worst && m.worst.edge >= 4 && (!w || m.worst.edge > w.edge)) w = {edge: m.worst.edge, by: f.r[0], dice: m.worst.dice, ty: OC_TY[m.worst.ty]}; });
      return w; }
    const ro = ocRole(n); return ro && ro.traits && ro.traits.includes('Fragile') ? {edge: 4, fragile: true} : null; });
}
function depOrder(d, P){
  const ex = depExposure(d, P), tier = {hold: 1, contest: 1, support: 2, backline: 2, run: 3, pressure: 4, fight: 4};
  const idx = P.plan.map((p, i) => i).filter(i => P.plan[i].job.kind !== 'guard');
  const key = i => (ex[i] ? 10 + ex[i].edge : 0) + (tier[P.plan[i].job.kind] || 3) + i * .01;
  const out = [];
  idx.sort((a, b) => key(a) - key(b)).forEach(i => { out.push(i);
    P.plan.forEach((g, gi) => { if(g.job.kind === 'guard' && g.job.of === P.plan[i].k) out.push(gi); }); });
  P.plan.forEach((g, gi) => { if(!out.includes(gi)) out.push(gi); });
  return {out, ex};
}
'''
rep("function deployHtml(d){", helper + "function deployHtml(d){")
rep("""    <div class="advice"><b>Deployment order:</b> ${P.plan.map((p, i) => nm(p.k)).join(' → ')}. ${P.prio""",
"""    ${(() => { const O = depOrder(d, P), late = O.out.filter(i => O.ex[i]);
      return `<div class="advice"><b>Deployment order:</b> ${O.out.map(i => nm(P.plan[i].k)).join(' → ')}.${late.length ? ` <b>Hold back</b> ${late.map(i => { const e = O.ex[i]; return e.fragile ? `${nm(P.plan[i].k)} (Fragile)` : `${nm(P.plan[i].k)} (${esc(e.by)}’s ${e.dice}-dice ${e.ty} attack is ${e.edge} dice over its ${e.ty} defence)`; }).join(', ')}: place ${late.length === 1 ? 'it' : 'them'} last, once ${P.foes.length ? (late.length === 1 ? 'that character is' : 'the character threatening each is') : 'their hitters are'} on the table, out of its reach or behind cover, so they can’t counter-deploy onto ${late.length === 1 ? 'it' : 'them'}.` : ''} ${P.prio""")
rep("""      : 'They place first, so you can answer them: keep your runners and hitters back and put them opposite whatever they commit.'} If one side has more characters, its extra pieces go down at the end.</div>""",
"""      : 'They place first, so you can answer them: keep your runners and hitters back and put them opposite whatever they commit.'} If one side has more characters, its extra pieces go down at the end.${P.foes.length ? '' : ' Add their characters in step 1 to see which of yours they can punish.'}</div>`; })()}""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
