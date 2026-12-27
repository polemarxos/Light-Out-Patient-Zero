# how each icon moves. t runs 0..1 and comes back to where it began. P: points of one part, o: the part (c middle, s size), i: its number
import numpy as np
from math import pi,sin,cos,exp
T=2*pi
def rot(P,ax,a,p=(0,0,0)):
    p=np.asarray(p,np.float32);c,s=np.cos(a),np.sin(a);Q=P-p;j,k=[(1,2),(2,0),(0,1)][ax];O=Q.copy();O[:,j]=Q[:,j]*c-Q[:,k]*s;O[:,k]=Q[:,j]*s+Q[:,k]*c;return O+p
def scl(P,s,p=(0,0,0)):p=np.asarray(p,np.float32);return (P-p)*np.asarray(s,np.float32)+p
def st(a,b,v):v=np.clip((v-a)/(b-a),0,1);return v*v*(3-2*v)
def pk(t,c,w):d=(t-c+.5)%1-.5;return exp(-(d/w)**2)
def wob(P,t,a=.03,f=2.2,q=0): # soft tissue
    x,y,z=P.T;w=T*t;D=np.stack([np.sin(f*y+w+q)+np.sin(f*1.7*z-w+q),np.sin(f*x+w+1+q)+np.sin(f*1.6*z+w),np.sin(f*x-w+2)+np.sin(f*1.8*y+w+q)],1);return P+a*.5*D
osc=lambda t,k=1,p=0:sin(T*(t*k+p))
def ease(t):return t*t*(3-2*t)
K={}
def k(names,n,sec):
    def d(f):
        for x in names.split():K[x]=(n,sec,f)
        return f
    return d
turn=lambda ax,a,p=(0,0,0):(lambda i,o,P,t:rot(P,ax,a*osc(t),p))
spin=lambda ax,dirn=1:(lambda i,o,P,t:rot(P,ax,dirn*T*t))

@k('heart',24,.95)
def _(i,o,P,t):
    a=pk(t,.08,.07);v=pk(t,.30,.10);y=P[:,1];w=1-st(.35,1.0,y);w=w[:,None];ax=np.stack([.10-.10*y,y,0*y],1)
    Q=ax+(P-ax)*(1-.15*v*w+.05*pk(t,.62,.16)*w);Q[:,1]+=.16*v*np.clip((.4-y)/1.8,0,1);th=-.20*v*np.clip((.5-y)/1.9,0,1);c,s=np.cos(th),np.sin(th);x,z=Q[:,0].copy(),Q[:,2].copy();Q[:,0]=x*c+z*s;Q[:,2]=-x*s+z*c
    if i>=31:Q=scl(P,1-.17*a+.09*v,o['c'])
    up=st(.8,1.2,y)[:,None];q=pk(t,.40,.10);Q=Q+(P-np.stack([P[:,0]*0+o['c'][0],y,0*y],1))*up*.06*q*(o['s'][0]<1.6);return Q
@k('lung',30,3.4)
def _(i,o,P,t):
    b=.5-.5*cos(T*t);b=ease(b);x,y,z=P.T;s=np.sign(x);w=(st(.18,.6,np.abs(x))*(1-st(.9,1.3,y)))[:,None];p=np.stack([s*.55,0*y+.9,0*y],1);return P+(P-p)*np.array([.13,.11,.20])*b*w
@k('eye',48,4.6)
def _(i,o,P,t):
    G=[(0,0),(0,0),(-1.05,.10),(-1.0,.12),(.15,-.42),(.20,-.45),(.48,.28),(.45,.25),(-.42,.52),(-.45,.50),(0,0)];x=t*(len(G)-1);j=min(int(x),len(G)-2);f=st(0,.28,x-j);a=G[j][0]*(1-f)+G[j+1][0]*f;b=G[j][1]*(1-f)+G[j+1][1]*f;j8=.006*sin(T*t*17);return rot(rot(P,1,a+j8),0,-b)
@k('brain',30,3.2)
def _(i,o,P,t):
    p=pk(t,.12,.06)+pk(t,.46,.06)+pk(t,.79,.06);return rot(scl(P,1+.022*p,(0,.1,0)),1,.30*osc(t),(0,0,0))
