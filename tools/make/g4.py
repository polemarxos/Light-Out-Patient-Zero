src=open('/home/claude/plague/art/germs2.py').read();i=src.index('def light(loc');exec(src[:i]+src[i:].split('def shell')[0])
def curve(pts,r,m,tp=lambda t:1):
    o=tube([pts],r,m,tp);s=o.data.splines[0];s.type='NURBS';s.use_endpoint_u=True;s.order_u=4;s.resolution_u=14;o.data.bevel_resolution=8;return o
def body(f,m,sub=7):
    o=obj(ico(sub,f),m);return o
def tree(f,m,start,head,n,r,step=.085,depth=0,lift=1.0):
    d=Vector(start).normalized();h=Vector(head);pts=[]
    for k in range(n):
        h=(h-h.dot(d)*d).normalized();a=.55*noise.noise(d*3.1+Vector((depth,k*.05,0)));h=(Matrix.Rotation(a*.6,3,d)@h);pts.append(f(d.copy())*lift);d=(d+h*step).normalized()
        if depth<3 and k>2 and random.random()<.30:tree(f,m,d,Matrix.Rotation(random.choice((-1,1))*random.uniform(.5,1.0),3,d)@h,int((n-k)*.75),r*(1-.6*k/n)*.62,step,depth+1,lift)
    if len(pts)>3:curve(pts,r,m,lambda t:1-.75*t)
fine=lambda v:.012*fb(v*9)+.005*fb(v*26)
def wet(b,e,d,s=7,bump=.5,sss=.35):return mat(b,e,.22,sss,bump,s,d,coat=1)
k=what
if k[:5]=='virus' and k[-1] in '123':ST=int(k[-1]);k='virus'
if k=='heart':
    def f(v):
        y=v.y;q=Vector((v.x*(1.02+.10*y)-.18*min(0,y)*-1.2,y*1.35,v.z*.92*(1+.05*y)));t=max(0,-y);q.x*=1-.42*t**1.5;q.z*=1-.38*t**1.5;q.x+=.30*t**1.3
        g=math.exp(-((v.x*.9-v.y*.35-.02)/.10)**2)*(v.z>0);return q*(1-.06*g+fine(v)*1.6+.02*fb(v*2.4))
    m=wet('#a11d1f','#ff9a86','#4d0a10',5,.45);body(f,m)
    fat=mat('#e8b860','#fff0c0',.3,.6,.5,14,'#c88a3a',coat=.8)
    for _ in range(0):
        a=random.gauss(0,.085);t=random.uniform(-.55,.75);d=Vector((.02+.35*t+a,t,.9)).normalized();s=random.uniform(.03,.075);o=obj(ico(3,lambda v:v*(1+.25*fb(v*2+d*9))),fat);o.matrix_world=Matrix.Translation(f(d)*.985)@up(d).to_matrix().to_4x4()@Matrix.Diagonal((s*1.3,s*1.3,s*.8,1))
    ar=wet('#d8232a','#ff9c8c','#8a0c14',6,.2);ve=wet('#3a4f9e','#a8c0ff','#1c2a66',6,.2)
    tree(f,ar,(.25,.75,.62),(-.15,-1,.2),17,.052,lift=1.012);tree(f,ve,(.40,.70,.60),(.35,-1,.2),15,.046,lift=1.012);tree(f,ar,(-.55,.55,.62),(-.3,-1,.1),14,.045,lift=1.012);tree(f,ar,(-.05,.45,.85),(-.25,-1,.1),14,.04,lift=1.012);tree(f,ve,(.75,.35,.5),(-.1,-1,.2),14,.042,lift=1.012);tree(f,ve,(-.15,.7,.7),(-.6,-.8,.3),13,.04,lift=1.012)
    V=Vector
    curve([V((-.1,.7,.1)),V((-.12,1.25,.15)),V((.02,1.75,.05)),V((.45,1.95,-.1)),V((.85,1.65,-.2)),V((.92,1.15,-.35))],.27,ar)
    for x,l in((.10,2.45),(.38,2.55),(.62,2.35)):curve([V((x,1.75,-.03)),V((x+.02,2.05,-.02)),V((x+.10,l,0))],.095,ar)
    curve([V((.25,.65,.5)),V((.12,1.15,.58)),V((.42,1.48,.42)),V((.95,1.55,.12)),V((1.35,1.5,-.1))],.235,ve);curve([V((-.72,.55,0)),V((-.68,1.2,0)),V((-.70,1.85,0)),V((-.66,2.4,0))],.215,ve)
    at=wet('#8d191d','#ff9a86','#4d0a10',6,.7)
    for p,s in((V((-.86,.62,.12)),.52),(V((.82,.72,.05)),.45)):o=obj(ico(6,lambda v:v*(1+.14*fb(v*2.2)+.03*fb(v*8))),at);o.matrix_world=Matrix.Translation(p)@Matrix.Diagonal((s*.95,s*1.15,s,1))
    D,Lz=9.6,78;off=(-.12,-.42)
