# three looks for each pathogen, after three real ways of the laboratory: e = electron microscope (grey), f = fluorescence, g = coated with gold
import cv2,numpy as np,glob,os,sys;from PIL import Image
OUT=sys.argv[1]
def ramp(l,st):
    x=[s[0] for s in st];return np.stack([np.interp(l,x,[s[c] for s in st]) for c in(1,2,3)],-1)
for f in sorted(glob.glob('web/a/p_*[123].webp')):
    im=np.array(Image.open(f).convert('RGBA')).astype(np.float32)/255;rgb,a=im[...,:3],im[...,3];l=rgb@np.array([.30,.59,.11],np.float32);m=a>.5;lo,hi=np.percentile(l[m],[2,99.3]);l=np.clip((l-lo)/(hi-lo),0,1);s=im.shape[0]
    w=cv2.GaussianBlur(a,(0,0),s/60);bl=cv2.GaussianBlur(l*a,(0,0),s/60)/np.maximum(w,.05);d=l-bl;fine=l-cv2.GaussianBlur(l*a,(0,0),s/300)/np.maximum(cv2.GaussianBlur(a,(0,0),s/300),.05)
    rim=np.clip(1-cv2.GaussianBlur((a>.5).astype(np.float32),(0,0),s/45),0,1)*2;rim=np.clip(rim,0,1);sat=rgb.max(-1)-rgb.min(-1);r_=rgb[...,0]-rgb[...,1];n=np.random.default_rng(4).normal(0,1,l.shape).astype(np.float32)
    k=os.path.basename(f)[:-5]
    e=np.clip(np.power(np.clip(.14+.62*l+1.1*d+.9*fine,0,1),.92)+rim*.42+n*.018,0,1);E=ramp(e,[(0,.02,.025,.03),(.5,.43,.45,.47),(1,.98,.99,1)])
    q=np.clip(.10+.78*l+1.1*d+fine,0,1);mx=np.clip(cv2.GaussianBlur(np.clip(r_*2.2,0,1)*a,(0,0),s/250)/np.maximum(cv2.GaussianBlur(a,(0,0),s/250),.05),0,1)[...,None];G=ramp(q,[(0,.0,.02,.03),(.35,.0,.26,.16),(.7,.10,.86,.42),(1,.86,1,.80)]);P=ramp(q,[(0,.03,.0,.05),(.35,.34,.02,.36),(.7,.96,.16,.78),(1,1,.86,1)]);F=G*(1-mx)+P*mx;F=np.clip(F+rim[...,None]*np.array([.02,.16,.14])+cv2.GaussianBlur(F*a[...,None],(0,0),s/50)*.35,0,1)
    g=np.clip(.10+.66*l+1.25*d+1.0*fine,0,1);g=np.clip(g+rim*.18,0,1);O=ramp(g,[(0,.05,.02,.005),(.3,.36,.19,.05),(.6,.80,.54,.17),(.85,1,.86,.46),(1,1,.99,.90)])
    for t,c in(('e',E),('f',F),('g',O)):Image.fromarray((np.dstack([c,a])*255+.5).clip(0,255).astype(np.uint8),'RGBA').save(f'{OUT}/{k}{t}.webp',quality=82,method=5)
