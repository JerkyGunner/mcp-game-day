"""Change 154: Hulkling, Speed and Wiccan (box MCP25, out 29 Jan 2027) added; Lady Sif's Master Swordswoman is now For Glory! For Asgard!
Runs on change 153. usage: patch_new.py in.html <built page with the new characters> <field_rows.json> out.html
The built page is build/combine/index.html after build.py (CH_CARDS and AP_DATA come from it)."""
import json, re, sys
s = open(sys.argv[1], encoding='utf-8').read(); B = open(sys.argv[2], encoding='utf-8').read()
FR = {r['slug']: r for r in json.load(open(sys.argv[3]))}
NEW = {'hulkling': 'Hulkling', 'speed': 'Speed', 'wiccan': 'Wiccan'}
DEC = json.JSONDecoder()
def one(t, a, b): assert t.count(a) == 1, (t.count(a), a[:90]); return t.replace(a, b)
def const(t, name):
    m = re.search(r'\b%s = ' % name, t); v, e = DEC.raw_decode(t, m.end()); return v, m.end(), e
def ser(v, text):
    for f in (lambda x: json.dumps(x, separators=(',', ':'), ensure_ascii=False), lambda x: json.dumps(x, ensure_ascii=False), lambda x: json.dumps(x, ensure_ascii=False, indent=0)):
        if f(json.loads(text)) == text: return f(v)
    raise SystemExit('serialisation: ' + text[:80])
def put(t, name, fn):
    v, a, b = const(t, name); return t[:a] + ser(fn(v), t[a:b]) + t[b:]
low = lambda x: x.lower().removeprefix('the ')
def insert(d, new):   # keep a dictionary in name order
    out, todo = {}, sorted(new, key=low)
    for k, v in d.items():
        while todo and low(todo[0]) < low(k): q = todo.pop(0); out[q] = new[q]
        out[k] = v
    for k in todo: out[k] = new[k]
    return out
def roles(t):   # one entry a line; put each before the next name
    i = t.index('const ROLES = {'); j = t.index('\n};', i); b = t[i:j]
    for n, nx in (('Hulkling', 'Iceman'), ('Speed', 'Spider-Ham'), ('Wiccan', 'Winter Soldier')):
        b = one(b, '\n"%s": [' % nx, '\n"%s": [\n%s,\n"j"\n],\n"%s": [' % (n, json.dumps(ROLES[n][0], ensure_ascii=False), nx))
    return t[:i] + b + t[j:]
# ---- numbers and jobs
def nums(r): return [r['tough_real_pct'], r['damage_real_pct'], r['weakest_to'][0], r['tough_real'], r['damage_real'], r['damage_extra'], r['threat'], int(r['zone']), int(r['retaliate']),
    r['tough_burst_pct'], int(r['heals']), r['conds_real'], r['inflicts'], r['mobility_pct'], r['carry_pct'], r['obj_tricks'], r['obj_extract_pct'], r['obj_secure_pct'], r['control_pct'], r['support']]
job = lambda r: r['job'] + (' · ' + r['traits'] if r['traits'] else '')
ROLES = {n: [job(FR[k]), 'j'] for k, n in NEW.items()}
s = put(s, 'CHAR_NUMS', lambda d: insert(d, {n: nums(FR[k]) for k, n in NEW.items()}))
s = roles(s)
bc = {c['s']: c for c in const(B, 'CH_CARDS')[0]}
def cards(L):
    for k in NEW:
        i = next((i for i, c in enumerate(L) if low(c['n']) > low(NEW[k])), len(L)); L.insert(i, bc[k])
    c = next(c for c in L if c['s'] == 'lady-sif')
    for f in ('st', 'pr'): assert 'Master Swordswoman' in c[f]; c[f] = c[f].replace('Master Swordswoman', 'For Glory! For Asgard!')
    for p in c['card']['p']:
        if p['n'] == 'Master Swordswoman': p['n'] = 'For Glory! For Asgard!'
    return L
s = put(s, 'CH_CARDS', cards)
# ---- opponents and matchups
OPP = [["Hulkling", 4, 3, "M", "3/3/3", "7", "P3/5", "dr,fl", "", "", 2, 1], ["Speed", 3, 2, "L", "3/3/3", "6", "P3/4", "dd", "", "", 1, 0],
       ["Wiccan", 4, 2, "M", "4/4/3", "7", "M4/5", "fl", "", "Hex,Incinerate,Shock,Slow", 1, 1]]