if k=='lung':
    m=wet('#c9616c','#ffd6d0','#8c2f3c',9,.7);r1=wet('#c01f2c','#ff9c8c','#7a0c14',6,.2);r2=wet('#4a4fa0','#a8c0ff','#262a66',6,.2);cart=mat('#e8d9c4','#fff8ea',.3,.4,.3,8,'#b89a80',coat=.8);V=Vector
    for s in(-1,1):
        def f(v,s=s):
            y=v.y;x=v.x*s;w=.86*(1-.34*max(0,y)**1.6)*(1+.10*max(0,-y));q=V((x*w*(1 if x>0 else .58),y*1.42,v.z*.62*(1-.25*max(0,y))));c1=math.exp(-((y+.10-.55*x)/.035)**2)*.075;c2=math.exp(-((y-.36+.25*x)/.035)**2)*.07*(s<0);cell=noise.cell(v*9)*.012
            return V((q.x*s,q.y,q.z))*(1-c1-c2+fine(v)*1.3+cell)+V((s*.80,-.35,0))
        body(f,m)
        for st,hd,mm in(((-.8*s,.15,.55),(s,.5,0),r1),((-.8*s,.0,.6),(s,-.5,0),r1),((-.8*s,-.15,.55),(s*.5,-1,0),r2),((-.75*s,.3,.55),(s*.5,1,0),r2)):tree(lambda d:f(d)+d*.014,mm,(st[0]*.55,st[1],.8),hd,16,.036,.085)
        curve([V((0,.62,.05)),V((s*.18,.38,.10)),V((s*.45,.18,.16)),V((s*.62,-.02,.12))],.135,cart)
    for y in np.linspace(.62,2.05,11):tube([[V((.185*cos(t),y,.05+.185*sin(t))) for t in np.linspace(0,2*pi,40)]],.055,cart)
    curve([V((0,.55,.05)),V((0,1.2,.05)),V((0,1.7,.05)),V((0,2.12,.05))],.165,wet('#c98a80','#ffe0d8','#8a4a44'));D,Lz=9.6,74;off=(0,-.35)
