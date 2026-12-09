# ---------- Game Day: character analysis (7 Dec 2026) ----------
# Roles: the 28 hand-read verdicts from the character analysis page, plus Zone Denier / Retaliator wherever a card has
# such a rule. Numbers: toughness and damage percentiles among same-Threat characters, with each card's rules and Power.
# Used in role lines, squad roles, target order, matchups (here) and deployment (deploy.js DEP_SCORE).
import json, re
norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower().replace('‘', "'").replace('’', "'"))
FOCUS = {f['slug']: f for f in json.load(open('/home/claude/chars/focus.json'))['rows']}
FIELD = [r for r in json.load(open('/home/claude/chars/field_rows.json')) if not r['is_form']]
METR = {c['slug']: c['name'] for c in json.load(open('/home/claude/chars/metrics.json'))['chars']}
KEYFIX = {'captain-america': 'Captain America (Steve Rogers)', 'captain-america-sam-wilson': 'Captain America (Sam Wilson)',
          'spider-man': 'Spider-Man (Peter Parker)', 'spider-man-miles-morales': 'Spider-Man (Miles Morales)',
          'nick-fury-and-the-howling-commandos': 'Nick Fury Sr. & The Howling Commandos'}

def roles_block(src):
    i = src.index('const ROLES = {'); j = src.index('\n};', i) + 3
    return i, j, json.loads(src[i + len('const ROLES = '):j - 1])

MISMATCH = []
def new_roles(roles):
    keyof = {norm(k): k for k in roles}
    out = dict(roles); nums = {}; changed = []
    for r in FIELD:
        key = KEYFIX.get(r['slug']) or keyof.get(norm(METR.get(r['slug'], r['name'])))
        if not key: continue
        nums[key] = [r['tough_real_pct'], r['damage_real_pct'], r['weakest_to'][0], r['tough_real'], r['damage_real'], r['damage_extra'], r['threat'],
                     int(r['zone']), int(r['retaliate']), r['tough_burst_pct'], int(r['heals']), r['conds_real'], r['inflicts'], r['mobility_pct'], r['carry_pct'], r['obj_tricks'], r['obj_extract_pct'], r['obj_secure_pct'], r['control_pct'], r['support']]
        tp, bp = r['tough_real_pct'], r['tough_burst_pct']
        sustain = r['heals'] and tp >= 65 and tp - bp >= 10
        text = roles[key][0]
        if r['slug'] in FOCUS:
            new = FOCUS[r['slug']].get('roles_suggested') or r['roles_auto']
        else:
            # everyone else: the roles judged from the numbers (Tank on burst toughness, Damage Dealer, objective roles,
            # Sustainer, Zone Denier, Retaliator), built on the same Game Day roles
            have = [x.strip() for x in text.split(',') if x.strip() and x.strip() != 'Not rated']
            base = [x.strip() for x in r['roles'].split(',') if x.strip() and x.strip() != 'Not rated']
            if sorted(have) == sorted(base):
                new = r['roles_auto'] if r['roles_auto'] != '—' else text
            else:
                MISMATCH.append((key, text, r['roles']))
                new = text
        if new != text:
            out[key] = [new, 'c']; changed.append((key, text, new))
    return out, nums, changed

