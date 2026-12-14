"""Carry a model-data change into the live Game Day page: build the page twice from the build folder (A: data before,
B: data after), then apply the A->B difference to the live page L. Whole lines where L still matches A; JSON constants
patched key by key (lists of cards by their 's' slug), so later edits to the live page (names, layout) are kept."""
import json, re, sys
DEC = json.JSONDecoder()

def parse_decl(line):
    """'const X = {..}, Y = {..};' -> (['X', 'Y'], [obj, obj], [serialised text, ...]) or None"""
    if not line.startswith('const '): return None
    i = 6; names, vals, texts = [], [], []
    while True:
        m = re.compile(r'(\w+) = ').match(line, i)
        if not m: return None
        try: v, e = DEC.raw_decode(line, m.end())
        except ValueError: return None
        names.append(m.group(1)); vals.append(v); texts.append(line[m.end():e]); i = e
        if line[i:] in (';', ''): return names, vals, texts, line[i:]
        if line[i:i + 2] != ', ': return None
        i += 2

def ser_like(v, text):
    for f in (lambda x: json.dumps(x, separators=(',', ':'), ensure_ascii=False), lambda x: json.dumps(x, ensure_ascii=False),
              lambda x: json.dumps(x).replace('<', '\\u003c'), lambda x: json.dumps(x, separators=(',', ':'))):
        try:
            if f(json.loads(text)) == text: return f(v)
        except Exception: pass
    raise SystemExit('unknown serialisation: ' + text[:60])

def roundtrips(text):
    try: ser_like(json.loads(text), text); return True
    except SystemExit: return False

def variants(k):
    return {k, k.replace('\u2018', '\u2019'), k.replace('\u2019', '\u2018')}

def text_patch(a, b, text):
    c = lambda v: json.dumps(v, separators=(',', ':'), ensure_ascii=False)
    for k in set(a) | set(b):
        if a.get(k) == b.get(k): continue
        assert k in a and k in b, k
        n = 0
        for kv in variants(k):
            o = f'{c(kv)}:{c(a[k])}'; n += text.count(o); text = text.replace(o, f'{c(kv)}:{c(b[k])}')
        print('    ', k, a[k], '->', b[k], f'({n} entries)')
        if not n: print('    CONFLICT: no entry for', k)
    return text

def json_patch(a, b, l):
    if isinstance(a, dict) and isinstance(b, dict) and isinstance(l, dict):
        out = dict(l)
        for k in set(a) | set(b):
            if a.get(k, '\0') == b.get(k, '\0'): continue
            if k not in b: out.pop(k, None)
            elif k in a and any(kv in l for kv in variants(k)):
                for kv in variants(k):
                    if kv in l: out[kv] = json_patch(a[k], b[k], l[kv])
            else: out[k] = b[k]; print('    new key', k)
        return out
    if isinstance(a, list) and a and all(isinstance(x, dict) and 's' in x for x in a + b + l):
        ai = {x['s']: x for x in a}; bi = {x['s']: x for x in b}
        assert set(ai) == set(bi)
        return [json_patch(ai[x['s']], bi[x['s']], x) if x['s'] in ai else x for x in l]
    if a != l: print('    CONFLICT: live differs from old build:', repr(a)[:70], '|', repr(l)[:70])
    return b

def patch_text(a, b, l, depth=0):
    al, bl, ll = a.split('\n'), b.split('\n'), l.split('\n')
    assert len(al) == len(bl)
    for i, (x, y) in enumerate(zip(al, bl)):
        if x == y: continue
        pa = parse_decl(x)
        if pa:
            j = next(j for j, z in enumerate(ll) if parse_decl(z) and parse_decl(z)[0] == pa[0])
            if ll[j] == x: ll[j] = y; print(' ' * depth + ','.join(pa[0]), 'replaced whole'); continue
            pb = parse_decl(y); pl = parse_decl(ll[j]); parts = []
            for n, va, vb, vl, tl in zip(pa[0], pa[1], pb[1], pl[1], pl[2]):
                if va == vb: parts.append(f'{n} = {tl}'); continue
                if isinstance(va, str):
                    print(' ' * depth + n, '(embedded page):'); new = patch_text(va, vb, vl, depth + 2)
                elif isinstance(va, dict) and not roundtrips(tl):
                    # the live object doesn't round-trip (later edits appended renamed keys): patch its text entry by entry
                    print(' ' * depth + n, 'patched as text'); parts.append(f'{n} = {text_patch(va, vb, tl)}'); continue
                else:
                    print(' ' * depth + n, 'patched by key'); new = json_patch(va, vb, vl)
                parts.append(f'{n} = {ser_like(new, tl)}')
            ll[j] = 'const ' + ', '.join(parts) + pl[3]; continue
        ctx = al[i - 3:i + 3]
        hits = [j for j in range(len(ll) - 5) if ll[j:j + 6] == ctx]
        assert len(hits) == 1, (i, x, hits)
        ll[hits[0] + 3] = y; print(' ' * depth + 'line', x.strip()[:45], '->', y.strip()[:45])
    return '\n'.join(ll)

if __name__ == '__main__':
    A, B, L = (open(f, encoding='utf-8').read() for f in sys.argv[1:4])
    open(sys.argv[4], 'w', encoding='utf-8').write(patch_text(A, B, L))
