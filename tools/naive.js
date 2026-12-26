// a new player: buys what looks good, reacts late. node naive.js runs
const fs=require('fs');const src=['map','data','strains','extra','perks','sim'].map(f=>fs.readFileSync(__dirname+'/../web/'+f+'.js','utf8')).join('\n');const R=+process.argv[2];
eval(src+`;if(process.env.C)DIFF[1].cure=+process.env.C;if(process.env.A)DIFF[1].aware=+process.env.A;
for(const t of Object.keys(STRAINS)){const o={};let y=0;for(let g=0;g<R;g++){const S=newGame(t,1,'x','std',ZERO[Math.random()*5|0].id);const st=IX[['IN','CN','EG','BR','NG','ID','TR'][Math.random()*7|0]];S.start=st;infect(S,st,1);const N=Object.values(STRAINS[t].nodes);
while(!S.over&&S.day<3500){step(S);S.ev=[];if(S.offer)takeCard(S,S.offer[Math.random()*3|0]);for(const q of S.orbs.slice()){q.t++;if(rnd()<.1)pop(S,q.id);else if(q.t>25)S.orbs.splice(S.orbs.indexOf(q),1)}
if(S.day%8===0){const late=S.nCountries>140||S.cure>40;const w=n=>(late?n.let*2+n.sev*.3:n.inf*2+(Object.keys(n.fx).length?2:0)-(n.sev>4?3:0))/n.cost*(.6+rnd());const n=N.filter(n=>canBuy(S,n)).sort((a,b)=>w(b)-w(a))[0];if(n&&w(n)>0)buy(S,n.id)}
if(powerReady(S)&&rnd()<.03&&(t!=='prion'||S.nCountries>140))power(S,Math.random()*NC|0);if(S.labs.length&&rnd()<.02&&S.dna>14)breakLab(S,S.labs[0])}
o[S.over||'time']=(o[S.over||'time']||0)+1;y+=S.day}console.log(t,JSON.stringify(o),Math.round(y/R))}`);
