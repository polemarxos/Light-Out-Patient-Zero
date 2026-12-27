import sys
src0=open('/home/claude/plague/art/g4.py').read();exec(src0[:src0.index("fine=lambda v")])
V=Vector;k=what
def cyl(r,y0,y1,m,R=Matrix(),seg=96,bev=.02,r2=None):
    if r2 is None:bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=y1-y0)
    else:bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r2,depth=y1-y0)
    o=bpy.context.object;o.matrix_world=R@Matrix.Translation((0,(y0+y1)/2,0))@Matrix.Rotation(-pi/2,4,'X');o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='ANGLE'
    for p in o.data.polygons:p.use_smooth=True
    o.modifiers.new('e','EDGE_SPLIT');return o
def box(M,s,m,bev=.05):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.matrix_world=M@Matrix.Diagonal((*s,1));bpy.context.view_layer.update()
    o.data.transform(Matrix.Diagonal((*s,1)));o.matrix_world=M;o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;return o
def glass(col,a=.14):
    gl=mat('#ffffff','#ffffff',.02,0,0,1,coat=1);n=next(n for n in gl.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Alpha'].default_value=a
    if n.inputs['Base Color'].links:gl.node_tree.links.remove(n.inputs['Base Color'].links[0])
    n.inputs['Base Color'].default_value=(*col,1);return gl
T=Matrix.Translation;RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z')
st=mat('#c8ccd2','#ffffff',.16,0,.05,8,metal=1);wh=mat('#eceff3','#ffffff',.3,.1,.05,6,coat=.5);bk=mat('#15171c','#4a505c',.35,0,.1,8);red=mat('#d01420','#ff7a5e',.25,.1,.05,6,coat=1);off=(0,0)
if k=='l_vac':
    R=RZ(.16)@RX(.12);liq=mat('#12b89a','#a8fff0',.06,.5,0,3,'#0a7a68',coat=1)
    cyl(1.06,-2.1,.75,glass((.8,.95,1)),R,bev=.22);cyl(.96,-2.0,.25,liq,R,bev=.18);cyl(1.06,.70,1.15,glass((.8,.95,1)),R,r2=.62);cyl(.60,1.05,1.45,glass((.8,.95,1)),R);cyl(.74,1.38,1.92,st,R,bev=.06);cyl(.70,1.90,2.12,red,R,bev=.07)
    lb=cyl(1.085,-1.55,-.15,wh,R,bev=.01)
    for s in((.62,.20),(.20,.62)):box(R@T((0,-.85,1.075)),(s[0],s[1],.09),red,.02)
    R2=T((1.55,-.35,.75))@RZ(-.42)@RX(.1);cyl(.27,-.75,1.0,glass((.8,.9,1)),R2);cyl(.22,-.72,.35,liq,R2);cyl(.235,.35,.50,bk,R2);cyl(.07,.5,1.65,wh,R2);cyl(.27,1.62,1.72,wh,R2);cyl(.38,.96,1.05,wh,R2);cyl(.10,-.98,-.74,wh,R2);cyl(.028,-1.95,-.95,st,R2,24,.003);D,Lz,off=10.8,74,(.35,0)
if k=='l_drug':
    R=T((-.35,.25,-.3))@RZ(.10)@RX(.14);am=glass((.95,.36,.03),.62);cyl(1.15,-2.0,1.05,am,R,bev=.16);cyl(1.22,1.05,1.95,wh,R,bev=.10)
    for i in range(40):a=i/40*2*pi;box(R@RY(a)@T((0,1.5,1.225)),(.09,.72,.07),wh,.025)
    cyl(1.17,-1.35,.45,wh,R,bev=.01);box(R@T((0,.12,1.165)),(1.0,.22,.07),red,.02)
    for j in range(3):box(R@T((0,-.30-j*.28,1.165)),(.9-.2*(j==2),.09,.07),bk,.01)
    pk=mat('#ff5f8f','#ffd0de',.25,.3,.05,6,coat=1);yl=mat('#f2b52a','#fff0b0',.25,.3,.05,6,coat=1)
    def caps(M,a,b,r=.27,h=.36):
        for s,m in((1,a),(-1,b)):
            o=obj(ico(4,lambda v,s=s:V((v.x*r,(v.y*r+h if v.y>0 else .0),v.z*r))),m);o.matrix_world=M@RZ(0 if s>0 else pi)
    caps(T((1.15,-1.75,1.0))@RZ(1.1),pk,wh);caps(T((-.55,-2.0,1.45))@RZ(-1.35),yl,wh);caps(T((.45,-1.95,1.75))@RZ(.35),red,wh)
    for p,a in(((1.55,-1.15,.75),.5),((-1.45,-1.85,1.05),-.4)):cyl(.34,-.10,.10,wh,T(p)@RX(1.0)@RZ(a),bev=.06)
    D,Lz,off=11.6,74,(0,.35)
if k=='l_trace':
    def man(x,y,z,s,m):
        o=obj(ico(4),m);o.matrix_world=T((x,y+.62*s,z))@Matrix.Diagonal((.30*s,.33*s,.30*s,1));o=obj(ico(5,lambda v:V((v.x*.52*(1-.25*max(0,v.y)),max(v.y,-.35)*.62,v.z*.34))),m);o.matrix_world=T((x,y-.18*s,z))@Matrix.Diagonal((s,s,s,1))
    gr=mat('#8d98a8','#e4ecf6',.35,.2,.05,6,coat=.6);P=[(-1.75,1.35,-.6),(1.65,1.45,-.7),(-1.95,-1.15,-.4)];c=V((-.05,.15,-.1))
    man(-.05,.05,-.1,1.35,red)
    for p in P:man(*p,.95,gr);curve([V(p)*(1-t)+c*t+V((0,0,-.35)) for t in(0,.33,.66,1)],.055,red)
    M=T((-.05,.15,1.0));tube([[M@V((1.32*cos(a),1.32*sin(a),0)) for a in np.linspace(0,2*pi,90)]],.15,st);cyl(1.3,-.03,.03,glass((.75,.9,1),.13),M@RX(pi/2),bev=.01)
    H=M@RZ(.80);cyl(.16,-1.95,-1.4,st,H);cyl(.25,-3.15,-1.85,bk,H,bev=.1);cyl(.27,-3.25,-3.1,st,H,bev=.05);D,Lz,off=11,72,(.2,.2)
if k=='l_guard':
    yl=mat('#f0b01c','#fff0a0',.3,.1,.1,6,coat=.7);R=T((-1.5,0,0));box(R@T((0,-1.1,0))@RY(.25),(1.0,2.1,.9),yl,.10);box(R@T((0,-2.2,0))@RY(.25),(1.35,.2,1.2),bk,.05);cyl(.34,-.45,.45,st,T((-1.5,-.35,.25))@RY(.25)@RX(pi/2),bev=.05)
    B=T((-1.5,-.35,.62))@RZ(.42)
    for i in range(8):box(B@T((-.55+i*.56,0,0)),(.56,.40,.20),red if i%2 else wh,.012)
    box(B@T((-1.05,0,0)),(.5,.62,.42),bk,.06)
    for x in(.2,1.32,2.44):cyl(.10,0,.08,red,B@T((x,.0,.10))@RX(pi/2))
    S0=T((1.05,-.95,.55));cyl(.09,-1.45,-.1,st,S0);o=cyl(.98,-.06,.06,wh,S0@T((0,.45,0))@RX(pi/2)@RY(pi/8),seg=8,bev=.02);cyl(.88,-.07,.09,red,S0@T((0,.45,.01))@RX(pi/2)@RY(pi/8),seg=8,bev=.02);box(S0@T((0,.45,.12)),(1.1,.26,.08),wh,.02)
    glw=mat('#ff3020','#ffb0a0',.2,.4,0,4,coat=1);o=obj(ico(4,lambda v:V((v.x*.27,max(v.y,-.2)*.36,v.z*.27))),glw);o.matrix_world=T((-1.5,.12,-.1));D,Lz,off=11.8,76,(.28,-.1)
exec(src0[src0.index("light((-3.4,4.2,3.6)"):])
