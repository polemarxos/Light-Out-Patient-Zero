import json,math,subprocess,os,sys,zlib,struct,glob,concurrent.futures as F,mapbox_vector_tile as M,cv2,numpy as np
caps=json.load(open('caps.json'));os.chdir('t');BR,GR,CAP=1500,2200,17000
T=json.loads(subprocess.check_output(['curl','-s','https://tiles.openfreemap.org/planet']))['tiles'][0];Z=14;n=2**Z
RC=['motorway','trunk','primary','secondary','tertiary','minor','service','path','track']
def dl(u,f):
    for _ in range(5):
        if os.path.exists(f):return f
        r=subprocess.run(['curl','-s','--compressed','-m','60','-w','%{http_code}','-o',f+'.t',u],capture_output=True,text=True).stdout
        if r=='200':os.replace(f+'.t',f)
        elif r in('204','404'):open(f,'wb').close()
    return f
def simp(p,e,closed):
    a=np.round(np.array(p,np.float32),2).reshape(-1,1,2);q=cv2.approxPolyDP(a,e,closed).reshape(-1,2);return q
def one(k):
    name,_,la,lo=caps[k];o='../out2/'+k+'.bin'
    if os.path.exists(o):return None
    fx=(lo+180)/360*n;fy=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n;mpt=40075016.7*math.cos(math.radians(la))/n;R=math.ceil(2900/mpt)+0;R=(2900/mpt)
    xs=range(int(fx-R),int(fx+R)+1);ys=range(int(fy-R),int(fy+R)+1);B=[];RD=[];PG=[]
    with F.ThreadPoolExecutor(6) as p:fs={(x,y):p.submit(dl,T.format(z=Z,x=x,y=y),f'{k}_{x}_{y}.pbf') for x in xs for y in ys};es={(x,y):p.submit(dl,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/{x}/{y}.png',f'{k}_e{x}_{y}.png') for x,y in {(x>>1,y>>1) for x in xs for y in ys}}
    for (x,y),f in fs.items():
        b=open(f.result(),'rb').read()
        if not b:continue
        d=M.decode(b,default_options={'y_coord_down':True})
        def P(c,E):return [((x+q[0]/E-fx)*mpt,(y+q[1]/E-fy)*mpt) for q in c]
        for L in('building','transportation','park','landcover','landuse','water'):
            if L not in d:continue
            E=d[L].get('extent',4096)
            for ft in d[L]['features']:
                g=ft['geometry'];p=ft['properties'];c=p.get('class')
                if L=='transportation':
                    if c not in RC:continue
                    for l in(g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']] if g['type']=='LineString' else []):RD.append((RC.index(c),P(l,E)))
                    continue
                polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']] if g['type']=='Polygon' else []
                if L=='building':
                    if p.get('hide_3d'):continue
                    for pl in polys:
                        # tiles overlap a little: a house belongs to the tile that holds its middle
                        cx=sum(q[0] for q in pl[0])/len(pl[0]);cy=sum(q[1] for q in pl[0])/len(pl[0])
                        edge=min(q[0] for q in pl[0])<0 or min(q[1] for q in pl[0])<0 or max(q[0] for q in pl[0])>E or max(q[1] for q in pl[0])>E
                        if edge and not(0<=cx<E and 0<=cy<E):continue
                        h=p.get('render_height') or 0;B.append((0 if h==5 else h,p.get('render_min_height') or 0,P(pl[0],E)))
                else:
                    if L=='landuse' and c not in('cemetery','pitch','stadium'):continue
                    if L=='landcover' and c not in('grass','wood','sand','wetland'):continue
                    t={'water':3}.get(L,1 if c=='pitch' else 2 if c=='sand' else 0)
                    if L=='water' and p.get('intermittent'):continue
                    for pl in polys:PG.append((t,[P(r,E) for r in pl]))
    # move to the densest spot nearby
    C=np.array([np.mean(b[2],0) for b in B]) if B else np.zeros((0,2));ox=oy=0
    if len(B):
        best=-1
        for a in range(-700,701,175):
            for b in range(-700,701,175):
                v=np.sum(np.hypot(C[:,0]-a,C[:,1]-b)<BR)*(1-.5*math.hypot(a,b)/700)
                if v>best:best,ox,oy=v,a,b
    hs=[b[0] for b in B if b[0]];med=float(np.median(hs)) if len(hs)>30 and len(hs)>.08*len(B) else 0
    out=bytearray()
    def z(v,o=out):
        v=int(v);v=(v<<1)^(v>>63);v&=0xffffffff
        while v>127:o.append(v&127|128);v>>=7
        o.append(v)
    K=[]
    for i,b in enumerate(B):
        r=math.hypot(C[i][0]-ox,C[i][1]-oy)
        if r>BR:continue
        q=simp(np.array(b[2])-[ox,oy],.45,True)
        if len(q)<3 or cv2.contourArea(q)<11:continue
        K.append((r,b[0],b[1],q))
    area=sum(cv2.contourArea(b[3]) for b in K)/(math.pi*BR*BR);filled=0
    if area<.075 or (len(K)<1300 and area<.13):
        # the map has streets but few houses here: invented houses stand along the streets, never on water, parks, streets or real houses
        N=BR*2;k2=N/(2*BR);occ=np.zeros((N,N),np.uint8);px=lambda a:np.round((np.array(a,float)-[ox,oy]+BR)*k2).astype(np.int32)
        for t,rs in PG:
            m=np.zeros((N,N),np.uint8);cv2.fillPoly(m,[px(r) for r in rs],255)
            if t==3 or (m>0).mean()<.05:occ|=m
        for b in K:cv2.fillPoly(occ,[np.round((b[3]+BR)*k2).astype(np.int32)],255)
        occ=cv2.dilate(occ,np.ones((5,5),np.uint8))
        for c,l in RD:
            if c<8:cv2.polylines(occ,[px(l)],False,255,int({0:16,1:15,2:13,3:11,4:9}.get(c,6)*k2+2))
        rng=np.random.default_rng(int(abs(la)*1000))
        for c,l in sorted(RD,key=lambda r:r[0]):
            if c<2 or c>6 or len(K)>8500:continue
            for a,b in zip(l[:-1],l[1:]):
                a=np.array(a);b=np.array(b);L=np.hypot(*(b-a))
                if L<10:continue
                u=(b-a)/L;nn=np.array([-u[1],u[0]])
                for sd in(-1,1):
                    t=rng.uniform(4,10)
                    while t<L-5:
                        w,dp=rng.uniform(9,19),rng.uniform(9,16);o0=a+u*t+nn*sd*((9 if c<5 else 6)+rng.uniform(0,3));z0=np.array([o0,o0+u*w,o0+u*w+nn*sd*dp,o0+nn*sd*dp])-[ox,oy];t+=w+rng.uniform(1.5,9);mid=z0.mean(0)
                        if np.hypot(*mid)>BR-15:continue
                        i=np.round((z0+BR)*k2).astype(np.int32);x0,y0=np.maximum(i.min(0),0);x1,y1=np.minimum(i.max(0)+1,N);m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillConvexPoly(m,i-np.array([x0,y0],np.int32),1)
                        if (occ[y0:y1,x0:x1][m>0]>0).any():continue
                        occ[y0:y1,x0:x1][m>0]=255;K.append((float(np.hypot(*mid)),0,0,z0.astype(np.float32)));filled+=1
    K.sort(key=lambda b:b[0]);K=K[:CAP];K.sort(key=lambda b:(int(b[3][0][0]//80),b[3][0][1]));tot=len(K);kn=sum(1 for b in K if b[1])
    z(len(K));z(round(med));lx=ly=0
    for r,h,m,q in K:
        z(len(q));z(round(h));z(round(m))
        for p in q:a,b=round(p[0]*2),round(p[1]*2);z(a-lx);z(b-ly);lx,ly=a,b
    def near(a):a=np.array(a);return a[:,0].max()>ox-GR and a[:,0].min()<ox+GR and a[:,1].max()>oy-GR and a[:,1].min()<oy+GR
    R2=[(c,simp(np.array(l)-[ox,oy],.6,False)) for c,l in RD if near(l)];R2=[r for r in R2 if len(r[1])>1 and not(r[0]>=6 and np.hypot(*(r[1][0]-r[1][-1]))<9)];z(len(R2));lx=ly=0
    for c,q in R2:
        z(len(q));z(c)
        for p in q:a,b=round(p[0]),round(p[1]);z(a-lx);z(b-ly);lx,ly=a,b
    G2=[]
    for t,rs in PG:
        if not near(rs[0]):continue
        rs=[simp(np.array(r)-[ox,oy],1.5,True) for r in rs];rs=[r for r in rs if len(r)>2 and cv2.contourArea(r)>60]
        if rs:G2.append((t,rs))
    z(len(G2));lx=ly=0
    for t,rs in G2:
        z(t);z(len(rs))
        for q in rs:
            z(len(q))
            for p in q:a,b=round(p[0]),round(p[1]);z(a-lx);z(b-ly);lx,ly=a,b
    ex=sorted({x for x,_ in es});ey=sorted({y for _,y in es});im=np.vstack([np.hstack([(lambda a:np.dstack([np.zeros((256,256)),np.zeros((256,256)),np.full((256,256),128)]).astype(np.uint8) if a is None else a)(cv2.imread(es[x,y].result(),1)) for x in ex]) for y in ey]).astype(np.float32);H=im[...,2]*256+im[...,1]+im[...,0]/256-32768;H=cv2.GaussianBlur(cv2.medianBlur(H,5),(0,0),2.2)
    N=97;g=(np.arange(N)/(N-1)*2-1)*GR;mx=((fx+(g+ox)/mpt)/2-ex[0])*256-.5;my=((fy+(g+oy)/mpt)/2-ey[0])*256-.5;h=cv2.remap(H,np.tile(mx.astype(np.float32),(N,1)),np.tile(my.astype(np.float32)[:,None],(1,N)),cv2.INTER_LINEAR);h0=float(np.median(h));h=np.maximum(h,-5) if h0>-5 else h;pv=0
    for v in h.ravel():v=round(float(v-h0)*2);z(v-pv);pv=v
    c=zlib.compress(bytes(out),9);open(o,'wb').write(c)
    for f in glob.glob(k+'_*'):os.remove(f)
    s=f'{k} {name}: {tot} houses, {kn*100//max(1,tot)}% known height, med {med}, {len(R2)} streets, {len(c)//1024} KB, relief {h.max()-h.min():.0f}, shift {ox},{oy}, built {area*100:.1f}%, invented {filled}';print(s,flush=True);return s
if __name__=='__main__':
    ks=sys.argv[1:] or list(caps)
    from multiprocessing import Pool
    with Pool(3) as p:
        for k in ks:p.apply_async(one,(k,),error_callback=lambda e,k=k:print('ERR',k,repr(e),flush=True))
        p.close();p.join()
    print('END',flush=True)
