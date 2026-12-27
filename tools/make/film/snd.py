import numpy as np,subprocess,sys;from scipy.io import wavfile
SR=48000;A='/home/claude/plague/web/a/m/'
def w(k):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+k+'.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def mk(L,off,ev,out):
    x=np.zeros((int(L*SR)+SR*3,2),np.float32);m=w('finale')[int(off*SR):];n=min(len(m),int(L*SR));m=m[:n];f=int(.25*SR) if off else 1;m[:f]*=np.linspace(0,1,f)[:,None];g=int(1.6*SR);m[-g:]*=np.linspace(1,0,g)[:,None]**1.3;x[:n]+=m*.92
    for k,t,v,*c in ev:
        s=w(k);s=s[:int(c[0]*SR)] if c else s
        if c:e=int(.4*SR);s[-e:]*=np.linspace(1,0,e)[:,None];s[:e]*=np.linspace(0,1,e)[:,None]
        i=int(t*SR);x[i:i+len(s)][:]+=(s*v)[:len(x)-i]
    x=x[:int(L*SR)];x=np.tanh(x*1.15)*.9;wavfile.write(out,SR,(x*32000).astype(np.int16))
if sys.argv[1]=='v':
    L=(168+84+168+84+168+132)/30;mk(L,4.0-.05,[('w_city',0,.5,8.4),('s_cough1',1.5,.8),('s_cough2',3.7,.8),('s_cough1',6.2,.6),('s_siren',14.6,.35),('s_bell',22.4,.6)],'/tmp/v.wav')
else:
    L=(120+168+168+165+252+84*3+168+165)/30;mk(L,0,[('w_city',7.2,.5,8.2),('s_cough1',10.6,.8),('s_cough2',12.9,.8),('s_cough1',14.4,.6)]+[('t_buy',15.2+5.5*b,.8) for b in(.24,.44,.64,.82)]+[('s_siren',26.2,.3),('s_fall',41,.5),('s_bell',43.1,.6)],'/tmp/h.wav')
print(L)
