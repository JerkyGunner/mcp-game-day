import sys, importlib
live, mod, out, old, new = sys.argv[1:6]
sys.path.insert(0,'/home/claude'); from patch_gd import parse_decl, ser_like
sys.path.insert(0,'/home/claude/avg'); T=importlib.import_module(mod).T
L=open(live).read().split('\n'); B=open('/home/claude/combine/index.html').read().split('\n')
def find(lines):
  for i,l in enumerate(lines):
    if l.startswith('const ') and 'CH_CARDS = ' in l[:200]:
      p=parse_decl(l)
      if p: return i,p
li,lp=find(L); bi,bp=find(B)
k=lp[0].index('CH_CARDS'); kb=bp[0].index('CH_CARDS')
lc=lp[1][k]; bc={c['s']:c for c in bp[1][kb]}
print('live hand before', sum(1 for c in lc if c.get('hand')))
n=0
for c in lc:
  if c['s'] in T:
    for f in ('hand','st','wk','pr','vd'):
      if f in bc[c['s']]: c[f]=bc[c['s']][f]
      elif f in c: del c[f]
    n+=1
print('patched',n)
texts=list(lp[2]); texts[k]=ser_like(lc,lp[2][k])
L[li]='const '+', '.join('%s = %s'%(a,b) for a,b in zip(lp[0],texts))+lp[3]
s='\n'.join(L); print('note', s.count(old)); assert s.count(old)==1
open(out,'w').write(s.replace(old,new))
