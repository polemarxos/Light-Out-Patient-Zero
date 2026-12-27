# builds an icon with its own making script, without the render, and turns everything into plain meshes that can be bent
import sys,os,re,numpy as np
NEW={'eye','brain','gut','liver','crowd','mosq','fly','kid','heart','lung','syr'}
def source(k,res,smp,out):
    f='g4.py' if k in NEW or k in('plane','ship') else 'germs2.py';s=open('/home/claude/plague/art/'+f).read();sys.argv=['x',k if k in NEW or k in('plane','ship') else 'i_'+k,str(res),str(smp),out]
    if f=='g4.py':g=open('/home/claude/plague/art/germs2.py').read();s=s
    s=s.replace('bpy.ops.render.render(write_still=True)','pass');return s
def bake(G):
    bpy=G['bpy'];dg=bpy.context.evaluated_depsgraph_get();dg.update();R=[]
    for o in list(G['S'].collection.objects):
        if o.type not in('MESH','CURVE'):continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));M=np.array(o.matrix_world);n=len(me.vertices)
        if not n:continue
        co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',co.ravel())
        for p in me.polygons:pass
        W=(co@M[:3,:3].T+M[:3,3]).astype(np.float32);ms=[m for m in me.materials]
        if not ms and o.type=='CURVE':
            for m in o.data.materials:me.materials.append(m)
        w=bpy.data.objects.new('b',me);R.append(dict(o=w,P=W,c=(W.min(0)+W.max(0))/2,s=W.max(0)-W.min(0),n=n,M=M,k=o.type));bpy.data.objects.remove(o)
        if np.linalg.det(M[:3,:3])<0:me.flip_normals()
    for r in R:G['S'].collection.objects.link(r['o'])
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        N=m.node_tree
        for l in list(N.links):
            if l.from_node.type=='TEX_COORD':
                t=l.to_socket;N.links.remove(l);a=N.nodes.new('ShaderNodeAttribute');a.attribute_name='rest';N.links.new(a.outputs['Vector'],t)
    return R
