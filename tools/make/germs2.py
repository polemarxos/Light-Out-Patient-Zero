import bpy,sys,math,random
import numpy as np
from math import pi,cos,sin,sqrt
from mathutils import Vector,noise,Matrix
what,RES,SMP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
random.seed(4);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def lin(h):
    r=[int(h[i:i+2],16)/255 for i in(1,3,5)];return[*(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4 for c in r),1]
def mat(base,edge,rough=.45,sss=.25,bump=.35,scale=9,dark=None,trans=0,coat=.15,metal=0):
    m=bpy.data.materials.new('m');m.use_nodes=True;N=m.node_tree;b=next(n for n in N.nodes if n.type=='BSDF_PRINCIPLED');L=N.links.new
    lw=N.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.32
    tc=N.nodes.new('ShaderNodeTexCoord');ns=N.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=scale;ns.inputs['Detail'].default_value=8;ns.inputs['Roughness'].default_value=.62;L(tc.outputs['Object'],ns.inputs['Vector'])
    r=N.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=lin(dark or base);r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].color=lin(base);r.color_ramp.elements[1].position=.62;L(ns.outputs['Fac'],r.inputs[0])
    mx=N.nodes.new('ShaderNodeMix');mx.data_type='RGBA';L(lw.outputs['Facing'],mx.inputs['Factor']);L(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=lin(edge);L(mx.outputs[2],b.inputs['Base Color'])
    bp=N.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=min(1,bump*1.25);bp.inputs['Distance'].default_value=.06;L(ns.outputs['Fac'],bp.inputs['Height'])
    if trans<.3 and bump>.03:
        vo=N.nodes.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=scale*3.4;vo.feature='SMOOTH_F1';L(tc.outputs['Object'],vo.inputs['Vector']);n2=N.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=scale*6;n2.inputs['Detail'].default_value=6;L(tc.outputs['Object'],n2.inputs['Vector'])
        b1=N.nodes.new('ShaderNodeBump');b1.inputs['Strength'].default_value=min(.8,bump*.9);b1.inputs['Distance'].default_value=.018;L(vo.outputs['Distance'],b1.inputs['Height']);b2=N.nodes.new('ShaderNodeBump');b2.inputs['Strength'].default_value=min(.7,bump*.8);b2.inputs['Distance'].default_value=.012;L(n2.outputs['Fac'],b2.inputs['Height']);L(b1.outputs[0],b2.inputs['Normal']);L(b2.outputs[0],bp.inputs['Normal'])
        if not metal:
            g=N.nodes.new('ShaderNodeNewGeometry');pr=N.nodes.new('ShaderNodeMapRange');pr.inputs[1].default_value=.40;pr.inputs[2].default_value=.52;pr.inputs[3].default_value=.42;pr.inputs[4].default_value=1.0;L(g.outputs['Pointiness'],pr.inputs[0]);mu=N.nodes.new('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs['Factor'].default_value=1;L(mx.outputs[2],mu.inputs[6]);L(pr.outputs[0],mu.inputs[7]);L(mu.outputs[2],b.inputs['Base Color'])
            rr=N.nodes.new('ShaderNodeMapRange');rr.inputs[3].default_value=max(.05,rough*.55);rr.inputs[4].default_value=min(1,rough*1.35);L(n2.outputs['Fac'],rr.inputs[0]);L(rr.outputs[0],b.inputs['Roughness'])
    L(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough if not b.inputs['Roughness'].links else .5;b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.25,.1,.08);b.inputs['Subsurface Scale'].default_value=.25;b.inputs['Coat Weight'].default_value=min(1,coat*1.7+(.12 if rough<.6 else 0));b.inputs['Coat Roughness'].default_value=.07;b.inputs['Transmission Weight'].default_value=trans;b.inputs['Metallic'].default_value=metal
    return m
def obj(me,m,smooth=True):
    if smooth:
        for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new('o',me);S.collection.objects.link(o);me.materials.append(m);return o
def ico(sub,f=None):
    if f and sub<7:sub+=1
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1);o=bpy.context.object;me=o.data
    if f:
        for v in me.vertices:v.co=f(v.co.copy())
    for p in me.polygons:p.use_smooth=True
    me=me.copy();bpy.data.objects.remove(o);return me
def inst(me,loc,rot=None,sc=1):
    o=bpy.data.objects.new('i',me);S.collection.objects.link(o);M=Matrix.Translation(loc)
    if rot is not None:M=M@rot.to_matrix().to_4x4()
    s=(sc,)*3 if not hasattr(sc,'__len__') else sc;o.matrix_world=M@Matrix.Diagonal((*s,1));return o
def tube(paths,r,m,taper=None):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=7;c.use_fill_caps=True
    for pts in paths:
        s=c.splines.new('POLY');s.points.add(len(pts)-1);s.use_smooth=True
        for i,(p,q) in enumerate(zip(s.points,pts)):p.co=(*q,1);p.radius=taper(i/(len(pts)-1)) if taper else 1
    c.materials.append(m);o=bpy.data.objects.new('t',c);S.collection.objects.link(o);return o
def fib(n):
    for i in range(n):
        z=1-2*(i+.5)/n;r=sqrt(1-z*z);a=i*2.399963;yield Vector((r*cos(a),r*sin(a),z))
fb=lambda p,o=4:noise.fractal(p,1,2,o)
up=lambda d,t=0:Vector(d).to_track_quat('Z','Y')@Matrix.Rotation(t,3,'Z').to_quaternion()
def rbc(m):
    def f(v):
        r=min(1,sqrt(v.x**2+v.y**2));h=sqrt(max(0,1-r*r))*(.13+.72*r*r-.42*r**4)*1.0;k=1+.03*fb(v*2);return Vector((v.x*k,v.y*k,math.copysign(h,v.z)*.75))
    me=ico(6,f);me.materials.append(m);return me
def trimer(m,h=.34,w=.105):
    # stalk and a three-lobed head, joined
    parts=[]
    bpy.ops.mesh.primitive_cone_add(vertices=14,radius1=w*.55,radius2=w*.38,depth=h*.7,location=(0,0,h*.3));parts.append(bpy.context.object)
    for k in range(3):
        a=k*2*pi/3
        for (rr,z,s) in((w*.72,h*.72,w*.78),(w*.95,h*.92,w*.72),(w*.4,h*1.02,w*.6)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=s,location=(rr*cos(a),rr*sin(a),z));parts.append(bpy.context.object)
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();o=bpy.context.object;me=o.data
    for v in me.vertices:v.co=o.matrix_world@v.co
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=w*.17;dg=bpy.context.evaluated_depsgraph_get();o.matrix_world=Matrix();dg.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    for v in me.vertices:v.co+=v.co.normalized()*.012*fb(v.co*24)
    for p in me.polygons:p.use_smooth=True
    me.materials.clear();me.materials.append(m);return me
def virus(R=1,n=62,at=Vector((0,0,0)),cols=('#b9b3ad','#f2efe9','#7d2323','#c22a2a','#ff9a83')):
    sh=mat(cols[0],cols[1],.55,.2,.9,7,'#6f6a68');sp=mat(cols[3],cols[4],.42,.35,.3,14,cols[2])
    me=ico(6,lambda v:v*R*(1+.045*fb(v*3.2)+.03*fb(v*9)));me.materials.append(sh);inst(me,at)
    t=trimer(sp);
    for i,d in enumerate(fib(n)):
        d=(d+Vector([random.uniform(-.09,.09) for _ in 'xyz'])).normalized();inst(t,at+d*R*.97,up(d,random.random()*6),R*random.uniform(.88,1.12))
    me2=ico(3,lambda v:v*(1+.2*fb(v*2)));me2.materials.append(mat('#d98a2b','#ffd9a0',.45,.3,.3,12))
    for d in fib(150):
        d=(d+Vector([random.uniform(-.12,.12) for _ in 'xyz'])).normalized();inst(me2,at+d*R*1.0,up(d),R*random.uniform(.035,.062))
def rod(m,hair,L=1.25,R=.5,at=Vector(),rot=Matrix(),nh=520,fl=5):
    def f(v):
        x=v.z*R+math.copysign(L*min(1,abs(v.z)*6),v.z) if 0 else 0;return v
    bm=[];nu,nv=150,96;vs=[];fs=[]
    for i in range(nu+1):
        s=i/nu;tot=2*L+pi*R;q=s*tot
        if q<pi*R/2:a=q/R;z=-L-R*cos(a);r=R*sin(a)
        elif q<pi*R/2+2*L:z=-L+(q-pi*R/2);r=R
        else:a=(q-pi*R/2-2*L)/R;z=L+R*sin(a);r=R*cos(a)
        r*=1-.07*math.exp(-(z/.13)**2)
        for j in range(nv):
            t=j/nv*2*pi;p=Vector((r*cos(t),r*sin(t),z));n=Vector((cos(t),sin(t),0));k=.035*fb(p*2.6)+.018*fb(p*9);vs.append(p+n*k*min(1,r/.15))
    for i in range(nu):
        for j in range(nv):fs.append((i*nv+j,i*nv+(j+1)%nv,(i+1)*nv+(j+1)%nv,(i+1)*nv+j))
    me=bpy.data.meshes.new('b');me.from_pydata(vs,[],fs);me.update();o=obj(me,m);M=Matrix.Translation(at)@rot.to_4x4();o.matrix_world=M
    P=[]
    for _ in range(nh):
        k=random.randrange(6*nv,(nu-5)*nv);p=vs[k];z=max(-L,min(L,p.z));n=(p-Vector((0,0,z))).normalized();l=random.uniform(.16,.42);b=Vector([random.uniform(-1,1) for _ in 'xyz'])*.5;P.append([p+n*l*t+b*l*t*t for t in np.linspace(0,1,7)])
    h=tube(P,.0085,hair,lambda t:1-.6*t);h.matrix_world=M
    F=[]
    for k in range(fl):
        a=k*2*pi/max(1,fl);ph=random.random()*6;q=[]
        for t in np.linspace(0,1,90):
            am=.17*min(1,t*4);q.append(Vector((R*.5*cos(a)*(1+t*1.5)+am*cos(t*21+ph),R*.5*sin(a)*(1+t*1.5)+am*sin(t*21+ph),-L-R*.8-t*1.9)))
        F.append(q)
    if F:tube(F,.017,hair).matrix_world=M
def light(loc,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=e;l.color=col;o=bpy.data.objects.new('a',l);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
D=5.6;lens=70;KEY=1;ST=int(what[-1]) if what[-1] in '123' else 1;what=what.rstrip('123')
def shell(m,f,at=Vector(),rot=Matrix(),sc=1,sub=6):
    me=ico(sub,f);me.materials.append(m);o=inst(me,at,None,sc);o.matrix_world=Matrix.Translation(at)@rot.to_4x4()@Matrix.Scale(sc,4);return o
if what=='virus':
    virus(1,[44,74,104][ST-1],cols=[('#b9b3ad','#f2efe9','#7d2323','#c22a2a','#ff9a83'),('#9a7f86','#f0d8d6','#5d0f2a','#b3123f','#ff8296'),('#4a3038','#d08a7a','#2a0410','#7d0618','#ff5a3c')][ST-1]);D=6.3
elif what=='ice':
    c=[('#8fb4c9','#f2fbff','#1d5a86','#3f9fd0','#d8f6ff'),('#6f9fc0','#ffffff','#123c78','#2a78c8','#bfe9ff'),('#33527a','#c8f0ff','#0a1f52','#1846a8','#8fe0ff')][ST-1]
    virus(.92,[30,54,84][ST-1],cols=c);g=mat('#d8f2ff','#ffffff',.06,0,.1,trans=.85,coat=1)
    for d in fib([26,60,110][ST-1]):
        d=(d+Vector([random.uniform(-.2,.2) for _ in 'xyz'])).normalized();l=random.uniform(.18,.34)*(.8+ST*.3);bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=.07+.02*ST,radius2=0,depth=l*2);o=bpy.context.object;o.data.materials.append(g);o.matrix_world=Matrix.Translation(d*(.95+l*.7))@up(d,random.random()*6).to_matrix().to_4x4()
    D=6.6
elif what=='prion':
    cs=[('#c98a2e','#ffe2a0','#7a4a10'),('#c25a1e','#ffc08a','#6a2408'),('#7a1a3a','#ff8ab0','#3a0618')][ST-1];m=mat(cs[0],cs[1],.35,.3,.25,6,cs[2],coat=.4);random.seed(9)
    def ribbon(P,w,th,m):
        vs=[];fs=[];n=len(P)
        for i,p in enumerate(P):
            T=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized();c=(p-Vector((0,p.y*.6,0))).normalized();B=T.cross(c).normalized();ww=w*(1 if i<n-9 else 1.9*(n-1-i)/8+.02);vs+=[p-B*ww,p+B*ww]
        for i in range(n-1):fs.append((2*i,2*i+1,2*i+3,2*i+2))
        me=bpy.data.meshes.new('r');me.from_pydata(vs,[],fs);me.update();o=obj(me,m);o.modifiers.new('s','SOLIDIFY').thickness=th;b=o.modifiers.new('b','BEVEL');b.width=.02;b.segments=2
    for k in range([5,8,12][ST-1]):
        a=random.random()*6;d=Vector([random.gauss(0,1) for _ in 'xyz']).normalized();R=d.to_track_quat('Y','Z').to_matrix();o=Vector([random.gauss(0,.42) for _ in 'xyz'])
        if k%3<2:
            ln=random.uniform(.8,1.25);P=[o+R@Vector((.24*cos(t*17+a),(t-.5)*2*ln,.24*sin(t*17+a))) for t in np.linspace(0,1,130)];ribbon(P,.085,.045,m)
        else:
            m3=mat('#5f7fa8','#cfe4ff',.35,.3,.2,6,'#2a3f66',coat=.4)
            for q in range(4):P=[o+R@Vector(((q-1.5)*.24,(t-.5)*1.7*(1 if q%2 else -1),.12*sin(t*5+q*.3))) for t in np.linspace(0,1,40)];ribbon(P,.095,.045,m3)
        P=[o*.6+Vector((fb(Vector((t*2.2,k*3.1,0)))*1.25,fb(Vector((t*2.2,9,k*3.1)))*1.25,fb(Vector((5,t*2.2,k*3.1)))*1.25)) for t in np.linspace(0,1,80)];tube([P],.04,m)
    D=6.6
elif what=='bact':
    c=[('#5f8f3a','#dff2a8','#2f5a24','#a9c878'),('#8a8f2a','#f6eea0','#4a4a10','#d8c870'),('#7a3a1e','#ffc27a','#33120a','#e0905a')][ST-1];ro=Matrix.Rotation(.95,3,'Y')@Matrix.Rotation(.3,3,'X');at=Vector((.35,.25,0))
    rod(mat(c[0],c[1],.5,.3,.55,8,c[2]),mat(c[3],'#fff6d8',.5,.2,0),rot=ro,at=at,nh=[420,800,1300][ST-1],fl=[4,8,13][ST-1],R=[.46,.52,.56][ST-1])
    if ST==3:
        k=mat('#c0392b','#ffc0a0',.4,.4,.3);t=ico(3,lambda v:v*(1+.2*fb(v*3)));t.materials.append(k)
        for _ in range(110):
            a=random.random()*6.3;z=random.uniform(-1.3,1.3);inst(t,at+ro@Vector((.58*cos(a),.58*sin(a),z)),None,random.uniform(.03,.075))
    D=9.3
elif what=='fung':
    st=mat('#8a7a55','#f0e2b6',.6,.3,.5,8,'#5d4c30');cc=[('#3f7f78','#c9f2dd','#1d4a4c'),('#7f8a2a','#f0f2a0','#3a4a10'),('#3a2a4a','#d8a0f0','#120a1c')][ST-1];sp=mat(cc[0],cc[1],.65,.2,.8,5,cc[2])
    hd=Vector((0,.45,0));inst((lambda m:(m.materials.append(st),m)[1])(ico(5,lambda v:v*(.42+.02*fb(v*4)))),hd)
    tube([[Vector((-.12*sin(t*2.2)-.25*t*t,.45-t*2.9,0)) for t in np.linspace(0,1,30)]],.15,st,lambda t:1+.25*(1-t)**6*2)
    s=ico(4,lambda v:v*(1+.05*fb(v*5)+.05*max(0,fb(v*11))));s.materials.append(sp)
    ph=ico(3,lambda v:Vector((v.x*.42,v.y*.42,v.z)));ph.materials.append(st)
    for i,d in enumerate(fib([170,280,380][ST-1])):
        if d.y<-.82:continue
        inst(ph,hd+d*.5,up(d),.1);n=random.randint(3+ST,6+ST*2);p=hd+d*.64;q=d.copy();r=.062
        for k in range(n):
            inst(s,p,up(q,random.random()*6),r*random.uniform(.9,1.08));q=(q+Vector([random.uniform(-.16,.16) for _ in 'xyz'])+Vector((0,-.035*k*.3,0))).normalized();p=p+q*r*1.86
    for _ in range(20*ST*ST):inst(s,hd+Vector((random.uniform(-2,2),random.uniform(-1.6,1.4),random.uniform(-1,1))),up(Vector((random.random(),random.random(),1))),.062)
    D=8.0+.45*ST
elif what in('para',):
    cc=[('#7a4bb0','#e9ccff','#42247a'),('#2f7f8f','#b8fff0','#0f3f5a'),('#a03a1e','#ffd080','#4a0f0a')][ST-1];m=mat(cc[0],cc[1],.4,.4,.35,7,cc[2]);n,k=220,28;vs=[];fs=[];cen=[]
    def c(t):return Vector((-1.55+3.1*t,.42*sin(t*8.2+.4)*(.55+.45*t),.28*cos(t*6)))
    w=lambda t:(.2+.06*ST)*(sin(pi*min(1,t*1.02)**.72)**.8)+.012
    for i in range(n+1):
        t=i/n;p=c(t);T=(c(min(1,t+.01))-c(max(0,t-.01))).normalized();U=Vector((0,0,1)).cross(T).normalized();B=T.cross(U);cen.append((p,U,B))
        for j in range(k):
            a=j/k*2*pi;q=p+(U*cos(a)+B*sin(a))*w(t);vs.append(q+(U*cos(a)+B*sin(a))*.02*fb(q*4))
    for i in range(n):
        for j in range(k):fs.append((i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k))
    me=bpy.data.meshes.new('t');me.from_pydata(vs,[],fs);me.update();obj(me,m)
    # undulating membrane and its flagellum
    vs=[];fs=[];E=[]
    for i in range(12,n+1):
        t=i/n;p,U,B=cen[i];h=w(t)+.2*sin(pi*t)**.6*(1+.35*sin(t*42));e=p+U*h+B*.1*sin(t*42);E.append(e);vs+=[p+U*w(t)*.8,p+U*(w(t)*.4+h*.6)+B*.05*sin(t*42),e]
    for i in range(len(E)-1):
        for j in(0,1):fs.append((i*3+j,i*3+j+1,i*3+j+4,i*3+j+3))
    me=bpy.data.meshes.new('u');me.from_pydata(vs,[],fs);me.update();o=obj(me,mat(cc[1],'#ffffff',.35,.5,.2,6));o.modifiers.new('s','SOLIDIFY').thickness=.018
    e=E[-1];T=(E[-1]-E[-4]).normalized();E+= [e+T*(.9*t)+Vector((0,.13*sin(t*9),0)) for t in np.linspace(.02,1,40)];tube([E],.027,mat('#d8b8f5','#ffffff',.4,.3,0),lambda t:1-.55*t)
    r=rbc(mat('#a3151a','#ff7a62',.32,.45,.12,5,'#7d0c12',coat=.4))
    for p,s,a in(((-1.3,-1.0,-.9),.72,(.5,.3)),((1.35,1.05,-1.0),.74,(-.7,.4)),((1.25,-1.0,-.5),.66,(.9,-.5)),((-.9,1.15,-1.3),.7,(1.1,.7)),((.1,-1.5,-1.6),.7,(.2,.9))):inst(r,Vector(p),(Matrix.Rotation(a[0],3,'X')@Matrix.Rotation(a[1],3,'Y')).to_quaternion(),s)
    D=8.0+.2*ST
elif what=='blood': # background: vessel full of cells
    r=rbc(mat('#9c1218','#ff6a52',.34,.45,.12,5,'#6e090f',coat=.4))
    for _ in range(330):
        z=random.uniform(-16,-1.5);x=random.uniform(-4.6,4.6)*(1+max(0,-z)*.16);y=random.uniform(-2.6,2.6)*(1+max(0,-z)*.16)
        inst(r,Vector((x,y,z)),Vector([random.gauss(0,1) for _ in 'xyz']).to_track_quat('Z','Y'),.72)
    D=7
elif what[0]=='i': # icons
    D=7.3;I=what
    if I=='i_spike':
        t=trimer(mat('#c22a2a','#ff9a83',.4,.35,.3,14,'#7d2323'));sh=mat('#b9b3ad','#f2efe9',.55,.2,.9,3,'#6f6a68');me=ico(6,lambda v:v*2.2*(1+.03*fb(v*5)));me.materials.append(sh);inst(me,Vector((0,-3.05,0)))
        for x,z,s in((0,.3,5.6),(-.95,-.1,4.6),(.98,-.2,4.4)):inst(t,Vector((x,-1.0-.18*abs(x),z)),up(Vector((x*.35,1,.12))),s)
    elif I=='i_drop':
        w=mat('#bfe4ff','#ffffff',.03,0,0,trans=1,coat=1);me=ico(5);me.materials.append(w)
        for p,s in(((0,0,0),.85),((-1.05,.75,-.3),.42),((.98,.85,-.2),.33),((1.15,-.45,.1),.5),((-.95,-.85,.2),.38),((.25,1.35,-.2),.26),((.2,-1.3,.2),.3)):inst(me,Vector(p),None,s)
        v=trimer(mat('#c22a2a','#ff9a83',.4,.3,.2,14,'#7d2323'));b=ico(4);b.materials.append(mat('#d8c9c0','#ffffff',.5));inst(b,Vector((0,0,0)),None,.3)
        for d in fib(26):inst(v,d*.29,up(d),.42)
    elif I in('i_rna','i_dna'):
        A=mat('#d8622a','#ffd0a0',.35,.3,.2);B=mat('#2a6fd8','#b0d8ff',.35,.3,.2);Q=[mat(c,'#ffffff',.35,.3,.1) for c in('#e8b62c','#3da85a','#c93a5a','#7a5ad8')]
        T=np.linspace(-1.75,1.75,120);h=lambda t,p:Vector((.62*cos(t*3.1+p),t,.62*sin(t*3.1+p)));tube([[h(t,0) for t in T]],.12,A)
        if I=='i_dna':tube([[h(t,2.5) for t in T]],.12,B)
        for k,t in enumerate(np.linspace(-1.7,1.7,17)):
            a,b=h(t,0),h(t,2.5) if I=='i_dna' else h(t,0)*.12+Vector((0,t*.88,0));m=(a+b)/2;tube([[a,m]],.07,Q[k%4]);tube([[m,b]],.07,Q[(k+2)%4])
    elif I=='i_lung':
        L=mat('#d9717a','#ffd3cc',.38,.5,.5,5,'#a83c4c');tr=mat('#e8d2c4','#ffffff',.4,.3,.2)
        def lobe(s):
            def f(v):
                x,y,z=v;y2=y*1.25;x2=x*.62*(1-.38*max(0,y))*(1.05-.1*y);x2+= .16*(1 if x<0 else -.2)*0
                k=1+.05*fb(v*2.5)+.018*fb(v*13);q=Vector((x2,y2,z*.55))*k
                for a,b in((.55,-.1),(-.5,.35)):q*=1-.07*math.exp(-((y+a*x*s-b)/.045)**2)
                return q
            return f
        for s in(-1,1):me=ico(7,lobe(s));me.materials.append(L);inst(me,Vector((s*.82,-.25,0)),Matrix.Rotation(s*.16,3,'Z').to_quaternion())
        tube([[Vector((0,1.75,.1)),Vector((0,1.2,.1)),Vector((0,.72,.1))]],.15,tr)
        for s in(-1,1):tube([[Vector((0,.75,.1)),Vector((s*.2,.5,.15)),Vector((s*.5,.3,.2))]],.11,tr)
        for k in range(6):
            bpy.ops.mesh.primitive_torus_add(major_radius=.155,minor_radius=.035,location=(0,.85+k*.16,.1),rotation=(pi/2,0,0));o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(tr)
    elif I=='i_brain':
        m=mat('#d99a96','#ffe3da',.32,.5,.15,4,'#b8655f',coat=.5)
        def f(s):
            def g(v):
                w=v*2.0+Vector((fb(v*1.6+Vector((s*3,0,0))),fb(v*1.6+Vector((5,0,0))),fb(v*1.6+Vector((0,9,0)))))*1.5;r=1-abs(noise.noise(w*1.5))*2.6;r=max(-.35,min(1,r));k=1-.13*max(0,r)**2.2;q=Vector((v.x*.74,v.y*.95,v.z*1.3))*k
                if q.x*s<-.36:q.x=-s*.36
                return q
            return g
        for s in(-1,1):me=ico(7,f(s));me.materials.append(m);o=inst(me,Vector(),None);o.matrix_world=Matrix.Rotation(-.75,4,'Y')@Matrix.Rotation(.35,4,'X')@Matrix.Translation(Vector((s*.41,.1,0)))
    elif I=='i_blood':
        r=rbc(mat('#a3151a','#ff7a62',.3,.45,.12,5,'#7d0c12',coat=.5))
        for p,s,a in(((-.55,.5,0),1.0,(.7,.4)),((.75,-.1,.5),.95,(-.5,-.6)),((-.35,-1.0,.6),.8,(1.1,.2)),((.7,1.2,-.6),.75,(.2,.9))):inst(r,Vector(p),(Matrix.Rotation(a[0],3,'X')@Matrix.Rotation(a[1],3,'Y')).to_quaternion(),s)
    elif I=='i_pill':
        W=mat('#f4f1ea','#ffffff',.18,.1,0,coat=1);R=mat('#1f8a7a','#9af0de',.18,.1,0,coat=1)
        def cap(M):
            for m,s,rr in((W,1,.44),(R,-1,.47)):
                me=ico(5,lambda v:Vector((v.x*rr,v.y*rr,(v.z*rr+.72*min(1,v.z*9)) if v.z>0 else v.z*.02)));me.materials.append(m);o=inst(me,Vector());o.matrix_world=M@Matrix.Diagonal((1,1,s,1))
        cap(Matrix.Translation((-.45,.3,0))@Matrix.Rotation(.9,4,'Y')@Matrix.Rotation(1.0,4,'X'));cap(Matrix.Translation((.6,-.75,.3))@Matrix.Rotation(-1.0,4,'Y')@Matrix.Rotation(1.3,4,'X'))
        me=ico(5,lambda v:Vector((v.x,v.y,max(-.2,min(.2,v.z*.6)))));me.materials.append(W);inst(me,Vector((.85,.95,-.4)),Matrix.Rotation(.6,3,'X').to_quaternion(),.55)
    elif I=='i_anti':
        m=mat('#3b7fc4','#cfe8ff',.4,.4,.4,8,'#1d4a86');m2=mat('#e0a030','#ffeab8',.4,.4,.4,8,'#a86a10');b=ico(4,lambda v:v*(1+.16*fb(v*2.2)));b.materials.append(m);b2=b.copy();b2.materials.clear();b2.materials.append(m2)
        for x in(-.17,.17):
            for y in(-1.25,-.7,-.2):inst(b,Vector((x,y,0)),None,.33)
        for s in(-1,1):
            for t in(0,1):inst(b,Vector((s*(.42+.5*t),.35+.52*t,0)),None,.33);inst(b2,Vector((s*(.76+.42*t),.1+.52*t,.08)),None,.28)
            inst(b2,Vector((s*1.25,1.3,.05)),None,.27)
    elif I in('i_bdna','i_bcure'):
        D=5.9;red=I=='i_bdna';g=mat('#ff5a5a' if red else '#5affc8','#ffffff',.03,0,0,trans=1,coat=1);me=ico(6,lambda v:v*1.55*(1+.012*fb(v*2)));me.materials.append(g);inst(me,Vector())
        if red:
            A=mat('#fff0e0','#ffffff',.3,.2,0);T=np.linspace(-1,1,90);h=lambda t,p:Matrix.Rotation(-.5,3,'Z')@Vector((.42*cos(t*4.4+p),t,.42*sin(t*4.4+p)))
            for p in(0,2.6):tube([[h(t,p) for t in T]],.12,A)
            for t in np.linspace(-.9,.9,9):tube([[h(t,0),h(t,2.6)]],.06,A)
        else:
            A=mat('#ffffff','#ffffff',.3,.2,0);tube([[Vector((-.75,0,0)),Vector((.75,0,0))]],.24,A);tube([[Vector((0,-.75,0)),Vector((0,.75,0))]],.24,A)
    elif I=='i_flask':
        gl=mat('#eafff8','#ffffff',.02,0,0,trans=1,coat=1);lq=mat('#12b894','#c0ffe8',.1,.3,0,trans=.4,coat=1)
        def lathe(P,m):
            n=64;vs=[(r*cos(k*2*pi/n),y,r*sin(k*2*pi/n)) for r,y in P for k in range(n)];me=bpy.data.meshes.new('l');me.from_pydata(vs,[],[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(P)-1) for k in range(n)]);me.update();o=obj(me,m);o.rotation_euler=(.3,0,-.12);return o
        lathe([(.02,-1.5),(1.2,-1.5),(1.36,-1.36),(1.3,-1.15),(.42,.55),(.42,1.5),(.54,1.6),(.54,1.68),(.36,1.68),(.36,.52),(1.2,-1.15),(1.2,-1.38),(.02,-1.4)],gl);lathe([(.02,-1.38),(1.16,-1.37),(1.16,-1.14),(.78,-.36),(.02,-.36)],lq)
    elif I=='i_plane':
        D=7.8;m=mat('#eef1f4','#ffffff',.25,0,.02,coat=.6);d=mat('#8d99a6','#d0d8e0',.3,0,.02)
        tube([[Vector((0,y,0)) for y in np.linspace(-1.8,1.9,30)]],.23,m,lambda t:min(1,(1-t)**.5*2.4,(.12+t*2.2)))
        def wing(a,b,c,e,mm,z=0):
            for s in(-1,1):
                me=bpy.data.meshes.new('w');me.from_pydata([(s*x,y,z+q) for q in(-.03,.03) for x,y in(a,b,c,e)],[],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]);me.update();obj(me,mm,False).modifiers.new('b','BEVEL').width=.02
        wing((.1,.62),(1.85,-.5),(1.85,-.74),(.1,-.28),m);wing((.05,-1.3),(.72,-1.72),(.72,-1.88),(.05,-1.66),m,.05);wing((0,-1.15),(.045,-1.15),(.045,-1.85),(0,-1.85),d,.3)
        for s in(-1,1):tube([[Vector((s*.72,.42,-.12)),Vector((s*.72,-.05,-.12))]],.12,d)
    elif I=='i_ship':
        D=7.8;h=mat('#7e2b22','#d8806a',.5,0,.1);dk=mat('#c9c2b4','#ffffff',.6,0,.1);C=[mat(c,'#ffffff',.5,0,.05) for c in('#c8452e','#2c6fa8','#d9a233','#4b8f5a','#ddd6c8')]
        prof=lambda t:.42*min(1,(1-t)**.55*1.9)*(.85+.15*min(1,t*8));Y=np.linspace(0,1,40);n=len(Y);v=[];
        for z,k in((-.3,.8),(.05,1)):
            v+=[(prof(t)*k,-1.75+3.5*t,z) for t in Y]+[(-prof(t)*k,-1.75+3.5*t,z) for t in Y[::-1]]
        N=2*n;me=bpy.data.meshes.new('h');me.from_pydata(v,[],[tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]);me.update();obj(me,h,False)
        def box(x,y,z,a,b,c,m):bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(a,b,c);o.data.materials.append(m)
        for i in range(9):
            for j in range(3):
                q=random.randint(1,3);box(-.24+j*.24,-.95+i*.24,.05+.09*q,.22,.215,.18*q,C[random.randrange(5)])
        box(0,-1.4,.35,.62,.26,.7,dk);box(0,-1.4,.75,.76,.12,.1,dk)
    elif I=='i_cell':
        c=mat('#e7a9b8','#fff0f2',.18,.5,.25,4,'#c9708a',trans=.45,coat=.6);me=ico(6,lambda v:v*1.3*(1+.05*fb(v*2.4)));me.materials.append(c);inst(me,Vector((-.25,-.2,0)))
        me=ico(5,lambda v:v*(1+.06*fb(v*4)));me.materials.append(mat('#7a2a78','#e09ae0',.4,.3,.6,6));inst(me,Vector((-.45,-.35,.5)),None,.6)
        virus(.42,34,Vector((1.05,.95,.75)))
    elif I=='i_ice':
        m=mat('#cfeaff','#ffffff',.08,.1,.15,6,trans=.75,coat=1);P=[]
        for k in range(6):
            a=k*pi/3+.2;d=Vector((cos(a),sin(a),0));P.append([Vector(),d*1.7])
            for r,l in((.55,.5),(.95,.6),(1.3,.34)):
                for s in(-1,1):e=Vector((cos(a+s*1.05),sin(a+s*1.05),0));P.append([d*r,d*r+e*l])
        o=tube(P,.085,m);o.rotation_euler=(.45,.35,0)
    elif I=='i_temp':
        gl=mat('#e6f4ff','#ffffff',.03,0,0,trans=1,coat=1);rd=mat('#d3121c','#ff8a7a',.2,.2,0,coat=1);M=Matrix.Rotation(-.6,4,'Z')
        for r,mm,a,b,q in((.3,gl,-1.0,1.6,.52),(.13,rd,-1.1,1.0,.37)):
            tube([[Vector((0,a,0)),Vector((0,b,0))]],r,mm).matrix_world=M;me=ico(5);me.materials.append(mm);inst(me,M@Vector((0,-1.25,0)),None,q);inst(me,M@Vector((0,b,0)),None,r)
        tube([[Vector((.0,y,.31)),Vector((.17,y,.25))] for y in np.linspace(-.5,1.4,12)],.014,mat('#222222','#444444')).matrix_world=M
