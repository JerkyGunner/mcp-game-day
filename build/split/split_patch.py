# Enabler split (16 Dec 2026, change 55): Enabler = helps allies, Controller = hinders enemies.
# Applies the code and text changes to a Game Day page (plain copy and the escaped Roster Roulette copy in RR_SRC).
# Usage: split_patch.py in.html out.html
import sys, json
s = open(sys.argv[1], encoding='utf-8').read()
R = [
 # job parser: old role names
 ("if(J.has('Enabler')){ if(T.has('Controls') || !T.has('Supports')) add('Control', 'Enabler'); if(T.has('Supports') || !T.has('Controls')) add('Support', 'Enabler'); }",
  "if(J.has('Enabler')) add('Support', 'Enabler');\n  if(J.has('Controller')) add('Control', 'Controller');", 2),
 ("Frontline, Striker, Enabler (fight). Traits:", "Frontline, Striker, Enabler, Controller (fight). Traits:", 2),
 # descriptions
 ('["Enabler", "Makes the rest work: helps allies (heals, moves, extra dice) or hinders enemies (pushes, throws, conditions)."]',
  '["Enabler", "Makes allies work: heals, moves, extra dice, Power or protection."], ["Controller", "Hinders enemies: pushes, throws, conditions, Power drain."]', 2),
 # squad groups (opponent, your squad, Roulette)
 ("['Enablers', ['Enabler']], ['Tough', ['Tough']]", "['Enablers', ['Enabler']], ['Controllers', ['Controller']], ['Tough', ['Tough']]", 2),
 ('  ["Enablers", ["Enabler"]],\n', '  ["Enablers", ["Enabler"]],\n  ["Controllers", ["Controller"]],\n', 1),
 ("const sup = bits.find(b => b[0] === 'Enablers'); if(sup) tips.push(`killing ${sup[1].join(' or ')} weakens the rest`);",
  "const sup = bits.find(b => b[0] === 'Enablers'); if(sup) tips.push(`killing ${sup[1].join(' or ')} weakens the rest`);\n  const ctl = bits.find(b => b[0] === 'Controllers'); if(ctl) tips.push(`${ctl[1].join(' and ')} will push you off points or hamper you, so spread out or leave a spare holder`);", 1),
 ('if (!by("Enablers").full.length) info.push("No Enabler: little to stop their plan or lift yours.");',
  'if (!by("Enablers").full.length && !by("Controllers").full.length) info.push("No Enabler or Controller: little to stop their plan or lift yours.");', 1),
 # notes
 ("Frontline, Striker, Enabler (helps allies or hinders enemies) for the fight.", "Frontline, Striker, Enabler (helps allies), Controller (hinders enemies) for the fight.", 1),
 ("into their Enablers, Backline or fragile Strikers", "into their Enablers, Controllers, Backline or fragile Strikers", 1),
 # deployment
 ("(Striker, Frontline) = fight; Enabler only = support.", "(Striker, Frontline) = fight; Enabler or Controller only = support.", 1),
 ("if(!obj.length) return J.has('Enabler') ? 'support' : 'both';", "if(!obj.length) return (J.has('Enabler') || J.has('Controller')) ? 'support' : 'both';", 1),
 ("else if(has('Enabler') && !has('Striker', 'Frontline')) lane = 1;", "else if(has('Enabler', 'Controller') && !has('Striker', 'Frontline')) lane = 1;", 1),
 # card colours
 ("Enabler:'#0891b2'}", "Enabler:'#0891b2', Controller:'#c026d3'}", 1),
 # Leadership fits: old Enabler covered both kinds, so both stay suited
 ('"power",["Enabler"]]', '"power",["Enabler","Controller"]]', 2),
 ('["Hits hard","Enabler"]]', '["Hits hard","Enabler","Controller"]]', 4),
 ('["Enabler","Supports"]]', '["Enabler","Controller","Supports"]]', 4),
]
def esc(x): return json.dumps(x)[1:-1]
k = s.index('const RR_SRC = '); e = s.index('\n', k)
head, rrline, tail = s[:k], s[k:e], s[e:]
for a, b, want in R:
    n = head.count(a) + tail.count(a); head = head.replace(a, b); tail = tail.replace(a, b)
    m = rrline.count(esc(a)); rrline = rrline.replace(esc(a), esc(b))
    print(f'{n}+{m}  {a[:70]}')
    if want is not None: assert n + m == want, (a, n, m)
    else: assert n + m >= 1, a
s = head + rrline + tail
open(sys.argv[2], 'w', encoding='utf-8').write(s)
