const {chromium}=require('/opt/node22/lib/node_modules/playwright');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',String(e)));
await p.goto('file:///home/user/gd/new12.html');await p.waitForTimeout(1500);
const r=await p.evaluate(()=>{const out={};st.prio=true;
 for(const e of ['ev','jb','sc','sa']) for(const s of Object.keys(CRISES).filter(k=>CRISES[k].type==='S')){ if(!CMAP[s]||!CMAP[e])continue;
  const view=([x,y])=>({X:x,D:36-y});const objs=[];[s,e].forEach(k=>depTokens(k).forEach(p=>objs.push({k,type:CRISES[k].type,...view(p)})));
  objs.forEach(o=>{o.lane=o.X<=12?0:o.X>=24?2:1;o.zone=o.D<=14?'near':o.D>=22?'far':'mid';});
  const t=depPairs(objs).filter(p=>p.tight&&!p.block).length; out[e]=(out[e]||0)+(t?1:0); }
 return out;});
console.log('missions with a tight source-point pair (of 30 Secures):',JSON.stringify(r));await b.close();})();