if what[0]=='i' and what!='ice':
    def L_(P,m,sq=1,n=64):
        vs=[(r*cos(k*2*pi/n),y,r*sin(k*2*pi/n)*sq) for r,y in P for k in range(n)];me=bpy.data.meshes.new('l');me.from_pydata(vs,[],[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(P)-1) for k in range(n)]);me.update();return obj(me,m)
    sph=lambda m,p,s,f=None,sub=5:(lambda me:(me.materials.append(m),inst(me,Vector(p),None,s))[1])(ico(sub,f or (lambda v:v*(1+.04*fb(v*4)))))
    def bug(fly=0):
        b=mat('#3a2a22','#b08a6a',.35,.2,.4,9,'#1a100c',coat=.5);a=mat('#7d1a14' if not fly else '#3f4a3a','#ffb090',.25,.5,.2,6,'#4a0c0a',coat=.6);w=mat('#cfd8e0','#ffffff',.08,0,0,trans=.8,coat=1);R=Matrix.Rotation(-.6,4,'Z')
        k=1.35 if fly else 1
        for m,p,s in((b,(0,.35,0),(.34*k,.42,.34*k)),(a,(0,-.65,0),(.27*k,.82 if not fly else .62,.27*k)),(b,(0,.95,0),(.22*k,.22,.22*k))):
            o=sph(m,p,1);o.matrix_world=R@Matrix.Translation(p)@Matrix.Diagonal((*s,1))
        e=mat('#7a1010','#ff6a4a',.15,.2,0,coat=1)
        for x in(-1,1):o=sph(e,(0,0,0),1);o.matrix_world=R@Matrix.Translation((x*.16*k,1.0,.08))@Matrix.Scale(.12*k,4)
        for x in(-1,1):
            me=bpy.data.meshes.new('w');me.from_pydata([(0,0,0)]+[(x*(.5*sin(t)*(1.1 if fly else .8)+.62*(1-cos(t))*.5),-1.7*(1-cos(t))/2,.05) for t in np.linspace(0,2*pi,30)],[],[(0,i,i+1) for i in range(1,30)]);me.update();o=obj(me,w);o.modifiers.new('s','SOLIDIFY').thickness=.012;o.matrix_world=R@Matrix.Translation((x*.12,.45,.32))@Matrix.Rotation(x*.35,4,'Z')
        P=[]
        for x in(-1,1):
            for y,q in((.6,.5),(.35,-.1),(.1,-.9)):P.append([Vector((x*.2,y,0)),Vector((x*.8,y+q*.4,.45)),Vector((x*1.25,y+q*.9,.0)),Vector((x*1.6,y+q*1.4,-.3))])
        if not fly:P+=[[Vector((0,1.1,0)),Vector((0,1.9,.1))],[Vector((.05,1.1,0)),Vector((.4,1.6,.1))],[Vector((-.05,1.1,0)),Vector((-.4,1.6,.1))]]
        tube(P,.035,b,lambda t:1-.5*t).matrix_world=R
    def worm(m,r,f,n=160,ring=0):
        P=[f(t) for t in np.linspace(0,1,n)];tube([P],r,m,lambda t:(min(1,t*9,(1-t)*9)**.6+.05)*(1+(.12*abs(sin(t*ring)) if ring else 0)))
    def helix(c,r,p,m):tube([[Vector((r*cos(t*2*pi+p)*(1+.1*sin(t*2*pi*c)),r*sin(t*2*pi+p)*(1+.1*sin(t*2*pi*c)),.13*cos(t*2*pi*c))) for t in np.linspace(0,1,300)]],.085,m)
    def myc(m,n,seed,r=.05):
        random.seed(seed);P=[]
        def g(p,d,l,k):
            q=[p]
            for _ in range(int(l*16)):d=(d+Vector([random.uniform(-.22,.22) for _ in 'xyz'])*.7);d.z*=.7;d.normalize();q.append(q[-1]+d*.075)
            P.append(q)
            if k:
                for _ in range(3):i=random.randrange(len(q)//4,len(q));g(q[i],(d+Vector([random.uniform(-1,1) for _ in 'xyz'])).normalized(),l*.62,k-1)
        for k in range(n):a=k*2*pi/n;g(Vector(),Vector((cos(a),sin(a),0)),1.15,2)
        tube(P,r,m,lambda t:1-.45*t);return P
    flesh=lambda a='#b8433f',b='#ffc0a8',d='#7a1f22',sc=5,bp=.3:mat(a,b,.28,.5,bp,sc,d,coat=.5)
    if I=='i_mosq':bug()
    if I=='i_fly':bug(1)
    if I=='i_egg':
        m=mat('#e8d8a0','#fffbe8',.15,.6,.15,5,'#c9a860',trans=.35,coat=.8);k=mat('#5a2a4a','#c890b0',.4,.3,.2)
        for p in((0,0,.3),(-.85,.25,0),(.85,.15,0),(-.42,-.75,.05),(.5,-.75,.1),(-.35,.95,-.1),(.5,.95,-.05)):o=sph(m,p,.5);o.scale=(.46,.56,.46);sph(k,(p[0]+.05,p[1]-.05,p[2]+.32),.2)
    if I=='i_larva':worm(mat('#e6d2a8','#fffaf0',.25,.6,.2,6,'#c0a070',coat=.6),.36,lambda t:Vector((1.15*cos(t*3.9+2.2),1.0*sin(t*3.9+2.2)+.1,.2*sin(t*6))),260,40)
    if I=='i_worm':worm(mat('#d98a80','#ffe0d8',.22,.5,.2,8,'#a8504a',coat=.7),.17,lambda t:Vector(((.35+1.05*t)*cos(t*13),(.35+1.05*t)*sin(t*13),.35*sin(t*9))),420,150)
    if I=='i_feather':
        m=mat('#3f4a58','#b8c8d8',.45,.1,.1,8,'#1a2028');w=mat('#e8e0d0','#ffffff',.4);R=Matrix.Rotation(-.55,4,'Z');c=lambda t:Vector((.18*sin(t*2.4),-1.7+3.4*t,0));tube([[c(t) for t in np.linspace(0,1,40)]],.045,w,lambda t:1.1-t).matrix_world=R;P=[]
        for t in np.linspace(.22,1,120):
            l=.62*sin(pi*min(1,(t-.16)/.9))**.6
            for x in(-1,1):P.append([c(t),c(t)+Vector((x*l*.5,.18,.05)),c(t)+Vector((x*l,.52+random.uniform(-.03,.03),0))])
        tube(P,.02,m).matrix_world=R
    if I=='i_water':
        w=mat('#6fb8e8','#ffffff',.03,0,0,trans=.9,coat=1);L_([(max(.001,.95*sin(t)*(sin(t/2)**1.25)),1.5*cos(t)) for t in np.linspace(.0,pi,60)],w).location=(0,.15,0)
        for p,s in(((-1.15,.7,0),.22),((1.2,.2,0),.28),((1.0,1.15,-.2),.15)):sph(w,p,s,lambda v:v)
    if I=='i_sun':
        m=bpy.data.materials.new('s');m.use_nodes=True;N=m.node_tree;b=next(n for n in N.nodes if n.type=='BSDF_PRINCIPLED');ns=N.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=3.2;ns.inputs['Detail'].default_value=10;ns.inputs['Distortion'].default_value=1.2;r=N.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=lin('#7a1500');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[1].color=lin('#ffb21a');r.color_ramp.elements[1].position=.62;N.links.new(ns.outputs['Fac'],r.inputs[0]);N.links.new(r.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.5;b.inputs['Base Color'].default_value=(0,0,0,1);sph(m,(0,0,0),1.15,lambda v:v,6);P=[]
        for d in fib(240):
            d=Vector((d.x,d.y,d.z*.35)).normalized();P.append([d*1.1,d*1.3+Vector((d.y,-d.x,0))*.09,d*(1.4+random.random()*.32)])
        tube(P,.045,m,lambda t:1-.95*t)
    if I=='i_apple':
        def f(v):r=sqrt(v.x**2+v.y**2*0+v.z**2);y=v.y*.92-.34*math.exp(-(r/.3)**2)*(1 if v.y>0 else -.5);k=1.0+.1*v.y;return Vector((v.x*k,y,v.z*k))
        sph(mat('#a8201a','#ff9a70',.2,.3,.1,3,'#8a5a14',coat=.8),(0,-.1,0),1.3,f,6);tube([[Vector((0,.8,0)),Vector((.05,1.2,0)),Vector((.2,1.55,0))]],.055,mat('#4a2f18','#a07848'));z=mat('#7f9a8a','#f0fff4',.8,.2,1,8,'#3f5a4a')
        for _ in range(150):
            a=random.gauss(.75,.3);e=random.gauss(-.05,.26);d=Vector((sin(a)*cos(e),sin(e),cos(a)*cos(e)));sph(z,(d.x*1.31,d.y*1.2-.1,d.z*1.31),random.uniform(.05,.12),None,2)
    if I=='i_syr':
        g=mat('#e6f4ff','#ffffff',.03,0,0,trans=1,coat=1);l=mat('#e0a828','#fff0a0',.1,.2,0,trans=.3,coat=1);w=mat('#e8ecf0','#ffffff',.25);s=mat('#b8c0c8','#ffffff',.18,0,0,metal=1);M=Matrix.Rotation(-.75,4,'Z')
        for P,m in(([(0,-1.0),(.34,-1.0),(.34,.85),(0,.85)],g),([(0,-.96),(.28,-.96),(.28,.1),(0,.1)],l),([(0,.1),(.27,.1),(.27,.26),(.07,.27),(.07,1.5),(.3,1.5),(.3,1.6),(0,1.6)],w),([(.5,.8),(.5,.9),(.3,.9),(.3,.8),(.5,.8)],w),([(0,-1.2),(.1,-1.2),(.13,-1.0),(0,-1.0)],w),([(0,-2.0),(.02,-2.0),(.026,-1.2),(0,-1.2)],s)):L_(P,m).matrix_world=M
    if I=='i_chemo':
        rod(mat('#5f8f3a','#dff2a8',.5,.3,.55,8,'#2f5a24'),mat('#b9d884','#fff6d8',.5,.2,0),L=.52,R=.36,rot=Matrix.Rotation(1.15,3,'Y')@Matrix.Rotation(.45,3,'X'),at=Vector((-.45,-.35,0)),nh=260,fl=5)
        for (x,y,z,r,c) in((1.05,.95,.1,.52,'#d3202a'),(1.35,-.25,-.2,.36,'#12a884'),(.15,1.35,-.3,.30,'#d3202a'),(.62,.30,.5,.13,'#ffb060'),(.30,.02,.6,.09,'#ffb060')):sph(mat(c,'#ffffff',.08,.35,0,4,coat=1),(x,y,z),r,lambda v:v)
    if I in('i_biof','i_caps','i_plas'):
        g=mat('#6f9a45','#e0f2a8',.4,.4,.4,8,'#38601f');rr=lambda m,p,q,l=.42,r=.2,b=0:(lambda o:setattr(o,'matrix_world',Matrix.Translation(p)@Matrix.Rotation(q,4,'Z')@Matrix.Rotation(b,4,'X')@Matrix.Diagonal((1,1,1,1))))(sph(m,(0,0,0),1,lambda v:Vector((v.x*r,v.y*r+math.copysign(l*min(1,abs(v.y)*5),v.y),v.z*r))*(1+.03*fb(v*4))))
        if I=='i_caps':rr(g,(0,0,0),-.7,.75,.42);rr(mat('#d8f0c0','#ffffff',.05,.1,.05,trans=.9,coat=1),(0,0,0),-.7,.85,.78)
        if I=='i_plas':
            for r,a,b,z in((.95,'#d8622a','#ffd0a0',0),(.5,'#2a6fd8','#b0d8ff',.3)):
                for p,cl in((0,a),(pi,b)):tube([[Vector(((r+.12*cos(t*2*pi*(14 if r>.8 else 8)+p))*cos(t*2*pi),(r+.12*cos(t*2*pi*(14 if r>.8 else 8)+p))*sin(t*2*pi),z+.12*sin(t*2*pi*(14 if r>.8 else 8)+p))) for t in np.linspace(0,1,500)]],.065,mat(cl,'#ffffff',.3,.3,.1))
        if I=='i_biof':
            for _ in range(38):a=random.random()*6.3;r=1.15*sqrt(random.random());rr(g,(r*cos(a),r*sin(a),random.uniform(-.25,.35)),random.random()*3,.24,.14)
            sph(mat('#a8c860','#f8ffe0',.05,.1,.2,4,trans=.88,coat=1),(0,0,0),1.45,lambda v:Vector((v.x,v.y,v.z*.38))*(1+.1*fb(v*2.5)))
    if I=='i_spor':
        o=sph(mat('#a88a4a','#fff0c0',.5,.2,1,7,'#5a4420'),(0,0,0),1.3,lambda v:v*(1-.09*max(0,1-abs(noise.noise(v*3.2))*5)));P=[]
    if I=='i_tox':
        c=[mat(a,b,.15,.1,0,coat=1) for a,b in(('#7fae1a','#f0ffb0'),('#2a2a2e','#a0a0b0'),('#c9a21a','#fff2a0'),('#a01a2a','#ffa0a0'))];w=mat('#c8c8c8','#ffffff',.3);V=[Vector((cos(k*pi/3)*.75,sin(k*pi/3)*.75,.15*(-1)**k)) for k in range(6)];E=[(k,(k+1)%6) for k in range(6)]
        for k in(0,2,3,5):V.append(V[k]*2+Vector((0,0,.2)));E.append((k,len(V)-1))
        for a,b in E:tube([[V[a],V[b]]],.09,w)
        for k,v in enumerate(V):sph(c[1 if k<6 and k%2 else 0 if k<6 else 2+k%2],v,.32 if k<6 else .27,lambda v:v)
    if I=='i_gut':
        g=flesh('#cf7468','#ffd8c8','#9a4038');worm(g,.21,lambda t:Vector((sin(t*2*pi*4.5)*(.95-.25*abs(t-.5)),.95-1.9*t,.18*cos(t*30))),420,70);worm(flesh('#b85a50','#ffc8b8','#84332e'),.29,lambda t:[Vector((-1.35,-1.1+t*2.3*2.2,0)),0,0][0] if t<.45 else Vector((-1.35+(t-.45)*2.7/.2,1.18+.1*sin((t-.45)*15),0)) if t<.65 else Vector((1.35,1.2-(t-.65)*2.3/.35,0)),200,110)
    if I=='i_skin':
        k=mat('#d8a084','#ffe4d4',.45,.6,.6,14,'#b87a62');L=[(random.uniform(-.95,.95),random.uniform(-.95,.95),random.uniform(.14,.3)) for _ in range(13)]
        def f(v):
            x,y=max(-1,min(1,v.x*1.5)),max(-1,min(1,v.y*1.5));h=0
            for a,b,r in L:h=max(h,.26*math.exp(-(((x*1.35-a)**2+(y*1.35-b)**2)/r**2)**2))
            return Vector((x*1.35,y*1.35,(.12+h if v.z>0 else -.3)))
        o=sph(k,(0,0,0),1,f,7);o.rotation_euler=(-.55,.35,.1);e=mat('#a81a1a','#ff8a6a',.12,.5,.1,5,coat=1);M=o.rotation_euler.to_matrix()
        for a,b,r in L:sph(e,M@Vector((a,b,.27)),r*.62,lambda v:Vector((v.x,v.y,v.z*.6)),4)
    if I=='i_heart':
        h=flesh('#a82a2a','#ff9a84','#6a1014',4,.5);v=flesh('#c84a40','#ffc0b0','#8a201c');b=flesh('#3a5a9a','#b0d0ff','#1a2a5a')
        def f(p):k=1-.34*max(0,-p.y)**1.4;return Vector((p.x*.95*k-.2*max(0,-p.y)**2+.1,p.y*1.15,p.z*.8*k))*(1+.05*fb(p*2)-.05*math.exp(-((p.x-.25+p.y*.3)/.08)**2))
        o=sph(h,(-.05,-.35,0),1.05,f,6);sph(h,(-.6,.6,-.05),.5);sph(h,(.6,.55,-.1),.45)
        tube([[Vector((.05,.4,0)),Vector((.08,1.0,0)),Vector((.35,1.45,0)),Vector((.8,1.4,-.1)),Vector((1.0,1.0,-.3))]],.23,v);tube([[Vector((.1,1.2,0)),Vector((-.02,1.75,0))],[Vector((.4,1.4,0)),Vector((.4,1.8,0))]],.1,v);tube([[Vector((-.55,.6,0)),Vector((-.6,1.6,0))]],.17,b);tube([[Vector((.4,.5,.25)),Vector((.1,1.0,.35)),Vector((-.35,1.15,.2))]],.2,b);P=[]
        for k in range(5):P.append([Vector((.25-.08*k+t*(k-2)*.38,.35-t*1.25,.93-.45*t*t)) for t in np.linspace(0,1,14)])
        tube(P,.03,v,lambda t:1-.6*t)
    if I=='i_eye':
        w=mat('#efe4dc','#ffffff',.12,.4,.05,3,'#e0b0a0',coat=1);sph(w,(0,0,0),1.35,lambda v:v,6);m=bpy.data.materials.new('iris');m.use_nodes=True;N=m.node_tree;b=next(n for n in N.nodes if n.type=='BSDF_PRINCIPLED');P=[];R=Matrix.Rotation(-.22,4,'X')@Matrix.Rotation(.25,4,'Y')
        ir=[mat(c,'#ffe0a0',.3,0,.1) for c in('#b85a14','#e0a030','#7a2a0c')];Q=[[],[],[]]
        for k in range(260):a=k*2*pi/260;Q[k%3].append([Vector((r*cos(a+random.uniform(-.02,.02)),r*sin(a),1.36-r*r*.42)) for r in(.2,.4,.62)])
        for k in range(3):tube(Q[k],.014,ir[k]).matrix_world=R
        o=sph(mat('#050505','#101010',.05,coat=1),(0,0,0),1);o.matrix_world=R@Matrix.Translation((0,0,1.325))@Matrix.Diagonal((.27,.27,.05,1));P=[]
        for k in range(26):
            a=random.random()*6.3;q=[]
            for t in np.linspace(0,1,14):e=1.5-t*.85;aa=a+.35*fb(Vector((t*3,k,0)));q.append(Vector((sin(e)*cos(aa),sin(e)*sin(aa),cos(e)))*1.355)
            P.append(q)
        tube(P,.013,mat('#b01a1a','#e05040',.3),lambda t:1-.8*t).matrix_world=R
    if I=='i_bone':
        m=mat('#e0d2b4','#fffbee',.45,.3,.35,7,'#b8a27a');M=Matrix.Rotation(-.75,4,'Z')
        def f(v):y=v.y*1.75;r=.24+.34*abs(v.y)**5;h=max(.001,sqrt(v.x**2+v.z**2));k=r*min(1,h*3)/h;x=v.x*k*1.25;y+=math.copysign(.18*abs(v.x/h)*max(0,abs(v.y)-.6),v.y);return Vector((x,y,v.z*k))*(1+.02*fb(v*6))
        o=sph(m,(0,0,0),1,f,6);o.matrix_world=M
        for y in(-1,1):
            for x in(-1,1):o=sph(m,(0,0,0),1);o.matrix_world=M@Matrix.Translation((x*.27,y*1.62,0))@Matrix.Scale(.34,4)
    if I=='i_liver':sph(flesh('#7d2a20','#e88a70','#4a120e',3,.2),(0,0,0),1.45,lambda v:Vector((v.x*1.08,v.y*(.78-.3*v.x)+.1*v.x,v.z*.5))*(1+.05*fb(v*2)-.08*math.exp(-((v.x-.2+v.y*.15)/.05)**2)),6);sph(mat('#4a7a2a','#d0f090',.15,.3,.1,coat=.8),(.25,-.95,.25),.32,lambda v:Vector((v.x*.75,v.y*1.3,v.z)))
    if I=='i_kid':
        for s in(-1,1):sph(flesh('#9a3028','#ff9a80','#5a1410',3,.15),(s*.72,.1,0),.95,lambda v:Vector((v.x*.68+s*.34*(1-v.y*v.y)*(1 if v.x*s<0 else .35)*1.0,v.y*1.15,v.z*.6)),6)
        tube([[Vector((s*.55,0,.1)),Vector((s*.25,-.3,.1)),Vector((s*.22,-1.6,.1))] for s in(-1,1)],.075,mat('#e0c060','#fff4c0',.3,.4))
        tube([[Vector((s*.55,.2,.1)),Vector((s*.1,.35,.1)),Vector((s*.1,1.5,.1))] for s in(-1,1)],.085,flesh())
    if I=='i_neur':
        m=mat('#5a6fc0','#d8e4ff',.35,.4,.3,6,'#2a3478',coat=.3);sph(m,(0,.15,0),.42,lambda v:v*(1+.16*fb(v*2)));myc(m,6,5,.06);sph(mat('#e0b040','#fff4b0',.3,.3),(0,.15,.32),.17)
    if I=='i_myc':myc(mat('#d8cdb0','#ffffff',.55,.3,.3,8,'#a89670'),8,3,.055)
    if I=='i_mush':
        for p,s,a in(((0,-.3,0),1,0),((-1.0,-.75,-.2),.55,.25),((.98,-.7,-.2),.62,-.22)):
            for m,P in((mat('#e6dcc4','#ffffff',.6,.4,.5,6,'#b8a888'),[(0,-1.0),(.34,-1.0),(.24,-.5),(.2,.1),(.22,.5),(0,.5)]),(mat('#a83a20','#ffb080',.3,.4,.3,5,'#6a1c10',coat=.5),[(.15,.36),(1.0,.22),(1.12,.32),(1.02,.62),(.75,.95),(.4,1.14),(0,1.2)])):
                o=L_(P,m);o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(.22,4,'X')@Matrix.Scale(s,4)
            for _ in range(int(22*s)):a2=random.uniform(-1.4,1.4);h=random.uniform(.3,.95);r=1.09*sqrt(max(0,1-((h-.1)/1.1)**2));o=sph(mat('#f4ead8','#ffffff',.7),(0,0,0),1,None,3);o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(.22,4,'X')@Matrix.Scale(s,4)@Matrix.Translation((r*sin(a2),h+.05,r*cos(a2)))@Matrix.Diagonal((.09,.08,.05,1))
    if I=='i_wheat':
        g=mat('#d0a040','#fff0b0',.4,.3,.3,6,'#8a6018');k=mat('#3a3a34','#90907a',.8,.1,.8,9,'#141410');M=Matrix.Rotation(-.3,4,'Z');tube([[Vector((0,-1.8,0)),Vector((.03,1.5,0))]],.045,g).matrix_world=M
        for i in range(9):
            for x in(-1,1):
                o=sph(k if (i*2+x)%5<2 else g,(0,0,0),1,None,4);p=Vector((x*.2,-.35+i*.23,.06));o.matrix_world=M@Matrix.Translation(p)@Matrix.Rotation(-x*.5,4,'Z')@Matrix.Diagonal((.13,.26,.12,1));tube([[p+Vector((x*.1,.2,0)),p+Vector((x*.42,.95,0))]],.012,g).matrix_world=M
    if I=='i_wind':
        m=mat('#4f8f80','#d8fff0',.6,.2,.8,6,'#234f48')
        for k in range(120):
            t=random.random();a=t*9+random.gauss(0,.18);r=.25+1.35*t;sph(m,(r*cos(a),r*sin(a)*.8,random.gauss(0,.3)),random.uniform(.05,.14)*(1.3-t*.5),None,3)
    if I=='i_snail':
        m=mat('#a8743a','#ffe0a8',.25,.3,.35,6,'#5a3414',coat=.8);n,k=420,28;vs=[];fs=[]
        for i in range(n):
            t=i/n*4.4*2*pi;R=.036*math.exp(.128*t)*1.05;c=Vector((R*cos(t),R*sin(t),.9-R*.62));u=Vector((cos(t),sin(t),0));r=R*.62*(1+.05*sin(t*14))
            for j in range(k):a=j/k*2*pi;vs.append(c+(u*cos(a)+Vector((0,0,1))*sin(a))*r)
        for i in range(n-1):
            for j in range(k):fs.append((i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k))
        me=bpy.data.meshes.new('s');me.from_pydata(vs,[],fs);me.update();obj(me,m);D=7.8
    if I=='i_coat':
        sph(mat('#cfc8c0','#ffffff',.5,.2,.8,4,'#8a8480'),(0,0,0),1.05);T=[trimer(mat(a,b,.4,.35,.3,14)) for a,b in(('#c22a2a','#ff9a83'),('#2a7ac2','#9ad8ff'),('#3a9a4a','#b0f0b0'),('#d0a020','#fff0a0'),('#8a3ac0','#e0b0ff'))]
        for i,d in enumerate(fib(56)):inst(T[(i*7+int(d.y*3+3))%5],d*1.0,up(d,i),1.25)
    if I=='i_fold':
        for k,(a,b) in enumerate((('#c98a2e','#ffe2a0'),('#5f7fa8','#cfe4ff'))):tube([[Vector((.45*cos(t*19+k*pi)-.55+1.1*k,(t-.5)*3,.45*sin(t*19+k*pi))) for t in np.linspace(0,1,200)]],.13,mat(a,b,.3,.3,.15,coat=.5))
    if I=='i_plaq':
        m=mat('#a86a34','#ffe0b0',.5,.3,.6,8,'#5a3010')
        tube([[d*.2,d*1.0+Vector([random.uniform(-.2,.2) for _ in 'xyz']),d*random.uniform(1.2,1.6)] for d in fib(330)],.05,m,lambda t:1-.5*t);sph(m,(0,0,0),.8,lambda v:v*(1+.2*fb(v*3)))
    if I=='i_perm':
        virus(.55,34);g=mat('#cfeaff','#ffffff',.04,0,.12,3,trans=.95,coat=1);bpy.ops.mesh.primitive_cube_add(size=2.1);o=bpy.context.object;o.data.materials.append(g);o.rotation_euler=(.45,.6,.1);b=o.modifiers.new('b','BEVEL');b.width=.12;b.segments=4
    if I=='i_cryst':
        g=mat('#9fd4ff','#ffffff',.05,0,.05,3,trans=.8,coat=1)
        for x,y,h,r,a in((0,-1.2,2.7,.36,0),(-.5,-1.1,1.9,.28,.38),(.55,-1.1,2.1,.3,-.35),(-.95,-1.0,1.2,.22,.7),(1.0,-1.0,1.3,.22,-.72)):o=L_([(0,0),(r,0),(r,h*.75),(0,h)],g,1,6);o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z');[setattr(p,'use_smooth',False) for p in o.data.polygons]
    if I=='i_meat':
        sph(flesh('#a82a26','#ff9a80','#d88a7a',3.2,.2),(0,0,0),1.4,lambda v:Vector((v.x*1.1+.12*v.y,v.y*.82*(1-.2*v.x),max(-.3,min(.3,v.z*.8))))*(1+.05*fb(v*1.8)),6);sph(mat('#f0dcc0','#ffffff',.3,.5,.3,coat=.5),(0,0,-.06),1.52,lambda v:Vector((v.x*1.1+.12*v.y,v.y*.82*(1-.2*v.x),max(-.24,min(.24,v.z*.8))))*(1+.05*fb(v*1.8)),6);sph(mat('#e8dcc4','#ffffff',.4,.3,.3),(-.75,.15,.26),.26,lambda v:Vector((v.x,v.y,v.z*.5)))
    if I=='i_mask':
        m=mat('#6fb4d0','#e8fbff',.7,.3,.5,16,'#4f94b0');sph(m,(0,0,0),1.3,lambda v:Vector((v.x*1.05,round(v.y*5.5)/5.5*.72*.35+v.y*.72*.65,max(-.05,v.z)*.55)),7);tube([[Vector((s*1.2,.45,0)),Vector((s*1.75,.5,-.1)),Vector((s*1.75,-.5,-.1)),Vector((s*1.2,-.45,0))] for s in(-1,1)],.035,mat('#ffffff','#ffffff',.6));tube([[Vector((-1.2,.52,.1)),Vector((0,.66,.55)),Vector((1.2,.52,.1))],[Vector((-1.2,-.52,.1)),Vector((0,-.66,.55)),Vector((1.2,-.52,.1))]],.05,mat('#e8f4f8','#ffffff',.6))
    if I=='i_pupp':
        for s in(-1,1):sph(flesh('#d99a96','#ffe3da','#b8655f',4,.2),(s*.42,-.1,0),1,lambda v:Vector((v.x*.62,v.y*.95,v.z*.9))*(1-.12*max(0,min(1,1-abs(noise.noise(v*3.4+Vector((s,0,0))))*3))**2),7)
        worm(mat('#5a2a8a','#d8a0ff',.25,.4,.2,8,'#301050',coat=.7),.13,lambda t:Vector((-1.35+2.7*t,.35*sin(t*14)-.05,.95*sin(pi*t)+.12)),260,90)
    if I in('i_flea','i_rat'):
        if I=='i_flea':
            b=mat('#7a3416','#ffb878',.2,.4,.25,9,'#3a1406',coat=.8);d=mat('#2a120a','#c08050',.3,.2,.2);R=Matrix.Rotation(-.25,4,'Z')
            for k in range(9):
                t=k/8;r=.34+.52*sin(pi*(t*.72+.12));o=sph(b,(0,0,0),1);o.matrix_world=R@Matrix.Translation((.95-2.0*t,.12-.10*sin(t*3),0))@Matrix.Rotation(.12-t*.3,4,'Z')@Matrix.Diagonal((.25,r,.36,1))
            o=sph(b,(0,0,0),1);o.matrix_world=R@Matrix.Translation((1.18,.0,0))@Matrix.Diagonal((.3,.3,.26,1));o=sph(mat('#080404','#a08080',.1,coat=1),(0,0,0),1);o.matrix_world=R@Matrix.Translation((1.27,.1,.2))@Matrix.Scale(.065,4);P=[]
            for z in(.18,-.18):
                P+=[[Vector((.55,-.5,z)),Vector((.85,-.95,z)),Vector((.6,-1.3,z)),Vector((.95,-1.5,z))],[Vector((.15,-.6,z)),Vector((.3,-1.1,z)),Vector((-.05,-1.4,z)),Vector((.25,-1.62,z))],[Vector((-.3,-.6,z)),Vector((-.1,-1.15,z)),Vector((-1.0,-.55,z)),Vector((-1.35,-1.5,z)),Vector((-.95,-1.68,z))]]
            tube(P,.075,b,lambda t:1.15-.7*t).matrix_world=R;Q=[[Vector((1.32,-.15,0)),Vector((1.42,-.6,.03))]]
            for k in range(46):x=random.uniform(-1.05,.9);s=random.choice((-1,1));y=.12+s*(.34+.5*sin(pi*((.95-x)/2*.72+.12)));Q.append([Vector((x,y*.95,.1)),Vector((x-.22,y+s*.14,.14))])
            tube(Q,.016,d,lambda t:1-.7*t).matrix_world=R
        else:
            f=mat('#5a4c44','#cbb8a8',.75,.15,.9,16,'#2c2420');k=mat('#d09a8c','#ffe0d4',.4,.5,.2,6,'#a86a60');P=[]
            def body(v):x=v.x;r=.62*(1-.18*x)*(1-.25*max(0,x)**2);return Vector((x*1.15,v.y*r+.05-.12*x,v.z*r*.8))*(1+.03*fb(v*5))
            sph(f,(-.25,-.1,0),1,body,6);sph(f,(1.0,-.05,.05),1,lambda v:Vector((v.x*.55,v.y*.36*(1-.45*max(0,v.x)),v.z*.32*(1-.45*max(0,v.x)))),5);sph(k,(1.55,-.1,.05),.07)
            for z in(-.22,.25):o=sph(k,(.72,.32,z),1);o.matrix_world=Matrix.Translation((.72,.32,z))@Matrix.Rotation(.3,4,'Z')@Matrix.Diagonal((.1,.2,.17,1))
            sph(mat('#050303','#806060',.08,coat=1),(1.16,.1,.3),.065);tube([[Vector((-1.3+-.62*sin(t*2.6),-.25-.1*t+.95*t*t,-.1+.2*t)) for t in np.linspace(0,1,40)]],.085,k,lambda t:1-.8*t)
            tube([[Vector((x,-.5,z)),Vector((x+.1,-.8,z)),Vector((x+.32,-.84,z))] for x in(-.8,.45) for z in(-.25,.32)],.085,k,lambda t:1-.4*t);W=[]
            for q in range(9):W.append([Vector((1.42,-.1,.12)),Vector((1.6+random.random()*.2,.25-q*.08,.35+random.random()*.2))])
            tube(W,.008,mat('#e8e0d8','#ffffff'))
            for q in range(900):
                a=random.uniform(-1,1);t=random.uniform(-.5,2.4);v=Vector((a,sqrt(1-a*a)*sin(t),sqrt(1-a*a)*cos(t)));p=body(v)+Vector((-.25,-.1,0));P.append([p,p+v*.05+Vector((-.13,-.02,0))])
            tube(P,.009,f,lambda t:1-.8*t)
    if I=='i_hour':
        w=mat('#6a3a1c','#d8a070',.35,.1,.2,7,'#3a1c0a',coat=.5);gl=mat('#eef8ff','#ffffff',.03,0,0,trans=1,coat=1);sd=mat('#d8a04a','#fff0b0',.7,.2,.5,14);R=Matrix.Rotation(-.2,4,'Z')
        for y in(-1.45,1.45):L_([(0,y-.13),(.95,y-.13),(1.0,y),(.95,y+.13),(0,y+.13)],w).matrix_world=R
        tube([[Vector((x,-1.4,z)),Vector((x,1.4,z))] for x,z in((-.8,.2),(.8,.2),(0,-.85))],.07,w).matrix_world=R;L_([(.72*abs(sin(t*pi/2.6))**.7*(1 if abs(t)<1.2 else (1.3-abs(t))*9.9)+.05,t) for t in np.linspace(-1.3,1.3,60)],gl).matrix_world=R;L_([(0,-1.27),(.6,-1.25),(.66,-1.0),(0,-.45)],sd).matrix_world=R;L_([(0,.12),(.12,.2),(.42,.62),(0,.66)],sd).matrix_world=R;tube([[Vector((0,.2,0)),Vector((0,-.6,0))]],.025,sd).matrix_world=R
    if I=='i_petri':
        gl=mat('#eef8ff','#ffffff',.04,0,0,trans=1,coat=1);ag=mat('#c8923a','#ffe0a0',.2,.5,.05,4,coat=.7);R=Matrix.Rotation(1.05,4,'X')
        L_([(0,-.14),(1.5,-.14),(1.5,.2),(1.44,.2),(1.44,-.08),(0,-.08)],gl).matrix_world=R;L_([(0,-.07),(1.43,-.07),(1.43,.03),(0,.04)],ag).matrix_world=R;cs=[mat(a,b,.4,.3,.6,9) for a,b in(('#e8e0c8','#ffffff'),('#5f8f6a','#d0ffd8'),('#c84a3a','#ffb0a0'))]
        for _ in range(34):a=random.random()*6.3;r=1.25*sqrt(random.random());o=sph(random.choice(cs),(0,0,0),1,None,3);s=random.uniform(.06,.24);o.matrix_world=R@Matrix.Translation((r*cos(a),.05,r*sin(a)))@Matrix.Diagonal((s,s*.35,s,1))
    if I=='i_lock':
        m=mat('#b8862e','#fff0b8',.25,0,.15,8,'#6a4510',metal=1);s=mat('#aab2ba','#ffffff',.2,0,.05,metal=1);R=Matrix.Rotation(.3,4,'Y')@Matrix.Rotation(-.1,4,'X');sph(m,(0,-.45,0),1,lambda v:Vector((math.copysign(min(1,abs(v.x)*1.6),v.x)*.95,math.copysign(min(1,abs(v.y)*1.6),v.y)*.8,math.copysign(min(1,abs(v.z)*1.6),v.z)*.34)),6).matrix_world=R@Matrix.Translation((0,-.45,0));tube([[Vector((.62*cos(t),.35+.95*max(0,sin(t))**.8,0)) for t in np.linspace(0,pi,40)]],.13,s).matrix_world=R
        k=mat('#0a0604','#201008',.6);sph(k,(0,0,0),1).matrix_world=R@Matrix.Translation((0,-.35,.33))@Matrix.Diagonal((.16,.16,.04,1));sph(k,(0,0,0),1).matrix_world=R@Matrix.Translation((0,-.62,.33))@Matrix.Diagonal((.07,.26,.04,1))
    if I=='i_key':
        m=mat('#c89a3a','#fff4c0',.25,0,.2,8,'#7a5010',metal=1);R=Matrix.Rotation(-.8,4,'Z')@Matrix.Rotation(.3,4,'Y');tube([[Vector((.5*cos(t),1.15+.5*sin(t),0)) for t in np.linspace(0,2*pi,50)]],.12,m).matrix_world=R;tube([[Vector((0,.65,0)),Vector((0,-1.6,0))],[Vector((0,-1.5,0)),Vector((.5,-1.5,0))],[Vector((0,-1.15,0)),Vector((.38,-1.15,0))],[Vector((.5,-1.5,0)),Vector((.5,-1.3,0))]],.12,m).matrix_world=R
    if I=='i_sciss':
        s=mat('#c8d0d8','#ffffff',.15,0,.03,metal=1);h=mat('#b0202a','#ff9a90',.25,.2,.05,coat=.7)
        for q in(-1,1):
            R=Matrix.Rotation(q*.36,4,'Z')@Matrix.Translation((0,0,q*.05));me=bpy.data.meshes.new('b');me.from_pydata([(-.13,-.3,z) for z in(-.04,.04)]+[(.13,-.3,z) for z in(-.04,.04)]+[(.13*q,1.75,z) for z in(-.02,.02)],[],[(0,1,3,2),(0,2,4),(1,5,3),(0,4,5,1),(2,3,5,4)]);me.update();obj(me,s,False).matrix_world=R;tube([[Vector((-q*.05,-.25,0)),Vector((-q*.12,-.75,0))]],.09,s).matrix_world=R;tube([[Vector((-q*.22+.33*cos(t),-1.15+.42*sin(t),0)) for t in np.linspace(0,2*pi,50)]],.11,h).matrix_world=R
        sph(s,(0,0,.1),.12)
    if I=='i_iron':
        m=mat('#7a4a34','#e8a080',.6,0,.9,7,'#3a2018',metal=.7);n=mat('#8a9098','#ffffff',.3,0,.3,9,'#5a4a44',metal=1)
        sph(m,(-.25,.15,-.2),1.0,lambda v:v*(1+.28*noise.noise(v*1.7)+.1*fb(v*5)),6)
        for x,y,a in((.7,-.6,.5),(.2,-1.0,-1.0),(1.0,.35,-.15)):R=Matrix.Translation((x,y,.6))@Matrix.Rotation(a,4,'Z');tube([[Vector((0,-.9,0)),Vector((0,.7,0))]],.075,n,lambda t:min(1,.15+t*6)).matrix_world=R;L_([(0,.68),(.2,.68),(.2,.76),(0,.78)],n).matrix_world=R
    if I=='i_crowd':
        for x,y,z,s,c in((-1.05,-.15,-.6,.9,'#4a5a72'),(1.05,-.1,-.7,.9,'#5a6a52'),(0,.25,-1.1,.9,'#6a5a5a'),(-.55,-.6,.1,1.0,'#7a4a42'),(.6,-.65,.2,1.0,'#3f5f6a')):m=mat(c,'#e8e0dc',.55,.2,.3,8);sph(m,(x,y+.62*s,z),.36*s,lambda v:Vector((v.x*.88,v.y*1.1,v.z)));sph(m,(x,y-.35*s,z),1,lambda v,s=s:Vector((v.x*.66*s,v.y*.62*s*(1 if v.y<0 else .85),v.z*.36*s)))
    if I=='i_tick':
        b=mat('#5a2a1c','#d8907a',.2,.4,.4,7,'#2a0e08',coat=.8);d=mat('#241008','#a07050',.3,.1,.3);sph(b,(0,-.25,0),1,lambda v:Vector((v.x*.85,v.y*1.0,v.z*.5))*(1+.03*fb(v*6)),6);sph(d,(0,.32,.25),1,lambda v:Vector((v.x*.48,v.y*.42,v.z*.3)));sph(d,(0,.86,.05),.2);P=[]
        for x in(-1,1):
            for k in range(4):a=.95-k*.55;P.append([Vector((x*.45,.35-k*.2,0)),Vector((x*(1.0+.1*k),.35-k*.2+a*.5,.4)),Vector((x*1.45,.35-k*.25+a*.8,-.05)),Vector((x*1.65,.35-k*.3+a*1.05,-.2))])
        tube(P,.085,d,lambda t:1.1-.6*t)
    if I=='i_bread':
        cr=mat('#8a4a1c','#f0b070',.6,.2,.9,5,'#4a2208');k=mat('#1c1418','#806a80',.6,.1,.5);sph(cr,(0,.15,0),1,lambda v:Vector((v.x*1.55,v.y*.85*(1 if v.y>0 else .6),v.z*.8))*(1+.05*fb(v*3)-.10*max(0,math.cos(v.x*9))**8*max(0,v.y)),6)
        for x,y,a in((-.6,-1.0,.5),(.15,-1.15,-.3),(.8,-.95,.9)):o=sph(k,(0,0,0),1);o.matrix_world=Matrix.Translation((x,y,.6))@Matrix.Rotation(a,4,'Z')@Matrix.Diagonal((.38,.11,.11,1))
    if I in('i_tube','i_bottle'):
        gl=mat('#eef8ff' if I=='i_tube' else '#8a4a14','#ffffff' if I=='i_tube' else '#ffc080',.03,0,0,trans=1 if I=='i_tube' else .8,coat=1)
        if I=='i_tube':
            for x,c,a in((-.62,'#c0202a',.12),(0,'#d8a020',0),(.62,'#2a7ac0',-.12)):R=Matrix.Translation((x,0,0))@Matrix.Rotation(a,4,'Z');L_([(0,-1.55),(.15,-1.52),(.26,-1.38),(.28,-1.2),(.28,1.4),(.34,1.45),(.34,1.5),(.23,1.5),(.23,-1.2),(0,-1.45)],gl).matrix_world=R;L_([(0,-1.44),(.12,-1.4),(.21,-1.25),(.215,.4),(0,.4)],mat(c,'#ffffff',.1,.3,0,trans=.3,coat=1)).matrix_world=R
        else:
            R=Matrix.Rotation(-.12,4,'Z');L_([(0,-1.5),(.82,-1.5),(.88,-1.4),(.88,.35),(.8,.55),(.36,.8),(.36,1.1),(0,1.1)],gl).matrix_world=R;L_([(.0,1.05),(.44,1.05),(.44,1.5),(0,1.52)],mat('#e8e4dc','#ffffff',.4)).matrix_world=R;L_([(.89,-1.1),(.895,-1.1),(.895,.1),(.89,.1)],mat('#f0e6d0','#ffffff',.7)).matrix_world=R;c=mat('#a01822','#ff8a80',.5);tube([[Vector((-.3,-.5,.9)),Vector((.3,-.5,.9))]],.11,c).matrix_world=R;tube([[Vector((0,-.8,.92)),Vector((0,-.2,.92))]],.11,c).matrix_world=R
    if I=='i_moon':
        def f(v):
            h=0
            for c,r in CR:h-=.05*max(0,1-((v-c).length/r)**2)-.03*math.exp(-(((v-c).length-r)/(.12*r))**2)
            return v*(1+h+.01*fb(v*6))
        CR=[(Vector([random.gauss(0,1),random.gauss(0,1),abs(random.gauss(0,1))]).normalized(),random.uniform(.08,.32)) for _ in range(46)];sph(mat('#a8a49c','#e8e4dc',.95,0,.4,4,'#6a665f',coat=0),(0,0,0),1.5,f,7)
    if I=='i_tooth':
        m=mat('#f0e8d4','#ffffff',.15,.5,.1,4,'#d0b888',coat=1);sph(m,(0,.45,0),1,lambda v:Vector((v.x*.92,v.y*.72+.12*math.cos(v.x*7)*max(0,v.y),v.z*.72)),6)
        for x in(-.45,.45):sph(m,(x,-.75,0),1,lambda v,x=x:Vector((v.x*.36*(1+.5*v.y)-.18*x*v.y,v.y*.95,v.z*.4*(1+.4*v.y))))
        sph(mat('#2a1810','#6a4030',.8),(.35,.98,.4),.2)
    if I=='i_stom':
        m=flesh('#c86a5a','#ffd0c0','#8a332c',4,.3);tube([[Vector((-.35,1.75,0)),Vector((-.3,1.2,0)),Vector((.0,.8,0)),Vector((.45,.45,0)),Vector((.62,-.1,0)),Vector((.4,-.65,0)),Vector((-.15,-.95,0)),Vector((-.75,-.85,0)),Vector((-1.15,-.5,0)),Vector((-1.35,-.9,0)),Vector((-1.3,-1.5,0))]],.75,m,lambda t:[.25,.27,.7,1,1.0,.95,.72,.42,.27,.3,.3][min(10,int(t*10+.5))])
        for o in list(S.collection.objects):
            if o.type=='CURVE':o.data.splines[0].type='NURBS';o.data.splines[0].use_endpoint_u=True;o.data.splines[0].order_u=4;o.data.splines[0].resolution_u=16
    if I=='i_leaf':
        g=mat('#4a7a2a','#d0f0a0',.4,.4,.5,6,'#7a5a1c');sph(g,(0,0,0),1,lambda v:(lambda t:Vector((v.x*.85*max(0,(1-t*t))**.7*1.2,t*1.6,.25*abs(v.x)-.25*t*t+(.03 if v.z>0 else -.03)+.03*math.sin(t*22-abs(v.x)*10))))(v.y),7);tube([[Vector((0,-2.0,-.3)),Vector((0,-1.4,-.12)),Vector((0,0,.05)),Vector((0,1.5,-.2))]],.05,mat('#a8c060','#ffffff'),lambda t:1.1-t)
        for _ in range(16):a,b=random.uniform(-.55,.55),random.uniform(-.9,.9);o=sph(mat('#3a2010','#a07040',.8),(0,0,0),1,None,3);o.matrix_world=Matrix.Translation((a*(1-b*b*.6),b*1.3,.1-.2*b*b))@Matrix.Diagonal((.11,.11,.05,1))
    if I=='i_fish':
        m=mat('#6a8a9a','#f0faff',.2,.3,.6,16,'#2f4a5a',coat=.8);R=Matrix.Rotation(.2,4,'Z');sph(m,(0,0,0),1,lambda v:Vector((v.x*1.35,v.y*.62*(1-.25*v.x)*(1-.45*max(0,-v.x)),v.z*.3)),6).matrix_world=R;f=mat('#4a6a7a','#d8f0ff',.35,.3,.3,12,trans=.2)
        for P in([(-1.15,0),(-1.85,.62),(-1.6,0),(-1.85,-.62)],[(-.4,.5),(-.55,1.0),(.45,.62),(.5,.5)],[(.1,-.5),(-.25,-.95),(-.35,-.45)]):me=bpy.data.meshes.new('f');me.from_pydata([(x,y,0) for x,y in P],[],[tuple(range(len(P)))]);me.update();o=obj(me,f,False);o.modifiers.new('s','SOLIDIFY').thickness=.05;o.matrix_world=R
        sph(mat('#0a0a0a','#303030',.05,coat=1),(0,0,0),1).matrix_world=R@Matrix.Translation((.95,.12,.2))@Matrix.Scale(.09,4)
    if I=='i_soil':
        s=mat('#4a2e1c','#a07a58',.95,0,1,6,'#24140a');sph(s,(0,-.5,0),1,lambda v:Vector((v.x*1.55,(v.y*.8 if v.y>0 else v.y*.5),v.z*.9))*(1+.13*fb(v*4)+.05*fb(v*14)),6);g=mat('#5a8a2a','#d8f8a0',.4,.4,.2)
        for a,l in((-.5,1.0),(.0,1.3),(.45,.9)):tube([[Vector((a*.4,.1,0)),Vector((a*.6,.1+l*.6,.05)),Vector((a*1.5,.1+l,.1))]],.05,g,lambda t:1.1-t)
        for _ in range(26):a=random.random()*6.3;r=random.uniform(.3,1.3);sph(s,(r*cos(a),-.2+random.uniform(-.3,.35),.5+random.random()*.4),random.uniform(.06,.17),None,2)
    if I=='i_helm':
        m=mat('#4c5233','#a8b088',.75,0,.5,14,'#33381f');sph(m,(0,.1,0),1.5,lambda v:Vector((v.x*(1+.10*max(0,.25-v.y)),max(v.y,-.18)*.98,v.z*1.12)),7);tube([[Vector((1.63*cos(t),-.2+.10*sin(t)*0,1.78*sin(t))) for t in np.linspace(0,2*pi,90)]],.07,mat('#3a3f26','#8a9068',.7))
        s=mat('#5a4a30','#b8a070',.8,0,.6,20)
        tube([[Vector((-1.45,-.2,.7)),Vector((-1.0,-1.0,.95)),Vector((0,-1.55,1.05)),Vector((1.0,-1.0,.95)),Vector((1.45,-.2,.7))]],.075,s)
        tube([[Vector((1.52*cos(t),.28,1.68*sin(t))) for t in np.linspace(.1,pi-.1,50)]],.06,s);sph(mat('#2a2a22','#9a9a80',.4,metal=1),(0,-1.55,1.08),.14)
    if I=='i_chain':
        m=mat('#8a9098','#ffffff',.22,0,.3,9,'#4a3a34',metal=1)
        for k in range(4):R=Matrix.Rotation(-.75,4,'Z')@Matrix.Translation((0,1.45-k*.97,0))@Matrix.Rotation(pi/2*(k%2)+.35,4,'Y');tube([[Vector((.36*cos(t),.36*sin(t)+math.copysign(.32,sin(t)),0)) for t in np.linspace(.001,2*pi+.001,60)]],.14,m).matrix_world=R
B=what=='blood'
light((-3.4,4.2,3.6),1.4,740,(1,.93,.84));light((4.6,1.6,-2.2),1.6,1150,(.50,.70,1));light((-4.4,-1.6,-2.6),1.6,760,(1,.30,.24));light((.6,-4.0,2.6),3,75,(1,.65,.6));light((1.5,3.2,5),4,70,(.9,.95,1))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bgn=w.node_tree.nodes['Background'];bgn.inputs[0].default_value=(.24,.22,.32,1) if not B else (.12,.01,.015,1);bgn.inputs[1].default_value=.5
c=bpy.data.cameras.new('c');c.lens=lens;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);co.location=(0,0,D);S.camera=co;c.dof.use_dof=True;c.dof.focus_distance=D-(.7 if what[:2]!='i_' else .35);c.dof.aperture_fstop=.6 if what[:2]!='i_' else 1.5
S.render.engine='CYCLES';S.cycles.samples=SMP;S.cycles.use_denoising=True;S.cycles.device='CPU';S.cycles.max_bounces=8;S.cycles.caustics_refractive=True;S.cycles.caustics_reflective=True;S.render.film_transparent=not B
S.render.resolution_x=RES;S.render.resolution_y=RES if not B else RES*9//20
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - High Contrast';S.view_settings.exposure=.12;S.render.filepath=OUT;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
bpy.ops.render.render(write_still=True)
