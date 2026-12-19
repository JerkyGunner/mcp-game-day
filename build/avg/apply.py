import json, sys, importlib
mod, NAME, PREV, LABEL, snap = sys.argv[1:6]
sys.path.insert(0,'/home/claude/avg'); T=importlib.import_module(mod).T
rows={x['slug']:x for x in json.load(open(snap))['rows']}
p='/home/claude/chars/build_data.py'; src=open(p).read()
src=src.replace('grp = {', NAME+' = {'+', '.join('%r: %r'%(s,v[0]) for s,v in T.items())+'}   # %s, 19 Dec 2026\n'%LABEL+'grp = {',1)
assert src.count('**%s}'%PREV)==1; src=src.replace('**%s}'%PREV,'**%s, **%s}'%(PREV,NAME),1)
mark="\n}\n\n# Claude's reading"; assert src.count(mark)==1
src=src.replace(mark, ''.join('\n %s: %s,'%(json.dumps(s),json.dumps(v[5],ensure_ascii=False)) for s,v in T.items())+mark,1)
i=src.index('FOCUS = {'); j=src.index('\n}\n', i)
src=src[:j]+'\n # %s (19 Dec 2026): first item = community roles as they stood'%LABEL+''.join('\n %s: (%s, %s, %s, %s, %s),'%(json.dumps(s),json.dumps(rows[s]['roles']),*[json.dumps(x,ensure_ascii=False) for x in v[1:5]]) for s,v in T.items())+src[j:]
open(p,'w').write(src)
p='/home/claude/chars/field_build.py'; fb=open(p).read()
old='''_re.search(r"^%s = \\{(.*?)\\}", src, _re.M).group(1)))'''%PREV
assert fb.count(old)==1
fb=fb.replace(old, old+''' | set(_re.findall(r"'([a-z0-9-]+)': ", _re.search(r"^%s = \\{(.*?)\\}", src, _re.M).group(1)))'''%NAME)
open(p,'w').write(fb)
