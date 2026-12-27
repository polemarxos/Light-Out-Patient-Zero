# the real centre of each city: the city's own point on OpenStreetMap, not the rough one of Natural Earth
import json,math,os,unicodedata,mapbox_vector_tile as M,functools,subprocess,concurrent.futures as F
T=json.loads(subprocess.check_output(['curl','-s','https://tiles.openfreemap.org/planet']))['tiles'][0]
nm=lambda s:''.join(c for c in unicodedata.normalize('NFD',s or '').lower() if c.isalnum())
Z=8;n=2**Z;o=json.load(open('more.json'));os.makedirs('pl',exist_ok=True)
def need(la,lo):
    x=(lo+180)/360*n;y=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n;return {(int(x+a),int(y+b)) for a in(-.35,0,.35) for b in(-.35,0,.35)}
J={t for v in o.values() for t in need(v[2],v[3])}
def g(t):
    f=f'pl/{t[0]}_{t[1]}.pbf'
    if not os.path.exists(f):subprocess.run(['curl','-s','--compressed','-m','60','-o',f,T.format(z=Z,x=t[0],y=t[1])])
with F.ThreadPoolExecutor(10) as p:list(p.map(g,J))
@functools.lru_cache(None)
def places(t):
    b=open(f'pl/{t[0]}_{t[1]}.pbf','rb').read()
    d=M.decode(b,default_options={'y_coord_down':True}) if b else {};L=d.get('place',{'features':[]});E=L.get('extent',4096);r=[]
    for f in L['features']:
        p=f['properties']
        if p.get('class') not in('city','town'):continue
        x,y=f['geometry']['coordinates'][:2];lo=(t[0]+x/E)/n*360-180;la=math.degrees(math.atan(math.sinh(math.pi*(1-2*(t[1]+y/E)/n))));r.append((la,lo,p))
    return r
km=lambda a,b,c,d:math.hypot((a-c)*111.2,(b-d)*111.2*math.cos(math.radians(a)))
c=json.load(open('caps.json'));mv={};
for k,v in o.items():
    P=[q for t in need(v[2],v[3]) for q in places(t)];N=[q for q in P if km(v[2],v[3],q[0],q[1])<45];A={nm(v[0]),nm(v[1])}
    f=[q for q in N if any(nm(str(x)) in A for a,x in q[2].items() if a.startswith('name'))] or [q for q in N if any(len(nm(str(x)))>3 and (nm(str(x)).startswith(nm(v[0])[:5])) for a,x in q[2].items() if a.startswith('name'))]
    f.sort(key=lambda q:(q[2]['class']!='city',q[2].get('rank',99),km(v[2],v[3],q[0],q[1])))
    if not f:print('??',k,v[0],[q[2].get('name:en') or q[2].get('name') for q in N][:6]);continue
    mv[k]=(round(f[0][0],5),round(f[0][1],5),round(km(v[2],v[3],f[0][0],f[0][1]),2))
json.dump(mv,open('centre.json','w'));d=sorted(x[2] for x in mv.values());print(len(mv),'median km',d[len(d)//2],'over .4:',sum(x>.4 for x in d),'over 5:',[(o[k][0],x[2]) for k,x in mv.items() if x[2]>5])
