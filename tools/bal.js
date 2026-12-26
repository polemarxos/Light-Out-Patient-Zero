// node bal.js runs scenarios(zero|all) : Normal only
const fs=require('fs');const src=['map','data','strains','extra','perks','sim'].map(f=>fs.readFileSync(__dirname+'/../web/'+f+'.js','utf8')).join('\n');const bot=fs.readFileSync(__dirname+'/bot2.js','utf8').replace("newGame(type,diff,'x',scen)","newGame(type,diff,'x',scen,globalThis.Z||'trav')");
const [R,mode,only]=[+process.argv[2],process.argv[3],process.argv[4]];
eval(src+bot.slice(bot.indexOf('function play'),bot.indexOf('const R=+process'))+`
const go=(k,h,z)=>{globalThis.Z=z;const o={};let y=0,l=0,c=0,b=0;for(let i=0;i<R;i++){const r=play(k,1,'smart',h);o[r.how]=(o[r.how]||0)+1;y+=r.day;c+=r.cure;b+=r.b}return JSON.stringify(o)+' day '+Math.round(y/R)+' cure '+Math.round(c/R)+' traits '+Math.round(b/R)};
if(mode==='zero')for(const z of ZERO.filter(z=>!process.env.ZZ||process.env.ZZ.includes(z.id)))for(const k of (only?only.split(','):Object.keys(STRAINS)))console.log(z.id,k,go(k,'std',z.id));
if(mode==='scen')for(const h of Object.keys(SCENS).filter(h=>h!=='std'))for(const k of HIST[h]?[HIST[h].type]:Object.keys(STRAINS))console.log(h,k,go(k,h,'trav'));
`);
