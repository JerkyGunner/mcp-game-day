# ---------- Game Day and Roster Roulette: jobs and traits (8 Dec 2026) ----------
# Runs after analysis_stage.py (same globals: FIELD, KEYFIX, METR, norm, roles_block, R).
# Every character in the model gets "Job[, Job] · Trait, Trait" from field_rows.json (job, traits). The role helpers
# parse that and still answer the older role names, so target order, matchups, squad scoring and deployment keep
# working; everything a player reads uses the new words.
import json
gd = open('/home/claude/combine/index.html', encoding='utf-8').read()

def jt_roles(roles):
    keyof = {norm(k): k for k in roles}
    out = dict(roles); n = 0
    for r in FIELD:
        key = KEYFIX.get(r['slug']) or keyof.get(norm(METR.get(r['slug'], r['name'])))
        if not key: continue
        out[key] = [r['job'] + (' · ' + r['traits'] if r['traits'] else ''), 'j']; n += 1
    return out, n

JT_JS = r'''/* Jobs and traits (8 Dec 2026). Text: "Job[, Job] · Trait, Trait". Jobs: Runner, Thief, Holder, Backline (objective);
   Frontline, Striker, Enabler (fight). Traits: Tough, Fragile, Heals, Hits hard, Controls, Supports, Guards, Retaliates, Zones,
   Grunts. has() also answers the older role names, so logic written for them keeps working. */
function jtParse(text, isJob){
  /* isJob: the text is a job line even without traits (no '·'), e.g. "Enabler" */
  if(!isJob && !text.includes('·')) return {jobs: [], traits: [], legacy: text.split(',').map(x => x.trim()).filter(x => x && !x.includes('('))};
  const [a, b = ''] = text.split('·');
  return {jobs: a.split(',').map(x => x.trim()).filter(Boolean), traits: b.split(',').map(x => x.trim()).filter(Boolean), legacy: null};
}
function jtNames(p){
  if(p.legacy) return p.legacy.map(x => [x, x]);
  const out = [], add = (old, label) => out.push([old, label]), J = new Set(p.jobs), T = new Set(p.traits);
  p.jobs.forEach(j => add(j, j)); p.traits.forEach(t => add(t, t));
  if(J.has('Runner')) add('Extract Runner', 'Runner');
  if(J.has('Thief')){ add('Extract Stealer', 'Thief'); add('Pay to Flip Specialist', 'Thief'); }
  if(J.has('Holder')) add('Secure Specialist', 'Holder');
  if(J.has('Backline')) add('Backpoint Sitter', 'Backline');
  if(J.has('Frontline')){ add('Brawler', 'Frontline'); if(T.has('Tough')) add('Tank', 'Frontline'); }
  else if(T.has('Tough')) add('Durable', 'Tough');
  if(J.has('Striker')){ add('Damage Dealer', 'Striker'); if(T.has('Fragile')) add('Glass Cannon', 'Striker'); }
  else if(T.has('Hits hard')) add('Damage Dealer', 'Hits hard');
  if(J.has('Enabler')){ if(T.has('Controls') || !T.has('Supports')) add('Control', 'Enabler'); if(T.has('Supports') || !T.has('Controls')) add('Support', 'Enabler'); }
  if(T.has('Controls')) add('Control', 'Controls');
  if(T.has('Supports')) add('Support', 'Supports');
  if(T.has('Guards')){ add('Bodyguard', 'Guards'); add('Taunt', 'Guards'); }
  if(T.has('Heals')) add('Sustainer', 'Heals');
  if(T.has('Retaliates')) add('Retaliator', 'Retaliates');
  if(T.has('Zones')) add('Zone Denier', 'Zones');
  if(T.has('Grunts')) add('Grunt Parent', 'Grunts');
  return out;
}
function jtRole(v){
  const p = jtParse(v[0], v[1] === 'j'), names = jtNames(p);
  const pick = (...rs) => { for(const r of rs){ const h = names.find(n => n[0] === r); if(h) return h[1]; } return null; };
  return {text: p.legacy ? v[0] : p.jobs.join(', ') + (p.traits.length ? ' · ' + p.traits.join(', ') : ''), list: names.map(n => n[0]),
    jobs: p.jobs, traits: p.traits, src: v[1], pick, has: (...rs) => !!pick(...rs), weak: () => ''};
}
'''
SRC_NOTE = "ro.src === 'j' ? 'job and traits, Dec 2026' : "