if k=='syr':
    R=Matrix.Rotation(-.72,4,'Z');V=Vector
    def cyl(r,y0,y1,m,seg=96,bev=.02):
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=y1-y0);o=bpy.context.object;o.matrix_world=R@Matrix.Translation((0,(y0+y1)/2,0))@Matrix.Rotation(-pi/2,4,'X');o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4
        for p in o.data.polygons:p.use_smooth=True
        o.modifiers.new('e','EDGE_SPLIT');return o
    gl=mat('#ffffff','#ffffff',.02,0,0,1,trans=1,coat=1);bs=next(n for n in gl.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['IOR'].default_value=1.45
    bs.inputs['Transmission Weight'].default_value=0;bs.inputs['Alpha'].default_value=.10;bs.inputs['Base Color'].links and gl.node_tree.links.remove(bs.inputs['Base Color'].links[0]);bs.inputs['Base Color'].default_value=(.75,.85,1,1);liq=mat('#c40c16','#ff6a4a',.06,.6,.0,3,'#8a0610',coat=1);st=mat('#c8ccd2','#ffffff',.14,0,.05,8,metal=1);bl=mat('#15171c','#4a505c',.35,0,.1,8);wh=mat('#e4e8ee','#ffffff',.25,.1,.05,6,coat=.6)
    o=cyl(.44,-1.0,1.05,gl);sd=o.modifiers.new('s','SOLIDIFY');sd.thickness=.05
    cyl(.375,-.98,.12,liq);cyl(.385,.12,.34,bl,bev=.05);cyl(.10,.34,2.0,wh);cyl(.42,1.98,2.08,wh,bev=.04);cyl(.60,1.0,1.10,wh,bev=.04);cyl(.17,-1.28,-1.0,wh,bev=.03);cyl(.10,-1.42,-1.26,st);cyl(.026,-2.55,-1.4,st,24,.004)
    for i in range(11):
        l=.62 if i%5==0 else .36;y=-.85+i*.165;tube([[V((.452*sin(a),y,.452*cos(a))) for a in np.linspace(-.05,l*1.3,14)]],.011,bl).matrix_world=R
    dp=obj(ico(5,lambda v:V((v.x*.085,(v.y*.10 if v.y<0 else v.y*.16*(1-.2*v.y)),v.z*.085))),liq);dp.matrix_world=Matrix.Translation(R@V((0,-2.62,0)))
    D,Lz=9.6,68;off=(0,.12)
if k=='virus':
    n0=mat(*[('#8f9aa8','#e8f0ff'),('#8a727c','#f4dcdc'),('#4a3038','#d08a7a')][ST-1],.35,.5,.5,14,['#4a5262','#4e333e','#1e1016'][ST-1],coat=.5);f=lambda v:v*(1+.03*fb(v*2.6)+.012*fb(v*9));body(f,n0)
    lip=ico(2);lip.materials.append(mat(['#a7b1c0','#a98e98','#5a3a42'][ST-1],['#ffffff','#ffeaea','#e8a090'][ST-1],.3,.4,.2,5,['#7682a0','#6e4a58','#2a161c'][ST-1],coat=.6))
    for i,d in enumerate(fib(2600)):inst(lip,f(d)*1.004,None,.029*random.uniform(.8,1.2))
    sp=trimer(mat(['#a80f1c','#a80f3c','#8a0614'][ST-1],['#ff7a5e','#ff7a96','#ff5a36'][ST-1],.28,.4,.5,22,['#5a0610','#50061e','#30020a'][ST-1],coat=.7),.42,.135);gly=ico(2,lambda v:v*(1+.3*fb(v*3)));gly.materials.append(mat('#ff9a4a','#ffe0b0',.3,.5,.4,9,'#c85a1a',coat=.6));M_=ico(3,lambda v:v*(1+.2*fb(v*2)));M_.materials.append(mat('#e8a92e','#fff0b0',.3,.4,.4,8,'#a86a10',coat=.6))
    for i,d in enumerate(fib([50,82,112][ST-1])):
        d=(d+Vector([random.gauss(0,.045) for _ in range(3)])).normalized();tl=(d+Vector([random.gauss(0,.13) for _ in range(3)])).normalized();q=up(tl,random.random()*6);inst(sp,f(d)*.985,q,random.uniform(.92,1.08))
        for _ in range(5):a=random.random()*6.28;hh=random.uniform(.16,.40);p=f(d)*.985+q@Vector((.15*cos(a),.15*sin(a),hh));inst(gly,p,None,random.uniform(.016,.03))
    for d in fib(190):
        d=(d+Vector([random.gauss(0,.06) for _ in range(3)])).normalized();inst(M_,f(d)*1.012,None,random.uniform(.025,.055))
    D,Lz=9.6,104;off=(0,0)

V=Vector
if k=='eye':
    n=mat('#f3ece6','#ffffff',.12,.45,.05,5,'#e6c9c0',coat=1);f=lambda v:v*(1 if v.z<.885 else 1-.16*min(1,(v.z-.885)/.012));sph=obj(ico(7,f),n);R=(Matrix.Rotation(.22,3,'X')@Matrix.Rotation(.30,3,'Y')).to_4x4();sph.matrix_world=R@Matrix.Scale(1.42,4)
    ir=bpy.data.meshes.new('i');N=220;vs=[];fs=[];M=26
    for i in range(M+1):
        r=.20+.44*i/M
        for j in range(N):
            a=j/N*2*pi;x,y=r*cos(a),r*sin(a);w=.030*noise.noise(V((cos(a)*14,sin(a)*14,i*.10)))+.018*noise.noise(V((cos(a)*38,sin(a)*38,i*.22)));vs.append((x,y,sqrt(max(0,1.40**2-r*r))-.06*(1-i/M)+w+.02))
    for i in range(M):
        for j in range(N):fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
    ir.from_pydata(vs,[],fs);ir.update();vc=ir.color_attributes.new('c','FLOAT_COLOR','POINT')
    A,B_,C_,E=[np.array(lin(h)[:3]) for h in('#f2b43a','#6f8f2f','#2d5a3a','#0e1a10')]
    for q,v in enumerate(vs):
        i,j=divmod(q,N);t=i/M;a=j/N*2*pi;h=.5+.5*noise.noise(V((cos(a)*22,sin(a)*22,t*1.2)));c=A*(1-t)**1.6+B_*(1-(1-t)**1.6);c=c*(1-t**3)+C_*t**3;c=c*(.35+1.1*h);c=c*(1-max(0,(t-.86)/.14))+E*max(0,(t-.86)/.14);vc.data[q].color=(*c,1)
    m=bpy.data.materials.new('i');m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');at=m.node_tree.nodes.new('ShaderNodeVertexColor');at.layer_name='c';m.node_tree.links.new(at.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.35;o=obj(ir,m);o.matrix_world=R
    bk=mat('#020202','#050505',.05,0,0,coat=1);bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=.235,depth=.02,location=(0,0,0));o=bpy.context.object;o.data.materials.append(bk);o.matrix_world=R@Matrix.Translation((0,0,1.352))
    gl=mat('#ffffff','#ffffff',.01,0,0,trans=1,coat=1);bs=next(x for x in gl.node_tree.nodes if x.type=='BSDF_PRINCIPLED');bs.inputs['Transmission Weight'].default_value=0;bs.inputs['Alpha'].default_value=.10;co_=obj(ico(6,lambda v:V((v.x*.68,v.y*.68,max(v.z,0)*.24))),gl);co_.matrix_world=R@Matrix.Translation((0,0,1.25))
    ve=mat('#b01018','#ff5a50',.25,.4,.1,6,'#8a0a10',coat=.6);sf=lambda v:v.normalized()*1.424
    ax=(R.to_3x3()@V((0,0,1))).normalized()
    for i in range(26):
        a=i/26*2*pi+random.uniform(-.1,.1);t=random.uniform(1.25,1.6);d=R.to_3x3()@V((sin(t)*cos(a),sin(t)*sin(a),cos(t)));tree(sf,ve,d,ax-d*.2,random.randint(7,12),random.uniform(.010,.019),.075,1)
    D,Lz,off=9.6,92,(0,0)
