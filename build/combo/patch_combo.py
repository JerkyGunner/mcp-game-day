import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (old[:80], n)
    s = s.replace(old, new)

# 1. Constants and helpers, before deployPlan.
helpers = r'''/* Two objectives in one activation (change 57, 17 Dec 2026). Rulebook: Interacting isn't an action, costs 1 Power, can be done
   any time in the activation within Range 1; a character may make two move actions; contesting is being within Range 1 at
   Cleanup; every character gains 1 Power in the Power Phase. So a character can Advance, pay 1 Power to pick up a token and
   Advance again onto a point. Tool lengths are community measurements (Short 3⅜", Medium 5", Long 7¼"; Range 1 taken as
   1½"), not official; the reach allows one tool length, Range 1 at each end and half the slack a 35 mm base gives. */
const COMBO_IN = {R1: 1.5, R2: 3, R5: 10, base: .7, Short: 3.375, Medium: 5, Long: 7.25};
const SPEED_RANK = {Short: 1, Medium: 2, Long: 3};
const comboReach = (sp, secK) => COMBO_IN[sp] + 2 * COMBO_IN.R1 + 2 * COMBO_IN.base + (secK === 'ld' ? COMBO_IN.R2 - COMBO_IN.R1 : 0);
/* Pay-to-flip Secure crises (Jarvis payToFlip): Controlling the point takes another Interact, 1 Power and a roll. */
const PTF = new Set(['dm', 'gs', 'mm', 'pr', 'mk', 'sw', 'st', 'xm']);
/* Extract crises' rules that matter for carrying a token onto a point (card text, Jarvis Protocol, 17 Dec 2026).
   block: the plan never pairs a token with a point for this crisis. */
const COMBO_EXT = {
  me: {block: true, t: 'A Senator holder makes only one move action per turn, so grabbing one and then moving onto a point takes two activations.'},
  tca: {block: true, t: 'A Canister holder’s speed becomes Short and picking one up can Poison it, so carrying one onto a point is slow.'},
  jb: {edge: true, src: true, t: 'A Prisoner is dropped if its holder ends an activation within Range 5 of any battlefield edge and away from a Cell, so only a point near the centre of the table can be held with one.'},
  sv: {block: true, t: 'Supplies can only be picked up while another ally contests them, and are dropped without an ally within Range 2: pairing them with a point needs two characters anyway.'},
  pp: {t: 'Picking up a Disturbance hurts without an ally within Range 2, and holders near an ally score a bonus VP: a point you share with an ally suits it.'},
  al: {t: 'A Power Core holder with 3 or more Power rolls for damage that also hits everyone within Range 2, allies on the point included: keep its Power under 3.'},
  sk: {t: 'Picking up a Skrull Agent can get its holder pushed a Short distance by the opponent, so grab it before moving onto the point, not after.'},
  si: {t: 'In the Power Phase the opponent may Advance a Spider-Infected holder a Short distance, which can pull it off a point.'},
  cube: {t: 'Fragments stack but hurt their holder every Cleanup, so a carrier sitting on a point takes damage each round.'},
  lv: {t: 'Each Cure already held costs 1 more Power to pick up another one.'},
  ss: {t: 'Bonus: 1 VP when all your Sample holders are within Range 2 of a Secure point, so carrying them onto points pays.'},
  ug: {t: 'Bonus: a Guest holder within Range 2 of a Secure point isn’t pushed in the Power Phase.'},
  ev: {src: true}, sc: {src: true}, sa: {src: true}
};
const COMBO_SEC = {
  mk: 'A token holder contesting an M’Kraan Crystal gains 1 Power in the Power Phase, which pays for the next flip.',
  gs: 'A token holder rerolls 1 die when interacting with a Security Terminal.',
  ld: 'Prison Blocks are contested from Range 2, so the reach is longer.',
  dl: 'Their characters can interact with a Detonation Console to hurt your token holders within Range 3 of it: the plan doesn’t pair tokens with consoles.',
  io: 'Interacting with a Dark Portal drops every token you hold (just contesting it is fine).',
  po: 'Three or more characters on one Power Conduit all take 1 damage at Cleanup.'
};
let CH_SPEED = null;
function depSpeed(name){
  if(!CH_SPEED){ CH_SPEED = new Map(); (typeof CH_CARDS !== 'undefined' ? CH_CARDS : []).forEach(c => { const m = /(Short|Medium|Long) speed/.exec(c.stat || ''); if(m) CH_SPEED.set(OC_NORM(c.n), m[1]); }); }
  const base = String(name).replace(/ with (the )?.*$/, '');
  return CH_SPEED.get(OC_NORM(name)) || CH_SPEED.get(OC_NORM(base)) || 'Medium';
}
/* Every Extract token and Secure point on your side or in the middle that one character can cover in the same activation. */
function depPairs(objs){
  const out = [];
  objs.filter(o => o.type === 'E' && o.k !== 'rs').forEach(t => objs.filter(o => o.type === 'S' && o.zone !== 'far').forEach(o => {
    const dist = Math.hypot(t.X - o.X, t.D - o.D);
    const need = ['Short', 'Medium', 'Long'].find(sp => dist <= comboReach(sp, o.k));
    if(!need) return;
    const ce = COMBO_EXT[t.k] || {}, edgeIn = COMBO_IN.R5 + COMBO_IN.base;
    const offEdge = Math.min(o.X, 36 - o.X, o.D, 36 - o.D) > edgeIn;
    const block = !!ce.block || (ce.edge && !offEdge) || o.k === 'dl' || PTF.has(o.k);
    // Round 1: can it reach the token with its first move from your deployment zone (within Range 3 of your edge)?
    const r1 = t.D <= 6 + COMBO_IN[need] + COMBO_IN.R1 + 2 * COMBO_IN.base;
    out.push({t, o, dist, need, block, r1, src: !!ce.src});
  }));
  return out.sort((a, b) => a.dist - b.dist);
}
'''
rep("function deployPlan(d){", helpers + "function deployPlan(d){")