i, j, roles = roles_block(gd)
ROLES2, NUMS, CHANGED = new_roles(roles)
roles_js = 'const ROLES = ' + json.dumps(ROLES2, ensure_ascii=False, indent=0) + ';'
nums_js = ('\n/* Character analysis (7 Dec 2026): [toughness pct, damage pct, weakest type, toughness, damage an activation, of it outside attacks,'
           ' Threat, zone rule, retaliation rule, burst toughness pct, heals, conditions inflicted an activation, conditions it inflicts, mobility pct (whole field), mobility while carrying a token pct, objective tricks, Extract score pct, Secure score pct, Control score pct (same Threat), Support points]. Percentiles among same-Threat characters, with every card\'s dice rules and Power. */\n'
           'const CHAR_NUMS = ' + json.dumps(NUMS, ensure_ascii=False, separators=(',', ':')) + ';\n'
           'const NUM_MAP = new Map(Object.entries(CHAR_NUMS).map(([n, v]) => [OC_NORM(n), v]));\n'
           "const ordn = n => n + (n % 100 >= 10 && n % 100 <= 20 ? 'th' : ({1: 'st', 2: 'nd', 3: 'rd'}[n % 10] || 'th'));\n"
           "function charNums(name){ const v = NUM_MAP.get(OC_NORM(name)); return v ? {tp: v[0], dp: v[1], weak: {P: 'Physical', E: 'Energy', M: 'Mystic'}[v[2]], tough: v[3], dmg: v[4], extra: v[5], t: v[6], zone: !!v[7], ret: !!v[8], bp: v[9], heals: !!v[10], cr: v[11] || 0, inf: v[12] || '', mp: v[13], cp: v[14], tricks: v[15] || '', ex: v[16], se: v[17], ct: v[18], su: v[19] || 0} : null; }\n"
           "function numLine(name){ const n = charNums(name); if(!n) return '';\n"
           "  return `<p class=\"note ocnums\">Among Threat ${n.t}s: objectives, Extract ${n.ex != null ? ordn(n.ex) : 'can’t carry tokens'}, Secure ${n.se != null ? ordn(n.se) : 'can’t contest'}${n.tricks ? ` (${n.tricks})` : ''}; control ${ordn(n.ct)}${n.su ? `, ${n.su} support points` : ''}. Fighting, with card rules and Power: toughness ${ordn(n.tp)} percentile${n.heals && n.tp - n.bp >= 5 ? ` (${ordn(n.bp)} before it heals)` : ''}, damage ${ordn(n.dp)}${n.extra >= 0.3 ? ` (${n.extra.toFixed(1)} an activation outside attacks)` : ''}; weakest to ${n.weak}${n.inf ? `; inflicts ${n.inf}` : ''}.</p>`; }\n")
gd = gd[:i] + roles_js + nums_js + gd[j:]
# Roster Roulette keeps the same roles
k = gd.index('const RR_SRC = '); e = gd.index('\n', k)
rr = json.loads(gd[k + len('const RR_SRC = '):e].rstrip(';'))
ri, rj, rroles = roles_block(rr)
RR2, _, _ = new_roles(rroles)
rr = rr[:ri] + 'const ROLES = ' + json.dumps(RR2, ensure_ascii=False, indent=0) + ';' + rr[rj:]
gd = gd[:k] + 'const RR_SRC = ' + json.dumps(rr).replace('<', '\\u003c') + ';' + gd[e:]

# role line: source label and numbers
gd = R(gd, "  return `<p class=\"note ocrole\"><b>${esc(ro.text)}</b> <span class=\"src\">${ro.src === 's' ? 'SG Protocol, May 2025' : ro.src === 'm' ? 'SG Protocol, adjusted Dec 2026' : 'our read'}</span></p>`;",
       "  return `<p class=\"note ocrole\"><b>${esc(ro.text)}</b> <span class=\"src\">${ro.src === 's' ? 'SG Protocol, May 2025' : ro.src === 'm' ? 'SG Protocol, adjusted Dec 2026' : ro.src === 'c' ? 'character analysis, Dec 2026' : 'our read'}</span></p>${numLine(name)}`;")
# role groups: zone and retaliation
gd = R(gd, "['Control', ['Control']], ['Support', ['Support']]];", "['Control', ['Control']], ['Support', ['Support']], ['Zone and retaliation', ['Zone Denier','Retaliator']]];", 2)
gd = R(gd, "['Durable', ['Tank','Bodyguard','Taunt']]", "['Durable', ['Tank','Durable','Bodyguard','Taunt','Sustainer']]", 2)
gd = R(gd, "  const dur = bits.find(b => b[0] === 'Durable'); if(dur && dur[1].length >= 2) tips.push('a durable core, so score around it rather than through it');",
       "  const dur = bits.find(b => b[0] === 'Durable'); if(dur && dur[1].length >= 2) tips.push('a durable core, so score around it rather than through it');\n"
       "  const zr = bits.find(b => b[0] === 'Zone and retaliation'); if(zr) tips.push(`${zr[1].join(', ')} punish${zr[1].length > 1 ? '' : 'es'} moving near or attacking from close: end moves outside Range 3 and attack from Range 4 where you can`);")
# squad roles list: source and footnote
gd = R(gd, "  const src = ro => ro.src === 'o' ? ' (our read)' : ro.src === 'm' ? ' (adjusted)' : '';",
       "  const src = ro => ro.src === 'o' ? ' (our read)' : ro.src === 'm' ? ' (adjusted)' : ro.src === 'c' ? ' (character analysis)' : '';")
