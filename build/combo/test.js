const {chromium}=require('/opt/node22/lib/node_modules/playwright');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});
for(const f of ['live','new']){const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.goto('file:///home/user/gd/'+f+'.html');await p.waitForTimeout(1500);
const r=await p.evaluate(()=>{const res={n:0,err:[],bad:0,merged:0,mergedPlans:0,pairs:0,notes:{},sample:[]};
 for(const aff of Object.keys(DATA)){ if(aff==='locked') continue; A=DATA[aff]; st.aff=aff;
  const S=A.deck.filter(k=>CRISES[k].type==='S'), E=Object.keys(CRISES).filter(k=>CRISES[k].type==='E');
  for(const s of S) for(const e of E){ if(!CMAP[s]||!CMAP[e]) continue; for(const prio of [true,false]){ st.prio=prio;
   try{ const ids=[s,e], threat=CRISES[s].t; const sig=leaderSignals(threat,ids); const leader=sig.rec; const squad=recSquad(threat,leader,s,e).squad;
    const d={ids,squad,leader,mine:s,theirs:e}; const P=deployPlan(d); res.n++;
    const ks=P.plan.map(p=>p.k).sort().join(); if(ks!==[...squad].sort().join()) res.bad++;
    if(P.merged!==undefined){ res.merged+=P.merged; if(P.merged) res.mergedPlans++; if(P.pairs.length) res.pairs++; }
    const h=deployHtml(d); if(P.merged && res.sample.length<4) res.sample.push(h.match(/Two objectives at once:.*?<\/p>/)?.[0], P.plan.filter(p=>p.job.grab).map(p=>A.chars[p.k].n+': '+depJobText(p.job,'x')).join(' | '));
   }catch(x){ if(res.err.length<5) res.err.push(aff+' '+s+' '+e+' '+x.stack.slice(0,300)); }
  }}}
 return res;});
console.log(f, JSON.stringify({...r,sample:undefined}), errs.slice(0,3)); if(f==='new') console.log(r.sample.join('\n\n'));
await p.close();}
await b.close();})();
