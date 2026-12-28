# where a film stands still or jumps: difference of each picture from the last one
import subprocess,sys,numpy as np
for f in sys.argv[1:]:
    p=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=240:-2,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    h=int(subprocess.run(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.split(',')[1].split()[0]);w0=int(subprocess.run(['ffprobe','-v','error','-show_entries','stream=width','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
    H=int(round(240*h/w0/2)*2);a=np.frombuffer(p,np.uint8).reshape(-1,H,240).astype(np.int16);d=np.abs(np.diff(a,axis=0)).mean((1,2));m=np.array([np.median(d[max(0,i-8):i+9]) for i in range(len(d))])
    print(f,len(a),'still',int((d<.02).sum()),'median %.2f'%np.median(d),'jumps',[(int(i),round(float(d[i]),1)) for i in np.where(d>m*3.2+.8)[0]][:12])
