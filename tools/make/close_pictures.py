# the way down to a city: two photos (160 and 22 km wide) and the ground under the houses
import os,sys,json,re,math;os.chdir('/home/claude/plague/geo/w');src=open('tileq.py').read();exec(src[:src.index('def one(')]);os.chdir('/home/claude/plague/lv')
import mapbox_vector_tile as MV
from PIL import Image
IDX=json.load(open('/home/claude/plague/city/caps.json'));SH={}
for l in list(open('/home/claude/plague/city/pack.log'))+list(open('/home/claude/plague/city/pack2.log')):
    m=re.match(r'(\w+) .*shift (-?\d+),(-?\d+)',l)
    if m:SH[m[1]]=(int(m[2]),int(m[3]))
RC={'motorway':1,'trunk':.95,'primary':.8,'secondary':.62,'tertiary':.45,'minor':.3}
def merc(l,la,z):n=2**z*256;return (l+180)/360*n,(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n
def tiles(z,X,Y,pre='e'):
    x0,x1,y0,y1=int(X.min()//256),int(X.max()//256),int(Y.min()//256),int(Y.max()//256);n=2**z;rows=[]
    for y in range(y0,y1+1):
        r=[]
        for x in range(x0,x1+1):
            a=cv2.imread(f't/e{z}_{x%n}_{y}.jpg');r.append(np.zeros((256,256,3),np.uint8) if a is None else a)
        rows.append(np.hstack(r))
    return np.vstack(rows),x0*256,y0*256
def photo(lon,la,z):
    X,Y=merc(lon,la,z);m,a,b=tiles(z,X,Y);s=max(1,abs(X[0,-1]-X[0,0])/X.shape[1]);m=G(m,s*.42) if s>1.3 else m;return cv2.remap(m,(X-a-.5).astype(np.float32),(Y-b-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def save(f,a,q):Image.fromarray(a[...,::-1] if a.ndim==3 else a).save(f,'WEBP',quality=q,method=6)
def hdcrop(X0,Y0,sz,n):
    # the sharp world map under this window
    gx=X0+(np.arange(n)+.5)/n*sz;gy=Y0+(np.arange(n)+.5)/n*sz;out=np.zeros((n,n,3),np.float32);w=np.zeros((n,n),np.float32)
    for i in range(int((gx[0]+30)//63),int((gx[-1]+30)//63)+1):
        for j in range(int((gy[0]+30)//63),int((gy[-1]+30)//63)+1):
            a=cv2.imread(f'../geo/w/hd2/{i}_{j}d.webp')
            if a is None:continue
            u=(gx-(-30+i*63-.5))*16-.5;v=(gy-(-30+j*63-.5))*16-.5;U_,V_=np.meshgrid(u.astype(np.float32),v.astype(np.float32));m=((U_>=7.5)&(U_<1015.5)&(V_>=7.5)&(V_<1015.5));r=cv2.remap(a,U_,V_,cv2.INTER_LINEAR);out[m]=r[m];w[m]=1
    return out,w
def match(im,ref,w,s):
    k=(w>.5).astype(np.float32)
    if k.mean()<.05:return im
    b=lambda a:G(a*(k if a.ndim==2 else k[...,None]),s)/(G(k,s)+1e-3 if a.ndim==2 else (G(k,s)+1e-3)[...,None]);r=(b(ref)+6)/(b(im)+6);k2=np.clip(G(k,s)*1.4,0,1)[...,None];return im*(1+(np.clip(r,.35,2.4)-1)*k2*.85)
NM=16*2700
def viirs(lon,la):
    x,y=(lon+180)/res-.5,(90-la)/res-.5;return grid(lambda a,b:im(f'/home/claude/plague/geo/w/n/{a}_{b}.png'),x,y,1500,32,14)
def one(k):
    if os.path.exists(f'out/{k}g.webp'):return None
    _,_,la0,lo0=IDX[k];ox,oy=SH[k];la0=la0-oy/111320;lo0=lo0+ox/(111320*math.cos(math.radians(la0)));cx,cy=[float(v) for v in fwd(np.array(lo0),np.array(la0))];S_=0;prev=None
    for lv,half,ze,zo in((1,4.0,10,9),(2,.55,13,12)):
        n=1024;X0,Y0,sz=cx-half,cy-half,half*2;gx,gy=np.meshgrid(X0+(np.arange(n)+.5)/n*sz,Y0+(np.arange(n)+.5)/n*sz);l,la=inv(gx,gy);lon=l+11
        if lon.mean()>180:lon=lon-360
        P=photo(lon,la,ze).astype(np.float32)
        if lv==1:ref,w=hdcrop(X0,Y0,sz,n);P=match(P,ref,w,70)
        else:
            u=((gx-prev[0])/prev[2]*1024-.5).astype(np.float32);v=((gy-prev[1])/prev[2]*1024-.5).astype(np.float32);P=match(P,cv2.remap(prev[3],u,v,cv2.INTER_LINEAR),np.ones((n,n),np.float32),90)
        m=G(P,1.1);P=np.clip(P+(P-m)*.2,0,255) # a little crisper
        wat=np.zeros((n,n),np.uint8);road=np.zeros((n,n),np.uint8);X,Y=merc(lon,la,zo);nn=2**zo
        for x in range(int(X.min()//256),int(X.max()//256)+1):
            for y in range(int(Y.min()//256),int(Y.max()//256)+1):
                f=f't/o{zo}_{x%nn}_{y}.pbf'
                b=open(f,'rb').read() if os.path.exists(f) else b''
                if not b:continue
                d=MV.decode(b,default_options={'y_coord_down':True})
                def Q(c,E):
                    c=np.array(c,float);a=(x+c[:,0]/E)/nn*360-180;t=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(y+c[:,1]/E)/nn))));p,q=fwd(a,t);return np.round((np.stack([(p-X0)/sz*n-.5,(q-Y0)/sz*n-.5],1))*16).astype(np.int32)
                if 'water' in d:
                    E=d['water'].get('extent',4096)
                    for ft in d['water']['features']:
                        g=ft['geometry']
                        for pl in(g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']] if g['type']=='Polygon' else []):cv2.fillPoly(wat,[Q(r,E) for r in pl],255,cv2.LINE_AA,4)
                if 'transportation' in d:
                    E=d['transportation'].get('extent',4096)
                    for ft in d['transportation']['features']:
                        c=RC.get(ft['properties'].get('class'));g=ft['geometry']
                        if not c:continue
                        for ln_ in(g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']] if g['type']=='LineString' else []):
                            t=np.zeros((1,1));cv2.polylines(road,[Q(ln_,E)],False,int(255*c),2 if c>.75 else 1,cv2.LINE_AA,4)
        N=viirs(lon,np.clip(la,-66,89.9)).astype(np.float32);R,Bk=N[...,2],N[...,0];g=np.clip(np.maximum(R-(Bk*.62+14),0)/170,0,1);g=G(g,6 if lv==1 else 14);w=wat.astype(np.float32)/255;r=road.astype(np.float32)/255*(1-w*.7);gr=P.mean(2);tex=np.clip((gr-G(gr,9 if lv==1 else 14))/26+.35,0,1.3);combo=np.clip(.5+.5*w-.5*r*(1-w)*.9,0,1)
        L=np.clip(np.hstack([g**.6,combo])*255,0,255).astype(np.uint8)
        ids=np.zeros((n,n),np.uint8);px=lambda r:np.round(((r-[X0,Y0])/sz*n-.5)*16).astype(np.int32);hit=lambda a,b:a[0]<X0+sz and b[0]>X0 and a[1]<Y0+sz and b[1]>Y0
        for c,rs,a,b in CT:
            if hit(a,b):
                q=[px(r) for r,s,t in rs if hit(s,t)]
                if q:m=np.zeros((n,n),np.uint8);cv2.fillPoly(m,q,255,cv2.LINE_8,4);ids[m>127]=c
        q=ids==0
        if q.any() and (~q).any():
            _,lab=cv2.distanceTransformWithLabels(q.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);lut=np.zeros(lab.max()+1,np.uint8);lut[lab[~q]]=ids[~q];ids[q]=lut[lab[q]]
        Image.fromarray(np.clip(P,0,255).astype(np.uint8)[...,::-1]).save(f'out/{k}{lv}d.avif','AVIF',quality=37,speed=6);Image.fromarray(L).save(f'out/{k}{lv}l.avif','AVIF',quality=40,speed=6);cv2.imwrite(f'out/{k}{lv}i.png',cv2.resize(ids,(512,512),interpolation=cv2.INTER_NEAREST),[16,9]);S_+=sum(os.path.getsize(f'out/{k}{lv}{e}') for e in('d.avif','l.avif','i.png'));prev=(X0,Y0,sz,P)
    n=512;g=(np.arange(n)+.5)/n*4400-2200;gx,gy=np.meshgrid(g,g);la=la0-gy/111320;lon=lo0+gx/(111320*math.cos(math.radians(la0)));P=photo(lon,la,14).astype(np.float32);save(f'out/{k}g.webp',P.clip(0,255).astype(np.uint8),62);S_+=os.path.getsize(f'out/{k}g.webp')
    a,b=fwd(np.array([lo0,lo0,lo0+.01]),np.array([la0,la0+.01,la0]));m1=1113.2;m2=1113.2*math.cos(math.radians(la0));J=[(a[2]-a[0])/m2,(b[2]-b[0])/m2,(a[1]-a[0])/m1,(b[1]-b[0])/m1] # map units for each metre to the east and to the north
    json.dump([la0,lo0,cx,cy]+J,open(f'out/{k}.json','w'));return S_
QD=[58,58]
if __name__=='__main__':
    os.makedirs('out',exist_ok=True);t=0
    for k in(sys.argv[1:] or IDX):
        try:s=one(k);t+=s or 0;print(k,s and s//1024,t//1024,flush=True)
        except Exception as e:
            import traceback;print('ERR',k,repr(e),traceback.format_exc().splitlines()[-3],flush=True)
    print('END',flush=True)
