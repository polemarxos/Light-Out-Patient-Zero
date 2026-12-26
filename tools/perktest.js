// every perk really does what its text says
const fs=require('fs');const src=['map','data','strains','extra','perks','sim'].map(f=>fs.readFileSync(__dirname+'/../web/'+f+'.js','utf8')).join('\n');
eval(src+`
const ids=new Set(PERKS.map(p=>p.id));console.log('perks',PERKS.length,'ids',ids.size,'icons',new Set(PERKS.map(p=>p.ic)).size,'missing icons',PERKS.filter(p=>!fs.existsSync(__dirname+'/../web/a/i_'+p.ic+'.webp')).map(p=>p.ic),'no text/source',PERKS.filter(p=>[p.n,p.e,p.d].some(x=>x.length!==2||!x[0]||!x[1])||!/^https/.test(p.src)).map(p=>p.id),'rarity',[1,2,3].map(r=>PERKS.filter(p=>p.r===r).length));
const mk=(id,day=14)=>{const S=newGame('virus',1,'x','std',null,id?[id]:[]);S.start=0;S.day=day;const N=STRAINS.virus.nodes;for(const n of Object.values(N).slice(0,12))S.has[n.id]=1;for(const n of Object.values(N))if(n.let)S.has[n.id]=1;S.bought=12;return S};
for(const p of PERKS){const A=mk(),B=mk(p.id);A.col[IX.IN]=B.col[IX.IN]=2;const a=stats(A),b=stats(B);const r={};for(const k of['inf','mul','let','air','sea','land','mut','reinf','relapse','leak','slowMul','det','early','letRich','letPoor','letLate','end','heal','clim','hosp','dna','orb','hotRes'])if(Math.abs((a[k]??0)-(b[k]??0))>1e-9)r[k]=a[k]?+(b[k]/a[k]).toFixed(3):b[k];
if(b.z||b.clim){const g={};C.forEach((c,i)=>{const q=+(beta(B,i,b)/beta(A,i,a)).toFixed(3);g[q]=(g[q]||0)+1});r.countries=g}console.log(p.id.padEnd(9),p.e[1].padEnd(62),JSON.stringify(r))}
let S=newGame('virus',1,'x','std',null,['lyso','reass']);console.log('lyso',Object.keys(S.has),'swap',S.swap);S.offer=offer(S);const o=S.offer.slice();console.log('swap',swap(S),o.some(x=>S.offer.includes(x)),swap(S));
for(const t of Object.keys(STRAINS)){S=newGame(t,1,'x','std',null,['lyso']);if(Object.keys(S.has).length!==1)console.log('BAD lyso',t)}
S=newGame('virus',1,'x','std',null,['market','spill','malaria']);S.start=IX.EG;infect(S,IX.EG,1);step(S);console.log('market day 1:',S.I[IX.EG].toFixed(1));const c=[];while(S.day<61){step(S);if([19,20,59,60].includes(S.day))c.push(S.day+':'+S.nCountries)}console.log('countries',c.join(' '));
let got=[],q={1:0,2:0,3:0};for(let i=0;i<9000;i++)q[PERK[drawPerk([])].r]++;for(let i=0;i<50;i++)got.push(drawPerk(got));console.log('draw by rarity',q,'all 50 unique',new Set(got).size,'then',drawPerk(got));
`);
