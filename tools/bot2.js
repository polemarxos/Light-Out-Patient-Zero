const fs=require('fs');const src=['map','data','strains','extra','perks','sim'].map(f=>fs.readFileSync(__dirname+'/../web/'+f+'.js','utf8')).join('\n');
eval(src+`
function play(type,diff,strat,scen='std',thr=45,popP=.85){const S=newGame(type,diff,'x',scen);const G=STRAINS[type],N=Object.values(G.nodes);const st=IX[type==='ice'?['CN','CA','RU','NO'][Math.floor(rnd()*4)]:strat==='rush'?'US':['IN','CN','EG','ZA'][Math.floor(rnd()*4)]];S.start=st;infect(S,st,1);
 const val=n=>(n.inf*1+Object.entries(n.fx).reduce((a,[k,v])=>a+(({air:1.6,sea:.9,land:1.2,cold:6,hot:6,dry:4,wet:4,rich:9,poor:4,slow:28,back:.25,burst:.7,hide:-10,net:8,hatch:3,feed:6,reinf:20})[k]||0)*(k==='hide'?v-1:v),0)+n.combos.filter(c=>c.need.some(q=>S.has[q])).reduce((a,c)=>a+c.inf,0))/n.cost,kil=n=>(n.let+n.combos.filter(c=>c.need.some(q=>S.has[q])).reduce((a,c)=>a+c.let,0)+(n.next?N.find(q=>q.id===n.next).let*.4:0))/n.cost;
let T=type==='prion';const m={};
 while(!S.over&&S.day<4000){step(S);S.ev=[];if(S.offer){const o=S.offer;const pref=['over','wave','fake','cheap','quiet','loot','mole','dark','rush','twin'];takeCard(S,pref.find(p=>o.includes(p))||o[0])}
  for(const o of S.orbs.slice()){o.t++;if(rnd()<popP/6)pop(S,o.id);else if(o.t>30)S.orbs.splice(S.orbs.indexOf(o),1)}
  if(S.nCountries>=NC||S.cure>thr){if(!m.T)m.T=S.day;T=true}
  if(S.day%6===0&&strat!=='none'){const ok=n=>!S.has[n.id]&&(!n.prev||S.has[n.prev]);const nb=Object.keys(S.has).length;const go=strat==='rush'||(T&&(type!=='prion'||m.T))||(type==='prion'&&nb>=13);let c=N.filter(ok);c=go?c.filter(n=>n.let>0||n.sym).sort((a,b)=>kil(b)-kil(a)):nb<(+process.env.Q||13)?c.filter(n=>!n.sym||n.sev<=1).sort((a,b)=>val(b)-val(a)):[];if(c[0])buy(S,c[0].id);for(const l of S.labs)if(S.dna>labCost(S)+4&&S.broke<4)breakLab(S,l);
   if(powerReady(S)){const k=type;let i=-1,go=true;if(k==='fung')i=C.findIndex((c,i)=>!S.hit[i]);if(k==='para'){i=C.findIndex((c,i)=>!S.hit[i])}if(G.pw.aim&&i<0)go=false;if(k==='virus')go=S.cure>14;if(k==='bact')go=S.seen&&S.cure>5;if(k==='prion')go=!!m.T||strat==='rush';if(go)power(S,i)}}
  if(S.nCountries>=100&&!m.c100)m.c100=S.day;if((S.tI+S.tD)>WORLD*.5&&!m.half)m.half=S.day;}
if(process.env.DBG&&S.over==='burn'&&S.nCountries==NC)console.log('left',type,C.map((c,i)=>[c.i,c.p,Math.round(c.p-S.D[i]),Math.round(S.R[i]),S.I[i]]).filter(x=>x[2]>0).slice(0,5).join(' / '));
 return {how:S.over||'timeout',day:S.day,...m,seen:S.seen,cure:S.cure,n:S.nCountries,D:S.tD/WORLD,b:Object.keys(S.has).length}}
const R=+process.argv[2]||12;const sc=process.argv[4]||'std';
for(const strat of (process.argv[3]||'smart,rush,none').split(','))for(const d of (process.argv[5]||'0,1,2').split(',').map(Number))for(const t of Object.keys(STRAINS))for(const s of sc.split(',')){const r=Array.from({length:R},()=>play(t,d,strat,s));const a=k=>Math.round(r.reduce((s,x)=>s+(x[k]||0),0)/R*100)/100;const h={};r.forEach(x=>h[x.how]=(h[x.how]||0)+1);
 console.log(strat,d,t,s,JSON.stringify(h),'day',a('day'),'c100',a('c100'),'half',a('half'),'T',a('T'),'seen',a('seen'),'cure',a('cure'),'n',a('n'),'D',a('D'),'buys',a('b'))}
`);
