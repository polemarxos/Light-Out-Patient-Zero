import cv2,numpy as np,json,sys,os,functools,time
cv2.setNumThreads(1);sc,tr,t1,t2=json.load(open('pr.json'));S=16;P=8;U=63;NI,NJ=33,16;H=W=1024;d=11.25;res=.0075
f3=lambda a:a[...,None];C=lambda *c:np.array(c[::-1],np.float32);G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def fwd(lon,la):
    l=np.radians((lon-11+180)%360-180);p=np.radians(la);a=p*p;b=a*a;return sc*l*(.8707-.131979*a+b*(-.013791+b*(.003971*a-.001529*b)))+tr[0],tr[1]-sc*p*(1.007226+a*(.015085+b*(-.044475+.028874*a-.005916*b)))
def inv(x,y):
    Y=(tr[1]-y)/sc;p=Y.copy()
    for _ in range(12):
        a=p*p;b=a*a;p=p-(p*(1.007226+a*(.015085+b*(-.044475+.028874*a-.005916*b)))-Y)/(1.007226+a*(.045255+b*(-.311325+.259866*a-.06507600000000001*b)))
    a=p*p;b=a*a;return np.degrees((x-tr[0])/sc/(.8707-.131979*a+b*(-.013791+b*(.003971*a-.001529*b)))),np.degrees(p)
assert abs(fwd(np.array(23.73),np.array(37.98))[0]-t1[0])<1e-3 and abs(fwd(np.array(175.),np.array(-41.))[1]-t2[1])<1e-3
@functools.lru_cache(24)
def im(f):
    a=cv2.imread(f);return np.zeros((1500,1500,3),np.uint8) if a is None else a
@functools.lru_cache(400)
def el(x,y):
    a=cv2.imread(f'e/{x}_{y}.png')
    if a is None:return np.zeros((256,256),np.float32)
    a=a.astype(np.float32);return a[...,2]*256+a[...,1]+a[...,0]/256-32768
def grid(get,gx,gy,n,mx,my,I=cv2.INTER_CUBIC):
    x0,x1,y0,y1=int(np.floor(gx.min()/n)),int(np.floor(gx.max()/n)),max(0,int(np.floor(gy.min()/n))),min(my-1,int(np.floor(gy.max()/n)))
    m=np.vstack([np.hstack([get(x%mx,y) for x in range(x0,x1+1)]) for y in range(y0,y1+1)]);return cv2.remap(m,(gx-x0*n).astype(np.float32),(gy-y0*n).astype(np.float32),I,borderMode=cv2.BORDER_REPLICATE)
def load(f):
    o=[]
    for k,l in json.load(open(f)):a=np.array(l,np.float32);o.append((k,a,a.min(0),a.max(0)))
    return o
ROAD=load('roads.json');RIV=load('riv.json');CT=[];LK=[]
for k,rs in json.load(open('ctry.json')):
    rs=[np.array(r,np.float32) for r in rs];a=[(r,r.min(0),r.max(0)) for r in rs];CT.append((k,a,np.min([q[1] for q in a],0),np.max([q[2] for q in a],0)))
for rs in json.load(open('lakes.json')):
    rs=[np.array(r,np.float32) for r in rs];LK.append((rs,np.min([r.min(0) for r in rs],0),np.max([r.max(0) for r in rs],0)))
