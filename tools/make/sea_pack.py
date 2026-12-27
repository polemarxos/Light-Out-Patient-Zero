import json,zlib,numpy as np,cv2,os,sys,collections
L=json.load(open('L.json'));R={}
for f in('r0.txt','r1.txt'):
    for l in open(f):
        a=l.split();s,t=int(a[1]),int(a[0]);p=np.array(a[3:],float).reshape(-1,2)[::-1];R[s,t]=p # from s to t
n=len(L);miss=collections.Counter(x for s in range(n) for t in range(s+1,n) if (s,t) not in R for x in(s,t));print('unreachable',[(L[k][1][0],v) for k,v in miss.items() if v>50])
o=bytearray()
def z(v):
    v=int(v);v=(v<<1)^(v>>63);v&=0xffffffff
    while v>127:o.append(v&127|128);v>>=7
    o.append(v)
for s in range(n):
    for t in range(s+1,n):
        p=R.get((s,t))
        if p is None:z(0);continue
        z(len(p));x,y=L[s][2],L[s][3]
        for a,b in p:z(a-x);z(b-y);x,y=a,b
c=zlib.compress(bytes(o),9);print(len(o),len(c));os.makedirs('/home/claude/plague/web/a/tr',exist_ok=True);open('/home/claude/plague/web/a/tr/sea.bin','wb').write(c)
air=json.load(open('air.json'));json.dump({'air':{k:[[a[1],a[2],a[3],a[0]] for a in v] for k,v in air.items()},'port':[[a[0],a[1][0],a[2],a[3]] for a in L]},open('/home/claude/plague/web/a/tr/net.json','w'),separators=(',',':'),ensure_ascii=False)
m=np.zeros((1800,3600),np.uint8);c=np.fromfile('cost.bin',np.float32).reshape(1800,3600);im=np.dstack([np.where(c>0,90,40),np.where(c>0,50,60),np.where(c>0,20,50)]).astype(np.uint8);rng=np.random.default_rng(1);K=list(R);q=[K[i] for i in rng.integers(0,len(K),450)]
for k in q:
    p=R[k];col=tuple(int(v) for v in rng.integers(120,255,3))
    for s in(-3600,0,3600):cv2.polylines(im,[np.round((p+[s,0])*8).astype(np.int32)],False,col,2,cv2.LINE_AA,3)
cv2.imwrite('/tmp/a.jpg',im[100:1500,::]);cv2.imwrite('/tmp/b.jpg',cv2.resize(im[250:700,1650:2450],None,fx=2,fy=2))
