# ---------- 8 Dec 2026 (evening): force the squad leader in Roster Roulette; leader-restriction rules; card colour key ----------
# Matthew: "When a roster is rolled up, allow me to force a leader without having to reroll it", e.g. Thanos rolled as leader
# but the best-fit squads were led by Corvus Glaive (First of the Black Order, only without Thanos), which left Thanos out.
import json as _json
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()

# ---- Game Day: a leader whose Leadership comes "only without X in the squad" never leads a squad with X ----
gd = R(gd, """    if(!s.includes(leader) || sum(s) !== threat) continue;
    if(!(affN(s) * 2 > s.length)) continue;""", """    if(!s.includes(leader) || sum(s) !== threat) continue;
    if(!(affN(s) * 2 > s.length)) continue;
    { const ex = /only without (.+?) in the squad/i.exec(A.chars[leader].via || '');   /* e.g. Corvus Glaive's First of the Black Order */
      if(ex && s.some(k => k !== leader && LN_NORM(A.chars[k].n).startsWith(LN_NORM(ex[1])))) continue; }""")

# ---- Characters tab: what the colour stripe on each card means ----
gd = R(gd, "  document.getElementById('chLegend').innerHTML = apLegend() + jtLegend(false);",
          "  document.getElementById('chLegend').innerHTML = `<p class=\"note chkey\">Colour stripe at the top of each card: its first job (an objective job comes before its fight job). ${Object.entries(CH_JOBCOL).map(([j, c]) => `<span class=\"chsw\"><i style=\"background:${c}\"></i>${j}</span>`).join(' ')} <span class=\"chsw\"><i style=\"background:var(--line)\"></i>no job</span></p>` + apLegend() + jtLegend(false);")
i = gd.index('</style>')
gd = gd[:i] + ".chkey{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center}.chsw{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}.chsw i{display:inline-block;width:18px;height:5px;border-radius:2px}\n" + gd[i:]

# ---- Roster Roulette ----
k = gd.index('const RR_SRC = '); e = gd.index('\n', k)
rr = _json.loads(gd[k + len('const RR_SRC = '):e].rstrip(';'))
def RX(a, b):
    global rr
    assert rr.count(a) == 1, a[:80]
    rr = rr.replace(a, b)
# squads: an optional forced leader; leaders with "only without X in the squad" can't lead a squad that has X
RX("""function squads(aff, roster) {
  const cs = roster.map(rc);
  const n = cs.length;
  const leadersIn = cs.some(c => isLeader(c, aff));""", """/* A leader whose Leadership comes "only without X in the squad" (Corvus Glaive's First of the Black Order) can't lead with X there. */
function canLead(c, aff, names) {
  if (!isLeader(c, aff)) return false;
  const ex = /only without (.+?) in the squad/i.exec(c.affs[aff] || "");
  return !ex || !names.some(n => n !== c.name && norm(n).startsWith(norm(ex[1])));
}
function squads(aff, roster, force) {
  const cs = roster.map(rc);
  const n = cs.length;
  const leadersIn = cs.some(c => isLeader(c, aff));
  const fi = force ? cs.findIndex(c => c.name === force) : -1;   /* the leader you picked for the squads: every squad has them, leading */""")
RX("""    if (clash || thr < 16 || thr > 20 || size < 3) continue;
    if (SOLO[aff]) { if (!lead) continue; }""", """    if (clash || thr < 16 || thr > 20 || size < 3) continue;
    if (lead) {   /* leader restrictions (First of the Black Order) */
      const nm = cs.filter((c, i) => m & (1 << i)).map(c => c.name);
      lead = fi >= 0 ? !!(m & (1 << fi)) && canLead(cs[fi], aff, nm) : cs.some((c, i) => (m & (1 << i)) && canLead(c, aff, nm));
    } else if (fi >= 0) continue;
    if (SOLO[aff]) { if (!lead) continue; }""")
RX("""      if (leadersIn && !lead && !CARD_LEADS[aff]) continue; /* a card-granted Leadership can come from any member */""",
   """      if ((leadersIn || fi >= 0) && !lead && !CARD_LEADS[aff]) continue; /* a card-granted Leadership can come from any member */""")
