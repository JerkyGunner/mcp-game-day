const {chromium}=require('/opt/node22/lib/node_modules/playwright');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});
for(const f of ['new9','new10']){const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.goto('file:///home/user/gd/'+f+'.html');await p.waitForTimeout(1500);
const r=await p.evaluate(()=>{const res={n:0,en:0,iso:0,err:0,bad:0};
 const jx=j=>j.targets&&j.targets.length?j.targets.reduce((t,o)=>t+o.X,0)/j.targets.length:LANE_X[j.lane];
 for(const aff of Object.keys(DATA)){ if(aff==='locked')continue; A=DATA[aff];
  const S=A.deck.filter(k=>CRISES[k].type==='S'),E=Object.keys(CRISES).filter(k=>CRISES[k].type==='E');
  for(const s of S)for(const e of E){ if(!CMAP[s]||!CMAP[e])continue; for(const prio of [true,false]){ st.prio=prio;
   try{const ids=[s,e],threat=CRISES[s].t,leader=leaderSignals(threat,ids).rec,squad=recSquad(threat,leader,s,e).squad;const P=deployPlan({ids,squad,leader});res.n++;
    if(P.plan.map(x=>x.k).sort().join()!==[...squad].sort().join())res.bad++; deployHtml({ids,squad,leader});
    P.plan.forEach(x=>{const ro=ocRole(A.chars[x.k].n);if(ro&&ro.jobs&&ro.jobs.includes('Enabler')&&x.job.kind!=='guard'){res.en++;const g=Math.min(99,...P.plan.filter(q=>q!==x).map(q=>Math.abs(jx(q.job)-jx(x.job))));if(g>4)res.iso++;}});
   }catch(x){res.err++;}}}}
 return res;});
console.log(f,JSON.stringify(r),errs.slice(0,2));await p.close();}
await b.close();})();
