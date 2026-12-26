// Is the detection figure right? 1) same day of discovery as the old daily dice roll (OLD=path of the older sim.js) 2) the figure never falls, is 100% exactly when found, and equals the sum of its three causes
const fs=require('fs');const W=__dirname+'/../web/';const R=+process.argv[2]||60;const base=['map','data','strains','extra','perks'].map(f=>fs.readFileSync(W+f+'.js','utf8')).join('\n');
const run=(sim,check)=>eval(base+'\n'+sim+`;const out={};for(const t of Object.keys(STRAINS)){const d=[],n=[];let bad=0,err=0,pre=[];for(let g=0;g<R;g++){const S=newGame(t,1,'x','std','trav');const st=IX[['IN','CN','EG','BR','NG'][g%5]];S.start=st;infect(S,st,1);const N=Object.values(STRAINS[t].nodes);let last=0;
while(!S.over&&!S.seen&&S.day<3000){step(S);S.ev=[];if(S.offer)takeCard(S,S.offer[0]);for(const q of S.orbs.slice())pop(S,q.id);
if(check){if(S.det<last-1e-12)bad++;last=S.det;if((S.det>=1)!==!!S.seen)bad++;err=Math.max(err,Math.abs(S.why[0]+S.why[1]+S.why[2]-S.det));}
if(S.day%8===0){const n=N.filter(n=>canBuy(S,n)).sort((a,b)=>b.inf/b.cost-a.inf/a.cost)[0];if(n)buy(S,n.id)}}
if(S.seen){d.push(S.seen);n.push(S.nCountries)}}d.sort((a,b)=>a-b);const m=a=>a.reduce((s,x)=>s+x,0)/a.length;out[t]={found:d.length,mean:Math.round(m(d)),se:Math.round(Math.sqrt(m(d.map(x=>x*x))-m(d)**2)/Math.sqrt(d.length)),p25:d[d.length>>2],p75:d[d.length*3>>2],countries:Math.round(m(n)),...(check?{bad,err:err.toExponential(1)}:{})}}out`);
if(process.env.OLD)console.log('old',run(fs.readFileSync(process.env.OLD,'utf8'),false));console.log('new',run(fs.readFileSync(W+'sim.js','utf8'),true));