# ----- Game Day -----
i, j, roles = roles_block(gd)
ROLES3, n_gd = jt_roles(roles)
gd = gd[:i] + 'const ROLES = ' + json.dumps(ROLES3, ensure_ascii=False, indent=0) + ';' + gd[j:]
gd = R(gd, """function ocRole(name){
  const v = ROLE_MAP.get(OC_NORM(name)); if(!v) return null;
  const list = v[0].split(',').map(x => x.trim()).filter(Boolean);
  /* has/pick count only full roles: "(weak)" and "(arguably)" entries are shown but don't drive suggestions. */
  const pick = (...rs) => list.find(x => rs.includes(x)) || null;
  return {text: v[0], list, src: v[1], pick, has: (...rs) => !!pick(...rs)};
}""", JT_JS + """function ocRole(name){
  const v = ROLE_MAP.get(OC_NORM(name)); return v ? jtRole(v) : null;
}""")
gd = R(gd, "<span class=\"src\">${ro.src === 's' ? 'SG Protocol, May 2025'", "<span class=\"src\">${" + SRC_NOTE + "ro.src === 's' ? 'SG Protocol, May 2025'")
# their squad's mix (opponent characters)
gd = R(gd, """  const groups = [['Extract runners', ['Extract Runner','Extract Stealer','Pay to Flip Specialist']], ['Secure holders', ['Secure Specialist','Backpoint Sitter']],
    ['Damage', ['Damage Dealer','Glass Cannon','Brawler']], ['Durable', ['Tank','Durable','Bodyguard','Taunt','Sustainer']], ['Control', ['Control']], ['Support', ['Support']], ['Zone and retaliation', ['Zone Denier','Retaliator']]];""",
"""  const groups = [['Runners and thieves', ['Runner','Thief']], ['Point holders', ['Holder','Backline']], ['Frontline', ['Frontline']], ['Strikers', ['Striker']],
    ['Enablers', ['Enabler']], ['Tough', ['Tough']], ['Zone and retaliation', ['Zones','Retaliates']]];""")
gd = R(gd, "  const run = bits.find(b => b[0] === 'Extract runners'); if(run && run[1].length >= 2)", "  const run = bits.find(b => b[0] === 'Runners and thieves'); if(run && run[1].length >= 2)")
gd = R(gd, "  const sup = bits.find(b => b[0] === 'Support'); if(sup) tips.push(`killing ${sup[1].join(' or ')} weakens the rest`);",
          "  const sup = bits.find(b => b[0] === 'Enablers'); if(sup) tips.push(`killing ${sup[1].join(' or ')} weakens the rest`);")
gd = R(gd, "  const dur = bits.find(b => b[0] === 'Durable'); if(dur && dur[1].length >= 2) tips.push('a durable core, so score around it rather than through it');",
          "  const dur = bits.find(b => b[0] === 'Tough'); if(dur && dur[1].length >= 2) tips.push('a tough core, so score around it rather than through it');")
# target order
gd = R(gd, "if(ro && ro.has('Support')){ s += 2; why.push('Support: the rest lean on it'); }",
          "if(ro && ro.has('Support')){ s += 2; why.push(`${ro.pick('Supports','Enabler')}: the rest lean on it`); }")
gd = R(gd, "if(ro && ro.has('Extract Runner','Extract Stealer')){ s += 3; why.push(`${ro.pick('Extract Runner','Extract Stealer')}: their extract scorer`); }",
          "if(ro && ro.has('Runner','Thief')){ s += 3; why.push(`${ro.pick('Thief','Runner')}: their extract scorer`); }")
gd = R(gd, "if(ro && ro.has('Pay to Flip Specialist')){ s += 2; why.push('Pay to Flip Specialist: flips your points cheaply'); }",
          "if(ro && ro.has('Thief')){ s += 1; why.push('Thief: steals tokens or flips your points cheaply'); }")