def opp(L):
    for r in OPP: L.insert(next((i for i, x in enumerate(L) if low(x[0]) > low(r[0])), len(L)), r)
    return L
s = put(s, 'OPP_CHARS', opp)
s = put(s, 'FX', lambda d: insert(d, {'Hulkling': {"a": "P3/5*0m|M3/5*4mD"}, 'Speed': {"a": "P3/4*0a|P2/7*6ma", "s": [7.25, 2]}, 'Wiccan': {"a": "M4/5*0|M3/7*3", "s": [3, 2]}}))
s = put(s, 'FXR', lambda d: insert(d, {'Speed': {"d": "$2db2"}, 'Wiccan': {"a": "7*3:nxd"}}))
s = one(s, ' hulk:p9P0,t9P4 ', ' hulk:p9P0,t9P4 hulkling:l9P0,t9M4 '); s = one(s, ' spider-ham:', ' speed:p9P6 spider-ham:') if ' spider-ham:' in s.split('const MOVE_TXT')[1].split('\n')[0] else s.replace(' ulik:p4P0 ', ' speed:p9P6 ulik:p4P0 ', 1)
s = one(s, ' winter-soldier:p3P4 ', ' wiccan:l9M0 winter-soldier:p3P4 ')
s = one(s, "hulkbuster: 'pay', magneto: 'pay',", "hulkbuster: 'pay', magneto: 'pay', speed: 'pay',")
s = one(s, "    'Hulkbuster','Iron Man','Iron Monger',", "    'Hulkbuster','Hulkling','Iron Man','Iron Monger',")
s = one(s, 'Object.fromEntries("agent-venom:3/3 ', 'Object.fromEntries("agent-venom:3/3 hulkling:3/3 ')
s = one(s, "shadowcat: 'd2', 'doctor-strange'", "shadowcat: 'd2', speed: 'd2', 'doctor-strange'")
s = one(s, 'const BASE_MM = {"50":"', 'const BASE_MM = {"50":"hulkling ')
# ---- team tactics
def tac(L):
    for t in ({"n": "Nega Wedding Rings", "mc": ["Hulkling", "Wiccan"]}, {"n": "Overdrive", "mc": ["Speed"]}, {"n": "Primordial Destiny", "mc": ["Wiccan"]}, {"n": "Secret Origins", "a": "Young Avengers"}):
        L.insert(next(i for i, x in enumerate(L) if x.get('gem') or x['n'].lower() > t['n'].lower()), t)
    return L
s = put(s, 'TAC_REQ', tac)
# ---- not out yet: random opponents leave them out until release day
i = s.index('RO_OFF = new Set('); j = s.index(';', i) + 1
s = s[:j] + " if(Date.now() < Date.UTC(2027, 0, 29)) ['hulkling', 'speed', 'wiccan'].forEach(n => RO_OFF.add(n));   /* released 29 Jan 2027 */" + s[j:]
# ---- Jarvis codes. Jarvis gives Nega Wedding Rings and Overdrive the codes of Face Me and Power of the Cosmos, so those two are left out.
def codes(t):
    t = one(t, '\n002502 Face Me|Power of the Cosmos\n', '\n002502 Face Me|Power of the Cosmos|Primordial Destiny|Secret Origins\n')
    return one(t, "\n302402 Dark Corruption|Eye for an Eye|Unfinished Business`", "\n302402 Dark Corruption|Eye for an Eye|Unfinished Business\n302501 Hulkling|Speed|Wiccan`")
# ---- leader note, in both copies
YA = ('Young Avengers is a new affiliation and these cards aren\'t on Jarvis Protocol yet.', 'Neither leader\'s card has been shown yet. Hulkling, Speed and Wiccan are in the tool, out 29 January 2027.')
# ---- card view, our own words
v, a, b = const(s, 'CV'); vt = s[a:b]; T, ta, tb = const(s, 'CV_T'); n0 = len(T)
def t(x):
    if x in T: return T.index(x)
    T.append(x); return len(T) - 1
