import json,os,shutil,sys,cv2
sys.path.insert(0,'/home/claude/plague/geo/w');os.chdir('/home/claude/plague/geo/w')
import numpy as np
src=open('tile.py').read();exec(src[:src.index('@functools.lru_cache(24)')])
os.chdir('/home/claude/plague');os.makedirs('web/a/hd',exist_ok=True);os.makedirs('web/a/city',exist_ok=True);H=[]
for f in os.listdir('geo/w/hd2'):
    if f.endswith('i.png'):
        k=f[:-5]
        try:
            for s in('l.webp','i.png'):
                if not os.path.exists('web/a/hd/'+k+s) or os.path.getmtime('geo/w/hd2/'+k+s)>os.path.getmtime('web/a/hd/'+k+s):
                    if 0:cv2.imwrite('web/a/hd/'+k+s,cv2.imread('geo/w/hd2/'+k+s,0),[64,52])
                    else:shutil.copy('geo/w/hd2/'+k+s,'web/a/hd/'+k+s)
            H.append(k)
        except Exception as e:print(e)
json.dump(sorted(H),open('web/a/hd/index.json','w'))
C=json.load(open('city/caps.json'));PO={k:v[4] for k,v in json.load(open('city/more.json')).items()};o={}
for k,v in C.items():
    f=f'city/out2/{k}.bin';j=f'lv/out/{k}.json'
    if not(os.path.exists(f) and os.path.exists(f'lv/out/{k}g.webp') and os.path.exists(j)):continue
    shutil.copy(f,'web/a/city/'+k+'.bin')
    for lv in'12':
        for e in('d.avif','l.avif','i.png'):shutil.copy(f'lv/out/{k}{lv}{e}','web/a/city/')
    shutil.copy(f'lv/out/{k}g.webp','web/a/city/');q=json.load(open(j));o[k]=v[:2]+[round(q[0],4),round(q[1],4),round(q[2],4),round(q[3],4)]+[float('%.6g'%x) for x in q[4:]]+([PO[k]] if k in PO else [])
json.dump(o,open('web/a/city/index.json','w'),ensure_ascii=False,separators=(',',':'));print(len(H),len(o))