gd = R(gd, "if(ro && ro.has('Secure Specialist','Backpoint Sitter')){ s += 1; why.push(`${ro.pick('Secure Specialist','Backpoint Sitter')}: holds their points`); }",
          "if(ro && ro.has('Holder','Backline')){ s += 1; why.push(`${ro.pick('Holder','Backline')}: holds their points`); }")
gd = R(gd, "if(ro && ro.has('Glass Cannon','Damage Dealer')){ s += 1; why.push(`${ro.pick('Glass Cannon','Damage Dealer')}: removes a damage source`); }",
          "if(ro && ro.has('Striker','Hits hard')){ s += 1; why.push(`${ro.pick('Striker','Hits hard')}: removes a damage source`); }")
gd = R(gd, "if(ro && ro.has('Zone Denier')) why.push('Zone Denier: don’t end moves within Range 3 of it');",
          "if(ro && ro.has('Zones')) why.push('Zones: don’t end moves within Range 3 of it');")
gd = R(gd, "if(ro && ro.has('Retaliator')) why.push('Retaliator: hits back if attacked from close');",
          "if(ro && ro.has('Retaliates')) why.push('Retaliates: hits back if attacked from close');")
gd = R(gd, "if(ro && ro.has('Sustainer')) why.push('Sustainer: heals each activation, so focus it down in one round or leave it');",
          "if(ro && ro.has('Heals')) why.push('Heals: recovers each activation, so focus it down in one round or leave it');")
# your squad's roles list
gd = R(gd, """  const groups = [['Extract runners', ['Extract Runner','Extract Stealer','Pay to Flip Specialist']], ['Point holders', ['Secure Specialist','Backpoint Sitter']],
    ['Damage', ['Damage Dealer','Glass Cannon','Brawler']], ['Durable', ['Tank','Durable','Bodyguard','Taunt','Sustainer']], ['Control', ['Control']], ['Support', ['Support']], ['Zone and retaliation', ['Zone Denier','Retaliator']]];""",
"""  const groups = [['Runners and thieves', ['Runner','Thief']], ['Point holders', ['Holder','Backline']], ['Frontline', ['Frontline']], ['Strikers', ['Striker']],
    ['Enablers', ['Enabler']], ['Tough', ['Tough']], ['Hits hard', ['Hits hard']], ['Zone and retaliation', ['Zones','Retaliates']]];""")
gd = R(gd, "  if(!by('Extract runners')) warn.push('no Extract Runner: extracts will be slow to grab and easy to lose');",
          "  if(!by('Runners and thieves')) warn.push('no Runner or Thief: extracts will be slow to grab and easy to lose');")
gd = R(gd, "  if(by('Damage') < 2) warn.push(by('Damage') ? 'only one damage piece' : 'no damage pieces');",
          "  const dmgN = s.filter(k => { const ro = ocRole(A.chars[k].n); return ro && ro.has('Striker','Hits hard'); }).length;\n"
          "  if(dmgN < 2) warn.push(dmgN ? 'only one Striker or hard hitter' : 'no Striker or hard hitter');")
gd = R(gd, "<p class=\"note\">Battlefield roles from SG Protocol (May 2025), adjusted or filled in from current cards where marked; “character analysis” roles and the percentiles come from the Dec 2026 character analysis (every card's dice rules and Power, compared with characters at the same Threat). Zone Denier: punishes enemies that move near it. Retaliator: hits back when attacked. Sustainer: heals itself, so it lasts a long game but can be knocked out in one focused round; Tank is judged on toughness before healing. Durable: hard to knock out but not built to stand at the front (a Tank must also be a front-liner).</p>",
          "<p class=\"note\">Each character has a job and traits (Dec 2026 character analysis, built on SG Protocol's community roles and every card's rules). Jobs: Runner, Thief (steals tokens or flips cheaply), Holder, Backline (holds from range) for objectives; Frontline, Striker, Enabler (helps allies or hinders enemies) for the fight. Traits are compared with characters at the same Threat (for Threats 2 and 6–8, which have few characters, against a value-for-Threat curve fitted across the whole field): Tough and Fragile on toughness before healing, Hits hard on damage, Controls on pushes, throws and conditions; Heals, Supports, Guards, Retaliates and Zones come from the card.</p>")