if k in('mosq','fly'):
    F=k=='fly';R=Matrix.Rotation(-.55,4,'Z');b=mat('#2c211c' if not F else '#27343a','#a88a70' if not F else '#7fc0c8',.35,.2,.5,16,'#120c08',coat=.5);ab=mat('#8a1410' if not F else '#1f5a52','#ff8a68' if not F else '#8affe0',.2,.6,.15,7,'#4a0806' if not F else '#0c2a2a',coat=.9);dk=mat('#1a120e','#7a6250',.5,.1,.3,20);hr=mat('#0f0c0a','#8a7a6a',.6,0,0)
    def el(m,p,s,ff=None):o=obj(ico(6,ff or(lambda v:v*(1+.03*fb(v*4)))),m);o.matrix_world=R@Matrix.Translation(p)@Matrix.Diagonal((*s,1));return o
    q=1.45 if F else 1;el(b,(0,.38,0),(.33*q,.42,.36*q));L_=.62 if F else .92;w_=.42 if F else .27
    el(ab,(0,-.28-L_*.62,.0),(w_,L_*.86,w_),lambda v:v*(1+.05*math.cos(v.y*21)))
    for i in range(6):
        y=-.35-L_*.62+(i-2.6)*L_*.24;rr=w_*sqrt(max(.02,1-((y+.28+L_*.62)/(L_*.86))**2))*1.03
        tube([[V((rr*cos(a),y,rr*sin(a))) for a in np.linspace(0,2*pi,50)]],.026,dk).matrix_world=R
    el(b,(0,.98,.02),(.21*q,.20*q,.21*q));ey=mat('#8a0c10','#ff6a3a',.12,.3,.6,42,'#3a0406',coat=1)
    for x in(-1,1):el(ey,(x*.15*q,1.06,.08),(.135*q,.15*q,.15*q))
    P=[]
    for _ in range(420):
        d=V([random.gauss(0,1) for _ in range(3)]).normalized();c,s=random.choice([((0,.38,0),(.33*q,.42,.36*q)),((0,.38,0),(.33*q,.42,.36*q)),((0,.98,.02),(.21*q,.2*q,.21*q)),((0,-.28-L_*.62,0),(w_,L_*.86,w_))]);p=V([c[i]+d[i]*s[i] for i in range(3)]);P.append([p,p+d*.07+V((0,-.03,0)),p+d*.12+V((0,-.09,0))])
    tube(P,.0055,hr,lambda t:1-.8*t).matrix_world=R
    wm=mat('#dfe9f2','#ffffff',.08,0,.0,trans=1,coat=1);bs=next(x for x in wm.node_tree.nodes if x.type=='BSDF_PRINCIPLED');bs.inputs['Transmission Weight'].default_value=0;bs.inputs['Alpha'].default_value=.20;bs.inputs['Metallic'].default_value=.35;vn=mat('#5a4a3c','#c8b098',.4,.2,0)
    for x in(-1,1):
        W=.52 if F else .34;H_=1.55 if F else 1.75;ed=[];n=60
        for t in np.linspace(0,1,n):ed.append((W*sin(pi*t**.75)*(1 if 1 else 0),-H_*t))
        out=[V((x*(e[0]*1.0),e[1],0)) for e in ed]+[V((-x*e[0]*.42,e[1],0)) for e in ed[::-1]]
        me=bpy.data.meshes.new('w');me.from_pydata([tuple(v) for v in out],[],[(i,i+1,2*n-2-i,2*n-1-i) for i in range(n-1)]);me.update();MM=R@Matrix.Translation((x*.17,.45,.22))@Matrix.Rotation(x*(.85 if F else .72),4,'Z')@Matrix.Rotation(.12*x,4,'Y');o=obj(me,wm);o.matrix_world=MM
        VN=[out+[out[0]]]
        for z in(-.30,-.05,.25,.52,.78):VN.append([V((x*(W*sin(pi*t**.75)*z*(1 if z>0 else 1.1)*min(1,t*2.4)),-H_*t,.004)) for t in np.linspace(0,.98,24)])
        for y,a,c in((.35,-.05,.25),(.5,.25,.52),(.62,.52,.78),(.68,-.3,-.05),(.8,.25,.52)):s=sin(pi*y**.75)*W;VN.append([V((x*s*a,-H_*y,.004)),V((x*s*c,-H_*y,.004))])
        tube(VN,.011,vn,lambda t:1-.4*t).matrix_world=MM
    G_=[]
    for x in(-1,1):
        for y,yy in((.62,1.0),(.38,.15),(.15,-.95)):G_.append([V((x*.24*q,y,-.05)),V((x*.72,y+.35*yy,.42)),V((x*1.12,y+.75*yy,-.05)),V((x*1.38,y+1.25*yy,-.30)),V((x*1.52,y+1.5*yy,-.34))])
    for p in G_:o=curve(p,.034 if F else .026,b,lambda t:1.25-.95*t);o.matrix_world=R
    if not F:
        for p in([V((0,1.12,.08)),V((.03,1.55,.12)),V((.0,1.98,.02))],):o=curve(p,.026,dk,lambda t:1.2-.8*t);o.matrix_world=R
    for x in(-1,1):
        p=[V((x*.07,1.12,.12)),V((x*.22,1.42,.22)),V((x*.46,1.72,.12))];o=curve(p,.012,dk);o.matrix_world=R
        if not F:
            Q=[];[Q.append([p[1].lerp(p[2],t),p[1].lerp(p[2],t)+V((random.uniform(-.16,.16),random.uniform(0,.13),random.uniform(-.1,.1)))]) for t in np.linspace(-.5,1,34)];tube(Q,.004,hr).matrix_world=R
    D,Lz,off=10.4,78,(0,.05)
