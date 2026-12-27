# frames -> moving webp, with the size and place that make it sit exactly on the still icon
import sys,os,json,glob,numpy as np;from PIL import Image
sys.path.insert(0,'/home/claude/plague/anim');A='/home/claude/plague/anim/';W='/home/claude/plague/web/a/'
import re
src=open(A+'move.py').read();os.makedirs(W+'an',exist_ok=True);P=json.load(open(A+'an.json')) if os.path.exists(A+'an.json') else {}
import importlib;K=importlib.import_module('move').K
bb=lambda im:im.getchannel('A').point(lambda v:255*(v>12)).getbbox()
for k in (sys.argv[1:] or K):
    n,sec=K[k][:2];f=sorted(glob.glob(f'{A}fr/{k}/*.png'))
    if len(f)<n or k in P and not sys.argv[1:]:continue
    im=[Image.open(x).convert('RGBA') for x in f[:n]];b0=bb(im[0]);B=[bb(x) for x in im];u=(min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B))
    s0=max(b0[2]-b0[0],b0[3]-b0[1]);c0=((b0[0]+b0[2])/2,(b0[1]+b0[3])/2);h=max(c0[0]-u[0],u[2]-c0[0],c0[1]-u[1],u[3]-c0[1]);n2=int(np.ceil(h))+1;box=(round(c0[0])-n2,round(c0[1])-n2,round(c0[0])+n2,round(c0[1])+n2)
    fr=[x.crop(box) for x in im];still=Image.open(W+f'i_{k}.webp').convert('RGBA');sb=bb(still);share=max(sb[2]-sb[0],sb[3]-sb[1])/still.width;scale=(2*n2/s0)*share # drawn this much bigger than the still picture's box
    fr[0].save(W+f'an/{k}.webp',save_all=True,append_images=fr[1:],duration=round(sec*1000/n),loop=0,quality=82,method=4,minimize_size=False,allow_mixed=True);P[k]=round(scale,3);print(k,n,sec,'box',2*n2,'scale',P[k],os.path.getsize(W+f'an/{k}.webp')//1024,'KB')
json.dump(P,open(A+'an.json','w'))