@k('gut',30,3.0)
def _(i,o,P,t):
    x,y,z=P.T;c=np.stack([x*0,y*0-.1,z*0],1);r=np.hypot(x,y);big=st(.85,1.0,np.maximum(np.abs(x),np.abs(y+.15)*.86));an=np.arctan2(y+.15,x)
    A=np.sin(3*an+T*t);B=np.sin(6*y-T*t+2.2*x);w=np.where(big>.5,A,B);D=np.stack([np.cos(an)*.06*A*big+.045*np.sin(5*y+T*t)*(1-big),np.sin(an)*.06*A*big+.035*np.sin(4*x-T*t)*(1-big),(.10*w)*(z>.0)],1);return P+D
@k('liver',24,1.8)
def _(i,o,P,t):v=pk(t,.2,.09)+.5*pk(t,.42,.1);return rot(scl(P,(1+.018*v,1+.03*v,1+.07*v),(0,.2,0)),2,.035*osc(t))
@k('kid',24,1.5)
def _(i,o,P,t):
    x=P[:,0];v=pk(t,.18,.08);u=pk(t,.34,.10);w=st(.45,.75,np.abs(x))[:,None];p=np.stack([np.sign(x)*.95,x*0+.15,x*0],1);Q=P+(P-p)*w*(.075*u);m=(np.abs(x)<.36)[:,None]*(np.abs(o['s'][0])<.4);yy=P[:,1];wv=np.exp(-(((yy-1.6+3.6*t))/.35)**2)[:,None]
    return Q+(P-np.array([o['c'][0],0,o['c'][2]])*[1,0,1]-np.stack([x*0,yy,x*0],1))*wv*.22*m
@k('stom',30,2.8)
def _(i,o,P,t):
    x,y,z=P.T;w=np.sin(3.0*y+T*t);r=1+.085*w;return np.stack([(x+.12)*r-.12+.05*np.sin(2*y-T*t),y+.03*np.sin(2*x+T*t),z*(1+.13*w)],1)
@k('crowd',36,4.0)
def _(i,o,P,t):
    n=i//4;ph=n*.37;H=[(0,-.12,.9),(-1.02,.09,.35),(1.02,.09,.35),(-.52,.68,-.5),(.55,.68,-.5),(0,1.24,-1.3),(-1.12,1.18,-1.3),(1.15,1.18,-1.3)][n];b=np.array(H)-[0,1.5,0]
    if i%4 in(0,1):
        a=.55*(st(.1,.25,(t+ph)%1)-st(.55,.7,(t+ph)%1))*(1 if n%2 else -1);c=.10*pk((t+ph)%1,.85,.05) if n in(0,2,5) else 0;P=rot(rot(P,1,a,H),0,.35*c*3,np.array(H)-[0,.3,0])
    P=P+np.array([0,.022*sin(T*(t*2+ph)),0]);return rot(P,2,.045*sin(T*(t+ph)),b)
def insect(i,o,P,t,first,legs,flap,buzz,hingey=.45,hz=.22,hx=.17):
    A=.55;Q=rot(P,2,A)
    if first<=i<first+4:
        x=-1 if i<first+2 else 1;Q=rot(Q,1,x*flap*sin(T*t*buzz)-x*.15,(x*hx,hingey,hz))
    elif legs<=i<legs+6:
        n=(i-legs)%3;s=-1 if i<legs+3 else 1
        if n==0:Q=Q+np.stack([-s*.16*st(.4,1.4,np.abs(Q[:,0]))*(1+.8*sin(T*t*3+s)),.10*st(.4,1.4,np.abs(Q[:,0]))*sin(T*t*3+s*1.5),0*Q[:,0]],1)
        else:Q=rot(Q,2,s*.07*sin(T*t*2+n*2+s),(s*.24,.2,0))
    return Q,A
@k('fly',24,1.3)
def _(i,o,P,t):
    Q,A=insect(i,o,P,t,12,16,.75,8)
    if i in(8,9,10) or i>21:Q=rot(rot(Q,1,.35*osc(t)),2,.12*osc(t,2),(0,.8,0))
    if 1<=i<=7:Q=scl(Q,(1+.05*osc(t,2),1+.03*osc(t,2),1+.05*osc(t,2)),(0,-.3,0))
    return rot(Q+[0,.03*osc(t,2),0],2,-A+.05*osc(t))