gd = R(gd, "<summary>Your squad’s roles</summary>", "<summary>Your squad’s jobs and traits</summary>")
gd = R(gd, "  const src = ro => ro.src === 'o' ? ' (our read)'", "  const src = ro => ro.src === 'j' ? '' : ro.src === 'o' ? ' (our read)'")

# ----- Roster Roulette -----
k = gd.index('const RR_SRC = '); e = gd.index('\n', k)
rr = json.loads(gd[k + len('const RR_SRC = '):e].rstrip(';'))
ri, rj, rroles = roles_block(rr)
RR3, n_rr = jt_roles(rroles)
rr = rr[:ri] + 'const ROLES = ' + json.dumps(RR3, ensure_ascii=False, indent=0) + ';' + rr[rj:]
rr = R(rr, """function rlRole(name) {
  const v = ROLE_MAP.get(RL_NORM(name)); if (!v) return null;
  const list = v[0].split(",").map(x => x.trim()).filter(Boolean);
  return { text: v[0], list, src: v[1], has: (...rs) => list.some(x => rs.includes(x)), weak: (...rs) => { const x = list.find(x => rs.some(r => x.startsWith(r + " ("))); return x ? x.slice(x.indexOf("(") + 1, -1) : ""; } };
}
const ROLE_GROUPS = [
  ["Extract runners", ["Extract Runner", "Extract Stealer", "Pay to Flip Specialist"]],
  ["Secure holders", ["Secure Specialist", "Backpoint Sitter"]],
  ["Damage", ["Damage Dealer", "Glass Cannon", "Brawler"]],
  ["Durable", ["Tank", "Bodyguard", "Taunt"]],
  ["Control", ["Control"]],
  ["Support", ["Support"]]
];""", JT_JS + """function rlRole(name) {
  const v = ROLE_MAP.get(RL_NORM(name)); return v ? jtRole(v) : null;
}
const ROLE_GROUPS = [
  ["Runners and thieves", ["Runner", "Thief"]],
  ["Point holders", ["Holder", "Backline"]],
  ["Frontline", ["Frontline"]],
  ["Strikers", ["Striker"]],
  ["Enablers", ["Enabler"]],
  ["Tough", ["Tough"]],
  ["Hits hard", ["Hits hard"]]
];""")
rr = R(rr, """  if (!by("Extract runners").full.length) warn.push(`No Extract Runner${by("Extract runners").weak.length ? " (only " + by("Extract runners").weak.join(", ") + ")" : ""}: extracts will be slow to grab and easy to lose.`);
  if (!by("Secure holders").full.length) warn.push("No Secure Specialist or Backpoint Sitter: nobody is built to hold a point.");
  if (by("Damage").full.length < 2) warn.push(`${by("Damage").full.length ? "Only one damage piece" : "No damage pieces"}: KOs will be hard to come by.`);
  if (!by("Durable").full.length) info.push("Nothing tanky (Tank, Bodyguard or Taunt): expect to trade characters quickly.");
  if (!by("Control").full.length && !by("Support").full.length) info.push("No Control or Support: little to stop their plan or lift yours.");""",
"""  const dmg = new Set([...by("Strikers").full, ...by("Hits hard").full]);
  if (!by("Runners and thieves").full.length) warn.push("No Runner or Thief: extracts will be slow to grab and easy to lose.");
  if (!by("Point holders").full.length) warn.push("No Holder or Backline: nobody is built to hold a point.");
  if (dmg.size < 2) warn.push(`${dmg.size ? "Only one Striker or hard hitter" : "No Striker or hard hitter"}: KOs will be hard to come by.`);
  if (!by("Frontline").full.length && !by("Tough").full.length) info.push("No Frontline and nothing Tough: expect to trade characters quickly.");
  if (!by("Enablers").full.length) info.push("No Enabler: little to stop their plan or lift yours.");""")
rr = R(rr, "Roles are SG Protocol's battlefield roles (May 2025, community opinion); \"our read\" covers characters they didn't rate.",
          "Jobs and traits from the Dec 2026 character analysis, built on SG Protocol's community roles and every card's rules.")
