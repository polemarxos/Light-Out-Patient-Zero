# a small kit for building monuments out of flat and round pieces. metres: x east, y up, z south. kinds: 0 stone 1 tower with windows 2 bare metal 3 red light 4 white light 5 gold 6 glass 7 dark opening 8 bricks and blocks 9 plaster
import numpy as np
from math import pi,sin,cos,hypot,atan2,sqrt,radians
T=2*pi;A=lambda *v:np.array(v,float)
hexc=lambda s:tuple(int(s[i:i+2],16) for i in(1,3,5))
class Mesh:
    def __init__(s):s.v=[];s.M=np.eye(4)
    def tri(s,p,c,k=0,n=None,f=255): # p: (m,3,3)
        p=np.asarray(p,float).reshape(-1,3,3);
        if n is None:n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n=np.repeat(n[:,None],3,1)
        else:n=np.asarray(n,float).reshape(-1,3,3)
        L=np.linalg.norm(n,axis=2,keepdims=True);n=n/np.maximum(L,1e-9);R=s.M[:3,:3];p=p@R.T+s.M[:3,3];n=n@R.T;m=len(p)*3;c=np.asarray(hexc(c) if isinstance(c,str) else c,float)
        c=np.broadcast_to(c,(m,3)) if c.ndim<2 else np.repeat(c,3,0) if len(c)==len(p) else c
        s.v.append(np.hstack([p.reshape(-1,3),n.reshape(-1,3),c,np.full((m,1),k),np.full((m,1),f)]))
    def quad(s,a,b,c,d,col,k=0,f=255):s.tri([[a,b,c],[a,c,d]],col,k,None,f)
    def prism(s,P,y0,y1,col,k=0,Q=None,cap=True,bot=False): # P around in x,z; Q the top outline
        P=np.asarray(P,float);Q=P if Q is None else np.asarray(Q,float);n=len(P);ar=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))
        if ar>0:P=P[::-1];Q=Q[::-1]
        for i in range(n):
            j=(i+1)%n;s.quad((P[i][0],y0,P[i][1]),(P[j][0],y0,P[j][1]),(Q[j][0],y1,Q[j][1]),(Q[i][0],y1,Q[i][1]),col,k)
        if cap:
            m=Q.mean(0)
            for i in range(n):j=(i+1)%n;s.tri([[(m[0],y1,m[1]),(Q[i][0],y1,Q[i][1]),(Q[j][0],y1,Q[j][1])]],col,0 if k in(1,7) else k)
    def box(s,x,y,z,a,h,b,col,k=0,r=0,t=1): # middle of the foot, size, turn, top scale
        c,q=cos(r),sin(r);P=[(x+u*a/2*c-v*b/2*q,z+u*a/2*q+v*b/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))];Q=[(x+(p[0]-x)*t,z+(p[1]-z)*t) for p in P];s.prism(P,y,y+h,col,k,Q)
    def ngon(s,x,z,r,n,a0=0):return [(x+r*cos(a0+T*i/n),z+r*sin(a0+T*i/n)) for i in range(n)]
    def lathe(s,prof,col,k=0,x=0,z=0,seg=28,ex=1,ez=1,a0=0,a1=T,colf=None):
        pr=np.asarray(prof,float);a=np.linspace(a0,a1,seg+1);d=np.diff(pr,axis=0);nr=np.stack([d[:,1],-d[:,0]],1);nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9);nv=np.zeros_like(pr);nv[:-1]+=nr;nv[1:]+=nr
        def pt(i,j):r,y=pr[i];return (x+r*cos(a[j])*ex,y,z+r*sin(a[j])*ez)
        for i in range(len(pr)-1):
            sharp=[False,False]
            for e,ii in enumerate((i,i+1)):
                o=ii-1 if e==0 else ii
                if 0<=o-(0 if e==0 else 0)<len(nr) and 0<=(i-1 if e==0 else i+1)<len(nr) and nr[i]@nr[i-1 if e==0 else i+1]<.75:sharp[e]=True
            n0=nr[i] if sharp[0] else nv[i];n1=nr[i] if sharp[1] else nv[i+1];p=[];n=[];cc=[]
            for j in range(seg):
                N=lambda q,j:(q[0]*cos(a[j])/ex,q[1],q[0]*sin(a[j])/ez);p+=[[pt(i,j),pt(i+1,j+1),pt(i,j+1)],[pt(i,j),pt(i+1,j),pt(i+1,j+1)]];n+=[[N(n0,j),N(n1,j+1),N(n0,j+1)],[N(n0,j),N(n1,j),N(n1,j+1)]]
                if colf:c=colf(i,j);cc+=[c,c]
            s.tri(p,np.array([hexc(c) for c in cc],float) if colf else col,k,n)
    def beam(s,p,q,w,col,k=2,h=None):
        p,q=A(*p),A(*q);d=q-p;L=np.linalg.norm(d)
        if L<1e-6:return
        d/=L;u=np.cross(d,(0,1,0) if abs(d[1])<.95 else (1,0,0));u/=np.linalg.norm(u);v=np.cross(u,d);u=u*w/2;v=v*(h or w)/2;c=[-u-v,u-v,u+v,-u+v]
        for i in range(4):a,b=c[i],c[(i+1)%4];s.quad(p+b,p+a,q+a,q+b,col,k)
    def ball(s,x,y,z,r,col,k=0,seg=24,ry=None,colf=None):ry=ry or r;s.lathe([(r*sin(pi*i/14),y-ry*cos(pi*i/14)) for i in range(15)],col,k,x,z,seg,colf=colf)
    def cyl(s,x,y,z,r,h,col,k=0,seg=16,r2=None):r2=r if r2 is None else r2;s.lathe([(r,y),(r2,y+h),(0,y+h)],col,k,x,z,seg)
    def at(s,x=0,y=0,z=0,r=0):
        m=np.eye(4);c,q=cos(r),sin(r);m[:3,:3]=[[c,0,-q],[0,1,0],[q,0,c]];m[:3,3]=(x,y,z);o=s.M;s.M=o@m
        class E:
            def __enter__(e):return s
            def __exit__(e,*a):s.M=o
        return E()
    def arch(s,x,y,z,w,h,r,col='#1c1613',d=.25,k=7,n=8): # a dark arched opening on a wall whose outside looks to +z turned by r
        with s.at(x,y,z,r):
            c=h-w/2;P=[(-w/2,0),(w/2,0)]+[(w/2*cos(a),c+w/2*sin(a)) for a in np.linspace(0,pi,n+1)];m=(0,c*.5)
            for i in range(len(P)):a,b=P[i],P[(i+1)%len(P)];s.tri([[(m[0],m[1],d),(a[0],a[1],d),(b[0],b[1],d)]],col,k,[[(0,0,1)]*3])
    def out(s):return np.vstack(s.v)
