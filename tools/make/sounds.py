# All the short sounds of the game, cut from real recordings that are CC0 (public domain). Sources: docs/SOUNDS.md
import numpy as np,subprocess,os,glob,sys
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
SR=44100;A='/tmp/sfxlib/a/sounds/';LC=A+'lavender-cc0-sounds/';OUT='/home/claude/plague/web/a/m/';R=np.random.default_rng(5);used=set()
SH={'w':LC+'40-cc0-water-splash-slime-sfx/','r':LC+'80-CC0-RPG-SFX/','c':LC+'80-CC0-creature-SFX/','c2':LC+'80-CC0-creature-sfx-2/','s':LC+'100-CC0-SFX/','s2':LC+'100-cc0-sfx-2/','b':LC+'75-cc0-breaking-falling-hit-sfx/','mud':LC+'25-CC0-mud-sfx/','mel':LC+'Micro Pack - CaptSubtle - Melon/','air':LC+'Micro Pack - Organic Wooshes/','cut':LC+'Micro Pack - Paper Cutter/','pill':LC+'bb - Pill Bottles (Jun 2021)/','ki':LC+'kenney_impactsounds/Audio/','kr':LC+'kenney_rpgaudio/Audio/','re':A+'redeclipse-ambience/','ka':A+'stargate-sample-pack/karoryfer/percussion/'}
def rd(p):
    d,f=p.split(':');g=glob.glob(glob.escape(SH[d])+f+'.*');assert g,p;used.add(g[0].replace(A,''))
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',g[0],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def flt(x,lo,hi):
    if lo:x=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),x)
    return x
def env(x):return np.convolve(np.abs(x),np.ones(441)/441,'same')
def pitch(x,k):n=int(len(x)/k);return np.interp(np.arange(n)*k,np.arange(len(x)),x)
def cut(x,d,at=None): # from its first real sound (or the loudest moment near at) for d seconds
    if at is not None:x=x[int(at*SR):]
    e=env(x);i=max(0,int(np.argmax(e>e.max()*.12))-200);x=x[i:i+int(d*SR)].copy();n=min(len(x)//3,int(.12*SR));x[-n:]*=np.cos(np.linspace(0,np.pi/2,n))**2;m=min(90,len(x));x[:m]*=np.linspace(0,1,m);return x
def lev(x,db): # the loud part (a tenth of a second) at one level for all
    w=int(.06*SR);p=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same').max());x=x*10**(db/20)/p;return np.tanh(x*.9)/.9
def mix(d,*p):
    y=np.zeros(int(d*SR))
    for x,a,g in p:i=int(a*SR);n=min(len(x),len(y)-i);y[i:i+n]+=x[:n]*g
    return y
def room(x,t,k,lo=250,hi=4500):
    n=int(t*SR);ir=flt(R.standard_normal(n)*np.exp(-6.9*np.arange(n)/n),lo,hi);ir/=np.sqrt((ir**2).sum());x=np.concatenate([x,np.zeros(n)]);return x+k*fftconvolve(x,ir)[:len(x)]
def save(n,x,br=80):
    x=x/max(1,np.abs(x).max()/.93);x=np.concatenate([x,np.zeros(400)]);subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a',f'{br}k',OUT+n+'.mp3'],input=x.astype(np.float32).tobytes(),check=True);print(f'{n:12}{len(x)/SR:5.2f}s peak {np.abs(x).max():.2f} rms {20*np.log10(np.sqrt((x*x).mean())+1e-9):6.1f}')
soft=lambda p,d,lo=120,hi=4200,k=1,at=None:lev(flt(cut(pitch(rd(p),k),d,at),lo,hi),-15)
# ---- the sound of what the picture shows: soft, short, never the same twice
th=lambda p,k:flt(cut(pitch(rd(p),k),.2),70,900)
# ---- what the hand does
for i,(p,k) in enumerate((('w:bubble_01',1.25),('s:plop_01',1.05),('w:bubble_02',1.5),('s:plop_02',1.25))): # the red bubble: a skin that gives, wet inside
    save(f't_dna{i}',lev(mix(.42,(soft(p,.34,k=k,hi=5000),0,1),(soft('w:slime_%02d'%(6,13,15,16)[i],.26,k=1.15,hi=4500),.03,.55)),-11))
for i,p in enumerate(('s:glass_02','s2:sfx100v2_glass_01')):save(f't_cure{i}',lev(room(mix(.4,(soft('s:plop_02',.3,k=.9),0,1),(soft(p,.34,k=.9,hi=5000),.02,.5)),.35,.18),-12))
save('t_lab',lev(room(mix(1.5,(lev(cut(rd('b:bfh1_glass_breaking_01'),.75),-11),0,1),(lev(cut(rd('b:bfh1_glass_falling_02'),.8),-15),.22,.8),(lev(cut(rd('b:bfh1_glass_falling_04'),.55),-17),.52,.7),(lev(cut(rd('w:splash_02'),.7),-14),.12,.9)),.5,.2,200,6000),-10),96)
save('t_flask',lev(room(mix(.5,(soft('b:bfh1_glass_hit_02',.32,k=.62,hi=4500),0,1)),.3,.15),-14))
# evolve: one plain, soft touch, always the same
save('t_buy',lev(room(mix(.4,(soft('s:plop_01',.28,k=.82,hi=2600),0,1),(lev(th('ki:impactSoft_heavy_003',2.2),-17),0,.7)),.18,.08,200,2500),-15))
save('t_pow',lev(room(mix(2.2,(lev(flt(cut(rd('air:*Twirl 2')[::-1],.7),120,5000),-14),0,1),(lev(cut(pitch(rd('s2:sfx100v2_thunder_01'),2.1),1.6),-10),.45,1),(soft('w:slime_09',.6,k=.6),.42,.6)),.8,.25,120,4000),-9.5),96)
save('t_card',lev(mix(.62,(soft('kr:bookFlip1',.5,k=.85,hi=5500),0,1),(soft('kr:bookPlace2',.3,hi=3000),.2,.9)),-14))
for i,(p,k) in enumerate((('kr:bookPlace1',1.15),('kr:bookPlace3',1.05),('ki:footstep_carpet_001',1.2))):save(f't_tap{i}',lev(flt(cut(pitch(rd(p),k),.10),110,2000),-20)) # a button: a fingertip on leather
save('t_bad',lev(room(mix(1.5,(lev(flt(cut(pitch(rd('s:gong_02'),.8),1.3),90,3000),-13),0,1),(lev(th('ki:impactSoft_heavy_003',1.6),-13),0,.8)),.9,.25,120,2500),-13),88)
# ---- the world: real coughs, a real bell, a street
save('s_cough1',lev(room(mix(1.0,(lev(flt(cut(rd('c:cough_02'),.35),120,5000),-13),0,1),(lev(flt(cut(rd('c:cough_01'),.42),120,5000),-15),.36,1)),.5,.3),-14))
save('s_cough2',lev(room(lev(flt(cut(pitch(rd('c:cough_03'),.92),.9),120,4500),-14),.7,.35),-14))
x=rd('s2:sfx100v2_loop_highway');n=int(.8*SR);b=x[:-n].copy();w=np.linspace(0,1,n);b[:n]=b[:n]*np.sqrt(w)+x[-n:]*np.sqrt(1-w);b=lev(flt(b,90,4200),-20);save('w_city',b,64)
open('/home/claude/plague/snd/used.txt','w').write('\n'.join(sorted(used)))
