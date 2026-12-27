import sys,os,json;sys.path.insert(0,'/home/claude/plague/lm');from kit import *
W='/home/claude/plague/web/a/city/';M={};B={}
def mon(k,name,la,lo,az=0,cut=40,flat=0,sink=0): # az: where the model's -z (its north) looks, degrees clockwise. cut: the houses of the map inside this circle go. flat: level the ground under it
    def d(f):M[name]=dict(k=k,la=la,lo=lo,az=az,cut=cut,flat=flat,sink=sink);B[name]=f;return f
    return d
ONION=lambda r,y,h:[(r*.72,y),(r*.95,y+h*.12),(r*1.05,y+h*.26),(r*.98,y+h*.42),(r*.70,y+h*.60),(r*.36,y+h*.76),(r*.14,y+h*.90),(0,y+h)]
DOME=lambda r,y,h,n=10:[(r*cos(pi/2*i/n),y+h*sin(pi/2*i/n)) for i in range(n+1)]
def lattice(m,H,W_,col,w,skip=None,colf=None):
    # four corner posts that lean in, crossed on every face
    P=lambda i:[(sx*W_[i],H[i],sz*W_[i]) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(len(H)-1):
        a,b=P(i),P(i+1);c=colf(H[i]) if colf else col;ww=w*max(.35,W_[i]/W_[0])
        for j in range(4):
            q=(j+1)%4;m.beam(a[j],b[j],ww*1.5,c);m.beam(b[j],b[q],ww*.8,c)
            if W_[i]>3.2:
                mi=[(np.array(a[j])+a[q])/2,(np.array(b[j])+b[q])/2];m.beam(a[j],mi[1],ww*.62,c);m.beam(a[q],mi[1],ww*.62,c)
            m.beam(a[j],b[q],ww*.6,c);m.beam(a[q],b[j],ww*.6,c)
@mon('FR','eiffel',48.85837,2.29448,45,96)
def eiffel(m):
    c='#7a6248';hw=lambda y:np.interp(y,[0,20,40,57,80,115,150,190,230,276],[62.4,52,42.5,35.3,28,20.2,14.2,9.6,6.6,4.6]);lw=lambda y:np.interp(y,[0,57,115,150],[25.5,16.5,11.5,14.2])
    H=[0,9.5,19,28.5,38,47.5,57,66.5,76,86,95.5,105.5,115,124,133,142]
    for sx in(-1,1):
        for sz in(-1,1):
            def P(y):o,l=hw(y),lw(y);i=max(0,o-l);return [(sx*o,y,sz*o),(sx*i,y,sz*o),(sx*i,y,sz*i),(sx*o,y,sz*i)]
            for y0,y1 in zip(H[:-1],H[1:]):
                a,b=P(y0),P(y1)
                for j in range(4):
                    q=(j+1)%4;w=2.0-y0*.008;m.beam(a[j],b[j],w,c);m.beam(b[j],b[q],w*.5,c);h=[(np.array(a[j])*(1-u)+np.array(b[j])*u,np.array(a[q])*(1-u)+np.array(b[q])*u) for u in(0,.5,1)]
                    for (r,s),(t,u) in zip(h[:-1],h[1:]):m.beam(r,u,w*.36,c);m.beam(s,t,w*.36,c)
                    m.beam(h[1][0],h[1][1],w*.36,c)
            m.box(sx*50,-3,sz*50,27,4.5,27,'#b8aa92',8)
    for y,w,h in((55.5,37.5,4.2),(113.5,21.8,3.6)):
        m.box(0,y,0,w*2,h,w*2,'#6d573f',2);m.box(0,y+h,0,w*2+1.5,1.1,w*2+1.5,'#86704f',2)
        if w>30:m.box(0,y+h+1,0,w*2-22,5,w*2-22,'#5a4836',1)
    for k in range(4):
        with m.at(r=k*pi/2): # the great arches between the feet
            Q=[(37.5*cos(a),14+37*sin(a)*1.05) for a in np.linspace(.06,pi-.06,25)];z=lambda y:hw(y)
            for (x0,y0),(x1,y1) in zip(Q[:-1],Q[1:]):
                m.beam((x0,y0,z(y0)),(x1,y1,z(y1)),1.5,c);f=1.11;m.beam((x0*f,14+(y0-14)*f,z(y0)),(x1*f,14+(y1-14)*f,z(y1)),1.1,c);m.beam((x0,y0,z(y0)),(x0*f,14+(y0-14)*f,z(y0)),.6,c);m.beam((x0,y0,z(y0)),(x1*f,14+(y1-14)*f,z(y1)),.4,c)
    H=[142]+list(np.linspace(150,276,20));lattice(m,H,[hw(y) for y in H],c,1.15)
    m.box(0,274,0,17,3,17,'#6d573f',2);m.box(0,277,0,12,5.5,12,'#5a4836',1);m.lathe(DOME(5,282.5,6),'#6d573f',2,seg=12);m.cyl(0,288,0,1.4,22,c,2,8,.8);m.cyl(0,310,0,.7,19,'#c8c8c8',2,6,.3);m.ball(0,330,0,.9,'#ff3020',3,8)
@mon('FR','invalides',48.85500,2.31255,0,26)
def invalides(m):
    s='#d8ccb0';m.box(0,0,0,56,27,56,s,8);m.lathe([(18,27),(18,33),(16.5,33),(16.5,47),(17.6,47),(17.6,50),(15.5,50),(15.5,58)],s,8,seg=36)
    for i in range(24):a=T*i/24;m.cyl(17*cos(a),33,17*sin(a),.9,14,'#e4dac0',0,8);m.arch(16.55*sin(a+.13),35,16.55*cos(a+.13),2.4,9,-(a+.13),'#3a3a42')
    m.lathe(DOME(15.5,58,23,14),'#d9a52c',5,seg=48,colf=lambda i,j:'#e6b63a' if j%4<2 else '#8f8f8a');m.cyl(0,80,0,3.6,10,'#e6b63a',5,14);m.lathe([(3.2,90),(1.2,95),(.4,107),(0,107)],'#e6b63a',5,seg=10)
    for r in(0,pi):
        with m.at(r=r):m.prism([(-17,28),(17,28),(17,33),(-17,33)],0,24,s,8);[m.cyl(-14+i*4,0,33.6,1,20,'#e8dfc8',0,10) for i in range(8)]
@mon('GB','bigben',51.50073,-.12463,-15,11)
def bigben(m):
    s='#c2a36c';d='#a98a56';m.box(0,0,0,13.5,4,13.5,d,8);m.box(0,4,0,12.2,51,12.2,s,8)
    for x in(-1,1):
        for z in(-1,1):m.box(x*5.9,0,z*5.9,1.7,64,1.7,'#cfb27c',0)
    for r in range(4):
        with m.at(r=r*pi/2):
            for i in range(5):m.box(-4+i*2,6,6.15,.5,48,.4,'#d2b781',0);
            for y in range(8,54,6):
                for i in range(4):m.arch(-3+i*2,y,6.12,.9,4.2,0,'#3a2f22')
            m.box(0,55,6.6,13.4,1.2,1,'#d8bd86',0);m.prism([(-5,6.4),(5,6.4),(5,6.9),(-5,6.9)],56.5,66.5,'#d9b34a',5);m.box(0,67,6.6,13.4,1.2,1,'#d8bd86',0)
            with m.at(0,61.5,7.0):
                q=[(3.6*cos(a),3.6*sin(a)) for a in np.linspace(0,T,33)]
                for a,b in zip(q[:-1],q[1:]):m.tri([[(0,0,0),(a[0],a[1],0),(b[0],b[1],0)]],'#fff4d0',4,[[(0,0,1)]*3])
                for a in range(12):m.beam((3.0*cos(a*pi/6),3.0*sin(a*pi/6),.05),(3.5*cos(a*pi/6),3.5*sin(a*pi/6),.05),.2,'#1a1a20',7)
                m.beam((0,0,.1),(1.2,1.6,.1),.35,'#101014',7);m.beam((0,0,.1),(-2.9,1.0,.1),.25,'#101014',7);m.lathe([(3.6,0),(3.95,0)],'#d9b34a',5)
            for i in range(7):m.arch(-4.2+i*1.4,69,6.25,.95,5,0,'#241c14')
    m.box(0,55,0,12.8,20.5,12.8,s,8);m.box(0,75.5,0,13.6,1.2,13.6,'#d8bd86',0);R='#4a5358'
    m.box(0,76.7,0,12.6,9,12.6,R,8,t=.52);m.box(0,85.7,0,6.8,4,6.8,'#d9b34a',5);m.box(0,89.7,0,7.2,11,7.2,R,8,t=.08);m.cyl(0,100,0,.25,5,'#d9b34a',5,6);[m.cyl(x*6,76,z*6,.7,7,'#cfb27c',0,6,.05) for x in(-1,1) for z in(-1,1)]
@mon('GB','eye',51.50330,-.11954,95,14)
def eye(m):
    c='#e9edf2';hy=71;R=60
    for r,z in((R,0),(R-2.6,-1.6),(R-2.6,1.6)):
        a=np.linspace(0,T,65)
        for p,q in zip(a[:-1],a[1:]):m.beam((r*cos(p),hy+r*sin(p),z),(r*cos(q),hy+r*sin(q),z),.62,c)
    for i in range(64):
        a=T*i/64;b=T*(i+1)/64;o=(R*cos(a),hy+R*sin(a),0);
        for z in(-1.6,1.6):m.beam(o,((R-2.6)*cos(b),hy+(R-2.6)*sin(b),z),.28,c);m.beam((0,hy,z*4),((R-2.6)*cos(a),hy+(R-2.6)*sin(a),z),.12,'#d5dbe2')
        if i%2==0:m.ball((R+3)*cos(a),hy+(R+3)*sin(a),0,2.1,'#a9c4d8',6,12,ry=1.9)
    with m.at(0,hy,0):
        a=np.linspace(0,T,17);[m.quad((1.7*cos(p),1.7*sin(p),-8),(1.7*cos(q),1.7*sin(q),-8),(1.7*cos(q),1.7*sin(q),14),(1.7*cos(p),1.7*sin(p),14),c,2) for p,q in zip(a[:-1],a[1:])]
    for x in(-26,26):m.beam((x,0,26),(0,hy,11),2.4,c)
    for x in(-12,12):m.beam((x,0,48),(0,hy,13),.4,'#c8ced6')
    m.box(0,0,2,100,3.2,14,'#8d9298',0)
@mon('IT','colosseum',41.8902,12.4922,-20,100,1)
def colosseum(m):
    s='#c9ad84';ax,az_=94,78;n=80;E=lambda r,a:((ax-r)*cos(a),(az_-r)*sin(a));full=lambda i:18<i<66 # the outer wall stands on one side only
    def ring(r,y0,y1,d,i,c=s):
        a,b=T*i/n,T*(i+1)/n;P=[E(r,a),E(r,b),E(r+d,b),E(r+d,a)];m.prism(P,y0,y1,c,8)
    for i in range(n):
        a,b=T*i/n,T*(i+1)/n;out_=n//2<=i<n-4 or i>=n//2-3 and i<n//2;r0=0 if out_ else 13;lv=[(0,10.5),(11.6,21),(22.2,32)] if out_ else [(0,10.5),(11.6,19.5)];mid=(a+b)/2
        for y0,y1 in lv:
            for u in((0,.17),(.83,1)):p,q=a+(b-a)*u[0],a+(b-a)*u[1];m.prism([E(r0,p),E(r0,q),E(r0+4,q),E(r0+4,p)],y0,y1,s,8)
            m.prism([E(r0,a),E(r0,b),E(r0+4,b),E(r0+4,a)],y1-2.2,y1+1.2,s,8);ring(r0+5,y0,y1,.5,i,'#5c4a36');p=E(r0-.5,a);m.cyl(p[0],y0,p[1],.75,y1-y0-.6,'#d6bd95',0,8)
            for q0,q1,h in((.17,.33,1.6),(.67,.83,1.6)):p,q=a+(b-a)*q0,a+(b-a)*q1;m.prism([E(r0+.2,p),E(r0+.2,q),E(r0+4,q),E(r0+4,p)],y1-2.2-h,y1-2,s,8)
        if out_:
            ring(0,33.2,47,3.2,i);ring(-.7,46.5,48.5,4.2,i,'#d6bd95')
            if i%2:p=E(-.05,mid);m.arch(p[0],38,p[1],2.2,3.4,atan2(p[0]*az_/ax,p[1]*ax/az_)*-1,'#241c14')
        for k in range(9):ring(16+k*3.6,0,(20 if not out_ else 27)-k*2.7*(1 if i%7 else .8),3.6,i,'#b99c74' if k%2 else '#a88b66')
    for i in range(9):x=-30+i*7.5;l=sqrt(max(0,1-(x/44)**2))*25;m.box(x,0,0,1.2,3.5,l*2,'#9c8260',8)
    m.lathe([(46,.3),(0,.3)],'#7d6a50',8,seg=40,ez=.62)
@mon('IT','vittoriano',41.89460,12.48310,-17.4,66)
def vittoriano(m):
    s='#eeeae0';m.box(0,0,20,118,16,60,s,8);m.box(0,0,-24,60,9,40,s,8);[m.box(0,i*1.6,-50+i*3.6,44,1.6,8,s,8) for i in range(10)];m.box(0,16,28,112,12,34,s,8)
    a=np.linspace(-.52,.52,17)
    for q in a:m.cyl(sin(q)*92,28,100-cos(q)*92,1.35,15,'#f6f3ea',0,12)
    for p,q in zip(a[:-1],a[1:]):P=[(sin(p)*94,100-cos(p)*94),(sin(q)*94,100-cos(q)*94),(sin(q)*82,100-cos(q)*82),(sin(p)*82,100-cos(p)*82)];m.prism(P,43,49,s,8);P2=[(sin(p)*85,100-cos(p)*85),(sin(q)*85,100-cos(q)*85),(sin(q)*82,100-cos(q)*82),(sin(p)*82,100-cos(p)*82)];m.prism(P2,28,43,'#cfc8b8',8)
    for x in(-1,1):m.box(x*50,28,22,17,24,20,s,8);m.box(x*50,52,22,9,3,8,'#3e4a3c',2);[m.ball(x*50+q,57,18,1.4,'#3e4a3c',2,8,ry=2.6) for q in(-3,-1,1,3)]
    m.box(0,9,-20,8,9,14,s,8);m.box(0,18,-20,2.2,3.4,7,'#b08a3a',5);m.ball(0,24,-20,1.3,'#b08a3a',5,8,ry=2.6)
@mon('GR','parthenon',37.97153,23.72657,-13,42,1)
def parthenon(m):
    s='#e2cfa6';L,D=69.5,30.9
    for i in range(3):m.box(0,i*.55-1.2,0,L+2.8-i*1.4,.55+(1.2 if i==0 else 0),D+2.8-i*1.4,s,8)
    y0=.5;h=10.4;xs=np.linspace(-L/2+1.1,L/2-1.1,17);zs=np.linspace(-D/2+1.1,D/2-1.1,8)
    def col(x,z,H=h):m.lathe([(.96,y0),(.93,y0+H*.4),(.74,y0+H*.93),(1.15,y0+H*.98),(1.15,y0+H)] if H==h else [(.96,y0),(.93,y0+H*.8),(0,y0+H*.8)],s,8,x,z,14)
    miss={(1,8),(1,9),(1,10)}
    for a in(0,1):
        for i,x in enumerate(xs):col(x,(-1,1)[a]*(D/2-1.1),h if (a,i) not in miss else 4+i%3*2)
    for x in(-1,1):[col(x*(L/2-1.1),z) for z in zs[1:-1]];[col(x*(L/2-5.4),z*.72) for z in zs[1:-1]]
    e=y0+h
    for x in(-1,1):
        m.box(x*(L/2-1.1),e,0,2.1,3.3,D,s,8);m.box(x*(L/2-1.1),e+3.2,0,2.9,.5,D+1.4,'#ead9b4',0);X=x*(L/2-1.1)
        for z0,z1,f in((-1,-.42,1),(.5,1,1)):
            z0*=D/2;z1*=D/2;H=lambda z:max(.3,(1-abs(z)/(D/2+.7))*3.6);P=[(z0,e+3.7),(z1,e+3.7),(z1,e+3.7+H(z1)),(z0,e+3.7+H(z0))];[m.quad((X+q,P[0][1],P[0][0]),(X+q,P[1][1],P[1][0]),(X+q,P[2][1],P[2][0]),(X+q,P[3][1],P[3][0]),s,8) for q in(-.8,.8)];m.quad((X-1.2,P[3][1],P[3][0]),(X-1.2,P[2][1],P[2][0]),(X+1.2,P[2][1],P[2][0]),(X+1.2,P[3][1],P[3][0]),'#ead9b4',0)
        for i in range(15):m.box(X+x*1.08,e+1.35,-D/2+1.1+i*2.05,.25,1.4,.75,'#efe0bd',0)
    for z in(-1,1):
        for a,b in(((-.5,.5),) if z<0 else ((-.5,-.03),(.17,.5))):m.box((a+b)/2*L,e,z*(D/2-1.1),(b-a)*L,3.3,2.1,s,8);m.box((a+b)/2*L,e+3.2,z*(D/2-1.1),(b-a)*L,.5,2.9,'#ead9b4',0);[m.box(x,e+1.35,z*(D/2-.05),.75,1.4,.25,'#efe0bd',0) for x in np.arange(a*L+1,b*L,2.05)]
    for a,b,H in((-.36,-.12,9),(-.12,.05,5),(.12,.34,7.5)):[m.box((a+b)/2*L,y0,z*9.6,(b-a)*L,H,1.2,'#d3bd92',8) for z in(-1,1)]
    m.box(-.36*L,y0,0,1.3,9,19,'#d3bd92',8);m.box(.34*L,y0,-5,1.3,8,9,'#d3bd92',8);m.arch(-.36*L-.7,y0,0,4.5,8.5,pi/2,'#2a2119')
@mon('GR','erechtheion',37.97207,23.72656,-13,30,1)
def erechtheion(m):
    s='#dcc79d';m.box(0,-1,0,25,2,13.5,s,8);m.box(0,1,0,23,7,11.4,s,8);m.box(0,8,0,24,1.4,12.4,'#e8d6ae',8);[m.cyl(11.9,1,-5+i*2,.42,7,'#ecdcb6',0,10) for i in range(6)];m.box(-6.5,-1,8.6,6,3.2,4,s,8);m.box(-6.5,4.4,8.6,6.2,.9,4.2,'#e8d6ae',8);[m.lathe([(.42,2.2),(.3,3.2),(.34,3.6),(.18,3.85),(.3,4.1),(.3,4.4)],'#ead9b4',0,-8.8+i*1.5,10,8) for i in range(4)];m.box(-7,-1,-9.5,11,1.4,7,s,8);[m.cyl(-11.2+i*2.8,.4,-12,.45,7.4,'#ecdcb6',0,10) for i in range(4)];m.box(-7,7.8,-9.5,11.4,1.3,7,'#e8d6ae',8)
@mon('RU','basil',55.75252,37.62309,0,34)
def basil(m):
    b='#a5382a';w='#efe6d6';m.box(0,0,0,58,5,58,'#e2d6c2',8);m.box(0,5,0,48,4,48,b,8)
    for i in range(20):[m.arch(-23+i*2.4,.4,z,1.6,4,0 if z>0 else pi,'#3a2018') for z in(29.1,-29.1)]
    m.prism(m.ngon(0,0,8.2,8,pi/8),9,30,b,8);[m.lathe([(8.6-k*.7,30+k*2.2),(8.9-k*.7,31+k*2.2),(7.2-k*.7,32.2+k*2.2)],w if k%2 else '#3f7d4f',9,seg=8) for k in range(3)];m.prism(m.ngon(0,0,6.2,8,pi/8),36,42,b,8);m.lathe([(6.6,42),(5.9,44),(2.2,57)],b,9,seg=8,colf=lambda i,j:'#a5382a' if (i+j)%2 else '#d9b45a');m.cyl(0,57,0,1.5,3,w,9,8);m.lathe(ONION(2.3,60,6),'#e0ac34',5,seg=16);m.beam((0,65.5,0),(0,69,0),.22,'#e0ac34',5);m.beam((-.9,67.8,0),(.9,67.8,0),.2,'#e0ac34',5)
    D=[(19,0,5.4,33,('#2f7d4a','#e2c14a')),(-19,0,5.4,33,('#b5342c','#e9e2d2')),(0,19,5.4,34,('#2b63a8','#f0ead8')),(0,-19,5.4,34,('#1f6f5c','#d98a2e')),(13.5,13.5,3.7,25,('#c2382e','#3f9a5a')),(-13.5,13.5,3.7,25,('#e3b63c','#2e7a4c')),(13.5,-13.5,3.7,25,('#3a74b8','#e9e2d2')),(-13.5,-13.5,3.7,25,('#8a2f6a','#e6c65a')),(24,-22,3,22,('#3f9a5a','#f0e4c0'))]
    for x,z,r,h,(c1,c2) in D:
        m.prism([(x+p*1.05,z+q*1.05) for p,q in m.ngon(0,0,r,8,pi/8)],5,h-9,b,8);m.lathe([(r*1.15,h-9),(r*1.15,h-8),(r*.85,h-6.5),(r*.72,h-6),(r*.72,h)],w,9,x,z,16);[m.arch(x+r*1.0*sin(a),h-18,z+r*1.0*cos(a),1.5,6,-a,'#3a2018') for a in np.arange(8)*pi/4]
        tw=(1 if x>=0 else -1);m.lathe(ONION(r*1.02,h,r*2.7),c1,9,x,z,24,colf=lambda i,j,tw=tw,c1=c1,c2=c2:c1 if ((j+i*2*tw)//3)%2 else c2);y=h+r*2.7;m.beam((x,y-.4,z),(x,y+2.6,z),.2,'#e0ac34',5);m.beam((x-.7,y+1.7,z),(x+.7,y+1.7,z),.18,'#e0ac34',5)
@mon('RU','spasskaya',55.75255,37.62140,65,12)
def spasskaya(m):
    b='#9c3a2c';w='#f1ece0';m.box(0,0,0,18,28,14,b,8);m.box(0,28,0,18.6,2,14.6,w,9);m.box(0,30,0,12,12,12,b,8);m.box(0,42,0,12.6,1.2,12.6,w,9)
    for r in range(4):
        with m.at(r=r*pi/2):
            with m.at(0,36.3,6.1):q=[(3*cos(a),3*sin(a)) for a in np.linspace(0,T,25)];[m.tri([[(0,0,0),(a[0],a[1],0),(c[0],c[1],0)]],'#15161c',7,[[(0,0,1)]*3]) for a,c in zip(q[:-1],q[1:])];[m.beam((2.3*cos(a*pi/6),2.3*sin(a*pi/6),.06),(2.8*cos(a*pi/6),2.8*sin(a*pi/6),.06),.22,'#e6bb4a',4) for a in range(12)];m.beam((0,0,.1),(1.9,1,.1),.22,'#e6bb4a',4);m.beam((0,0,.1),(-.7,1.6,.1),.28,'#e6bb4a',4);m.lathe([(3,.0),(3.3,.0)],'#e6bb4a',5)
            [m.cyl(-8+i*4,30,7 if r%2==0 else 9,.4,4,w,9,6,.05) for i in range(5) if r%2==0]
            [m.arch(-2.4+i*2.4,45,4.05,1.5,5.4,0,'#2a1812') for i in range(3)]
    m.arch(0,0,7.1,5,9,0,'#1c120e');m.arch(0,0,-7.1,5,9,pi,'#1c120e');m.prism(m.ngon(0,0,4.6,8,pi/8),43,53,w,9);m.lathe([(5,53),(1.3,67),(1,67),(1,68)],'#3d6b4e',9,seg=8);m.ball(0,69.8,0,1.6,'#e02420',3,5)
@mon('TR2','sophia',41.00850,28.98000,35,52,1)
def sophia(m):
    s='#c98f72';g='#8d979c';p='#d9a486';m.box(0,0,0,82,16,72,s,8);m.box(0,16,0,76,3,58,g,2);m.box(0,16,0,38,20,72,p,8);m.box(0,16,0,40,24,40,p,8)
    for x in(-1,1):m.lathe(DOME(17,30,16),g,2,x*17,0,32);m.lathe([(17,14),(17,30)],p,8,x*17,0,32);[m.lathe(DOME(7,22,8),g,2,x*31,z,20) or m.lathe([(7,14),(7,22)],p,8,x*31,z,20) for z in(-14,14)]
    for x in(-1,1):[m.box(x*14,0,z*32,9,35,14,s,8,t=.86) for z in(-1,1)]
    m.lathe([(18.5,39),(18.5,45),(17,45)],p,8,seg=40);[m.arch(18.55*sin(a),40.5,18.55*cos(a),1.5,4,-a,'#f3c66a' if i%3==0 else '#2a211c',k=7) for i,a in enumerate(np.linspace(0,T,40,endpoint=False))];m.lathe(DOME(17,45,11.5,12),g,2,seg=40,colf=lambda i,j:'#97a1a6' if j%2 else '#868f95');m.beam((0,56,0),(0,61,0),.4,'#d9a52c',5)
    for r in(0,pi):
        with m.at(r=r):[m.arch(-12+i*4,20+(4 if 1<i<5 else 0),20.1,2.2,6,0,'#2a211c') for i in range(7)];[m.arch(-36+i*6,4,36.1,2.6,7,0,'#2a211c') for i in range(13)]
    for x,z,b in((-45,-38,'#a86a50'),(-45,38,'#dcd4c6'),(45,-38,'#dcd4c6'),(45,38,'#dcd4c6')):m.box(x,0,z,7,16,7,b,8);m.lathe([(2.7,16),(2.4,42),(3.7,43),(3.7,44.3),(2.1,44.3),(2.0,54),(2.6,54.5),(0,68)],b,8,x,z,14);m.beam((x,67,z),(x,71,z),.25,'#d9a52c',5)
@mon('TR2','bluemosque',41.00540,28.97680,-45,50,1)
def bluemosque(m):
    s='#c9cbc8';g='#7f8d98';m.box(0,0,8,64,14,64,s,8);m.box(0,0,-52,66,9,56,s,8);m.box(0,9,-52,50,.4,40,'#b9b4a8',0);[m.lathe(DOME(3.2,9,2.8,5),g,2,x,-52+z,12) for x in np.arange(-29,30,7.2) for z in(-24,24)];[m.lathe(DOME(3.2,9,2.8,5),g,2,x,-52+z,12) for x in(-29,29) for z in np.arange(-17,18,7)]
    m.box(0,14,8,44,10,44,s,8)
    with m.at(0,0,8):
        for r in range(4):
            with m.at(r=r*pi/2):m.lathe([(11,18),(11,24)],s,8,0,16,24);m.lathe(DOME(11,24,10),g,2,0,16,24);[m.arch(-24+i*6,4,32.1,2.4,6,0,'#2b2a2c') for i in range(9)];m.lathe([(4.6,14),(4.6,19)],s,8,22,22,14);m.lathe(DOME(4.6,19,4.6),g,2,22,22,14)
        m.lathe([(13,24),(13,31)],s,8,seg=32);[m.arch(13.05*sin(a),25.5,13.05*cos(a),1.3,4,-a,'#2b2a2c') for a in np.linspace(0,T,28,endpoint=False)];m.lathe(DOME(12.4,31,12),g,2,seg=36);m.beam((0,42.5,0),(0,47,0),.4,'#d9a52c',5);[m.lathe([(2.2,14),(2.2,33),(0,38)],s,8,x*14.5,z*14.5,10) for x in(-1,1) for z in(-1,1)]
    for x,z,n in((-34,-24,3),(34,-24,3),(-34,42,3),(34,42,3),(-35,-81,2),(35,-81,2)):
        P=[(2.3,0),(2.1,18)];y=18
        for i in range(n):y+=9;P+=[(1.9,y),(3,y+1),(3,y+2),(1.8,y+2)]
        P+=[(1.6,y+10),(2.1,y+10.4),(0,y+22)];m.lathe(P,'#d6d8d4',8,x,z,12)
@mon('US2','empire',40.74844,-73.98566,29,62)
def empire(m):
    s='#b9b1a2'
    for a,b,y0,y1 in((57,129,0,25),(50,98,25,85),(46,86,85,105),(42,72,105,280),(38,62,280,300),(34,52,300,320)):m.box(0,y0,0,b,y1-y0,a,s,1)
    m.box(0,320,0,32,12,24,s,1);m.lathe([(8.5,332),(8.2,362),(9,362),(9,366),(6,371),(4,377),(2.2,381)],'#c8ccd0',1,seg=20);[m.box(8.8*cos(a),332,8.8*sin(a),2.4,32,2.4,'#d0d3d6',2,r=a,t=.6) for a in np.arange(4)*pi/2];m.cyl(0,381,0,1.6,28,'#a8acb0',2,8,1);m.cyl(0,409,0,.8,34,'#a8acb0',2,6,.25);m.ball(0,443,0,1.1,'#ff3020',3,8)
@mon('US2','chrysler',40.75165,-73.97530,29,36)
def chrysler(m):
    s='#c4c2be';m.box(0,0,0,60,60,60,s,1);m.box(0,60,0,48,50,40,s,1);m.box(0,110,0,33,105,33,s,1);m.box(0,215,0,30,22,30,s,1);g='#d6dbe0'
    for k in range(7):
        w=15-k*1.75;y=232+k*6.2
        for r in range(4):
            with m.at(r=r*pi/2):
                a=np.linspace(0,pi,13);P=[(w*cos(t),y+w*1.15*sin(t)) for t in a];[m.tri([[(0,y,w),(p[0],p[1],w),(q[0],q[1],w)]],g,2,[[(0,.1,1)]*3]) for p,q in zip(P[:-1],P[1:])];[m.quad((p[0],p[1],w),(q[0],q[1],w),(q[0],q[1],-w*0),(p[0],p[1],-w*0),g,2) for p,q in zip(P[:-1],P[1:])];[m.tri([[(w*.80*cos(t-.12),y+w*.92*sin(t-.12),w+.1),(w*.80*cos(t+.12),y+w*.92*sin(t+.12),w+.1),(w*.98*cos(t),y+w*1.12*sin(t),w+.1)]],'#ffe9a8',4,[[(0,0,1)]*3]) for t in a[1:-1:2]]
    m.lathe([(4.4,270),(2.2,284),(.9,300),(.25,319),(0,319)],g,2,seg=8)
@mon('US','washington',38.88948,-77.03524,0,30,1)
def washington(m):
    s='#e8e4da';m.box(0,0,0,16.8,46,16.8,'#ece8de',8,t=(16.8-1.77)/16.8);m.box(0,46,0,15.03,106.5,15.03,s,8,t=10.5/15.03);m.box(0,152.5,0,10.5,16.8,10.5,'#efebe2',8,t=.01);[m.box(10*0+44*cos(a),0,44*sin(a),.15,11,.15,'#c8c8c8',2) for a in np.linspace(0,T,50,endpoint=False)];m.lathe([(41,0),(40,.2),(0,.2)],'#cfc8ba',8,seg=48)
@mon('AU2','opera',-33.85678,151.21530,2,105,1)
def opera(m):
    w='#f4f1e6';c='#b79a80';m.prism([(-55,85),(55,85),(58,20),(48,-70),(20,-98),(-20,-98),(-48,-70),(-58,20)],-3,8,c,8);m.prism([(-50,60),(50,60),(48,10),(40,-60),(-40,-60),(-48,10)],8,13,c,8);[m.box(0,-2+i*1,86-i*2.2,96,1,6,c,8) for i in range(9)]
    def shell(x,z,h,L,Wd,d,y0=12): # d=-1 opens to the north, 1 to the south
        n,q=14,12;fz=z+d*L*.36
        def ridge(u):t=u*pi*.5;return A(x,y0+h*sin(t)**.92,z-d*L*.62+d*L*(1-cos(t))*1.12)
        for sx in(-1,1):
            F=A(x+sx*Wd/2,y0,fz-d*L*.12);G=np.zeros((n+1,q+1,3))
            for i in range(n+1):
                R=ridge(i/n);
                for j in range(q+1):v=j/q;p=F*(1-v)+R*v;p=p+A(sx*Wd*.20*sin(pi*v)*(1-.3*v),h*.16*sin(pi*v)*(i/n*.6+.4),0);G[i,j]=p
            N=np.zeros_like(G);du=np.gradient(G,axis=0);dv=np.gradient(G,axis=1);N=np.cross(du,dv);N*=np.sign((N*A(sx,.6,0)).sum(2,keepdims=True)+1e-9)
            t=[];nn=[];cc=[]
            for i in range(n):
                for j in range(q):t+=[[G[i,j],G[i+1,j],G[i+1,j+1]],[G[i,j],G[i+1,j+1],G[i,j+1]]];nn+=[[N[i,j],N[i+1,j],N[i+1,j+1]],[N[i,j],N[i+1,j+1],N[i,j+1]]];k=hexc(w if i%2 else '#e9e4d4');cc+=[k,k]
            m.tri(t,np.array(cc,float),9,nn);R=ridge(1);m.tri([[tuple(F),tuple(R),(x,y0,fz-d*L*.12)]],'#3c4a58',6)
            P=[F*(1-v)+ridge(1)*v+A(sx*Wd*.20*sin(pi*v)*(1-.3*v),h*.16*sin(pi*v),0) for v in np.linspace(0,1,13)];mid=A(x,y0,fz-d*L*.05);[m.tri([[tuple(mid),tuple(a),tuple(b)]],'#46586a',6) for a,b in zip(P[:-1],P[1:])];[m.beam(a,b,1.1,w,9) for a,b in zip(P[:-1],P[1:])]
    for x,k,r in((-24,1,.10),(25,.86,-.10)):
        with m.at(x,0,0,r):shell(0,-52,31*k,36,33*k,-1);shell(0,-24,55*k,46,42*k,-1);shell(0,10,42*k,40,40*k,-1);shell(0,40,26*k,30,34*k,1)
    with m.at(-44,0,66,.2):shell(0,-4,13,16,15,-1,9);shell(0,9,11,14,14,1,9)
@mon('AU2','harbour',-33.85228,151.21075,28,1)
def harbour(m):
    c='#6f7a80';S=251.5;N=28;xs=np.linspace(-S,S,N+1);top=lambda x:57+(134-57)*(1-(abs(x)/S)**2.1);bot=lambda x:4+(116-4)*(1-(x/S)**2)
    with m.at(r=pi/2):
        for z in(-15,15):
            for a,b in zip(xs[:-1],xs[1:]):m.beam((a,top(a),z),(b,top(b),z),2.6,c);m.beam((a,bot(a),z),(b,bot(b),z),3.2,c);m.beam((a,bot(a),z),(a,top(a),z),1.3,c);(m.beam((a,top(a),z),(b,bot(b),z),1.2,c) if a<0 else m.beam((a,bot(a),z),(b,top(b),z),1.2,c));m.beam((a,53,z*1.4),(a,bot(a),z),.8 if bot(a)>53 else 1.2,c)
        for a in xs:m.beam((a,top(a),-15),(a,top(a),15),1.1,c);m.beam((a,bot(a),-15),(a,bot(a),15),1.3,c)
        for a,b in zip(xs[:-1],xs[1:]):m.beam((a,top(a),-15),(b,top(b),15),.7,c);m.beam((a,top(a),15),(b,top(b),-15),.7,c)
        m.box(0,50.5,0,1000,3,46,'#4c5054',2);m.box(0,53.5,0,1000,.3,43,'#3c3e42',0);[m.box(0,53.5,z,1000,1.6,.5,'#8b9298',2) for z in(-23,23)]
        for x in(-1,1):
            for z in(-1,1):m.box(x*268,-4,z*25,18,56,13,'#b7a88e',8);m.box(x*268,52,z*25,15,37,11,'#c2b49a',8,t=.82)
            for i in range(5):m.box(x*(310+i*42),-6,0,6,57,34,'#a99c86',8,t=.9)
@mon('MY','petronas',3.15785,101.71170,-40.5,95)
def petronas(m):
    g='#b8c4cc'
    for x in(-1,1):
        star=lambda r,a0=0:[(r*(1 if i%2==0 else .86)*cos(a0+T*i/16),r*(1 if i%2==0 else .86)*sin(a0+T*i/16)) for i in range(16)];X=x*54
        with m.at(X,0,0):
            for r,y0,y1 in((28,0,30),(23.5,30,235),(21.5,235,287),(18.6,287,325),(15,325,352),(11.5,352,372)):m.prism(star(r),y0,y1,g,1);m.lathe([(r*.98,y1-1),(r*1.03,y1),(r*.9,y1+.6)],'#e2e8ec',2,seg=16)
            m.lathe([(9.5,372),(8.5,380),(5.5,390),(3.4,396),(3.2,404),(1.6,412),(1.4,430),(2.3,432),(1.4,434),(.4,452),(0,452)],'#d6dde2',2,seg=16);m.ball(0,452,0,1,'#ff3020',3,8);m.cyl(x*4,0,34,11.5,190,g,1,20)
    m.box(0,170,0,64,8,5,'#c4ced4',1);[m.beam((x*2,170,0),(x*31,128,0),1.4,'#d6dde2') for x in(-1,1)];m.box(0,0,0,176,22,80,'#a8a49c',1)
@mon('AE2','burj',25.19720,55.27437,10,95)
def burj(m):
    g='#aebcc6';L=[0,0,0];ys=[0,70,95,120,150,175,200,235,260,290,320,345,375,405,430,455,480,505,530,555,575]
    ln=[[52,46,40,35,30,25,19],[52,47,42,36,31,26,20],[52,48,43,38,33,28,21]];top=[[90,175,262,345,432,505,560],[118,202,290,375,458,528,575],[148,235,318,405,482,548,585]]
    for k in range(3):
        with m.at(r=T*k/3):
            y=0
            for l,t in zip(ln[k],top[k]):m.box(l/2,y,0,l,t-y,15.5-(52-l)*.12,g,1);m.cyl(l,y,0,(15.5-(52-l)*.12)/2,t-y,g,1,14);m.lathe([((15.5-(52-l)*.12)/2,t),(0,t+2)],'#dfe6ea',2,l,0,14);y=t-1
    m.prism(m.ngon(0,0,13,6),0,600,g,1);m.lathe([(11,600),(9.5,600),(9.5,640),(7.6,640),(7.6,676),(5.6,676),(5.6,712),(3.8,712),(3.6,745),(2.2,745),(1.8,790),(.6,828),(0,828)],'#cdd7de',2,seg=14);m.ball(0,828,0,1.5,'#ff3020',3,8);m.lathe([(90,.3),(0,.3)],'#c8bfae',8,seg=40)
@mon('CA2','cntower',43.64257,-79.38706,0,38)
def cntower(m):
    s='#b9b6ae'
    m.prism(m.ngon(0,0,10,6),0,335,s,9,m.ngon(0,0,6,6))
    for k in range(3):
        with m.at(r=T*k/3):m.quad((4,0,-3.4),(33,0,-2.4),(6,335,-1.6),(3,335,-1.8),s,9);m.quad((33,0,2.4),(4,0,3.4),(3,335,1.8),(6,335,1.6),s,9);m.quad((33,0,-2.4),(33,0,2.4),(6,335,1.6),(6,335,-1.6),s,9)
    m.lathe([(7,330),(15,335),(21,338),(22.5,341),(22.5,344),(20,345),(20,349),(17,350),(17,356),(12,357),(8,361),(5,361),(4.2,442)],'#dcdcd8',9,seg=36);m.lathe([(20.1,345.2),(20.1,348.8)],'#5a6a78',1,seg=36);m.lathe([(17.1,350.4),(17.1,355.6)],'#5a6a78',1,seg=36);m.lathe([(4.2,442),(7.5,446),(7.5,450),(4,454),(2.4,454),(2.2,490),(1.4,490),(1.2,525),(.5,553),(0,553)],'#e4e4e0',9,seg=16,colf=lambda i,j:'#d8d8d4' if i<8 else '#c23a2e');m.ball(0,553,0,1.1,'#ff3020',3,8)
@mon('DE','fernsehturm',52.52082,13.40945,0,30)
def fernsehturm(m):
    s='#c6c2ba';m.lathe([(16,0),(10,12),(8.2,40),(6.6,120),(5.2,200)],s,9,seg=28);m.ball(0,216,0,16,'#aeb6bc',6,36,colf=lambda i,j:'#c3cad0' if (i+j)%2 else '#98a2aa');m.lathe([(16.2,207),(16.6,210)],'#ffd98a',4,seg=36);m.lathe([(5,231),(4.4,250),(3,250),(3,285),(2.1,285),(2.1,320),(1.2,320),(1.1,350),(.4,368),(0,368)],'#e8e8e4',9,seg=14,colf=lambda i,j:'#d8d5ce' if i<2 else '#c8372c' if (i//2)%2 else '#efefec');m.ball(0,368,0,1,'#ff3020',3,8)
    for k in range(6):
        with m.at(r=T*k/6):m.prism([(12,-9),(34,0),(12,9)],0,7,'#b9b4aa',8)
@mon('DE','brandenburg',52.51628,13.37770,0,36,1)
def brandenburg(m):
    s='#d5c39e'
    with m.at(r=pi/2):
        for x in(-27.4,-16.6,-6.2,6.2,16.6,27.4):
            for z in(-4.9,4.9):m.lathe([(1.15,0),(1.15,.6),(.92,.8),(.82,12.4),(1.15,13),(1.15,13.6)],s,8,x,z,14)
            m.box(x,0,0,1.5,13.6,8.4,'#c6b48e',8)
        m.box(0,13.6,0,62.5,3,11.8,s,8);m.box(0,16.6,0,63.6,.7,13,'#e2d3b2',0);m.box(0,17.3,0,34,3.4,10.5,s,8);m.box(0,20.7,0,35,.6,11.4,'#e2d3b2',0);g='#4f8a78'
        m.box(0,21.3,1,3,1.6,3,g,9);[m.ball(-2.7+i*1.8,23,-2.2,.55,g,9,8,ry=1.0) or m.ball(-2.7+i*1.8,24.3,-3.4,.3,g,9,8,ry=.7) or m.box(-2.7+i*1.8,21.3,-2.2,.4,1.3,1.8,g,9) for i in range(4)];m.lathe([(.8,22.9),(.5,24.3),(.35,25.2),(0,25.9)],g,9,0,1,10);m.beam((.9,22.9,1),(.9,27.5,1),.15,g,9);[m.beam((0,24.6,1.2),(x*1.8,26.2,1.8),.35,g,9) for x in(-1,1)]
        for x in(-1,1):m.box(x*41,0,2,18,8.5,20,s,8);[m.cyl(x*41-7.5+i*5,0,-8.6,.6,7,'#e2d3b2',0,10) for i in range(4)]
@mon('JP','tokyotower',35.65858,139.74543,30,50)
def tokyotower(m):
    H=[0,18,36,52,67,81,94,106,117,127,136,145]+list(np.linspace(155,250,13));hw=lambda y:np.interp(y,[0,20,45,80,120,145,200,250],[44,34,25,17,11.5,9,5.6,3.4]);lattice(m,H,[hw(y) for y in H],0,1.7,colf=lambda y:'#e2502a' if y<60 or 94<=y<117 or 170<y<200 or y>225 else '#f0ede6')
    m.box(0,145,0,27,4,27,'#f0ede6',1);m.box(0,149,0,28,5,28,'#f6f4ee',1);m.box(0,248,0,12,6,12,'#f0ede6',1);H=list(np.linspace(254,300,8));lattice(m,H,[2.2-.12*i for i in range(8)],'#f0ede6',.9);m.cyl(0,300,0,.9,33,'#e2502a',2,8,.3);m.ball(0,333,0,1,'#ff3020',3,8);m.box(0,0,0,62,16,62,'#b7b2a8',1)
@mon('TW','taipei101',25.03396,121.56447,0,60)
def taipei101(m):
    g='#7fa394';m.box(0,0,0,63,113,63,g,1,t=.80);y=113
    for k in range(8):m.box(0,y,0,46,32.5,46,g,1,t=1.16);m.box(0,y+32.5,0,55,1.6,55,'#a9c2b6',2);[m.box(sx*24,y+27,sz*24,5,6,5,'#c3cfc8',2) for sx in(-1,1) for sz in(-1,1)];y+=33.8
    m.box(0,y,0,38,24,38,g,1,t=.92);m.box(0,y+24,0,26,16,26,g,1,t=.85);m.box(0,y+40,0,16,14,16,'#9db8ac',1,t=.7);m.lathe([(5,y+54),(4,y+72),(2.4,y+80),(1.6,y+100),(.4,508),(0,508)],'#cfd8d2',2,seg=10);m.ball(0,508,0,1.2,'#ff3020',3,8);m.box(62,0,0,66,38,100,'#a7a79f',1)
@mon('EG4','giza',29.97700,31.13250,0,900)
def giza(m):
    def pyr(x,z,b,h,c,cap=None):
        n=int(h/2.9);[m.box(x,h*i/n,z,b*(1-i/n),h/n,b*(1-i/n),c if i%3 else '#b89c70',8) for i in range(n-1)]
        if cap:m.box(x,h*(1-cap),z,b*cap*1.12,h*cap,b*cap*1.12,'#d9cdb2',8,t=.01)
    dx=lambda lo:(lo-31.13250)*96440;dz=lambda la:-(la-29.97700)*110850
    pyr(dx(31.13420),dz(29.97938),230,139,'#c4a878');pyr(dx(31.13083),dz(29.97605),215,137,'#c9ae80',.24);pyr(dx(31.12826),dz(29.97255),103,62,'#bb9f72');[pyr(357,q,46,28,'#b59a6e') for q in(-208,-153,-98)];[pyr(dx(31.12826)+q,dz(29.97255)+92,40,24,'#b59a6e') for q in(-48,0,48)]
    with m.at(dx(31.13760),0,dz(29.97527),0):
        s='#c7a970';m.box(-6,0,0,52,9,14,s,8,t=.86);m.lathe(DOME(8,8,5,6),s,8,-26,0,14);[m.box(32,0,z,26,4,4.5,s,8) for z in(-7,7)];m.box(17,0,0,12,13,11,s,8,t=.8);m.ball(19,16.5,0,3.6,s,8,14,ry=4.4);m.prism([(13,-6),(19,-5.4),(19,5.4),(13,6)],11,20.5,s,8,[(15,-3),(19,-3),(19,3),(15,3)])
@mon('IN11','taj',27.17502,78.04215,0,190,1)
def taj(m):
    w='#efece4';d='#d6d0c4';m.box(0,-2,0,300,3.2,112,'#b5654a',8);m.box(0,1.2,0,95,6,95,w,8);q=28.5;ch=8;P=[(-q+ch,-q),(q-ch,-q),(q,-q+ch),(q,q-ch),(q-ch,q),(-q+ch,q),(-q,q-ch),(-q,-q+ch)];m.prism(P,7.2,31,w,9);m.prism([(a*1.01,b*1.01) for a,b in P],30.2,32,'#e4dfd4',9)
    for r in range(4):
        with m.at(r=r*pi/2):
            m.box(0,7.2,28.6,19,29,1.6,w,9);m.arch(0,7.6,29.45,12.5,23,0,'#8f897d',k=9);m.arch(0,7.6,29.55,5,10,0,'#4a463f');[m.arch(x,y,28.55,5.6,9.5,0,'#a39d90',k=9) for x in(-14.6,14.6) for y in(8.4,19.6)];[m.lathe([(.7,7.2),(.6,38),(1,38.5),(0,41)],w,9,x,29.4,8) for x in(-9.8,9.8)]
            with m.at(r=pi/4):[m.arch(0,y,34.65,5.4,9.5,0,'#a39d90',k=9) for y in(8.4,19.6)]
            with m.at(16*sqrt(2)*sin(pi/4)*1.0,32,16*sqrt(2)*cos(pi/4)):[m.cyl(3.4*cos(a),0,3.4*sin(a),.4,5,w,9,8) for a in np.arange(8)*pi/4];m.lathe([(4.2,5),(4.6,5.5),(3.6,6)],w,9,seg=16);m.lathe(ONION(3.7,6,7.6),w,9,seg=18);m.beam((0,13,0),(0,16,0),.2,'#d9a52c',5)
    m.lathe([(13.2,32),(13.2,42),(13.8,42.4),(13.8,43.2),(13,43.6)],w,9,seg=36);m.lathe([(12.6,43.6),(14.2,47),(14.8,51),(14.2,55.5),(11.8,60),(8,63.8),(4,66.4),(1.6,67.6),(0,68.4)],w,9,seg=44);m.beam((0,68,0),(0,77,0),.5,'#d9a52c',5);m.ball(0,71,0,1,'#d9a52c',5,10)
    for x in(-1,1):
        for z in(-1,1):m.lathe([(3.2,7.2),(2.9,18),(4,18.6),(4,19.4),(2.8,19.4),(2.6,29),(3.7,29.6),(3.7,30.4),(2.5,30.4),(2.3,40),(3.5,40.6),(3.5,41.4),(1.9,41.4),(1.9,45)],w,9,x*47.5,z*47.5,16);m.lathe(ONION(2.3,45,4.6),w,9,x*47.5,z*47.5,14)
        m.box(x*122,1.2,0,30,19,60,'#b5654a',8);[m.lathe(ONION(r,20,r*2),w,9,x*122,z,18) for r,z in((9,0),(6.5,-19),(6.5,19))];[m.arch(x*106.9,1.2,z,7,13,x*pi/2,'#5a2f22') for z in(-19,0,19)]
    m.box(0,-.4,150,300,.5,190,'#5f7d45',0);m.box(0,.12,150,9,.12,180,'#3f6f8c',6);[m.box(x,.1,150,3.5,.12,180,'#c9a98a',8) for x in(-7,7)]
@mon('BR3','cristo',-22.95192,-43.21049,80,130,1)
def cristo(m):
    s='#d2cec2';m.box(0,-10,0,34,10,24,'#a9a498',8);m.box(0,0,0,9,8,9,'#8c867a',8)
    m.lathe([(4.2,8),(3.9,14),(3.5,22),(3.4,27),(3.1,30),(2.4,32.4),(1.0,33.4)],s,9,seg=18,ez=.72);[m.beam((sin(a)*3.9*1.0,8,cos(a)*2.9),(sin(a)*3.2,30,cos(a)*2.3),.45,'#c4bfb2',9) for a in np.linspace(0,T,14,endpoint=False)];m.ball(0,35.4,0,1.55,s,9,16,ry=2.1);m.lathe([(1.7,34.4),(1.8,36),(1.3,37.4)],'#c4bfb2',9,0,.3,12)
    for x in(-1,1):m.beam((x*1.5,30.6,0),(x*9.5,30.7,0),2.5,s,9,h=2.7);m.beam((x*9,30.4,0),(x*12.4,30.9,0),1.7,s,9,h=1.6);m.beam((x*12.2,31,0),(x*14.2,31.2,0),1.2,s,9,h=.6);m.quad((x*2,29,1),(x*11.8,29.8,.7),(x*9.5,26.6,.6),(x*3,22,1),s,9);m.quad((x*3,22,-1),(x*9.5,26.6,-.6),(x*11.8,29.8,-.7),(x*2,29,-1),s,9)
@mon('ES2','sagrada',41.40363,2.17436,-45,52)
def sagrada(m):
    s='#c9ae86';d='#b59a74';m.box(0,0,0,30,45,88,s,8);m.box(0,0,-4,60,45,26,s,8);m.box(0,0,0,44,30,88,d,8);[m.lathe([(2.2,30),(1.6,46),(0,56)],'#d6c09a',8,x*20,-40+i*11,8) for x in(-1,1) for i in range(9)];[m.arch(x*22.1,6,-38+i*9.5,4,20,-x*pi/2,'#3d4a5a',k=6) for x in(-1,1) for i in range(9)]
    def tw(x,z,h,r,c=s):
        P=[(r,0)]+[(r*(1-(i/18)**2.6*.80),h*.93*i/18) for i in range(1,19)];m.lathe(P,c,8,x,z,16,colf=lambda i,j:'#4a3b2c' if j%2 and i>3 and i%2 else c);t=h*.93;m.lathe([(r*.3,t),(r*.42,t+h*.02),(r*.16,t+h*.045),(0,h)],'#d9b84a',5,x,z,8);m.ball(x,h*.99,z,r*.22,'#e8e0cc',9,8)
    for sx,rz in((1,0),(-1,0)):[tw(sx*36,-4+q,h,3.6) for q,h in((-13,98),(-4.6,107),(4.6,107),(13,98))]
    [tw(q,46,h,3.8) for q,h in((-13,112),(-4.6,120),(4.6,120),(13,112))];[tw(x,z,135,5) for x in(-10,10) for z in(-13,5)];tw(0,-32,138,6.5);tw(0,-4,172,8.5);m.beam((0,166,-4),(0,180,-4),1.4,'#f0ecdc',4);m.beam((-4,174,-4),(4,174,-4),1.4,'#f0ecdc',4)
@mon('US14','needle',47.62050,-122.34930,0,24)
def needle(m):
    w='#ece9e0'
    for k in range(3):
        with m.at(r=T*k/3):
            P=[(15,0),(9,30),(5.2,70),(3.6,110),(4.2,130),(7.5,150),(11,156)]
            for (a,y0),(b,y1) in zip(P[:-1],P[1:]):[m.beam((a,y0,z),(b,y1,z),1.5,w,9) for z in(-1.8,1.8)];m.beam((b,y1,-1.8),(b,y1,1.8),.8,w,9)
    m.prism(m.ngon(0,0,3,6),0,150,'#c8c4b8',9);m.lathe([(4,148),(14,154),(18.5,157),(21,158.4),(20.5,159.4),(17,160),(17,163.5),(20.5,164.2),(16,166.5),(9,169.5),(4,171.5),(2,173),(1,178),(.3,184),(0,184)],w,9,seg=36);m.lathe([(17.1,160.1),(17.1,163.4)],'#5a6a78',1,seg=36);m.ball(0,184,0,.8,'#ff3020',3,8);m.lathe([(17,30),(17,32),(0,32)],w,9,seg=30)
@mon('AR','obelisco',-34.60374,-58.38157,0,18,1)
def obelisco(m):s='#eceae4';m.box(0,0,0,9.5,1.2,9.5,'#c9c5ba',8);m.box(0,1.2,0,6.8,61.8,6.8,s,8,t=3.6/6.8);m.box(0,63,0,3.6,4.5,3.6,s,8,t=.05);m.lathe([(30,.15),(0,.15)],'#7fa05c',0,seg=36)
@mon('ID','monas',-6.17539,106.82715,0,60,1)
def monas(m):s='#e6e2d8';m.box(0,-1,0,80,4,80,'#c9c4b8',8);m.box(0,3,0,17,14,17,s,8,t=1);m.prism([(-8.5,-8.5),(8.5,-8.5),(8.5,8.5),(-8.5,8.5)],14,17,s,9,[(-22.5,-22.5),(22.5,-22.5),(22.5,22.5),(-22.5,22.5)]);m.box(0,17,0,45,2,45,s,9);m.box(0,19,0,9,96,9,s,8,t=.55);m.box(0,115,0,11,3,11,s,9);m.lathe([(2.6,118),(3.4,121),(3,125),(1.6,129),(.7,131.5),(0,132)],'#e6b63a',5,0,0,14)
@mon('CN2','pearl',31.23970,121.49980,0,55)
def pearl(m):
    c='#bfc3c8';p='#b2476a';[m.cyl(9.5*cos(a),0,9.5*sin(a),4.5,263,c,9,16) for a in np.arange(3)*T/3];[m.beam((9.5*cos(a),92,9.5*sin(a)),(52*cos(a),0,52*sin(a)),7,c,9) for a in np.arange(3)*T/3];cf=lambda i,j:p if (i+j)%2 else '#c65f82';m.ball(0,93,0,25,p,6,32,colf=cf);[m.ball(0,y,0,6,p,6,14,colf=cf) for y in(145,172,199,226)];m.ball(0,285,0,22.5,p,6,32,colf=cf);m.cyl(0,305,0,4.5,38,c,9,16);m.ball(0,350,0,8,p,6,18,colf=cf);m.lathe([(3.2,356),(3,390),(2,390),(1.8,425),(1,425),(.3,468),(0,468)],'#d8dade',2,seg=10);m.ball(0,468,0,1.1,'#ff3020',3,8);m.lathe([(38,0),(36,9),(0,12)],'#a9b4a4',9,seg=36);[m.lathe([(r+.2,y-1),(r+.2,y+1)],'#ffd98a',4,seg=32) for r,y in((25,93),(22.5,285))]
@mon('GR2','whitetower',40.62639,22.94833,0,24,1)
def whitetower(m):
    s='#d8cfbb';m.lathe([(11.8,-3),(11.4,27),(11.9,27.6),(11.9,29.2)],s,8,seg=40);[m.box(11.4*cos(a),29.2,11.4*sin(a),1.0,1.6,1.7,s,8,r=a) for a in np.linspace(0,T,24,endpoint=False)];m.lathe([(6,27),(6,34),(6.4,34.3),(6.4,35)],s,8,seg=28);[m.box(6*cos(a),35,6*sin(a),.8,1.2,1.2,s,8,r=a) for a in np.linspace(0,T,14,endpoint=False)];[m.arch(11.75*sin(a),y,11.75*cos(a),.9,1.9,-a,'#241e18') for y,n,o in((7,6,.2),(13,7,.5),(19,7,.1),(24,8,.3)) for a in np.linspace(o,T+o,n,endpoint=False)];m.arch(0,-.1,11.9,2.2,4,0,'#241e18');m.beam((0,35,0),(0,43,0),.2,'#c8c8c8');m.quad((0,43,0),(3.2,43,.2),(3.2,40.9,.2),(0,40.9,0),'#2a5fb0',9);m.quad((0,40.9,0),(3.2,40.9,.2),(3.2,43,.2),(0,43,0),'#2a5fb0',9)
if __name__=='__main__':
    ix={};tot=0
    for k in(sys.argv[1:] or B):
        m=Mesh();B[k](m);v=m.out();q=M[k];n=len(v);o=np.zeros(n,dtype=[('p','<i2',4),('n','i1',4),('c','u1',4)]);o['p'][:,:3]=np.round(v[:,:3]*16).clip(-32000,32000);o['n'][:,:3]=np.round(v[:,3:6]*127);o['n'][:,3]=v[:,9];o['c'][:,:3]=v[:,6:9];o['c'][:,3]=v[:,10];import zlib
        b=zlib.compress(o.tobytes(),9);open(W+f'lm_{k}.bin','wb').write(b);tot+=len(b);print(k,q['k'],n//3,'tris',len(b)//1024,'KB','top',round(v[:,1].max()),flush=True)
    OFF=dict(eiffel=(0,8),eye=(-8,0),bigben=(4,3),basil=(-2,4),spasskaya=(-3,4),sophia=(3,-4),bluemosque=(1.5,10.5),vittoriano=(-2.6,6),empire=(-1,2),chrysler=(-3,5),petronas=(10,-8),burj=(-21,-2),cntower=(-2,-2),fernsehturm=(-2,0),taipei101=(34,32),taj=(-7,-1),sagrada=(-1,8),monas=(2,2),obelisco=(-5,-4),cristo=(-181,-30),parthenon=(4,3),colosseum=(5,0),tokyotower=(1,-1),brandenburg=(0,0)) # measured on the outlines of OpenStreetMap
    for k,(x,z) in OFF.items():q=M[k];q['lo']+=x/(111320*cos(radians(q['la'])));q['la']-=z/111320
    d={}
    for k,q in M.items():d.setdefault(q['k'],[]).append([k,q['la'],q['lo'],q['az'],q['cut'],q['flat']])
    json.dump(d,open(W+'lm.json','w'),separators=(',',':'));print('all',tot//1024,'KB')