if k=='gut':
    si=wet('#d97868','#ffe0d0','#a8443c',7,.35);la=wet('#b4504a','#ffb8a4','#7a2622',6,.4);random.seed(5);P=[];rows=6
    # small bowel: soft folds that wind down the middle
    for i in range(rows):
        y=.72-i*.27;xs=np.linspace(-.74,.74,7);xs=xs if i%2==0 else xs[::-1];P+=[V((x*(1-.10*abs(i-2.5)*.4),y+.07*sin(x*5+i*2.1)+random.uniform(-.03,.03),.12*sin(x*4+i)+.10)) for x in xs]
    def ser(p,r,m,fr,am):
        o=curve(p,r,m,lambda t:1);d=bpy.context.evaluated_depsgraph_get();return o
    s=[];Q=P;N=900
    def cat(P,n):
        out=[]
        for q in np.linspace(0,len(P)-1.0001,n):
            i=int(q);t=q-i;a,b,c,d=P[max(0,i-1)],P[i],P[min(len(P)-1,i+1)],P[min(len(P)-1,i+2)];out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        return out
    c=cat(P,900);tube([c],.158,si,lambda t:(1+.07*math.sin(t*560)+.05*noise.noise(V((t*60,0,0))))*min(1,.6+t*20))
    lg=[V((-1.18,-1.25,0)),V((-1.22,-.7,.05)),V((-1.16,0,.05)),V((-1.20,.7,0)),V((-1.02,1.14,.02)),V((-.5,1.08,.18)),V((0,.98,.24)),V((.5,1.10,.18)),V((1.02,1.16,.02)),V((1.20,.7,0)),V((1.16,0,.03)),V((1.18,-.65,.02)),V((.85,-1.08,.1)),V((.35,-1.12,.1)),V((.05,-1.35,.05)),V((.03,-1.75,0))]
    c=cat(lg,900);tube([c],.27,la,lambda t:(1-.17*abs(math.cos(t*62))**5+.04*noise.noise(V((t*40,3,0))))*(1 if t<.85 else 1-(t-.85)*2.2)*min(1,.55+t*18))
    te=wet('#e8a090','#fff0e0','#c06a5a',5,.1);tube([[p+V((0,0,.255)) for p in c[20:800]]],.030,te)
    ve=mat('#a01420','#ff7a6a',.25,.4,.1,6,coat=.6)
    for i in range(18):
        t=random.uniform(.04,.8);p=c[int(t*899)];a=random.uniform(-1,1);tube([[p+V((.24*sin(a+u*.8)+.05*sin(u*9),.12*(u-.5)+.03*sin(u*14),.262*cos(a+u*.8))) for u in np.linspace(0,1,14)]],.010,ve,lambda t:1.2-t)
    curve([V((-1.18,-1.2,.02)),V((-1.12,-1.45,.08)),V((-.95,-1.55,.12)),V((-.80,-1.44,.14)),V((-.76,-1.3,.14))],.075,si,lambda t:1-.35*t)
    D,Lz,off=10.2,82,(0,-.12)
