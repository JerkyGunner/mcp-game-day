import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
rep("</style>", """.dnote{margin:6px 0;font-size:13px;color:var(--muted)}.dnote>summary{cursor:pointer;list-style:revert}.dnote>summary b{color:var(--ink)}.dnote[open]>summary{margin-bottom:4px}.dnote p{margin:4px 0 0}
</style>""", 1)
# Collapsible notes that stay open or closed across re-renders (change 69).
rep("function comboHtml(d, P){", """const DN_OPEN = new Set();
document.addEventListener('toggle', e => { const t = e.target; if(t && t.matches && t.matches('details.dnote')){ (t.open ? DN_OPEN.add(t.dataset.dn) : DN_OPEN.delete(t.dataset.dn)); } }, true);
function dnote(key, summary, body){ return `<details class="dnote" data-dn="${key}"${DN_OPEN.has(key) ? ' open' : ''}><summary>${summary}</summary>${body}</details>`; }
function comboHtml(d, P){""")
# Clearer, consistent combo text.
rep("""    if(ce && ce.src) out.push(`${esc(EXT_TOK[ek][1])} leave the game every Cleanup, so the grab has to be repeated every round: 1 Power and both moves each time.`);""",
"""    if(ce && ce.src) out.push(`${esc(EXT_TOK[ek][1])} leave the game every Cleanup, so the grab is repeated every round: 1 Power each time, plus both moves unless the point is right beside the ${esc(EXT_TOK[ek][2] || 'source')}.`);""")
rep("""    if(P.merged) out.push(`This plan gives ${P.merged === 1 ? 'one point-holder a token too' : P.merged + ' point-holders a token too'}, because there are more points and tokens than characters free to cover them; the character freed goes to the next job.`);""",
"""    const mt = P.plan.filter(p => p.job.grab && p.job.pair && p.job.pair.tight).length, ms = P.merged - mt;
    if(mt) out.push(`${mt === 1 ? 'One point here sits' : mt + ' points here sit'} right beside a ${esc(EXT_TOK[ek][2] || 'source')}, so ${mt === 1 ? 'its holder contests' : 'their holders contest'} both from one spot and ${mt === 1 ? 'takes' : 'take'} a new ${esc(tn)} each round (1 Power, no move).`);
    if(ms) out.push(`This plan gives ${ms === 1 ? 'one point-holder a token too' : ms + ' point-holders a token too'}, because there are more points and tokens than characters free to cover them; the character freed goes to the next job.`);""")
rep("""    else if(ps.some(p => !p.block)) out.push(""", """    if(!P.merged && ps.some(p => !p.block)) out.push(""")
rep("""  return `<p class="note"><b>Two objectives at once:</b> ${out.join(' ')} Distances use community-measured tool lengths and straight lines; terrain can stretch them.</p>`;""",
"""  const sum = !ps.length ? 'no token in reach of a point' : P.merged ? `${P.merged} point-holder${P.merged === 1 ? '' : 's'} also take${P.merged === 1 ? 's' : ''} a token here` : `${ps.filter(p => !p.block).length ? 'possible here, not used by this plan' : 'not worth it here'}`;
  return dnote('combo', `<b>Two objectives at once:</b> ${sum}`, `<p>${out.join(' ')} Distances use community-measured tool lengths and straight lines; terrain can stretch them.</p>`);""")
# Jailbreak text consistent with Cell pairs.
rep("""  jb: {edge: true, src: true, t: 'A Prisoner is dropped if its holder ends an activation within Range 5 of any battlefield edge and away from a Cell, so only a point near the centre of the table can be held with one.'},""",
"""  jb: {edge: true, src: true, t: 'A Prisoner is dropped if its holder ends an activation within Range 5 of any battlefield edge and more than Range 1 from a Cell, so a holder carries one only at a Cell or on a point near the centre of the table.'},""")
# The jobs explanation folds too.
i = s.index('    <p class="note">Jobs decide who does what:')
j = s.index('</p>', i) + 4
para = s[i:j]
body = para.replace('    <p class="note">', '<p>')
s = s[:i] + "    ${dnote('jobs', '<b>How jobs are assigned</b>', `" + body.replace('`', '\\`') + "`)}" + s[j:]
open(out, 'w', encoding='utf-8').write(s); print('ok')