# 2. Merge pairs into point jobs when there are more objectives than characters to cover them.
rep("""  jobs.sort((a, b) => b.w - a.w);
  // Roles first;""", """  jobs.sort((a, b) => b.w - a.w);
  // Two objectives at once (change 57): when the squad has fewer non-fight characters than objectives worth covering, a point
  // job on your side or in the middle takes a token within one activation's reach as well, and that token's run is dropped.
  // Only pairs no crisis rule spoils (see COMBO_EXT, COMBO_SEC, PTF); the closest first, each token and point once.
  const pairs = depPairs(objs), merged = [];
  { const nFight = d.squad.filter(k => k !== d.leader && depFocus(A.chars[k].n) === 'fight').length;
    const nGuard = Math.min(d.squad.filter(k => { const ro = ocRole(A.chars[k].n); return k !== d.leader && ro && ro.has('Bodyguard', 'Taunt'); }).length, d.squad.length >= 6 ? 2 : 1);
    const need = jobs.filter(j => j.kind === 'hold' || j.kind === 'contest' || (j.kind === 'run' && (!j.one || j.w >= 8))).length;
    let spare = need - Math.max(0, d.squad.length - nFight - nGuard);
    const usedT = new Set(), usedO = new Set();
    pairs.filter(p => !p.block).forEach(p => {
      if(spare <= 0 || usedT.has(p.t) || usedO.has(p.o)) return;
      const pj = jobs.find(j => (j.kind === 'hold' || j.kind === 'contest') && j.targets[0] === p.o);
      const rj = jobs.find(j => j.kind === 'run' && j.targets.includes(p.t));
      if(!pj || !rj || pj.grab) return;
      usedT.add(p.t); usedO.add(p.o); spare--;
      pj.grab = p.t; pj.need = p.need; pj.pair = p; pj.rj = rj; pj.rjTargets = [...rj.targets];
      rj.targets = rj.targets.filter(t => t !== p.t);
      if(!rj.targets.length) jobs.splice(jobs.indexOf(rj), 1);
      merged.push(pj);
    });
  }
  // Roles first;""")

# 3. take(): a character that can't carry tokens or is too slow for the pair keeps the point only, and the run comes back.
rep("""  const take = (k, j) => { plan.push({k, job: j, fit: j.kind === 'guard' ? 1 : score(k, j.kind)}); const i = open.indexOf(j); if(i >= 0) open.splice(i, 1); };""",
"""  const restored = [];
  const canGrab = (k, j) => { const n = charNums(A.chars[k].n); return !(n && n.ex === null) && SPEED_RANK[depSpeed(A.chars[k].n)] >= SPEED_RANK[j.need]; };
  const take = (k, j) => {
    if(j.grab && !canGrab(k, j)){
      const rj = j.rj; j.grab = null; merged.splice(merged.indexOf(j), 1);
      if(open.includes(rj)) rj.targets = j.rjTargets; else { rj.targets = j.rjTargets; open.push(rj); open.sort((a, b) => b.w - a.w); restored.push(rj); }
    }
    plan.push({k, job: j, fit: j.kind === 'guard' ? 1 : score(k, j.kind)}); const i = open.indexOf(j); if(i >= 0) open.splice(i, 1); };""")

rep("""    const j = top.shift(), rest = top;""", """    if(restored.length){ top.push(...restored.splice(0).filter(r => open.includes(r) && !top.includes(r))); top.sort((a, b) => b.w - a.w); }
    const j = top.shift(), rest = top;""")

rep("""  return {prio, objs, plan, foes};
}""", """  return {prio, objs, plan, foes, pairs, merged: plan.filter(p => p.job.grab).length};
}""")