@k('mosq',24,1.2)
def _(i,o,P,t):
    Q,A=insect(i,o,P,t,12,16,.95,8);w=.5-.5*cos(T*t)
    if 1<=i<=7:Q=scl(Q,(1+.34*w,1+.06*w,1+.34*w),(0,-.3,0))
    return rot(Q+[0,.05*osc(t),0],2,-A+.04*osc(t))
@k('syr',36,2.8)
def _(i,o,P,t):
    a=.72;Q=rot(P,2,a);w=ease(min(1,t/.72)) if t<.72 else 1-ease((t-.72)/.28);d=-.62*w # the plunger goes in and comes back
    if i in(2,3,4):Q=Q+[0,d,0]
    if i==1:y=Q[:,1];Q[:,1]=np.where(y>-.4,y+d,y)
    if i==20:
        g=(t*1.45)%1 if t<.69 else 0;Q=scl(Q,.35+.9*min(1,g*1.6),(0,-2.55,0))+[0,-.9*max(0,g-.62)**2*4,0]
    return rot(Q,2,-a)
@k('temp',36,3.2)
def _(i,o,P,t):
    a=.6;Q=rot(P,2,a);w=.5-.5*cos(T*t);d=-1.55*(1-w)
    if i==3:y=Q[:,1];Q[:,1]=np.where(y>.2,y+d,y)
    if i==5:Q=Q+[0,d,0]
    return rot(Q,2,-a+.03*sin(T*t*6)*st(.35,.5,w))
@k('blood',36,4.0)
def _(i,o,P,t):
    P=rot(P,[0,1,0,1][i],T*t*[1,-1,-1,1][i],o['c']) if i!=9 else P;return P+np.array([.05*sin(T*t+i*2),.07*cos(T*t+i*1.7),0])
@k('dna rna',40,4.0)
def _(i,o,P,t):return rot(P,1,T*t)
@k('fold',36,3.4)
def _(i,o,P,t):
    s=-1 if i==0 else 1;y=P[:,1];Q=rot(P,1,s*.9*osc(t)+s*.55*osc(t)*y,(s*.55,0,0));Q[:,1]*=1-.12*(.5-.5*cos(T*t));return Q
@k('coat spor plaq',36,5.0)
def _(i,o,P,t):return rot(rot(scl(P,1+.025*osc(t,3)),1,T*t),0,.12*osc(t))
@k('moon',40,5.0)
def _(i,o,P,t):return rot(rot(P,1,.75*osc(t)),0,.12*osc(t,1,.25))
@k('sun',36,3.0)
def _(i,o,P,t):
    r=np.linalg.norm(P,axis=1)
    if i==1:w=st(1.1,1.65,r)[:,None];a=np.arctan2(P[:,1],P[:,0]);P=P*(1+.10*w*np.sin(5*a+T*t*2)[:,None])+w*.05*np.stack([np.sin(4*P[:,1]+T*t*2),np.sin(4*P[:,0]-T*t*2),0*r],1)
    return rot(scl(P,1+.02*osc(t,2)),2,T*t/1)
@k('neur',36,2.4)
def _(i,o,P,t):
    d=P-np.array([0,.15,0]);r=np.linalg.norm(d,axis=1)
    if i==1:P=P+(P*[0,0,1])*0+d/np.maximum(r,.1)[:,None]*0;w=st(.6,2.2,r)[:,None];P=P+.09*w*np.stack([np.sin(2.4*P[:,1]+T*t),np.sin(2.4*P[:,0]+T*t+1),np.sin(2*P[:,0]-T*t)],1)
    else:P=scl(P,1+.10*pk(t,.15,.07)+.06*pk(t,.6,.07),(0,.15,0))
    return P
