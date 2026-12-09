/* ===================== DEPLOYMENT (step 8) =====================
   Token positions from Jarvis Protocol's crisis maps (read 6 Dec 2026). MAPS holds x from the left edge and y from the top
   edge on the 36 x 36 table as the cards draw it: the top (red) edge is the player without priority, the bottom (blue) edge
   the player with priority. A Range of n is 2n on this grid, so deployment (within Range 3 of your edge) is the 6 nearest. */
const MAPS = __MAPS__;
const CMAP = __CMAP__;
const CMAP_IDX = {tcl: [0, 2]};   // Terrigen Clouds: the two points near the side edges of Map C
const LANES = ['left', 'centre', 'right'], LANE_X = [6, 18, 30];
const DEP_SCORE = {
  run: {'Extract Runner': 5, 'Extract Stealer': 4, 'Pay to Flip Specialist': 2},
  // Zone Denier (punishes enemies moving near it) belongs on points the enemy must walk to; Retaliator (hits back when attacked) where it will be attacked.
  hold: {'Backpoint Sitter': 5, 'Secure Specialist': 4, 'Zone Denier': 3, 'Tank': 2, 'Durable': 2, 'Sustainer': 2, 'Bodyguard': 2, 'Support': 1},
  contest: {'Tank': 4, 'Secure Specialist': 4, 'Zone Denier': 4, 'Brawler': 3, 'Taunt': 3, 'Retaliator': 3, 'Sustainer': 3, 'Durable': 2, 'Bodyguard': 2, 'Damage Dealer': 1},
  pressure: {'Damage Dealer': 5, 'Glass Cannon': 4, 'Secure Specialist': 4, 'Brawler': 3, 'Control': 2, 'Retaliator': 2},
  support: {'Support': 5, 'Control': 4, 'Bodyguard': 2}
};
/* Extract crises where a character can carry only one token (card text, Jarvis Protocol, 6 Dec 2026): "can hold only 1",
   or a source a holder can't take from again. Hammers, Cube Fragments and Legacy Cures stack; Research Station is about the Researcher. */
const ONE_EACH = new Set(['al', 'id', 'me', 'pp', 'ss', 'sh', 'sk', 'si', 'tca', 'mo', 'ug', 'ev', 'jb', 'sc', 'sa', 'sv']);
const EXT_TOK = {al: ['Power Core', 'Power Cores'], lv: ['Legacy Cure', 'Legacy Cures'], ev: ['Evidence', 'Evidence tokens', 'Server'], fg: ['Celestial Hammer', 'Celestial Hammers'],
  id: ['Inhuman Weapon', 'Inhuman Weapons'], jb: ['Prisoner', 'Prisoners', 'Cell'], me: ['Senator', 'Senators'], pp: ['Disturbance', 'Disturbances'],
  rs: ['Researcher', 'Researcher and Evac Points'], sv: ['Supplies', 'Supplies'], ss: ['Sample', 'Samples'], sc: ['Nanite', 'Nanites', 'Factory'],
  sh: ['Keycard', 'Keycards'], sk: ['Skrull Agent', 'Skrull Agents'], si: ['Spider-Infected', 'Spider-Infected'], cube: ['Cube Fragment', 'Cube Fragments'],
  sa: ['Mutant', 'Mutants', 'Haven'], tca: ['Canister', 'Canisters'], mo: ['Spellbook', 'Spellbooks'], ug: ['Guest', 'Guests']};