if k=='brain':
    m=wet('#d8857c','#ffe2d6','#9a3f3e',6,.35);cb=wet('#c46a62','#ffc8ba','#8a3432',6,.3);R=(Matrix.Rotation(.18,3,'X')@Matrix.Rotation(-.10,3,'Y')).to_4x4()
    def f(v):
        w=v*1.55+V((noise.noise(v*1.7+V((3,0,0))),noise.noise(v*1.7+V((0,7,0))),noise.noise(v*1.7+V((0,0,9)))))*.95
        g=abs(noise.noise(w*1.9));h=abs(noise.noise(w*3.3+V((5,5,5))));dp=.16*math.exp(-(g/.085)**2)+.05*math.exp(-(h/.07)**2)
        q=V((v.x*1.55*(1-.05*v.x),v.y*1.12*(1 if v.y>0 else .80),v.z*1.0))
        dp+=.20*math.exp(-((v.y+.30-.28*v.x)/.05)**2)*max(0,min(1,(v.x+.75)*3))*(v.z>0)*(1 if v.x<.55 else 0);return q*(1-dp)
    me=ico(7,f);o=obj(me,m);o.matrix_world=Matrix.Translation((-.02,.28,0))@R
    o=obj(ico(7,lambda v:V((v.x*.62,v.y*.44,v.z*.70))*(1-.07*max(0,math.cos((v.y+.18*v.x)*46))**2)),cb);o.matrix_world=Matrix.Translation((.92,-.72,-.05))@Matrix.Rotation(-.25,4,'Z')
    curve([V((.38,-.45,-.1)),V((.42,-.95,-.05)),V((.55,-1.35,-.05)),V((.62,-1.75,-.08))],.27,wet('#dca890','#fff0e4','#b0705c',6,.2),lambda t:1.15-.5*t)
    ar=mat('#b0141c','#ff8070',.22,.4,.1,6,coat=.7);ff=lambda v:f(v)*1.012
    for d,h,n in((V((-.2,-.35,.9)),V((-.5,1,0)),12),(V((.1,-.3,.95)),V((.4,1,0)),12),(V((-.5,-.2,.85)),V((-1,.4,0)),9),(V((.45,-.05,.9)),V((1,.35,0)),9)):
        n0=len(bpy.data.objects);S_=set(S.collection.objects);tree(ff,ar,d,h,n,.022,.085,1)
        for o in set(S.collection.objects)-S_:o.matrix_world=Matrix.Translation((-.02,.28,0))@R
    D,Lz,off=10.4,86,(0,-.05)
if k=='kid':
    kd=wet('#8f2622','#ff9a80','#520e0e',6,.3);ar=wet('#d02228','#ff9a88','#8a0c14',6,.15);ve=wet('#34509e','#a8c4ff','#1a2a66',6,.15);ur=wet('#d8a850','#fff0c0','#a87428',6,.15);ad=wet('#e0a048','#fff0b8','#a86a1c',9,.5)
    for s in(-1,1):
        f=lambda v,s=s:V((v.x*.56+(-s)*(.20*v.y*v.y-.12)-(-s)*.26*math.exp(-(v.y/.32)**2)*max(0,-s*v.x)**1.2*(1),v.y*.98,v.z*.50))*(1+.02*fb(v*2.4))
        o=obj(ico(7,f),kd);MM=Matrix.Translation((s*.92,.15,0))@Matrix.Rotation(-s*.16,4,'Z');o.matrix_world=MM
        for d,h in((V((-s*.55,.15,.8)),V((s,.8,0))),(V((-s*.55,-.1,.8)),V((s,-.8,0))),(V((-s*.4,0,.9)),V((s,.05,0)))):
            S_=set(S.collection.objects);tree(lambda v:f(v)*1.008,ar if h.y>=0 else ve,d,h,10,.024,.09,1)
            for o in set(S.collection.objects)-S_:o.matrix_world=MM
        curve([V((s*.12,.62,.02)),V((s*.32,.42,.05)),V((s*.58,.26,.10))],.075,ar);curve([V((s*-.02,.40,.10)),V((s*.30,.22,.14)),V((s*.60,.10,.12))],.082,ve)
        curve([V((s*.60,-.04,.04)),V((s*.42,-.22,.08)),V((s*.40,-.7,.06)),V((s*.30,-1.2,.04)),V((s*.24,-1.75,0))],.066,ur,lambda t:1.35-.5*min(1,t*3))
        o=obj(ico(6,lambda v:V((v.x*.34,v.y*.20,v.z*.24))*(1+.12*fb(v*2.5))),ad);o.matrix_world=Matrix.Translation((s*.72,1.17,0))@Matrix.Rotation(-s*.5,4,'Z')
    curve([V((.13,1.75,-.02)),V((.13,.8,-.02)),V((.13,0,-.02)),V((.13,-1.0,-.02)),V((.13,-1.75,-.02))],.125,ar);curve([V((-.15,1.75,.02)),V((-.15,.8,.02)),V((-.15,0,.02)),V((-.15,-1.0,.02)),V((-.15,-1.75,.02))],.14,ve)
    D,Lz,off=10.6,84,(0,0)