@k('myc',36,3.4)
def _(i,o,P,t):r=np.linalg.norm(P,axis=1);w=st(.2,2.1,r)[:,None];return P*(1+.05*w*np.sin(3*np.arctan2(P[:,1],P[:,0])+T*t)[:,None])+.08*w*np.stack([np.sin(2.2*P[:,1]+T*t),np.sin(2.2*P[:,0]-T*t),0*r],1)
@k('cell',36,3.2)
def _(i,o,P,t):
    w=pk(t,.5,.20)
    if i<2:
        P=wob(P,t,.035,2.4);d=P-np.array([1.05,.95,.75]);r=np.linalg.norm(d,axis=1);P=P-np.array([.62,.55,.45])*(.42*w*np.exp(-(r/.75)**2))[:,None] if i==0 else P+[.03*osc(t),.03*osc(t,1,.25),0];return P
    return rot(P,2,T*t,(1.05,.95,.75))-np.array([.30,.26,.20])*w
@k('drop',36,3.4)
def _(i,o,P,t):
    if i==0:return wob(P,t,.045,2.6)
    if i>6:return rot(rot(P,1,.7*osc(t)),0,.35*osc(t,1,.25))
    return wob(P,t,.03,4,i)+np.array([.10*sin(T*t+i*1.9),.12*sin(T*t+i*2.7),.1*cos(T*t+i)])
@k('wind',36,3.0)
def _(i,o,P,t):
    c=o['c'];r=np.hypot(c[0],c[1]);return rot(P,2,-T*t)+np.array([0,0,.10*sin(T*t*2+i)])
@k('egg',30,2.6)
def _(i,o,P,t):
    n=i//2;c=o['c'];w=max(0,sin(T*(t*2+n*.31)))**3
    if i%2:return P+np.array([.07*sin(T*(t*2+n*.31)*1),.07*cos(T*(t+n*.31)),.02])
    return scl(rot(P,2,.12*w*(1 if n%2 else -1),c),(1+.05*w,1-.04*w,1),c)
@k('caps',30,3.4)
def _(i,o,P,t):P=rot(P,2,.78);P=P+np.stack([.05*np.sin(2*P[:,1]+T*t),0*P[:,0],0*P[:,0]],1);P=rot(P,1,T*t);return rot(P,2,-.78+.10*osc(t))
@k('biof',36,3.6)
def _(i,o,P,t):
    c=o['c']
    if o['n']>3000 and o['s'].max()<1.2 and i<37:return rot(P,2,.25*sin(T*t+i*1.3),c)+np.array([.06*sin(T*t+i),.06*cos(T*t+i*1.7),.04*sin(T*t+i*.7)])
    return wob(P,t,.06,2.6)
@k('petri',36,4.0)
def _(i,o,P,t):
    if i<2:return P
    w=.5-.5*cos(T*(t+(i*.13)%1*.3));return scl(P,.55+.62*w,o['c']-[0,.02,.04])
@k('plas',36,3.6)
def _(i,o,P,t):return rot(P,2,(T*t) if i<2 else -T*t)
@k('tox',36,4.4)
def _(i,o,P,t):P=rot(P,1,T*t);return P+[0,.05*osc(t),0]
@k('anti',30,2.4)
def _(i,o,P,t):
    x,y,z=P.T
    if y.mean()>-.02 and abs(o['c'][0])>.2:s=np.sign(o['c'][0]);P=rot(P,2,s*(-.20*osc(t)-.08),(s*.18,.05,0))
    return rot(P,1,.45*osc(t,1,.25))
@k('spike',30,2.8)
def _(i,o,P,t):
    if i==0:return P
    y=P[:,1];w=st(-1.1,1.0,y)[:,None];p=i*2.1;return P+w*np.array([.17*sin(T*t+p),.02,.16*cos(T*t+p)])+w*.03*np.stack([np.sin(4*y+T*t*2),0*y,0*y],1)
@k('key',36,2.8)
def _(i,o,P,t):
    P=rot(P,2,.78);a=1.55*(st(.08,.32,t)-st(.52,.76,t));return rot(rot(P,1,a),2,-.78)
@k('lock',36,2.6)
def _(i,o,P,t):
    w=st(.30,.38,t)-st(.80,.92,t);j=.035*sin(T*t*9)*(st(.05,.1,t)-st(.26,.30,t))
    if i==1:P=P+[0,.36*w,0];P=rot(P,1,-.75*st(.40,.52,t)*(1-st(.68,.80,t)),(-.48,0,0))
    return rot(P,2,j)