const EXT_NOTE = {
  sv: 'Supplies can only be picked up while another of your characters contests them, and the holder drops them if it ends an activation without an ally within Range 2: send the carrier with a partner.',
  pp: 'Picking up a Disturbance deals 1 damage unless an ally is within Range 2, and holders near an ally score a bonus VP: carry them in pairs.',
  lv: 'Cures stack, but each one already held costs 1 Power to pick up another, and a character holding all three is KO’d for 6 VP.',
  fg: 'Hammers stack: one character can carry several.',
  cube: 'Fragments stack, but each one deals 1 damage to its holder every Cleanup.'
};
const DEP_ORDER = {hold: 1, contest: 2, support: 3, guard: 3, run: 4, pressure: 5};
function depTokens(k){
  const pts = MAPS[CMAP[k]]; if(!pts) return [];
  return (CMAP_IDX[k] || pts.map((_, i) => i)).map(i => pts[i]);
}
function deployPlan(d){
  const prio = !!st.prio;
  // Your edge always at the bottom: X from your left, D = distance from your edge.
  const view = ([x, y]) => prio ? {X: x, D: 36 - y} : {X: 36 - x, D: y};
  const objs = [];
  d.ids.forEach(k => depTokens(k).forEach(p => objs.push({k, type: CRISES[k].type, ...view(p)})));
  objs.forEach((o, i) => { if(objs.slice(0, i).some(q => Math.abs(q.X - o.X) < .8 && Math.abs(q.D - o.D) < .8)) o.X += 1.4; });
  objs.forEach(o => { o.lane = o.X <= 12 ? 0 : o.X >= 24 ? 2 : 1; o.zone = o.D <= 14 ? 'near' : o.D >= 22 ? 'far' : 'mid'; });

  const jobs = [];
  const ext = objs.filter(o => o.type === 'E');
  const n0 = d.squad.length, cap = Math.max(2, Math.ceil(n0 / 2));
  d.ids.filter(k => CRISES[k].type === 'E').forEach(k => {
    const t = ext.filter(o => o.k === k);
    if(ONE_EACH.has(k)){
      // One token per character: every token needs its own carrier. Nearest first; past half the squad they rank below the points.
      const zw = {near: 8.5, mid: 8.3, far: 3};
      [...t].sort((a, b) => a.D - b.D).forEach((o, i) => jobs.push({kind: 'run', one: true, lane: o.lane, w: zw[o.zone] - i * .05 - (i >= cap ? 5 : 0), targets: [o]}));
    } else [0, 1, 2].forEach(l => { const tl = t.filter(o => o.lane === l); if(!tl.length) return;
      jobs.push({kind: 'run', lane: l, w: 5 + tl.reduce((s, o) => s + (o.zone === 'near' ? 2 : o.zone === 'mid' ? 1.5 : .5), 0), targets: tl}); });
  });
  objs.filter(o => o.type === 'S').forEach(o => jobs.push(o.zone === 'far'
    ? {kind: 'pressure', lane: o.lane, w: o.D <= 24 ? 4 : 3, targets: [o]}
    : {kind: o.zone === 'near' ? 'hold' : 'contest', lane: o.lane, w: o.zone === 'near' ? 8 : 9, targets: [o]}));
  jobs.sort((a, b) => b.w - a.w);
  // Roles first; the character analysis's objective scores (same-Threat percentiles) nudge it: +1 at the 75th or above,
  // -1 below the 25th, and a card that can't carry tokens or contest points is never picked for that job.
  const score = (k, kind) => { const ro = ocRole(A.chars[k].n);
    let s = ro ? Math.max(0, ...ro.list.map(r => DEP_SCORE[kind][r] || 0)) : 0;
    const n = typeof charNums === 'function' ? charNums(A.chars[k].n) : null;
    const v = !n ? undefined : kind === 'run' ? n.ex : (kind === 'hold' || kind === 'contest') ? n.se : undefined;
    if(n && v === null && (kind === 'run' || kind === 'hold' || kind === 'contest')) return -5;
    if(v != null) s += v >= 75 ? 1 : v < 25 ? -1 : 0;
    return s; };
  const isGuard = k => { const ro = ocRole(A.chars[k].n); return !!(ro && ro.has('Bodyguard', 'Taunt')); };
  const plan = [], open = [...jobs];
  const take = (k, j) => { plan.push({k, job: j, fit: j.kind === 'guard' ? 1 : score(k, j.kind)}); const i = open.indexOf(j); if(i >= 0) open.splice(i, 1); };
  let left = [...d.squad];
  // 1. The leader takes a near or middle job, never the far point or a run on their own.
  const lead = left.includes(d.leader) ? d.leader : null;
  if(lead){
    const opts = open.filter(j => j.kind === 'contest' || j.kind === 'hold');
    const j = opts.sort((a, b) => (score(lead, b.kind) * 10 + b.w) - (score(lead, a.kind) * 10 + a.w))[0] || {kind: 'support', lane: 1, w: 1, targets: []};
    take(lead, j); left = left.filter(k => k !== lead);
  }
  // 2. Guards (Bodyguard or Taunt) stay with someone, the leader first: dedicated guards before damage pieces, one guard (two in a squad of six).
  const busyRole = k => { const ro = ocRole(A.chars[k].n); return ro && ro.has('Damage Dealer', 'Extract Runner', 'Secure Specialist') ? 1 : 0; };
  const guards = left.filter(isGuard).sort((a, b) => busyRole(a) - busyRole(b)).slice(0, d.squad.length >= 6 ? 2 : 1);
  left = left.filter(k => !guards.includes(k));
  // 3. Specialists do their speciality: Secure Specialists and Backpoint Sitters take points (pressuring theirs included),
  //    Extract Runners and Stealers take tokens. A specialist only heads for a far point if the others can still cover
  //    every point left on your side and in the middle (anyone can carry a token).
  const isSec = k => { const ro = ocRole(A.chars[k].n); return !!(ro && ro.has('Secure Specialist', 'Backpoint Sitter')); };
  const isRun = k => { const ro = ocRole(A.chars[k].n); return !!(ro && ro.has('Extract Runner', 'Extract Stealer')); };
  const secJob = j => ['hold', 'contest'].includes(j.kind) || (j.kind === 'pressure' && j.targets.length);
  for(;;){
    let best = null;
    left.filter(k => isSec(k) || isRun(k)).forEach(k => open.forEach(j => {
      if(!((isSec(k) && secJob(j)) || (isRun(k) && j.kind === 'run'))) return;
      if(j.kind === 'pressure'){ const others = left.length - 1, need = open.filter(o => o !== j && (o.kind === 'hold' || o.kind === 'contest')).length; if(need > others) return; }
      const v = score(k, j.kind) * 10 + j.w; if(!best || v > best.v) best = {v, k, j};
    }));
    if(!best) break;
    take(best.k, best.j); left.splice(left.indexOf(best.k), 1);
  }
  // 4. Everyone else: most important job first, each to the free character who suits it best,
  //    minus half of what they'd bring to a job still open.
  const top = open.slice(0, left.length);
  const busy = [0, 1, 2].map(l => objs.filter(o => o.lane === l && o.zone !== 'near').length);
  const hot = busy.indexOf(Math.max(...busy));
  while(top.length < left.length) top.push(top.length % 2 ? {kind: 'support', lane: 1, w: 1, targets: []} : {kind: 'pressure', lane: hot, w: 2, targets: [], flex: true});
  top.sort((a, b) => b.w - a.w);
  while(left.length && top.length){
    const j = top.shift(), rest = top;
    let best = null;
    left.forEach(k => { const v = score(k, j.kind) * 10 - .5 * Math.max(0, ...rest.map(r => score(k, r.kind) * 10)); if(!best || v > best.v) best = {v, k}; });
    const fit = score(best.k, j.kind);
    take(best.k, j.kind === 'pressure' && !fit ? {kind: 'support', lane: 1, w: 1, targets: []} : j);
    left.splice(left.indexOf(best.k), 1);
  }
  plan.sort((a, b) => DEP_ORDER[a.job.kind] - DEP_ORDER[b.job.kind] || a.job.lane - b.job.lane);
  guards.forEach((g, gi) => {
    const cover = gi === 0 && lead ? plan.find(p => p.k === lead)
      : [...plan].filter(p => p.job.kind !== 'guard' && p.k !== lead).sort((a, b) => A.chars[b.k].t - A.chars[a.k].t)[0];
    if(!cover){ plan.push({k: g, job: {kind: 'support', lane: 1, w: 1, targets: []}, fit: 0}); return; }
    plan.splice(plan.indexOf(cover) + 1, 0, {k: g, job: {kind: 'guard', lane: cover.job.lane, w: 0, targets: cover.job.targets, of: cover.k, ofJob: cover.job}, fit: 1});
  });
  return {prio, objs, plan};
}
const depPos = X => X < 9 ? 'left' : X < 16 ? 'left of centre' : X <= 20 ? 'centre' : X <= 27 ? 'right of centre' : 'right';
function depJobText(j, leaderName){
  const t = j.targets[0], s = t ? CRISES[t.k].s : '', L = j.targets.length === 1 ? depPos(t.X) : LANES[j.lane];
  const tk = t && EXT_TOK[t.k];
  if(j.kind === 'run' && tk){
    if(j.one) return tk[2] ? `Take ${tk[0] === 'Evidence' ? 'an' : 'a'} ${tk[0] === 'Evidence' ? 'Evidence token' : tk[0]} from a ${tk[2]}, ${L} (one per character)` : `Grab ${tk[0] === 'Supplies' ? 'the' : 'a'} ${tk[0]}, ${L} (one per character)`;
    return j.targets.length === 1 ? `Run the ${tk[0]}, ${L}` : `Run the ${j.targets.length} ${tk[1]}, ${L}`;
  }
  if(j.kind === 'run') return j.targets.length === 1 ? `Run the ${esc(s)} token, ${L}` : `Run the ${j.targets.length} ${esc(s)} tokens, ${L}`;
  if(j.kind === 'hold') return `Hold the ${esc(s)} point on your side, ${L}`;
  if(j.kind === 'contest') return `Take and hold the middle ${esc(s)} point, ${L}`;
  if(j.kind === 'pressure') return t ? `Pressure their ${esc(s)} point, ${L}` : `Damage, ${LANES[j.lane]}, where most objectives are contested`;
  if(j.kind === 'guard') return `Guard ${esc(A.chars[j.of].n)}: deploy beside them and go where they go, close enough for the guard ability to cover them`;
  return `Support from the centre, near ${esc(leaderName)}`;
}
function deployHtml(d){
  if(!d.squad.length) return `<h2><span class="num">8</span>Deployment</h2><p class="note">No squad yet: build one in step 6 and the plan appears here.</p>`;
  if(!d.ids.every(k => CMAP[k])) return `<h2><span class="num">8</span>Deployment</h2><p class="note">No map for one of these crises yet.</p>`;
  const P = deployPlan(d), Y = D => 36 - D;
  // Each marker sits straight below what it's heading for, so the lines run up and don't cross. A multi-token run
  // aims at its nearest token; supports sit in their lane; a guard sits beside the character it guards.
  const want = P.plan.map(p => { const t = [...p.job.targets].sort((a, b) => a.D - b.D)[0]; return t ? t.X : LANE_X[p.job.lane]; });
  P.plan.forEach((p, i) => { if(p.job.kind === 'guard'){ const o = P.plan.findIndex(q => q.k === p.job.of); if(o >= 0) want[i] = want[o] + .01; } });
  // Markers that would touch merge into a group, spaced evenly and centred on what its members aim at.
  const GAP = 3, order = P.plan.map((_, i) => i).sort((a, b) => want[a] - want[b] || a - b), xs = [];
  const place = g => { const w = (g.m.length - 1) * GAP; g.c = Math.min(34.4 - w / 2, Math.max(1.6 + w / 2, g.m.reduce((t, i) => t + want[i], 0) / g.m.length)); g.l = g.c - w / 2; g.r = g.c + w / 2; return g; };
  let groups = order.map(i => place({m: [i]}));
  for(let merged = true; merged;){ merged = false;
    for(let n = 1; n < groups.length; n++) if(groups[n].l - groups[n - 1].r < GAP - 1e-6){ groups.splice(n - 1, 2, place({m: [...groups[n - 1].m, ...groups[n].m]})); merged = true; break; } }
  groups.forEach(g => g.m.forEach((i, n) => { xs[i] = g.l + n * GAP; }));
  const mark = P.plan.map((p, i) => ({x: xs[i], y: 33}));
  const tok = o => o.type === 'S'
    ? `<rect x="${(o.X - .8).toFixed(2)}" y="${(Y(o.D) - .8).toFixed(2)}" width="1.6" height="1.6" transform="rotate(45 ${o.X.toFixed(2)} ${Y(o.D).toFixed(2)})" class="dtS"/>`
    : `<circle cx="${o.X.toFixed(2)}" cy="${Y(o.D).toFixed(2)}" r=".9" class="dtE"/>`;
  const pairs = P.plan.map((p, i) => p.job.kind === 'guard' ? (() => { const o = P.plan.findIndex(q => q.k === p.job.of); return o < 0 ? '' : `<line x1="${mark[i].x.toFixed(2)}" y1="${mark[i].y}" x2="${mark[o].x.toFixed(2)}" y2="${mark[o].y}" class="dPair"/>`; })() : '').join('');
  const lines = P.plan.map((p, i) => p.job.kind === 'guard' ? '' : p.job.targets.map(t => `<line x1="${mark[i].x.toFixed(2)}" y1="${mark[i].y}" x2="${t.X.toFixed(2)}" y2="${Y(t.D).toFixed(2)}" class="dLine"/>`).join('')).join('');
  const marks = P.plan.map((p, i) => `<g><circle cx="${mark[i].x.toFixed(2)}" cy="${mark[i].y}" r="1.35" class="dMark${p.k === d.leader ? ' lead' : ''}"/><text x="${mark[i].x.toFixed(2)}" y="${mark[i].y + .55}" class="dNum">${i + 1}</text></g>`).join('');
  const svg = `<svg viewBox="-1 -2.6 38 41.2" class="dmap" role="img" aria-label="Map of both crises' tokens with your edge at the bottom">
    <rect x="0" y="0" width="36" height="36" class="dBoard"/>
    <rect x="0" y="0" width="36" height="6" class="dTheirs"/><rect x="0" y="30" width="36" height="6" class="dYours"/>
    <line x1="0" y1="18" x2="36" y2="18" class="dMid"/><line x1="12" y1="0" x2="12" y2="36" class="dLane"/><line x1="24" y1="0" x2="24" y2="36" class="dLane"/>
    ${lines}${pairs}${P.objs.map(tok).join('')}${marks}
    <text x="18" y="-.8" class="dEdge">Their edge</text><text x="18" y="38.2" class="dEdge">Your edge</text></svg>`;
  const nm = k => esc(A.chars[k].n);
  const leaderName = A.chars[d.leader] ? A.chars[d.leader].n : 'your leader';
  const rows = P.plan.map((p, i) => { const ro = ocRole(A.chars[p.k].n);
    return `<li><b>${i + 1}. ${nm(p.k)}</b>${p.k === d.leader ? ' <span class="pill rec">Leader</span>' : ''} <span class="note">${ro ? esc(ro.text) : 'no role yet'}</span><br>${depJobText(p.job, leaderName)}${p.fit > 0 ? '' : ' <span class="note">(nobody built for this; best available)</span>'}</li>`; }).join('');
  const sides = ['near', 'mid', 'far'].map(z => [z, P.objs.filter(o => o.type === 'S' && o.zone === z).length]);
  const extN = P.objs.filter(o => o.type === 'E').length;
  const glass = P.plan.filter(p => { const ro = ocRole(A.chars[p.k].n); return ro && ro.has('Glass Cannon'); }).map(p => A.chars[p.k].n);
  const crit = d.ids.map(k => `${esc(CRISES[k].s)} (Map ${CMAP[k]})`).join(' and ');
  const ek = d.ids.find(k => CRISES[k].type === 'E');
  const carriers = P.plan.filter(p => p.job.kind === 'run' && p.job.one).length;
  const extNote = !ek ? '' : ONE_EACH.has(ek)
    ? ` <b>${esc(EXT_TOK[ek] ? EXT_TOK[ek][1] : CRISES[ek].s + ' tokens')} are one per character</b>, so each needs its own carrier: this plan sends ${carriers} for ${extN}.${EXT_NOTE[ek] ? ' ' + esc(EXT_NOTE[ek]) : ''}`
    : (EXT_NOTE[ek] ? ' ' + esc(EXT_NOTE[ek]) : '');
  return `<h2><span class="num">8</span>Deployment</h2>
    <p class="note">${P.prio ? 'You have priority: you deploy from the blue edge of the crisis maps and place first.' : 'They have priority: you deploy from the red edge and they place first.'} Change it in Setup. The map is turned so your edge is at the bottom.</p>
    <div class="dwrap">${svg}
      <div class="dkey"><span><svg viewBox="0 0 2 2" class="dk"><rect x=".4" y=".4" width="1.2" height="1.2" transform="rotate(45 1 1)" class="dtS"/></svg>Secure</span><span><svg viewBox="0 0 2 2" class="dk"><circle cx="1" cy="1" r=".7" class="dtE"/></svg>Extract</span><span><svg viewBox="0 0 2 2" class="dk"><circle cx="1" cy="1" r=".8" class="dMark"/></svg>Your character, by lane</span></div></div>
    <p class="note">${crit}. Secure points: ${sides.map(([z, c]) => `${c} ${z === 'near' ? 'on your side' : z === 'mid' ? 'in the middle' : 'on their side'}`).join(', ')}. Extract tokens: ${extN}.${extNote}</p>
    <ol class="dplan">${rows}</ol>
    <div class="advice"><b>Deployment order:</b> ${P.plan.map((p, i) => nm(p.k)).join(' → ')}. ${P.prio
      ? 'You place first, so put down the pieces whose spot is obvious and keep the runners and hitters until you’ve seen where theirs go.'
      : 'They place first, so you can answer them: keep your runners and hitters back and put them opposite whatever they commit.'} If one side has more characters, its extra pieces go down at the end.</div>
    <p class="note"><b>Round 1:</b> priority is rolled again after deployment, so they may move first. ${glass.length ? `Keep ${esc(glass.join(' and '))} back from the front of your zone or behind cover.` : 'Keep fragile pieces behind cover or back from the front of your zone.'} Lanes, not exact spots: terrain decides the rest.</p>`;
}