if k=='liver':
    lv=wet('#7e221c','#ff8c70','#420a08',5,.28);ve=mat('#c02a28','#ffa088',.22,.4,.1,6,coat=.7);gb=wet('#4f7a2a','#d8f890','#26421a',5,.15)
    def f(v):
        x,y,z=v;t=(x+1)/2;q=V((x*1.62,(y*.98 if y>0 else y*.92)*(1.06-.44*t**1.35)*1.12+.22-.14*x,z*(.78-.36*t)));q*=1-.10*math.exp(-((x-.18-.10*y)/.045)**2)*(z>0);return q*(1+.018*fb(v*2.2))
    body(f,lv);o=obj(ico(6,lambda v:V((v.x*.20,v.y*.40*(1+.2*v.y),v.z*.2))),gb);o.matrix_world=Matrix.Translation((-.12,-.72,.18))@Matrix.Rotation(.35,4,'Z')
    curve([V((.0,-.35,.2)),V((.12,-.75,.12)),V((.18,-1.2,.05)),V((.14,-1.55,0))],.075,gb,lambda t:1.1-.4*t);curve([V((.28,-.2,.2)),V((.34,-.8,.12)),V((.36,-1.5,0))],.09,wet('#34509e','#a8c4ff','#1a2a66',6,.15))
    for d,h,n,r in((V((.1,-.55,.8)),V((-1,.7,0)),15,.028),(V((.15,-.5,.85)),V((-.2,1,0)),13,.026),(V((.3,-.4,.85)),V((1,.35,0)),13,.024),(V((.0,-.6,.78)),V((-1,-.1,0)),12,.024)):tree(lambda v:f(v)*1.007,ve,d,h,n,r,.085,1)
    D,Lz,off=10.6,80,(-.05,0)
if k=='crowd':
    sk=[mat(c,'#ffe0c8',.35,.5,.12,9,d,coat=.3) for c,d in(('#d8a07c','#b87858'),('#8a5a3c','#5a3420'),('#ecc0a0','#c89070'),('#5a3826','#301a10'),('#c88a60','#a06640'))];cl=[mat(c,'#ffffff',.75,.1,.6,30,d) for c,d in(('#b32a2e','#7a1418'),('#2f5a8a','#183658'),('#c89a34','#8a6414'),('#3a7a5e','#1c4a38'),('#6a6e78','#3a3e48'))];ha=[mat(c,'#a08070',.55,0,.8,24,'#0c0806') for c in('#2a1a12','#5a3a20','#16110f','#3a2418')]
    for x,y,z,s,i in((0,-.42,.9,1.0,0),(-1.02,-.18,.35,.90,1),(1.02,-.18,.35,.90,2),(-.52,.42,-.5,.86,3),(.55,.42,-.5,.86,4),(0,1.0,-1.3,.80,1),(-1.12,.95,-1.3,.78,2),(1.15,.95,-1.3,.78,0)):
        M0=Matrix.Translation((x,y,z))@Matrix.Rotation(random.uniform(-.25,.25),4,'Y')@Matrix.Scale(s,4)
        o=obj(ico(6,lambda v:V((v.x*.35*(1-.14*max(0,-v.y)),v.y*.44,v.z*.38))),sk[i%5]);o.matrix_world=M0@Matrix.Translation((0,.30,0))
        o=obj(ico(6,lambda v:V((v.x*.39,max(v.y,-.15+.75*max(0,v.z))*.47,v.z*.41-.03))*(1+.03*fb(v*6))),ha[i%4]);o.matrix_world=M0@Matrix.Translation((0,.36,-.02))
        curve([V((0,-.35,-.02)),V((0,.05,0))],.15,sk[i%5]).matrix_world=M0
        o=obj(ico(6,lambda v:V((math.copysign(abs(v.x)**.8,v.x)*.72,v.y*.62,v.z*.40))*(1+.02*fb(v*3))),cl[i%5]);o.matrix_world=M0@Matrix.Translation((0,-.75,0))
    D,Lz,off=11.6,86,(0,.05)