def one(i,j,out):
    X0,Y0=-30+i*U-P/S,-30+j*U-P/S;X1,Y1=X0+64,Y0+64;hit=lambda a,b:a[0]<X1 and b[0]>X0 and a[1]<Y1 and b[1]>Y0;px=lambda r:np.round(((r-[X0,Y0])*S-.5)*16).astype(np.int32)
    ids=np.zeros((H,W),np.uint8);land=np.zeros((H,W),np.uint8)
    for k,rs,a,b in CT:
        if not hit(a,b):continue
        q=[px(r) for r,_,_ in rs if hit(r.min(0),r.max(0))]
        if not q:continue
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,q,255,cv2.LINE_AA,4);land=np.maximum(land,m) if 1 else land;ids[m>127]=k
        land=np.minimum(255,land.astype(np.int32)+0).astype(np.uint8)
    if not land.any():return 0
    # seams between two neighbours are land too
    land=cv2.morphologyEx(land,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));lk=np.zeros((H,W),np.uint8)
    for rs,a,b in LK:
        if hit(a,b):cv2.fillPoly(lk,[px(r) for r in rs],255,cv2.LINE_AA,4)
    ln=land.astype(np.float32)/255;lake=lk.astype(np.float32)/255
    gx,gy=np.meshgrid(X0+(np.arange(W)+.5)/S,Y0+(np.arange(H)+.5)/S);l,la=inv(gx,gy);out_=(np.abs(l)>180.2)|(la>84.9);v=l[~out_&(land>0)];v=v if v.size else np.array([0.]);l=np.clip(l,max(-181,v.min()-3),min(181,v.max()+3));l[out_]=np.median(v);lon=l+11;la=np.clip(la,-66,89.9)
    x,y=(lon+180)/res-.5,(90-la)/res-.5;day=grid(lambda a,b:im(f'd/{a}_{b}.jpg'),x,y,1500,32,14).astype(np.float32)/255;N=grid(lambda a,b:im(f'n/{a}_{b}.png'),x,y,1500,32,14).astype(np.float32);day=np.clip(day,0,1)
    r=np.radians(np.clip(la,-85,85));E=grid(el,(lon+180)/360*128*256-.5,(1-np.log(np.tan(np.pi/4+r/2))/np.pi)/2*128*256-.5,256,128,90)
    riv=np.zeros((H,W),np.uint8);road=np.zeros((H,W),np.uint8)
    for src,dst in((RIV,riv),(ROAD,road)):
        for k,p,a,b in src:
            if hit(a,b):cv2.polylines(dst,[px(p)],False,int(255*k),1,cv2.LINE_AA,4)
    riv=riv.astype(np.float32)/255;road=road.astype(np.float32)/255
    g=day.mean(2);blue=day[...,0]-day[...,2];cw=np.clip((blue+.012)/.03,0,1)*np.clip((.20-g)/.06,0,1)
    dry=ln*(1-lake);water=np.maximum(1-dry,riv*.5*ln)
    ok=((cw<.25)&(dry>.9)).astype(np.float32);a=G(ok,6);fill=G(day*f3(ok),6)/f3(a+1e-4);k=np.clip(cw*dry*np.clip(a*8,0,1),0,1);day=day*f3(1-k)+fill*f3(k);k=np.clip(1-ok,0,1)*np.clip(a*8,0,1)*dry;day=day*f3(1-k)+fill*f3(k);g=day.mean(2)
    def shade(z,s,k):
        z=G(z,s);x=cv2.Sobel(z,cv2.CV_32F,1,0)/8;y=cv2.Sobel(z,cv2.CV_32F,0,1)/8;nx,ny=-x*k,-y*k;return (-.52*nx-.52*ny+.68)/np.sqrt(nx*nx+ny*ny+1)
    e=np.maximum(E,0);sh=np.clip((.5*shade(e,.8,1/70)+.3*shade(e,2.5,1/55)+.2*shade(e,12,1/16))/.68,.08,2.3);sb=np.minimum(E,0);bs=np.clip((.6*shade(sb,3,1/60)+.4*shade(sb,16,1/30))/.68,.35,1.8)
    dep=np.clip(-E/5000,0,1);shelf=np.exp(-np.maximum(-G(E,10),0)/150)
    al=np.clip(day,0,1)**.62;m=f3(al.mean(2));al=np.clip(m+(al-m)*1.25,0,1)*C(1.03,1.0,.93);snow=np.clip((E-2300)/900,0,1)*np.clip(sh,0,1)*np.clip((g-.25)/.2,0,1);lc=al*f3(.22+.72*sh);lc=lc*f3(1-snow*.75)+f3(snow*.75*np.clip(sh,.3,1.2));sea=C(.035,.15,.32)*f3((1.25-dep*.6)*(.6+.4*bs))+C(.04,.26,.27)*f3(shelf)
    D=np.clip((lc*f3(1-water)+sea*f3(water))*255,0,255).astype(np.uint8)
    R,Bk=N[...,2],N[...,0];bg=G(cv2.erode(R,np.ones((25,25))),20);v=np.maximum(R-np.maximum(bg*1.1+6,Bk*.62+5),0)/200;lit=np.clip(v,0,1)
    if abs(la).max()>62:lit*=np.clip((G(np.maximum(road,lit),30)-.004)*200,0,1) # moonlit ice is not a town
    sharp=np.clip(G(lit,.7)**.8,0,1)
    combo=np.clip(.5+.5*water-.5*road*(1-water),0,1);L=np.clip(np.hstack([sharp,combo])*255,0,255).astype(np.uint8)
    # a country reaches a little into the sea, so the coast has no gaps
    I=ids.copy();q=(ids==0)&(land<128);src=(ids>0).astype(np.uint8)
    if src.any() and q.any():
        dist,lab=cv2.distanceTransformWithLabels(1-src,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);lut=np.zeros(lab.max()+1,np.uint8);lut[lab[src>0]]=ids[src>0];n=(dist<14)&(ids==0)&((land<128)|(dist<3));I[n]=lut[lab[n]]
    n=f'{out}/{i}_{j}';cv2.imwrite(n+'d.webp',D,[64,84]);cv2.imwrite(n+'l.webp',L,[64,82]);cv2.imwrite(n+'i.png',I,[16,9]);return sum(os.path.getsize(n+s) for s in('d.webp','l.webp','i.png'))
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True);todo=[tuple(map(int,a.split(','))) for a in sys.argv[2:]] or [(i,j) for j in range(NJ) for i in range(NI)];t=time.time();s=0;n=0
    for k,(i,j) in enumerate(todo):
        if os.path.exists(f'{out}/{i}_{j}i.png'):continue
        try:b=one(i,j,out)
        except Exception as e:print('ERR',i,j,repr(e),flush=True);continue
        s+=b;n+=b>0
        if k%20==0:print(i,j,n,s//1024,round(time.time()-t),flush=True)
    print('END',n,s//1024,round(time.time()-t),flush=True)
