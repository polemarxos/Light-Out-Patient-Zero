import os,subprocess,sys,cv2,concurrent.futures as F
def get(u,f,m=150):
    for _ in range(6):
        if os.path.exists(f) and os.path.getsize(f)>200:return 1
        subprocess.run(['curl','-sf','-m',str(m),'-o',f+'.t',u])
        if os.path.exists(f+'.t'):os.replace(f+'.t',f)
    print('FAIL',f,flush=True);return 0
J=[];d=11.25;n=1500
os.makedirs('n',exist_ok=True);os.makedirs('d',exist_ok=True);os.makedirs('e',exist_ok=True)
if sys.argv[1]=='g':
    for y in range(0,14):
        for x in range(-16,16):
            bb=f'{x*d},{90-(y+1)*d},{(x+1)*d},{90-y*d}';b='https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&SRS=EPSG:4326&WIDTH=1500&HEIGHT=1500&BBOX='+bb
            J+=[(b+'&LAYERS=VIIRS_Black_Marble&FORMAT=image/png&TIME=2016-01-01',f'n/{x+16}_{y}.png'),(b+'&LAYERS=BlueMarble_NextGeneration&FORMAT=image/jpeg&TIME=2004-08-01',f'd/{x+16}_{y}.jpg')]
    w=8
else:
    for y in range(0,90):
        for x in range(128):J.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/7/{x}/{y}.png',f'e/{x}_{y}.png'))
    w=24
with F.ThreadPoolExecutor(w) as p:r=list(p.map(lambda j:get(*j),J))
print('done',sum(r),len(r),flush=True)