@k('sciss',30,1.5)
def _(i,o,P,t):
    a=.36*(.5-.5*cos(T*t*2))**.8;s=1 if i<3 else -1
    return rot(P,2,s*(-a+.07)) if i<6 else P
@k('chain',36,3.0)
def _(i,o,P,t):
    a=[.05,.09,.14,.20][i];p=[(1.6,1.7,0),(1.0,1.05,0),(.33,.35,0),(-.33,-.36,0)]
    for j in range(i+1):P=rot(P,2,[.05,.08,.10,.13][j]*sin(T*t-j*.7),p[j]) if j==0 else P+0
    return rot(rot(P,2,a*sin(T*t-i*.6),(1.6,1.7,0)),0,a*.8*cos(T*t-i*.6),(1.6,1.7,0))
@k('hour',48,5.0)
def _(i,o,P,t):
    f=min(1,t/.80);h=0 if t<.80 else ease((t-.80)/.20);a=.20;Q=rot(P,2,-a) if 0 else rot(P,2,-.205)
    y=Q[:,1]
    if i==5:Q=scl(Q,(.02+.98*max(0,1-f)**.45,.02+.98*max(0,1-f)**.8,.02+.98*max(0,1-f)**.45),(0,.14,0)) if f<1 else scl(Q,.001,(0,.14,0))
    if i==4:b=float(y.min());Q=scl(Q,(.55+.45*min(1,f*2),.04+.96*f,.55+.45*min(1,f*2)),(0,b,0))
    if i==6 and f>=.98:Q=scl(Q,.001)
    Q=rot(Q,2,pi*h);return rot(Q,2,.205)
@k('ice',36,5.0)
def _(i,o,P,t):Q=rot(rot(P,1,-.35),0,-.45);return rot(rot(rot(Q,2,T*t/6),0,.45),1,.35+.45*osc(t))
@k('cryst',30,3.2)
def _(i,o,P,t):b=-1.2;w=1+[.03,.09,.08,.14,.13][i]*sin(T*t+i*1.4);return rot(scl(P,(1,w,1),(o['c'][0]*.5,b,0)),1,.42*osc(t))
@k('perm',36,4.6)
def _(i,o,P,t):return rot(rot(P,1,.42*osc(t)),0,.14*osc(t,1,.25))+[0,.07*osc(t),0]
@k('water',30,2.4)
def _(i,o,P,t):
    if i==0:y=P[:,1:2];w=.075*osc(t,2);P=np.concatenate([P[:,:1]*(1+w),(y-.1)*(1-w)+.1,P[:,2:]*(1+w)],1);return P+np.stack([.05*np.sin(1.6*P[:,1]+T*t),0*P[:,0],0*P[:,0]],1)
    return wob(P,t,.02,6,i)+np.array([.05*sin(T*t+i*2),.13*sin(T*t+i*1.6),0])
@k('plane',36,4.0)
def _(i,o,P,t):return rot(rot(P,1,.42*osc(t)),2,-.10*osc(t,1,-.12))+[0,.06*osc(t,2),0]
@k('ship',36,4.4)
def _(i,o,P,t):return rot(rot(rot(P,1,.20*osc(t)),0,.10*osc(t,1,.25)),2,-.55+.06*osc(t))+[0,.05*osc(t),0]
@k('mask',30,2.8)
def _(i,o,P,t):
    b=osc(t);x,y,z=P.T;w=np.exp(-(x/1.0)**2-(y/.75)**2)
    return P+np.stack([0*x,.05*b*y*w,.42*b*w],1)*(1 if i!=1 else 0) if 1 else P
@k('tube',30,2.4)
def _(i,o,P,t):
    n=i//2;a=.10*osc(t)
    if i%2:y=P[:,1];w=st(-.4,.42,y);c=o['c'];P=P+np.stack([0*y,-w*.55*(P[:,0]-c[0])*sin(T*t+1)+w*.05*np.sin(9*P[:,0]+T*t*2),0*y],1)
    return rot(P,2,a,(0,-1.4,0))
