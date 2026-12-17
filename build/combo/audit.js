const {chromium}=require('/opt/node22/lib/node_modules/playwright');
const file=process.argv[2];
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const p=await b.newPage();
await p.goto('file://'+file);await p.waitForTimeout(1500);
const r=await p.evaluate(()=>{
 const FIT=(J,job)=>{const h=(...x)=>x.some(y=>J.has(y));const k=job.kind;
  if(k==='run') return h('Runner','Thief')?2:0;
  if(k==='hold'||k==='contest'){ let v=k==='hold'?(h('Holder','Backline')?2:h('Frontline')?1:0):(h('Holder','Frontline')?2:h('Backline','Striker')?1:0); if(job.grab&&h('Runner','Thief')) v=Math.max(v,2); return v;}
  if(k==='pressure') return h('Backline')?-1:h('Striker')?2:h('Holder','Frontline')?1:0;
  if(k==='support') return h('Enabler','Controller')?2:h('Backline')?1:0;
  if(k==='backline') return 2; if(k==='fight') return h('Striker','Frontline','Controller')?2:0; return 1;};
 const res={plans:0,mis:{},swap:0,ex:[]};
 for(const aff of Object.keys(DATA)){ if(aff==='locked')continue; A=DATA[aff];
  const S=A.deck.filter(k=>CRISES[k].type==='S'),E=Object.keys(CRISES).filter(k=>CRISES[k].type==='E');
  for(const s of S)for(const e of E){ if(!CMAP[s]||!CMAP[e])continue; for(const prio of [true,false]){ st.prio=prio;
   const ids=[s,e],threat=CRISES[s].t,leader=leaderSignals(threat,ids).rec,squad=recSquad(threat,leader,s,e).squad;const P=deployPlan({ids,squad,leader});res.plans++;
   const J=x=>new Set((ocRole(A.chars[x.k].n)||{jobs:[]}).jobs||[]);
   P.plan.forEach(x=>{const f=FIT(J(x),x.job); if(f<=0){const key=x.job.kind+(x.job.grab?'+grab':'')+' by '+[...J(x)].join('/'); res.mis[key]=(res.mis[key]||0)+1;}});
   const sw=P.plan.filter(x=>!['guard','fight'].includes(x.job.kind));
   let found=false; for(let i=0;i<sw.length;i++)for(let j=i+1;j<sw.length;j++){const a=sw[i],c=sw[j]; if(a.k===leader||c.k===leader)continue;
    if(FIT(J(a),c.job)+FIT(J(c),a.job)>FIT(J(a),a.job)+FIT(J(c),c.job)){found=true; if(res.ex.length<12)res.ex.push(aff+' '+s+'+'+e+': '+A.chars[a.k].n+'('+[...J(a)]+') '+a.job.kind+' <-> '+A.chars[c.k].n+'('+[...J(c)]+') '+c.job.kind);}}
   if(found)res.swap++;
  }}}
 return res;});
console.log(JSON.stringify({plans:r.plans,swapPlans:r.swap}));console.log(Object.entries(r.mis).sort((a,b)=>b[1]-a[1]).slice(0,25).map(x=>x[1]+'  '+x[0]).join('\n'));console.log(r.ex.join('\n'));
await b.close();})();