rr = R(rr, "<summary>Battlefield roles${warn.length", "<summary>Jobs${warn.length")
rr = R(rr, '    if (ro) sub.push("Role: " + ro.text + (ro.src === "o" ? " (our read)" : ro.src === "m" ? " (adjusted)" : ""));',
          '    if (ro) sub.push((ro.src === "j" ? "Job: " : "Role: ") + ro.text + (ro.src === "o" ? " (our read)" : ro.src === "m" ? " (adjusted)" : ""));')

# ----- descriptions: every job and trait name can be hovered or tapped, plus a legend (8 Dec 2026) -----
JT_DESC = [
  ('Jobs: objectives', [
    ('Runner', 'Grabs and carries Extract tokens: quick, and keeps moving while carrying (80th percentile or above for its Threat).'),
    ('Thief', 'Steals tokens from enemies, or interacts with objectives cheaply or from range.'),
    ('Holder', 'Sits on Secure points and is hard to shift: tough, counts extra, or can’t be pushed.'),
    ('Backline', 'Holds a point at the back while attacking from Range 4 or more.')]),
  ('Jobs: the fight', [
    ('Frontline', 'Stands at the front and soaks attacks; built to be in the enemy’s face.'),
    ('Striker', 'Its main value is damage: knocking enemy characters out.'),
    ('Enabler', 'Makes the rest work: helps allies (heals, moves, extra dice) or hinders enemies (pushes, throws, conditions).')]),
  ('Traits', [
    ('Tough', 'Hard to knock out: top quarter for its Threat, judged before any healing.'),
    ('Fragile', 'Easy to knock out: bottom 15% for its Threat. Tournament lists with one did a little worse on average.'),
    ('Heals', 'Heals itself, so it lasts a long game but can be knocked out in one focused round.'),
    ('Hits hard', 'Deals a lot of damage: top quarter for its Threat.'),
    ('Controls', 'Moves or hampers enemies (pushes, throws, places, conditions): top quarter for its Threat.'),
    ('Supports', 'Helps allies with its superpowers: heals, moves, extra dice or protection.'),
    ('Guards', 'Bodyguard or Taunt: protects allies by taking or redirecting attacks.'),
    ('Retaliates', 'Hits back when it’s attacked (Ghost Rider and Gwenom also when a nearby ally is).'),
    ('Zones', 'Punishes enemies that move or end near it.'),
    ('Grunts', 'Brings a Grunt: a small extra character that activates just before it each turn. Its attack is counted in this character’s damage, attacks the enemy spends on it in this character’s toughness, and some Grunts also work objectives.')])]
JT_CSS = ('.jt{border-bottom:1px dotted currentColor;cursor:help;outline:none}.jt:focus-visible{outline:2px solid var(--accent);outline-offset:1px}'
  '#jtTip{position:fixed;z-index:2147483647;pointer-events:none;max-width:min(280px,calc(100vw - 16px));font-size:12px;font-weight:400;font-style:normal;'
  'line-height:1.35;padding:6px 8px;border-radius:6px;background:var(--ink);color:var(--bg);box-shadow:0 2px 10px rgba(0,0,0,.3);display:none;text-align:left;white-space:normal}'
  '.jtlegend{margin:8px 0}.jtlegend summary{cursor:pointer;font-weight:600}.jtlegend dl{margin:6px 0 0;display:grid;grid-template-columns:max-content 1fr;gap:3px 10px;font-size:13px}'
  '.jtlegend dt{font-weight:600}.jtlegend dd{margin:0}.jtlegend h4{grid-column:1/-1;margin:6px 0 0;font-size:12px;text-transform:uppercase;letter-spacing:.04em;opacity:.7}')
