const {chromium}=require('/opt/node22/lib/node_modules/playwright');
const f=process.argv[2];
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',String(e)));
await p.goto('file:///home/user/gd/'+f+'.html');await p.waitForTimeout(1500);
const r=await p.evaluate(()=>{const out=[];A=DATA.wakanda;
 for(const prio of [true,false]){st.prio=prio;const ids=['ld','jb'];const lead=Object.keys(A.chars).find(k=>A.chars[k].n==='Black Panther');
 const squad=Object.keys(A.chars).filter(k=>['Black Panther','Okoye','Shuri','Storm','Ultimate Spider-Man','Killmonger, Usurper'].includes(A.chars[k].n));
 const P=deployPlan({ids,squad,leader:lead});
 out.push('objs '+P.objs.map(o=>o.type+o.zone+'@'+o.X.toFixed(0)+','+o.D.toFixed(0)).join(' '));
 P.plan.forEach(x=>out.push(prio+' '+A.chars[x.k].n+': '+depJobText(x.job,'L').replace(/<[^>]+>/g,'').slice(0,140)));}
 return out;});
console.log(r.join('\n'));await b.close();})();
