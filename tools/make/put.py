import cv2,numpy as np,glob,os
W='../web/a/'
for f in sorted(glob.glob('n/*.png')):
    k=os.path.basename(f)[:-4];a=cv2.imread(f,-1)
    if a is None:print('no',k);continue
    ic=k[:2]=='i_';S=256 if ic else 720
    if ic and k[2:] in('eye','brain','gut','liver','crowd','mosq','fly','kid','heart','lung','syr'):
        ys,xs=np.where(a[...,3]>12);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;s=max(x1-x0,y1-y0);cx,cy=(x0+x1)/2,(y0+y1)/2;s=s/.96;M=np.float32([[S/s,0,S/2-cx*S/s],[0,S/s,S/2-cy*S/s]]);p=a.astype(np.float32);p[...,:3]*=p[...,3:]/255;p=cv2.warpAffine(p,M,(S,S),flags=cv2.INTER_AREA if s>S else cv2.INTER_CUBIC);al=np.clip(p[...,3:],0,255);p[...,:3]=np.where(al>0,p[...,:3]*255/np.maximum(al,1),0);p[...,3:]=al;a=np.clip(p,0,255).astype(np.uint8)
    else:a=cv2.resize(a,(S,S),interpolation=cv2.INTER_AREA)
    cv2.imwrite(W+(k if ic else 'p_'+k)+'.webp',a,[64,86])