def face(st, atk, sp): return ["", [*st, [[n, ty, r, d, c, [t(x) for x in tx]] for n, ty, r, d, c, tx in atk], [[k, n, c, t(x) if x else -1] for k, n, c, x in sp]], 1]
CARDS = {
 'hulkling': ["Hulkling", "hulkling", [face(["3", "3", "3", "7", "4", "3", "M"], [
    ("Shape-Shifting Strike", "p", "Range 3", "5", 0, ["Gains Power equal to the damage.", "Wild: can Place the target within Range 1 of where it stands, afterwards."]),
    ("Excelsior, the Star-Sword", "m", "Range 3", "5", 4, ["+1 die for each point of the target’s Mystic Defence.", "Wild: the target loses 1 Power for each wild.", "Wild + block: can throw the target Medium before damage, whatever its Size."])],
   [("a", "Kree Strength", "3", "Throws terrain of Size 3 or less, within Range 3, Medium. Once a turn."), ("a", "Let Me Get That For You", "2", "Interacts with an objective token within Range 2, with no Power to pay for the interaction. Once a turn."),
    ("i", "Skrull Heritage", "", "On its activation, enemies can’t use reactive superpowers or reactive team tactics."), ("i", "Kree-Skrull Hybrid Physiology", "", "Takes 1 less damage from enemy effects (never below 1)."), ("i", "Flight", "", "")])]],
 'speed': ["Speed", "speed", [face(["3", "3", "3", "6", "3", "2", "L"], [
    ("Blurring Strike", "p", "Beam 3", "4", 0, ["Gains 1 Power after each attack of the Beam.", "Afterwards, Places within Range 2 of the last target."]),
    ("Super Cyclone", "p", "Area 2", "6", 6, ["Every attack gets +1 die for each enemy within Range 2 who isn’t Dazed.", "Each target is then pushed Short towards Speed."])],
   [("a", "Speedster", "2", "Drops its objective tokens and Advances Long. Once a turn."), ("r", "Fast Hands", "1", "When an ally within Range 2 would drop objective tokens, takes one of them instead, up to the crisis’s limit."),
    ("r", "Molecular Acceleration", "2", "+2 dice on defence or a dodge. Against an attack, that attack’s rules also can’t push or throw Speed."), ("i", "Wall Crawler", "", "")])]],
 'wiccan': ["Wiccan", "wiccan", [face(["4", "4", "3", "7", "4", "2", "M"], [
    ("Chaos Cantrip", "m", "Range 4", "5", 0, ["Gains Power equal to the damage."]),
    ("Reality Manipulation", "m", "Range 3", "7", 3, ["The defender’s criticals don’t count and add no dice.", "Rolls 1 more attack die for each critical the defender rolled."])],
   [("a", "Teleportation", "2", "Places within Range 2 of where it stands. Once a turn."), ("r", "Bestow Power", "2", "When another ally within Range 3 attacks, that ally has Chaos Magic for the attack. Once a turn."),
    ("i", "Chaos Magic", "", "After each attack, rolls a die. Critical or wild: the target gains Hex, Incinerate, Shock or Slow. Block or failure: Wiccan or an ally within Range 3 heals 1 or loses a condition. Hit: takes 1 Power from the target. Blank: Places the target within Range 1 of where it stands."), ("i", "Flight", "", "")])]]}
for x in v['lady-sif'][2][0][1:]:
    for p in x[8]:
        if p[1] == 'Master Swordswoman': p[1] = 'For Glory! For Asgard!'
