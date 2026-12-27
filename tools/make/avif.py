import os,sys
from PIL import Image
S='/home/claude/plague/geo/w/hd2/';D='/home/claude/plague/web/a/hd/';L=sorted({f[:-6] for f in os.listdir(S) if f.endswith('d.webp')},key=lambda k:abs(int(k.split('_')[0])-17)+abs(int(k.split('_')[1])-4)*2);t=0
for n,k in enumerate(L):
    o=D+k+'d.avif'
    if not os.path.exists(o):Image.open(S+k+'d.webp').save(o+'.t','AVIF',quality=50,speed=6);os.replace(o+'.t',o)
    t+=os.path.getsize(o)
    if n%20==0:print(n,t//1024,flush=True)
print('END',t//1024,flush=True)
