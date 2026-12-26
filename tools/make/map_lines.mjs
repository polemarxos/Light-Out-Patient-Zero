import fs from 'fs';import {createRequire} from 'module';const rq=createRequire('/home/claude/plague/lib/x.js');const d3=await import(rq.resolve('d3-geo'));const topo=await import(rq.resolve('topojson-client'));
const w=JSON.parse(fs.readFileSync('/home/claude/plague/lib/node_modules/world-atlas/countries-110m.json'));const land={type:'FeatureCollection',features:topo.feature(w,w.objects.countries).features.filter(f=>f.properties.name!=='Antarctica')};
const p=d3.geoNaturalEarth1().rotate([-11,0]).fitWidth(2000,land);const M=new Function(fs.readFileSync('../web/map.js','utf8')+';return MAP')();const IX={};M.c.forEach((c,i)=>IX[c.i]=i);
// lines and country shapes in map units
const go=(ls,out,k)=>{for(const l of ls){let run=[];let last=null;for(const c of l){const q=p(c);if(!q)continue;if(last&&Math.hypot(q[0]-last[0],q[1]-last[1])>60){if(run.length>1)out.push([k,run]);run=[]}run.push([+q[0].toFixed(3),+q[1].toFixed(3)]);last=q}if(run.length>1)out.push([k,run])}};
const L=(f,key)=>{const o=[];for(const g of JSON.parse(fs.readFileSync(f)).features){if(!g.geometry)continue;const k=key(g.properties);if(!k)continue;go(g.geometry.type.startsWith('Multi')?g.geometry.coordinates:[g.geometry.coordinates],o,k)}return o};
const sr=p=>+(p.scalerank??p.SCALERANK??8);
fs.writeFileSync('w/roads.json',JSON.stringify(L('ne_10m_roads.geojson',q=>/erry/.test(JSON.stringify(q))?0:sr(q)<6?1:.6)));
fs.writeFileSync('w/riv.json',JSON.stringify(L('ne_10m_rivers_lake_centerlines.geojson',q=>sr(q)<7?1:.5)));
const path=d3.geoPath(p).digits(3),A3={NOR:'NO',FRA:'FR',KOS:'XK',SOM:'SO',SOL:'SO',CYP:'CY',CYN:'CY',TWN:'TW',SAH:'EH',PSX:'PS',GRL:'GL',NCL:'NC',FLK:'FK',PRI:'PR'};const out=[];const seen={};
for(const f of JSON.parse(fs.readFileSync('ne_10m_admin_0_countries.geojson')).features){const q=f.properties,c=A3[q.ADM0_A3]||q.ISO_A2_EH||q.ISO_A2;if(q.ADM0_A3==='ATA')continue;const i=IX[c];if(i!==undefined)seen[c]=1;
 const d=path(f);if(!d)continue;out.push([i===undefined?0:i+1,d.slice(1).replace(/Z/g,'').split('M').map(r=>r.split('L').map(v=>v.split(',').map(Number)))]);}
console.log(M.c.filter(c=>!seen[c.i]).map(c=>c.i),out.length);fs.writeFileSync('w/ctry.json',JSON.stringify(out));
const lk=[];for(const f of JSON.parse(fs.readFileSync('ne_10m_lakes.geojson')).features){const d=f.geometry&&path(f);if(d)lk.push(d.slice(1).replace(/Z/g,'').split('M').map(r=>r.split('L').map(v=>v.split(',').map(Number))))}fs.writeFileSync('w/lakes.json',JSON.stringify(lk));