if k in('plane','ship'):
    W_=mat('#e9edf1','#ffffff',.28,0,.03,30,'#dfe4e9',coat=.5);G_=mat('#aeb7c0','#dfe6ec',.35,0,.04,40,'#9aa4ae',coat=.3);DK=mat('#3a424b','#7a848e',.4,0,.05,20,'#2a3036')
    def poly(P,z,t,m):
        n=len(P);me=bpy.data.meshes.new('p');me.from_pydata([(x,y,z-t/2) for x,y in P]+[(x,y,z+t/2) for x,y in P],[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);me.update();o=obj(me,m,False);b=o.modifiers.new('b','BEVEL');b.width=min(.012,t*.4);b.segments=2;return o
    def loft(R,m,n=48): # rings: y, half width, half height, z
        vs=[];fs=[]
        for y,w,h,z in R:vs+=[(w*cos(a),y,z+h*sin(a)) for a in np.linspace(0,2*pi,n,endpoint=False)]
        for i in range(len(R)-1):fs+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
        fs+=[tuple(range(n))[::-1],tuple(range((len(R)-1)*n,len(R)*n))];me=bpy.data.meshes.new('l');me.from_pydata(vs,[],fs);me.update();return obj(me,m)
if k=='plane':
    # a twin-engine airliner seen from above, nose up
    loft([(1.86,.01,.01,-.03),(1.82,.06,.055,-.03),(1.72,.115,.11,-.02),(1.56,.165,.165,0),(1.3,.19,.19,0),(-.7,.19,.19,0),(-1.15,.155,.16,.02),(-1.5,.10,.115,.05),(-1.78,.045,.06,.08),(-1.86,.01,.02,.09)],W_)
    for s in(-1,1):
        poly([(s*.12,.62),(s*.62,.22),(s*1.78,-.50),(s*1.88,-.62),(s*1.88,-.70),(s*1.70,-.66),(s*.72,-.34),(s*.14,-.34)][::s],-.07,.045,G_)
        for a,b in(((.30,-.36),(.68,-.35)),((.78,-.375),(1.35,-.565))):poly([(s*a[0],a[1]+.075),(s*b[0],b[1]+.075),(s*b[0],b[1]+.063),(s*a[0],a[1]+.063)][::s],-.045,.012,DK)
        poly([(s*.05,-1.42),(s*.62,-1.74),(s*.66,-1.80),(s*.64,-1.86),(s*.05,-1.72)][::s],.05,.03,G_)
        poly([(s*1.86,-.60),(s*1.90,-.62),(s*1.90,-.76),(s*1.86,-.70)][::s],.02,.16,W_)
        o=loft([(.62,.085,.085,-.20),(.58,.105,.105,-.20),(.30,.105,.105,-.20),(.02,.06,.06,-.18)],W_);o.location=(s*.62,.0,0)
        o=loft([(.635,.075,.075,-.20),(.60,.078,.078,-.20)],DK);o.location=(s*.62,0,0)
        nav=mat('#ff2018' if s<0 else '#10d060','#ffffff',.2,.2,0);o=obj(ico(2,lambda v:v*.03),nav);o.location=(s*1.88,-.62,.03)
    loft([(-1.30,.012,.02,.14),(-1.40,.018,.12,.20),(-1.62,.02,.30,.32),(-1.86,.016,.34,.42),(-1.92,.01,.12,.5)],mat('#1f5fa8','#8fc0ff',.3,0,.03,12,'#174a86',coat=.6))
    poly([(-.10,1.60),(.10,1.60),(.075,1.70),(-.075,1.70)],.135,.07,DK)
    D,Lz,off=11,92,(0,0)
if k=='ship':
    hl=mat('#1d3a5a','#5a82a8',.45,0,.08,18,'#142a42',coat=.3);dk=mat('#7a3b2c','#b07058',.6,0,.1,20,'#5a2a1e');wh=mat('#e6e8ea','#ffffff',.4,0,.05,20)
    B=.27;Y=np.linspace(-1.9,1.9,60);hw=lambda y:B*(min(1,max(.0,(1.9-y)/.62))**.55)*(1-.16*max(0,(-1.55-y)/.35))
    P=[(hw(y),y) for y in Y]+[(-hw(y),y) for y in Y[::-1]];n=len(P);P=P[::-1]
    poly(P,0,.30,hl);poly([(x*.93,y*.985) for x,y in P],.155,.02,dk)
    random.seed(11);C=['#8a2f28','#2b5476','#9a9ea2','#4a6b52','#b06a2c','#d8d4cc','#6a2030','#33607a','#7a7f86','#a84a30'];CM=[mat(c,'#e8e8e8',.6,0,.12,34,None) for c in C]
    def box(x,y,z,a,b,c,m):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(a,b,c);o.data.materials.append(m)
    y=1.42
    while y>-1.72:
        if -1.18<y<-.92:y-=.27;continue
        w=hw(y)*.93;nc=int(w*2/.052)
        h=random.choice((3,4,5,5,6)) if y<1.2 else 2
        for i in range(nc):
            hh=max(1,h-random.choice((0,0,0,1,2)));box((i-(nc-1)/2)*.052,y,.165+hh*.024,.048,.118,hh*.048,CM[random.randrange(10)])
        y-=.128
    box(0,-1.05,.36,.46,.13,.42,wh);box(0,-1.03,.60,.54,.05,.05,wh);box(0,-1.03,.585,.52,.055,.02,DK);box(0,-1.17,.40,.16,.07,.40,mat('#c8402c','#ffa088',.5,0,.05));
    D,Lz,off=11,92,(0,0)
light((-3.4,4.2,3.6),1.4,760,(1,.93,.84));light((4.6,1.6,-2.2),1.6,1250,(.50,.70,1));light((-4.4,-1.6,-2.6),1.6,820,(1,.28,.22));light((.6,-4.0,2.6),3,60,(1,.6,.55))
light((0,0,7),5,150,(1,1,1));w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.22,.20,.30,1);b.inputs[1].default_value=.42
c=bpy.data.cameras.new('c');c.lens=Lz;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);co.location=(off[0],-off[1],D);S.camera=co;c.dof.use_dof=True;c.dof.focus_distance=D-.8;c.dof.aperture_fstop=.9
S.render.engine='CYCLES';S.cycles.samples=SMP;S.cycles.use_denoising=True;S.cycles.device='CPU';S.cycles.max_bounces=10;S.render.film_transparent=True;S.render.resolution_x=S.render.resolution_y=RES
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - High Contrast';S.render.filepath=OUT;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';bpy.ops.render.render(write_still=True)