# 4. Job text.
rep("""  if(j.kind === 'hold') return `Hold the ${esc(s)} point on your side, ${L}`;
  if(j.kind === 'contest') return `Take and hold the middle ${esc(s)} point, ${L}`;""",
"""  const g = j.grab, gk = g && EXT_TOK[g.k];
  const grab = !g ? '' : `, picking up ${gk ? (gk[0] === 'Evidence' ? 'an Evidence token' : gk[0] === 'Supplies' ? 'the Supplies' : 'a ' + gk[0]) : 'a ' + esc(CRISES[g.k].s) + ' token'} ${depPos(g.X)} on the way (move, pay 1 Power, move onto the point${j.need === 'Short' ? '' : `; ${j.need} speed${j.need === 'Long' ? '' : ' or faster'}`}${COMBO_EXT[g.k] && COMBO_EXT[g.k].src ? '; the token leaves the game each Cleanup, so this repeats every round' : ''}${j.pair && !j.pair.r1 ? '; out of reach in round 1, so from round 2' : ''})`;
  if(j.kind === 'hold') return `Hold the ${esc(s)} point on your side, ${L}${grab}`;
  if(j.kind === 'contest') return `Take and hold the middle ${esc(s)} point, ${L}${grab}`;""")

# 5. Lines on the map from the pair's marker to the token too.
rep("""  const lines = P.plan.map((p, i) => p.job.kind === 'guard' ? '' : p.job.targets.map(t =>""",
"""  const lines = P.plan.map((p, i) => p.job.kind === 'guard' ? '' : [...p.job.targets, ...(p.job.grab ? [p.job.grab] : [])].map(t =>""")

# 6. Note under the plan.
note = r'''function comboHtml(d, P){
  const sk = d.ids.find(k => CRISES[k].type === 'S'), ek = d.ids.find(k => CRISES[k].type === 'E');
  if(!sk || !ek || ek === 'rs') return '';
  const tn = EXT_TOK[ek] ? EXT_TOK[ek][0] : CRISES[ek].s + ' token', sn = CRISES[sk].s;
  const ps = P.pairs, out = [];
  if(!ps.length) out.push(`No ${esc(tn)} sits within one activation’s reach of a ${esc(sn)} point on your side or in the middle, so tokens and points need their own characters.`);
  else {
    const best = ps.slice(0, 3).map(p => `the ${esc(tn)} ${depPos(p.t.X)} and the ${p.o.zone === 'near' ? 'near' : 'middle'} point ${depPos(p.o.X)} (about ${Math.round(p.dist)}″ apart, ${p.need === 'Short' ? 'any speed' : p.need + (p.need === 'Long' ? ' speed' : ' speed or faster')}${p.r1 ? '' : ', from round 2'})`);
    out.push(`A character can move, pay 1 Power to pick up a token and move again to contest a point in the same activation. Closest here: ${best.join('; ')}.`);
    if(PTF.has(sk)) out.push(`${esc(sn)} points are pay-to-flip: flipping one is another Interact, 1 Power and a roll, so grabbing a token and flipping in one activation needs 2 Power, which nobody has in round 1 (everyone starts it with 1).`);
    else out.push('Contesting a point costs nothing, so the only cost is the 1 Power for the pickup; in round 1 that is all the Power a character has, and both actions go on moving, so no attack that activation.');
    const ce = COMBO_EXT[ek];
    if(ce && ce.t) out.push(esc(ce.t));
    if(ce && ce.src) out.push(`${esc(EXT_TOK[ek][1])} leave the game every Cleanup, so the grab has to be repeated every round: 1 Power and both moves each time.`);
    if(COMBO_SEC[sk]) out.push(esc(COMBO_SEC[sk]));
    if(P.merged) out.push(`This plan gives ${P.merged === 1 ? 'one point-holder a token too' : P.merged + ' point-holders a token too'}, because there are more points and tokens than characters free to cover them; the character freed goes to the next job.`);
    else if(ps.some(p => !p.block)) out.push('This plan keeps separate carriers because you have the characters to cover everything; if one goes down, the point-holder nearby can take over its token.');
  }
  return `<p class="note"><b>Two objectives at once:</b> ${out.join(' ')} Distances use community-measured tool lengths and straight lines; terrain can stretch them.</p>`;
}
'''
rep("function deployHtml(d){", note + "function deployHtml(d){")
rep("""    <ol class="dplan">${rows}</ol>
""", """    <ol class="dplan">${rows}</ol>
    ${comboHtml(d, P)}
""")
rep("const carriers = P.plan.filter(p => p.job.kind === 'run' && p.job.one).length;", "const carriers = P.plan.filter(p => (p.job.kind === 'run' && p.job.one) || p.job.grab).length;")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
