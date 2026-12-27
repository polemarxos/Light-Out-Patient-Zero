s=open('germs.py').read()
def r(a,b,c=1):
    global s
    assert a in s,a[:80];s=s.replace(a,b) if c==0 else s.replace(a,b,c)
# material: two sizes of surface detail, dirt in the hollows, a wet coat
r("bp=N.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.06;L(ns.outputs['Fac'],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])",
"""bp=N.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=min(1,bump*1.25);bp.inputs['Distance'].default_value=.06;L(ns.outputs['Fac'],bp.inputs['Height'])
    if trans<.3 and bump>.03:
        vo=N.nodes.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=scale*3.4;vo.feature='SMOOTH_F1';L(tc.outputs['Object'],vo.inputs['Vector']);n2=N.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=scale*6;n2.inputs['Detail'].default_value=6;L(tc.outputs['Object'],n2.inputs['Vector'])
        b1=N.nodes.new('ShaderNodeBump');b1.inputs['Strength'].default_value=min(.8,bump*.9);b1.inputs['Distance'].default_value=.018;L(vo.outputs['Distance'],b1.inputs['Height']);b2=N.nodes.new('ShaderNodeBump');b2.inputs['Strength'].default_value=min(.7,bump*.8);b2.inputs['Distance'].default_value=.012;L(n2.outputs['Fac'],b2.inputs['Height']);L(b1.outputs[0],b2.inputs['Normal']);L(b2.outputs[0],bp.inputs['Normal'])
        if not metal:
            g=N.nodes.new('ShaderNodeNewGeometry');pr=N.nodes.new('ShaderNodeMapRange');pr.inputs[1].default_value=.40;pr.inputs[2].default_value=.52;pr.inputs[3].default_value=.42;pr.inputs[4].default_value=1.0;L(g.outputs['Pointiness'],pr.inputs[0]);mu=N.nodes.new('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs['Factor'].default_value=1;L(mx.outputs[2],mu.inputs[6]);L(pr.outputs[0],mu.inputs[7]);L(mu.outputs[2],b.inputs['Base Color'])
            rr=N.nodes.new('ShaderNodeMapRange');rr.inputs[3].default_value=max(.05,rough*.55);rr.inputs[4].default_value=min(1,rough*1.35);L(n2.outputs['Fac'],rr.inputs[0]);L(rr.outputs[0],b.inputs['Roughness'])
    L(bp.outputs[0],b.inputs['Normal'])""")
r("rough;b.inputs['Subsurface Weight']","rough if not b.inputs['Roughness'].links else .5;b.inputs['Subsurface Weight']")
r("b.inputs['Coat Weight'].default_value=coat","b.inputs['Coat Weight'].default_value=min(1,coat*1.7+(.12 if rough<.6 else 0));b.inputs['Coat Roughness'].default_value=.07")
r("def ico(sub,f=None):\n","def ico(sub,f=None):\n    if f and sub<7:sub+=1\n")
r("c.bevel_resolution=4","c.bevel_resolution=7")
i=s.index('# lights: strong key');s=s[:i]+"""B=what=='blood'
light((-3.4,4.2,3.6),1.4,740,(1,.93,.84));light((4.6,1.6,-2.2),1.6,1150,(.50,.70,1));light((-4.4,-1.6,-2.6),1.6,760,(1,.30,.24));light((.6,-4.0,2.6),3,75,(1,.65,.6));light((1.5,3.2,5),4,70,(.9,.95,1))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bgn=w.node_tree.nodes['Background'];bgn.inputs[0].default_value=(.24,.22,.32,1) if not B else (.12,.01,.015,1);bgn.inputs[1].default_value=.5
c=bpy.data.cameras.new('c');c.lens=lens;co=bpy.data.objects.new('c',c);S.collection.objects.link(co);co.location=(0,0,D);S.camera=co;c.dof.use_dof=True;c.dof.focus_distance=D-(.7 if what[:2]!='i_' else .35);c.dof.aperture_fstop=.6 if what[:2]!='i_' else 1.5
S.render.engine='CYCLES';S.cycles.samples=SMP;S.cycles.use_denoising=True;S.cycles.device='CPU';S.cycles.max_bounces=8;S.cycles.caustics_refractive=True;S.cycles.caustics_reflective=True;S.render.film_transparent=not B
S.render.resolution_x=RES;S.render.resolution_y=RES if not B else RES*9//20
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - High Contrast';S.view_settings.exposure=.12;S.render.filepath=OUT;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
bpy.ops.render.render(write_still=True)
"""
open('germs2.py','w').write(s)
