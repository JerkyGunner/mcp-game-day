import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (old[:90], n); s = s.replace(old, new)
rep("""        a.job = b.job; b.job = o; open.splice(open.indexOf(o), 1); a.fit = score(a.k, a.job.kind); b.fit = score(b.k, b.job.kind); again = true; } }); }); });""",
"""        a.job = b.job; b.job = o; open.splice(open.indexOf(o), 1); a.fit = score(a.k, a.job.kind); b.fit = score(b.k, b.job.kind); again = true; } }); }); });
    // Change 67: the same through a third character, when the one who should move can't take the open job itself (a Runner
    // leader can't run a far token): the fallback character takes b's job, b takes c's, c takes the open one.
    if(!again) sw.filter(a => filler(a.job)).forEach(a => { if(again) return; sw.forEach(b => { if(again || b === a || filler(b.job)) return;
      sw.forEach(c => { if(again || c === a || c === b || filler(c.job)) return; left.forEach(o => { if(again) return;
        const now = jobFit(a.k, a.job) + jobFit(b.k, b.job) + jobFit(c.k, c.job), alt = jobFit(a.k, b.job) + jobFit(b.k, c.job) + jobFit(c.k, o);
        if(alt > now && jobFit(a.k, b.job) >= 0 && jobFit(b.k, c.job) >= 0 && canDo(a.k, b.job) && canDo(b.k, c.job) && canDo(c.k, o)){
          a.job = b.job; b.job = c.job; c.job = o; open.splice(open.indexOf(o), 1);
          [a, b, c].forEach(x => { x.fit = score(x.k, x.job.kind); }); again = true; } }); }); }); });""")
# Source crises: the carrier stays by the source every round.
rep("""    if(j.one) return tk[2] ? `Take ${tk[0] === 'Evidence' ? 'an' : 'a'} ${tk[0] === 'Evidence' ? 'Evidence token' : tk[0]} from a ${tk[2]}, ${L} (one per character)`""",
"""    if(j.one) return tk[2] ? `Take ${tk[0] === 'Evidence' ? 'an' : 'a'} ${tk[0] === 'Evidence' ? 'Evidence token' : tk[0]} from a ${tk[2]}, ${L} (one per character; ${tk[1]} leave the game every Cleanup, so stay near the ${tk[2]}s and take a new one each round)`""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
