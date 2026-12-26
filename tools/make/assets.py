import json,os,shutil,sys,cv2
sys.path.insert(0,'/home/claude/plague/geo/w');os.chdir('/home/claude/plague/geo/w')
import numpy as np
src=open('tile.py').read();exec(src[:src.index('@functools.lru_cache(24)')])
os.chdir('/home/claude/plague');os.makedirs('web/a/hd',exist_ok=True);os.makedirs('web/a/city',exist_ok=True);H=[]
for f in os.listdir('geo/w/hd2'):
    if f.endswith('i.png'):
        k=f[:-5]
        try:
            for s in('d.webp','l.webp','i.png'):
                if not os.path.exists('web/a/hd/'+k+s) or os.path.getmtime('geo/w/hd2/'+k+s)>os.path.getmtime('web/a/hd/'+k+s):
                    if 0:cv2.imwrite('web/a/hd/'+k+s,cv2.imread('geo/w/hd2/'+k+s,0),[64,52])
                    else:shutil.copy('geo/w/hd2/'+k+s,'web/a/hd/'+k+s)
            H.append(k)
        except Exception as e:print(e)
json.dump(sorted(H),open('web/a/hd/index.json','w'))
C=json.load(open('city/caps.json'));o={}
for k,v in C.items():
    f=f'city/out2/{k}.bin'
    if os.path.exists(f):
        shutil.copy(f,'web/a/city/'+k+'.bin');x,y=fwd(np.array(float(v[3])),np.array(float(v[2])));o[k]=v+[round(float(x),2),round(float(y),2)]
json.dump(o,open('web/a/city/index.json','w'),ensure_ascii=False,separators=(',',':'));print(len(H),len(o))