# render: the squads use state.lead; a picker for it above the table
RX("""  const { out } = squads(aff, state.roster);
  const ok = Object.values(out).every(o => o.count > 0);""", """  const rosterLeaders = cs.filter(c => isLeader(c, aff)).map(c => c.name).filter((x, i, a) => a.indexOf(x) === i);
  if (state.lead && !rosterLeaders.includes(state.lead)) state.lead = "";
  const { out } = squads(aff, state.roster, state.lead);
  const ok = Object.values(out).every(o => o.count > 0);
  $("leadPick").innerHTML = rosterLeaders.length ? `<label class="check" for="leadSel" style="align-items:center;gap:8px;margin:0 0 8px"><span>Squads led by</span>
    <select id="leadSel" style="width:auto">${rosterLeaders.map(nm => `<option value="${esc(nm)}"${nm === state.lead ? " selected" : ""}>${esc(nm)}${nm === state.rolled ? " (rolled)" : ""}</option>`).join("")}
    <option value=""${!state.lead ? " selected" : ""}>Any leader in the roster (best fit)</option></select></label>` : "";
  if ($("leadSel")) $("leadSel").onchange = ev => { state.lead = ev.target.value; render(); };""")
RX("""      const names = cs.filter((c, i) => o.best & (1 << i)).map(c => isLeader(c, aff) ? `<b>${esc(c.name)}</b>` : esc(c.name));""",
   """      const nmAll = cs.filter((c, i) => o.best & (1 << i)).map(c => c.name);
      const names = cs.filter((c, i) => o.best & (1 << i)).map(c => (state.lead ? c.name === state.lead : canLead(c, aff, nmAll)) ? `<b>${esc(c.name)}</b>` : esc(c.name));""")
RX("""    let squad = '<span class="squad-bad">None. Rerolling open slots or opening a kept one may fix it.</span>';""",
   """    let squad = `<span class="squad-bad">None${state.lead ? ` with ${esc(state.lead)} leading. Pick another leader above, or reroll` : ". Rerolling"} open slots or opening a kept one may fix it.</span>`;""")
# (the panel heading is HTML: insert the picker holder there)
a = '<h2>Full-Threat squads</h2>'
assert rr.count(a) == 1
rr = rr.replace(a, a + '\n      <div id="leadPick"></div>')
RX("""and no two characters sharing an Alter Ego (two copies of Prime Sentinel or Sentinel MK4 are allowed). The squad shown is the one whose characters have the highest average fit.""",
   """and no two characters sharing an Alter Ego (two copies of Prime Sentinel or Sentinel MK4 are allowed). Every squad has the leader picked above (the rolled one to start with; change it without rerolling), and a leader whose Leadership needs someone left out (Corvus Glaive's First of the Black Order: no Thanos) only leads without them. The squad shown is the one whose characters have the highest average fit.""")
# a new roll starts with the rolled leader; rerolling open slots keeps your pick
RX("""  state = { aff, roster: res.roster, replaced: [] };
  render(res);""", """  state = { aff, roster: res.roster, replaced: [], lead: kept[0].via ? "" : kept[0].name, rolled: kept[0].via ? "" : kept[0].name };
  render(res);""")
RX("""  state = { aff, roster: res.roster, replaced };""", """  const firstLead = kept.find(s => s.role === "leader");
  state = { aff, roster: res.roster, replaced, lead: firstLead ? firstLead.name : "", rolled: firstLead ? firstLead.name : "" };""")
# lock: the leader picked for the squads is the one Game Day starts with
RX("""    return { n: c.name, t: c.threat, gems: s.gems || [], aff: inAff(c, aff), ae: c.ae, lead, via: s.via || (lead && c.affs[aff] !== "printed Leadership" ? c.affs[aff] : ""), role: s.role, fit: f === null ? null : f };""",
   """    const role = state.lead ? (c.name === state.lead ? "leader" : s.role === "leader" ? "core" : s.role) : s.role;
    return { n: c.name, t: c.threat, gems: s.gems || [], aff: inAff(c, aff), ae: c.ae, lead, via: s.via || (lead && c.affs[aff] !== "printed Leadership" ? c.affs[aff] : ""), role, fit: f === null ? null : f };""")
gd = gd[:k] + 'const RR_SRC = ' + _json.dumps(rr).replace('<', '\\u003c') + ';' + gd[e:]
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('leader stage: Roulette leader pick, leader restrictions, card colour key')
