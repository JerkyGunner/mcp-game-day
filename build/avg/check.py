import json,sys
n=sys.argv[1]
a={x['slug']:x for x in json.load(open('/tmp/before/characters%s.json'%n))['rows']}
b={x['slug']:x for x in json.load(open('/home/claude/chars/characters.json'))['rows']}
ch={}
for s in b:
  for k in set(a[s])|set(b[s]):
    if a[s].get(k)!=b[s].get(k): ch.setdefault(k,[]).append(s)
print({k:len(v) for k,v in ch.items()})
fa={x['slug']:x for x in json.load(open('/tmp/before/focus%s.json'%n))['rows']}
fb={x['slug']:x for x in json.load(open('/home/claude/chars/focus.json'))['rows']}
print(len(fb), [s for s in fa if fa[s]!=fb[s]], [s for s in fb if '§' in json.dumps(fb[s],ensure_ascii=False)])
