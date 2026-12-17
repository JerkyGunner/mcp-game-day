const {chromium}=require('/opt/node22/lib/node_modules/playwright');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.goto('file:///home/user/gd/new6.html');await p.waitForTimeout(1500);
const r=await p.evaluate(()=>{const out={n:0,err:[],held:0,plans:0,samples:[]};
 const names=OPP_CHARS.map(r=>r[0]);
 for(const aff of Object.keys(DATA)){ if(aff==='locked')continue; A=DATA[aff];
  const S=A.deck.filter(k=>CRISES[k].type==='S'),E=Object.keys(CRISES).filter(k=>CRISES[k].type==='E');
  let seed=1; const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647;};
  for(const s of S)for(const e of E){ if(!CMAP[s]||!CMAP[e])continue; for(const withF of [false,true]){ st.prio=true;
   st.oppChars = withF ? Array.from({length:5},()=>names[Math.floor(rnd()*names.length)]) : [];
   try{ const ids=[s,e],threat=CRISES[s].t,leader=leaderSignals(threat,ids).rec,squad=recSquad(threat,leader,s,e).squad;const d={ids,squad,leader};
    const P=deployPlan(d); const O=depOrder(d,P); out.n++; if(O.out.length!==P.plan.length||new Set(O.out).size!==P.plan.length) out.err.push('order '+aff+s+e);
    const h=deployHtml(d); P.plan.filter(x=>x.job.kind==='guard').forEach(x=>{const c=P.plan.find(q=>q.k===x.job.of); const key=(withF?'F ':'- ')+(c?c.job.kind:'none')+(x.job.why?' exposed':'')+(c&&c.k===leader?' leader':''); out[key]=(out[key]||0)+1; if(withF&&x.job.why&&out.samples.length<3) out.samples.push(st.oppChars.join(', ')+' :: '+A.chars[x.k].n+': '+depJobText(x.job,'L'));}); const late=O.out.filter(i=>O.ex[i]).length; if(late){out.plans++;out.held+=late;}
    if(false) out.samples.push(st.oppChars.join(', ')+' :: '+(h.match(/Deployment order:.*?<\/div>/s)||[''])[0].replace(/<[^>]+>/g,''));
   }catch(x){ if(out.err.length<5) out.err.push(aff+s+e+' '+x.stack.slice(0,200)); }
  }}}
 st.oppChars=[]; return out;});
console.log(JSON.stringify({...r,samples:undefined}),errs.slice(0,3));console.log(r.samples.join('\n\n'));await b.close();})();
