# only the game's own music: its two layers, the dark one rises to the end. No voice, no other sounds
import numpy as np,subprocess,sys;from scipy.io import wavfile
SR=48000;A='/home/claude/plague/web/a/m/';L=float(sys.argv[2])
w=lambda k:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+k+'.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)[:int(L*SR)]
a,b=w('rosie_a'),w('rosie_b');n=min(len(a),len(b));t=np.linspace(0,1,n)[:,None];x=a[:n]*(1-.2*t)+b[:n]*(.15+.95*t**1.2)
f=int(.05*SR);x[:f]*=np.linspace(0,1,f)[:,None];g=int(2*SR);x[-g:]*=np.linspace(1,0,g)[:,None]**1.4
x=x/np.sqrt((x**2).mean())*.17;x=np.tanh(x)*.95;wavfile.write(f'/tmp/{sys.argv[1]}.wav',SR,(x*32000).astype(np.int16));print(len(x)/SR,abs(x).max())