JT_UI = r"""
const JT_DESC = __DESC__;
const JT_TIP = Object.fromEntries(JT_DESC.flatMap(g => g[1]));
function jtEsc(x){ return String(x).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
/* The description shows in one floating box fixed to the window, above everything else on the page, so nothing covers or clips it.
   Hover shows it; a tap or keyboard focus shows it until focus moves on. */
(function(){
  let tip = null, cur = null;
  const box = () => { if(!tip){ tip = document.createElement('div'); tip.id = 'jtTip'; tip.setAttribute('role', 'tooltip'); document.body.appendChild(tip); } return tip; };
  const show = el => {
    const t = box(); cur = el; t.textContent = el.dataset.tip; t.style.display = 'block'; t.style.left = '0px'; t.style.top = '0px';
    const r = el.getBoundingClientRect(), w = t.offsetWidth, h = t.offsetHeight, vw = document.documentElement.clientWidth, vh = window.innerHeight;
    const left = Math.max(8, Math.min(r.left, vw - w - 8));
    const top = r.bottom + 6 + h <= vh - 4 ? r.bottom + 6 : Math.max(4, r.top - h - 6);
    t.style.left = left + 'px'; t.style.top = top + 'px';
  };
  const hide = el => { if(tip && (!el || el === cur)){ tip.style.display = 'none'; cur = null; } };
  document.addEventListener('mouseover', e => { const el = e.target.closest && e.target.closest('.jt'); if(el) show(el); });
  document.addEventListener('mouseout', e => { const el = e.target.closest && e.target.closest('.jt'); if(el && el !== document.activeElement) hide(el); });
  document.addEventListener('focusin', e => { const el = e.target.closest && e.target.closest('.jt'); if(el) show(el); });
  document.addEventListener('focusout', e => { const el = e.target.closest && e.target.closest('.jt'); if(el) hide(el); });
  window.addEventListener('scroll', () => hide(), true);
  window.addEventListener('resize', () => hide());
})();
/* One job or trait name, with its description on hover or tap (tap focuses it). */
function jtTag(n){ const t = JT_TIP[n]; return t ? `<span class="jt" tabindex="0" data-tip="${jtEsc(n + ': ' + t)}">${jtEsc(n)}</span>` : jtEsc(n); }
/* "Job[, Job] · Trait, Trait" as HTML with every name hoverable; older role text is just escaped. */
function jtHtml(ro){
  if(!ro) return '';
  if(!ro.jobs || (!ro.jobs.length && !ro.traits.length)) return jtEsc(ro.text);
  return ro.jobs.map(jtTag).join(', ') + (ro.traits.length ? ' · ' + ro.traits.map(jtTag).join(', ') : '');
}
function jtLegend(open){
  return `<details class="jtlegend"${open ? ' open' : ''}><summary>What the jobs and traits mean</summary><dl>${JT_DESC.map(g => `<h4>${jtEsc(g[0])}</h4>` + g[1].map(([n, t]) => `<dt>${jtEsc(n)}</dt><dd>${jtEsc(t)}</dd>`).join('')).join('')}</dl>
    <p class="note" style="margin:6px 0 0">A character has up to one fight job and usually one objective job (a Thief can also have a second one, such as Namor: Runner, Thief); a pure objective piece may have no fight job. Hover over or tap any job or trait to see this.</p></details>`;
}
""".replace('__DESC__', json.dumps([[g, [list(x) for x in items]] for g, items in JT_DESC], ensure_ascii=False))

def add_css(doc):
    i = doc.index('</style>'); return doc[:i] + JT_CSS + '\n' + doc[i:]

# Game Day: helpers, CSS, the three places names are shown, a legend in each section that shows them
gd = add_css(gd)
gd = R(gd, "function ocRole(name){\n  const v = ROLE_MAP.get(OC_NORM(name)); return v ? jtRole(v) : null;\n}",
          "function ocRole(name){\n  const v = ROLE_MAP.get(OC_NORM(name)); return v ? jtRole(v) : null;\n}" + JT_UI)
gd = R(gd, '<p class="note ocrole"><b>${esc(ro.text)}</b>', '<p class="note ocrole"><b>${jtHtml(ro)}</b>')
gd = R(gd, "${ro ? esc(ro.text + src(ro)) : 'no role yet'}", "${ro ? jtHtml(ro) + esc(src(ro)) : 'no role yet'}")
gd = R(gd, "<span class=\"note\">${ro ? esc(ro.text) : 'no role yet'}</span><br>${depJobText(", "<span class=\"note\">${ro ? jtHtml(ro) : 'no role yet'}</span><br>${depJobText(")
gd = R(gd, "with characters at the same Threat (for Threats 2 and 6–8, which have few characters, against a value-for-Threat curve fitted across the whole field): Tough and Fragile on toughness before healing, Hits hard on damage, Controls on pushes, throws and conditions; Heals, Supports, Guards, Retaliates and Zones come from the card.</p>",
          "with characters at the same Threat (for Threats 2 and 6–8, which have few characters, against a value-for-Threat curve fitted across the whole field): Tough and Fragile on toughness before healing, Hits hard on damage, Controls on pushes, throws and conditions; Heals, Supports, Guards, Retaliates and Zones come from the card.</p>${jtLegend(false)}")