v = insert(v, CARDS); nt = ser(v, vt); tt = ser(T, s[ta:tb]); print('new card texts', len(T) - n0)
for (p, q, x) in sorted([(a, b, nt), (ta, tb, tt)], reverse=True): s = s[:p] + x + s[q:]
# ---- heads
s = one(s, "const CH_ICON_BY = new Map(", """/* Change 154: the Young Avengers box, from the art on their cards. */
Object.assign(CH_ICON, {
  'Hulkling': ['#5a3f86', hM(hF('#4a7a2a', 'M30 104C10 92 -4 62 2 18 12 34 20 30 26 42 30 60 34 80 40 92z') + hL('#2f5a18', 2, 'M4 24C8 54 18 80 32 96M22 40C24 60 30 78 36 90')) + hP(['#86bf4a', '#558a2a'], '#22222c', 'none', '#e0b04a', {eye: '#2f5a1c', lip: '#4a6a1c', brow: '#8a6420'}) + hM(hF('#7a4fb0', 'M8 98C14 88 26 87 36 83L50 104H40z')) + hF('#e8bc52', 'M25 48C20 38 20 26 26 20L20 14 32 13 34 4 43 10 52 1 57 9 68 5 68 14 79 15 74 23C80 30 80 40 75 48L70 36 63 30 58 37 51 29 44 37 38 30 31 36z') + hM(hL('#fbe39a', 2, 'M45 12L42 24M34 16L36 27')) + hM(hL('#c9ced8', 2.4, 'M22 58C18 62 19 66 23 66'))],
  'Speed': ['#3a7a5a', hP(HW, '#2f8a56', 'none', '#e8edf2', {brow: '#9aa6b2', mood: 'grin'}) + hM(hF('#f0f3f6', 'M2 104C5 92 14 87 26 85L38 104z')) + hF('#f0f3f6', 'M42 88H58L54 104H46z') + hF('#e8edf2', 'M25 47C18 40 14 32 16 22L24 25 20 10 33 15 36 1 46 10 56 -2 61 10 74 4 73 17 86 14 79 27C82 34 80 42 75 47L70 34 61 28 55 33 47 26 40 33 33 30z') + hM(hL('#a4b2be', 2, 'M45 11L43 23M32 15L36 26M22 26L30 32')) + hF('#c9d3da', 'M23 45C34 42 44 44 50 48 56 44 66 42 77 45L76 58C70 65 57 64 50 56 43 64 30 65 24 58z') + hM(hF('#f08a24', 'M27.5 48C36 46 44 48 47.500 52 45 59 34 62 28 56z') + hL('#ffd08a', 2, 'M31 50.5C35 49.500 39 50 42 51.5'))],
  'Wiccan': ['#3f6a94', hM(hF('#b8362a', 'M46 104H-6C-4 82 10 66 34 70L48 90z') + hL('#7a1c16', 2.2, 'M4 96C10 80 22 74 36 80M22 104C26 94 34 90 44 92')) + hP(HW, '#22283a', 'none', '#1b1b22', {eye: '#2c5a86'}) + hF('#c43c2e', 'M26 80C34 86 42 84 50 89 58 84 66 86 74 80L78 92 62 98 50 104 38 98 22 92z') + hL('#7a1c16', 2, 'M28 86C36 92 44 90 50 95 56 90 64 92 72 86') + hF('#1b1b22', 'M25 42C18 34 18 24 24 18L18 10 31 11 32 1 43 8 51 -1 57 8 69 2 69 12 82 11 76 20C82 28 80 36 75 42L69 33 60 29 54 34 46 28 39 34 32 31z') + hM(hL('#5a6278', 2, 'M45 11L43 23M32 14L36 25')) + hF('#b9c2cc', 'M25.500 34C40 29 60 29 74.500 34L75 42C60 37 40 37 25 42z') + hL('#7a8694', 1.4, 'M26 41.500C40 37 60 37 74 41.500') + hL('#eef3f7', 1.6, 'M31 34.500C40 32 50 31.500 58 32')]
});
const CH_ICON_BY = new Map(""")
# ---- the page's own code copy and Roulette
s = codes(s)
i = s.index('const RR_SRC = ') + 15; j = s.index('\n', i); body = s[i:j].rstrip(); tail = ';' if body.endswith(';') else ''
if tail: body = body[:-1]
r = json.loads(body)
rser = next(f for f in [lambda t, a=a, e=e: json.dumps(t, ensure_ascii=a).replace(*e) for a in (False, True) for e in (('<', '\\u003c'), ('</', '<\\/'), ('', ''))] if f(r) == body)
def raw(t, line, before): return one(t, '\n' + before, '\n' + line + '\n' + before)
r = raw(r, 'Hulkling|Theodore Altman|4|U2027-01-29|', 'Iceman|'); r = raw(r, 'Speed|Thomas Shepherd|3|U2027-01-29|', 'Spider-Ham|'); r = raw(r, 'Wiccan|William Kaplan|4|U2027-01-29|', 'Winter Soldier|')
r = one(r, 'unreleased: flag === "U",', 'unreleased: flag === "U" || flag[0] === "U" && new Date() < new Date(flag.slice(1) + "T00:00:00"),')
r = one(r, 'Threat | U = unreleased |', 'Threat | U = unreleased (U2027-01-29: until that day) |')
r = roles(r); ap = const(json.loads(B[B.index('const RR_SRC = ') + 15:B.index('\n', B.index('const RR_SRC = '))].rstrip().rstrip(';')), 'AP_DATA')[0]
r = one(r, 'const AP_DATA = {', 'const AP_DATA = {' + ''.join('%s:%s,' % (json.dumps(n), json.dumps(ap[n], separators=(',', ':'))) for n in NEW.values()))
r = one(codes(r), *YA); s = s[:i] + rser(r) + tail + s[j:]
k = s.index('const LEADER_NOTES = '); e = s.index('\n', k); s = s[:k] + one(s[k:e], *YA) + s[e:]
assert 'Master Swordswoman' not in s
open(sys.argv[4], 'w', encoding='utf-8').write(s)
