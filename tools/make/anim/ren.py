import sys;sys.path.insert(0,'/home/claude/plague/anim');from base import *;from move import K;import os,time
k,res,smp,step=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);out=sys.argv[5];os.makedirs(f'{out}/{k}',exist_ok=True)
src=source(k,res,smp,'/tmp/x.png').replace('def ico(sub,f=None):\n','def ico(sub,f=None):\n    sub=min(sub,5)\n');G={'__name__':'x'};os.chdir('/home/claude/plague/art');exec(compile(src,'s','exec'),G);R=bake(G);bpy=G['bpy'];S=G['S'];n,sec,f=K[k];S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.05;S.render.use_persistent_data=True;S.cycles.max_bounces=6;S.render.threads_mode='FIXED';S.render.threads=1
S.camera.data.lens*=.90;t0=time.time()
for j in range(0,n,step):
    p=f'{out}/{k}/{j:03d}.png'
    if os.path.exists(p):continue
    for i,r in enumerate(R):r['o'].data.vertices.foreach_set('co',np.asarray(f(i,r,r['P'].copy(),j/n),np.float32).ravel());r['o'].data.update()
    S.render.filepath=p;bpy.ops.render.render(write_still=True)
print('OK',k,n,sec,round((time.time()-t0),1),flush=True)