gd = R(gd, "    return `<li><b>${esc(c.n)}</b> <span class=\"note\">${ro ? esc(ro.text + src(ro)) : 'no role yet'}</span></li>`; }).join('');",
       "    const n = charNums(c.n);\n    return `<li><b>${esc(c.n)}</b> <span class=\"note\">${ro ? esc(ro.text + src(ro)) : 'no role yet'}${n ? ` · for Threat ${n.t}: Extract ${n.ex != null ? ordn(n.ex) : '—'}, Secure ${n.se != null ? ordn(n.se) : '—'}${n.tricks ? ` (${n.tricks})` : ''} · toughness ${ordn(n.tp)}, damage ${ordn(n.dp)}` : ''}</span></li>`; }).join('');")
gd = R(gd, "Battlefield roles from SG Protocol (May 2025), adjusted or filled in from current cards where marked.",
       "Battlefield roles from SG Protocol (May 2025), adjusted or filled in from current cards where marked; “character analysis” roles and the percentiles come from the Dec 2026 character analysis (every card's dice rules and Power, compared with characters at the same Threat). Zone Denier: punishes enemies that move near it. Retaliator: hits back when attacked. Sustainer: heals itself, so it lasts a long game but can be knocked out in one focused round; Tank is judged on toughness before healing. Durable: hard to knock out but not built to stand at the front (a Tank must also be a front-liner).")
# target order: objective pieces count for more than fighting numbers (Longshanks check, 7 Dec 2026: runners, stealers and
# flippers are what players take and what wins; toughness and damage percentiles barely predicted either)
gd = R(gd, "  if(ro && ro.has('Extract Runner','Extract Stealer')){ s += 2; why.push(`${ro.pick('Extract Runner','Extract Stealer')}: their extract scorer`); }",
       "  if(ro && ro.has('Extract Runner','Extract Stealer')){ s += 3; why.push(`${ro.pick('Extract Runner','Extract Stealer')}: their extract scorer`); }\n"
       "  if(ro && ro.has('Pay to Flip Specialist')){ s += 2; why.push('Pay to Flip Specialist: flips your points cheaply'); }\n"
       "  if(ro && ro.has('Secure Specialist','Backpoint Sitter')){ s += 1; why.push(`${ro.pick('Secure Specialist','Backpoint Sitter')}: holds their points`); }")
# target order: numbers and the two new roles
gd = R(gd, "  if(i.flags.includes('bg')){ why.push('guards allies within Range 2'); }",
       "  if(i.flags.includes('bg')){ why.push('guards allies within Range 2'); }\n"
       "  const nn = charNums(r[0]);\n"
       "  if(nn){\n"
       "    const tq = nn.heals ? nn.bp : nn.tp;   // healers: judged before healing, since a focused round gives it no time to heal\n"
       "    if(tq <= 25){ s += 1; why.push(`fragile for its Threat (${ordn(tq)} percentile${nn.heals ? ' before it heals' : ''})`); }\n"
       "    else if(tq >= 80){ s -= 1; why.push(`very tough for its Threat (${ordn(tq)} percentile)`); }\n"
       "    if(nn.dp >= 80){ s += 1; why.push(`top damage for its Threat (${ordn(nn.dp)} percentile)`); }\n"
       "  }\n"
       "  if(ro && ro.has('Zone Denier')) why.push('Zone Denier: don’t end moves within Range 3 of it');\n"
       "  if(ro && ro.has('Retaliator')) why.push('Retaliator: hits back if attacked from close');\n"
       "  if(nn && nn.inf && nn.cr >= 0.9) why.push(`inflicts ${nn.inf} (${nn.cr.toFixed(1)} conditions an activation)`);\n"
       "  if(ro && ro.has('Sustainer')) why.push('Sustainer: heals each activation, so focus it down in one round or leave it');")
# matchups: retaliation note
gd = R(gd, "  if(mr && tr && tr.has('Brawler')){",
       "  if(tr && tr.has('Retaliator')) rwhy.push('it hits back: attack from beyond Range 3 if you can');\n  if(mr && tr && tr.has('Brawler')){")
gd = R(gd, ".ocrole{", ".ocnums{margin-top:2px}\n.ocrole{") if '.ocrole{' in gd else gd
open('/home/claude/combine/index.html', 'w', encoding='utf-8').write(gd)
json.dump(CHANGED, open('/home/claude/combine/roles_changed.json', 'w'), ensure_ascii=False, indent=0)
print('analysis stage: roles changed', len(CHANGED), 'mismatch', MISMATCH[:10], len(MISMATCH), 'nums', len(NUMS), len(gd))