gd = R(gd, "<details class=\"ocbox\" open><summary>Their characters, card by card</summary><div class=\"ocgrid\">",
          "<details class=\"ocbox\" open><summary>Their characters, card by card</summary>${jtLegend(false)}<div class=\"ocgrid\">")
gd = R(gd, "Roles are SG Protocol’s battlefield roles (May 2025, community opinion); “adjusted” marks ones we changed after checking current cards (Dec 2026); “our read” fills characters it didn’t rate.</p>",
          "Jobs and traits come from the Dec 2026 character analysis, built on SG Protocol’s community roles (May 2025, checked against current cards) and every card’s rules.</p>")
# stale wording found while doing this: target-order and matchup notes still named the old roles
gd = R(gd, "Ranked by what losing each character costs them (possible leader +3; Support or Extract Runner +2; Damage Dealer or Glass Cannon +1)",
          "Ranked by what losing each character costs them (possible leader +3; Runner or Thief +3, a Thief +1 more; Supports or a supporting Enabler +2; Holder, Backline, Striker or Hits hard +1; fragile or top damage for its Threat +1, very tough −1)")
gd = R(gd, "and battlefield roles (SG Protocol, May 2025: a damage role into their Support, Control, Backpoint Sitter or Glass Cannon; a durable role into a Brawler).",
          "and jobs and traits (a Striker, hard hitter or Frontline into their Enablers, Backline or fragile Strikers, unless the target is a tough Frontline; a tough Frontline or a Guard into their Frontline).")
gd = R(gd, "rwhy.push(`${a}: can soak a Brawler`);", "rwhy.push(`${a}: can soak their Frontline`);")

# Roster Roulette: same helpers and CSS; the job line becomes its own hoverable part; legend under the balance panel
rr = add_css(rr)
rr = R(rr, "function rlRole(name) {\n  const v = ROLE_MAP.get(RL_NORM(name)); return v ? jtRole(v) : null;\n}",
          "function rlRole(name) {\n  const v = ROLE_MAP.get(RL_NORM(name)); return v ? jtRole(v) : null;\n}" + JT_UI)
rr = R(rr, '    if (ro) sub.push((ro.src === "j" ? "Job: " : "Role: ") + ro.text + (ro.src === "o" ? " (our read)" : ro.src === "m" ? " (adjusted)" : ""));',
          '    const jobHtml = ro ? (ro.src === "j" ? "Job: " : "Role: ") + jtHtml(ro) + (ro.src === "o" ? " (our read)" : ro.src === "m" ? " (adjusted)" : "") : "";')
rr = R(rr, '${sub.length ? `<small>${esc(sub.join(" · "))}</small>` : ""}',
          '${sub.length || jobHtml ? `<small>${esc(sub.join(" · "))}${sub.length && jobHtml ? " · " : ""}${jobHtml}</small>` : ""}')
rr = R(rr, "Jobs and traits from the Dec 2026 character analysis, built on SG Protocol's community roles and every card's rules.",
          "Jobs and traits from the Dec 2026 character analysis, built on SG Protocol's community roles and every card's rules. Hover over or tap a job or trait in the roster for what it means.")
rr = R(rr, "A guide to gaps, not a rule: Leadership and crises matter more.</p></details>`;",
          "A guide to gaps, not a rule: Leadership and crises matter more.</p>${jtLegend(false)}</details>`;")
k = gd.index('const RR_SRC = '); e = gd.index('\n', k)   # recomputed: the Game Day edits above move it
gd = gd[:k] + 'const RR_SRC = ' + json.dumps(rr).replace('<', '\\u003c') + ';' + gd[e:]
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
print('roles stage: Game Day', n_gd, 'Roulette', n_rr, len(gd))
