import json,math,os,subprocess,concurrent.futures as F,mapbox_vector_tile
CT_=None;T=json.loads(subprocess.check_output(['curl','-s','https://tiles.openfreemap.org/planet']))['tiles'][0]
import sys;sys.path.insert(0,'.')
src=open('../geo/w/tileq.py').read();os.chdir('../geo/w');exec(src[:src.index('@functools.lru_cache(24)')]);os.chdir('../../lv')
def need(cx,cy,half,z):
    n=2**z;g=np.linspace(-half,half,9);x,y=np.meshgrid(cx+g,cy+g);l,la=inv(x,y);lon=(l+11+180)%360-180;lon=np.unwrap(np.radians(lon.ravel()));lon=np.degrees(lon);la=np.clip(la.ravel(),-84,84);X=(lon+180)/360*n;Y=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n
    return [(z,a%n,b) for a in range(int(np.floor(X.min())),int(np.floor(X.max()))+1) for b in range(max(0,int(np.floor(Y.min()))),min(n-1,int(np.floor(Y.max())))+1)]
LV=((4.0,10,9),(.55,13,12))
if __name__=='__main__':
    import re;I=json.load(open('../city/caps.json'));CT_={}
    for l in list(open('../city/pack.log'))+list(open('../city/pack2.log')):
        m=re.match(r'(\w+) .*shift (-?\d+),(-?\d+)',l)
        if m and m[1] in open('../city/redo').read().split():
            k=m[1];_,_,la,lo=I[k];la-=int(m[3])/111320;lo+=int(m[2])/(111320*math.cos(math.radians(la)));x,y=[float(v) for v in fwd(np.array(lo),np.array(la))];CT_[k]=[0,0,la,lo,x,y]
    print('cities',len(CT_),flush=True)
    J=set()
    for k,c in CT_.items():
        for half,ze,zo in LV:
            for z,x,y in need(c[4],c[5],half,ze):J.add((f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg',f't/e{z}_{x}_{y}.jpg'))
            for z,x,y in need(c[4],c[5],half,zo):J.add((T.format(z=z,x=x,y=y),f't/o{z}_{x}_{y}.pbf'))
        n=2**14;fx=(c[3]+180)/360*n;fy=(1-math.asinh(math.tan(math.radians(c[2])))/math.pi)/2*n;r=2900/(40075016.7*math.cos(math.radians(c[2]))/n)
        for a in range(int(fx-r),int(fx+r)+1):
            for b in range(int(fy-r),int(fy+r)+1):J.add((f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/14/{b}/{a}.jpg',f't/e14_{a}_{b}.jpg'))
    print(len(J),flush=True)
    def g(j):
        u,f=j
        for _ in range(6):
            if os.path.exists(f):return 1
            r=subprocess.run(['curl','-s','--compressed','-m','60','-w','%{http_code}','-o',f+'.t',u],capture_output=True,text=True).stdout
            if r=='200':os.replace(f+'.t',f);return 1
            if r in('204','404'):open(f,'wb').close();return 1
        print('FAIL',u,flush=True);return 0
    with F.ThreadPoolExecutor(20) as p:
        n=0
        for i,r in enumerate(p.map(g,sorted(J))):
            n+=r
            if i%1000==0:print(i,flush=True)
    print('DONE',n,flush=True)