@k('bottle',30,2.6)
def _(i,o,P,t):return rot(rot(P,1,.55*osc(t)),2,.13*osc(t,1,.2),(0,-1.4,0))
@k('pill',36,4.0)
def _(i,o,P,t):
    C=[(-.45,.30,0),(-.45,.30,0),(.60,-.75,.30),(.60,-.75,.30),(.85,.95,-.40)];n=[0,0,1,1,2][i];c=C[i];P=rot(P,[2,2,0][n],[1,-1,1][n]*(T*t),c) if n<2 else rot(P,0,T*t,c);return P+np.array([0,.06*sin(T*t+n*2),0])
@k('bone',36,4.0)
def _(i,o,P,t):Q=rot(P,2,.75);Q=rot(Q,1,T*t);return rot(Q,2,-.75+.10*osc(t))
@k('meat',24,1.6)
def _(i,o,P,t):return wob(P,t,.055,2.6)
@k('tooth',30,1.8)
def _(i,o,P,t):q=pk(t,.35,.22);P=rot(P,2,.13*sin(T*t*5)*q,(0,-1.5,0));return rot(P,1,.35*osc(t))
@k('skin',30,2.4)
def _(i,o,P,t):
    if i==0:return P
    w=.5-.5*cos(T*(t+i*.17));return scl(P,.80+.42*w,o['c']-[0,.03,.03])
@k('iron',36,4.2)
def _(i,o,P,t):
    if i==0:return rot(P,1,.35*osc(t),o['c'])
    n=(i-1)//2;c=[(.72,-.67,.6),(.13,-1.03,.6),(1.02,.26,.6)][n];w=st(.12,.45,t)-st(.60,.95,t);d=np.array([-.33,.19,0])-np.array(c)*[1,1,0];return rot(P,2,.22*sin(T*t+n*2),c)+d*np.array([.20,.20,0])*w
@k('rat',24,.9)
def _(i,o,P,t):
    x,y,z=P.T
    if i==7:p=np.where(x>-.1,0,pi)+np.where(z>0,0,pi);w=st(-.52,-.85,y);P=P+np.stack([.17*w*np.sin(T*t+p),.10*w*np.maximum(0,np.cos(T*t+p)),0*x],1)
    if i==6:w=st(-1.3,-1.95,x);P=P+np.stack([0*x,.20*w*np.sin(T*t+2.5*x),.2*w*np.cos(T*t+2.5*x)],1)
    if i in(1,2,3,4,5,8):P=rot(P,2,.055*osc(t,2),(.4,0,0));P=P+(np.array([0,.03*osc(t,4),0]) if i in(2,8) else 0)
    return P+np.array([0,.028*osc(t,2),0]) if i!=7 else P
@k('fish',24,1.2)
def _(i,o,P,t):
    x=P[:,0];w=st(1.1,-1.9,x);d=.34*w*np.sin(2.1*x+T*t);yaw=.55*w*np.cos(2.1*x+T*t);return rot(np.stack([x-0*x,P[:,1],P[:,2]+d],1),1,.32+.06*osc(t))+[0,.04*osc(t),0]
@k('flea',30,1.5)
def _(i,o,P,t):
    j=pk(t,.45,.13);c=pk(t,.22,.09)
    if i==11:y=P[:,1:2];w=st(-.4,-1.6,y[:,0])[:,None];P=P+w*np.array([-.10,-.18,0])*j+w*np.array([.05,.10,0])*c;return P+np.array([0,.34*j,0])
    return rot(P,2,.10*j-.05*c)+np.array([0,.34*j-.13*c,0])
@k('tick',24,1.4)
def _(i,o,P,t):
    x,y,z=P.T
    if i==3:n=np.floor((y+2)*1.6);w=st(.5,1.6,np.abs(x));P=P+np.stack([.03*w*np.sin(T*t+n),.15*w*np.sin(T*t+n*pi+np.sign(x)*1.57),.10*w*np.cos(T*t+n*pi+np.sign(x)*1.57)],1);return P
    if i==0:w=.5-.5*cos(T*t);P=scl(P,1+.055*w,(0,.2,0))
    return rot(P,2,.035*osc(t))
@k('larva',30,1.9)
def _(i,o,P,t):
    x,y,z=P.T;a=np.arctan2(y+.2-1.0,x+.1);c=np.array([-.1,.8,0]);r=np.hypot(x+.1,y-.8);w=np.sin(3*a+T*t);k_=1+.045*w;Q=P.copy();Q[:,0]=-.1+(x+.1)*k_;Q[:,1]=.8+(y-.8)*k_;Q[:,2]=z*(1+.09*np.sin(3*a+T*t+1));return rot(Q,2,.09*osc(t),(0,.3,0))
@k('worm',36,2.6)
def _(i,o,P,t):
    x,y,z=P.T;a=np.arctan2(y,x);r=np.hypot(x,y);p=a*2+r*5-T*t;Q=P+np.stack([np.cos(a)*.075*np.sin(p),np.sin(a)*.075*np.sin(p),.10*np.sin(p+1)],1);return rot(Q,2,.12*osc(t))
@k('pupp',36,2.8)
def _(i,o,P,t):
    if i==2:x=P[:,0];return P+np.stack([.05*np.sin(4*x+T*t),.17*np.sin(3.2*x-T*t)*st(1.6,.9,np.abs(x))+.10*np.sin(3.2*x-T*t),.05*np.sin(5*x-T*t)],1)
    return scl(P,1+.03*pk(t,.3,.1)+.02*pk(t,.7,.1),(0,0,0))
@k('snail',30,2.8)
def _(i,o,P,t):return rot(rot(P,2,.16*osc(t)),1,.42*osc(t,1,.25))
@k('soil',36,2.8)
def _(i,o,P,t):
    if i in(1,2,3):y=P[:,1];w=st(.05,1.4,y);return P+np.stack([w*.30*np.sin(T*t-.9*y+i),-.05*w,w*.14*np.cos(T*t+i)],1)
    return P
@k('mush',36,3.4)
def _(i,o,P,t):
    x,y,z=P.T;w=st(-1.2,.8,y);s=1+.035*osc(t);q=1+.10*np.maximum(0,np.sin(T*t))*st(0,.5,y);Q=np.stack([x*(1+.05*osc(t)*w),(y+1.3)*s-1.3,z*(1+.05*osc(t)*w)],1);return Q+np.stack([.10*w*np.sin(T*t+x),0*x,0*x],1)
@k('leaf',36,3.0)
def _(i,o,P,t):
    x,y,z=P.T;w=st(-1.9,1.2,y);Q=P+np.stack([.12*w*np.sin(T*t-y),0*x,.42*w*np.sin(T*t-1.2*y)+.18*np.abs(x)*np.sin(T*t*2-y)],1);return rot(Q,2,.10*osc(t),(0,-1.9,0))
@k('feather',36,3.2)
def _(i,o,P,t):
    Q=rot(P,2,.55);x,y,z=Q.T;w=st(-1.7,1.6,y);Q=Q+np.stack([.13*w*np.sin(T*t-1.1*y),0*x,.40*w*np.sin(T*t-1.3*y)+.55*x*np.sin(T*t-1.1*y)*w],1);return rot(Q,2,-.55+.09*osc(t))
@k('wheat',36,3.0)
def _(i,o,P,t):
    y=P[:,1];w=st(-1.8,1.9,y)**1.2;return P+np.stack([w*(.26*np.sin(T*t-.5*y)+.05*np.sin(T*t*3-2*y)),-.03*w,w*.16*np.cos(T*t-.5*y)],1)
@k('bread',30,3.0)
def _(i,o,P,t):
    if i==0:return rot(rot(P,1,.45*osc(t)),2,.04*osc(t,2))
    w=abs(sin(T*(t+i*.17)));return rot(P,2,.45*sin(T*(t+i*.17)),o['c'])+[0,.16*w,0]
@k('apple',36,3.4)
def _(i,o,P,t):
    P=rot(P,2,.09*osc(t),(0,-1.2,0))
    if i>1:c=o['c'];c=rot(c[None]*1.,2,.09*osc(t),(0,-1.2,0))[0];w=.5-.5*cos(T*t);P=scl(P,.55+.62*w,c*(.985))
    return P
