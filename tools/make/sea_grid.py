# a water grid of the Earth at 0.1 degrees, with the straits and canals open, and the cheapest way between every two ports
import json,cv2,numpy as np
W,H=3600,1800;m=np.zeros((H*2,W*2),np.uint8)
for f in json.load(open('/home/claude/plague/geo/ne_10m_admin_0_countries.geojson'))['features']:
    g=f['geometry']
    for p in(g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
        r=np.array(p[0])[:,:2];cv2.fillPoly(m,[np.round(np.stack([(r[:,0]+180)*20,(90-r[:,1])*20],1)*16).astype(np.int32)],255,cv2.LINE_8,4)
m[(90+60)*20:]=255 # Antarctica
land=(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA)>150).astype(np.uint8)
d=cv2.distanceTransform(1-land,cv2.DIST_L2,5)
P=lambda la,lo:(int(round((lo+180)*10-.5)),int(round((90-la)*10-.5)))
CUT=['31.35 32.33 30.6 32.33 30.0 32.55 29.8 32.55','9.45 -79.92 9.1 -79.75 8.85 -79.52','41.4 29.2 41.15 29.05 40.95 28.95','40.6 27.2 40.2 26.45 39.95 26.1','36.0 -6.2 35.95 -5.5 36.05 -4.9','56.6 11.9 56.1 12.6 55.6 12.75 55.2 12.8','55.4 10.9 55.8 10.9 56.4 11.1','45.0 36.6 45.6 36.6','12.3 43.6 12.8 43.2 13.4 42.9','26.1 56.4 26.6 56.5 26.4 55.9','1.1 103.6 1.2 104.2','2.2 102.0 1.5 102.9 1.1 103.5','50.3 0.6 51.0 1.5 51.6 2.2','59.5 22.0 59.7 24.0 59.95 27.0 59.95 29.9','49.9 -65 49.2 -67.5 48.1 -69.6 47.1 -70.7 46.8 -71.3 46.3 -72.6 45.6 -73.5','53.95 8.3 53.85 9.0 53.55 9.8','51.95 3.5 51.95 4.05','51.45 3.3 51.4 3.9 51.3 4.3','30.2 32.55 29.95 32.6 29.5 32.6','-35.3 -56.0 -34.9 -57.4 -34.6 -58.2','-6.0 12.2 -5.9 12.6','29.2 -94.6 29.5 -94.9','28.9 -89.4 29.4 -89.8 29.95 -90.1','36.9 -75.7 36.9 -76.3','37.75 -122.7 37.8 -122.4','48.35 -124.9 48.25 -123.6 48.2 -122.8 47.7 -122.45','48.7 -123.2 49.2 -123.4','21.0 91.6 22.3 91.8','21.3 88.2 22.0 88.0','16.2 96.4 16.8 96.2','35.0 139.7 35.4 139.7','34.6 136.95 35.0 136.85','33.7 135 34.3 135 34.7 135.2','59.0 10.6 59.8 10.6','59.3 19.2 59.4 18.4 59.33 18.1','-38.35 144.7 -37.95 144.9','56.95 23.9 57.05 24.0','55.72 20.8 55.72 21.1','38.75 125 38.7 125.3','11.7 -16.2 11.85 -15.7','40.75 28 40.95 28.7','3.8 9.3 4.0 9.6','6.1 -55.2 5.85 -55.2','4.0 -77.3 3.9 -77.1','-2.9 -80.2 -2.3 -79.95','29.6 48.9 30.0 48.0','44.5 -63.4 44.65 -63.55','68.4 38 69.2 34 69.0 33.1','36.35 14 36.35 15.2','38.2 15.6 37.8 15.45','30.1 122.6 30.6 122.1','22.1 113.8 22.7 113.65','10.2 107.1 10.6 107.0','63.9 -52.2 64.15 -51.8','28.0 34.5 28.8 34.75 29.5 34.95','34.0 126.2 34.3 127.5','46.2 30.9 46.5 30.75','64.3 -22.6 64.17 -21.95','37.0 10.6 36.85 10.35','20.6 107.2 20.8 106.9','45.3 13.2 45.55 13.7','38.6 26.6 38.45 27.1','37.6 23.7 37.92 23.62','40.1 22.9 40.6 22.9','51.8 -8 53.3 -5.7']
cut=np.zeros((H,W),np.uint8)
for l in CUT:
    v=list(map(float,l.split()));cv2.polylines(cut,[np.array([P(a,b) for a,b in zip(v[::2],v[1::2])],np.int32)],False,1,2)
water=((land==0)|(cut>0)).astype(np.uint8)
# only the great ocean, no lakes. The map wraps at the date line
n,lab=cv2.connectedComponents(np.hstack([water,water[:,:1]]),connectivity=4);big=np.bincount(lab.ravel()*(np.hstack([water,water[:,:1]]).ravel()>0))[1:].argmax()+1;lab=lab[:,:W];print('ocean cells',(lab==big).sum(),'of',water.sum());o=lab==big
for name,la,lo in(('Black',43,34),('Med',36,18),('Baltic',57,19),('Red',20,38),('Gulf',27,51),('Caspian',42,50.5),('Azov',46,36.6)):x,y=P(la,lo);print(name,o[y,x],end=' ')
cost=1+1.6*np.exp(-d/2.2);la=90-(np.arange(H)+.5)/10;cost*=np.where(la>76,9,np.where(la>70.5,2.2,np.where(la<-57,6,np.where(la<-50,2.2,np.where(la<-42,1.25,1)))))[:,None]
cost[(90-83)*10:(90-68)*10,120:1150]*=30
cost=np.where(cut>0,1.15,cost);cost[~o]=0;cost.astype(np.float32).tofile('/home/claude/plague/tr/cost.bin')
port=json.load(open('/home/claude/plague/tr/port.json'));L=[];ys,xs=np.nonzero(o)
for k,v in port.items():
    for p in v:
        x,y=P(p[1],p[2]);w=np.hypot((xs-x)*np.cos(np.radians(p[1])),ys-y);q=w.argmin();L.append((k,p,int(xs[q]),int(ys[q])))
        if w[q]>4:print('\nfar',k,p,round(w[q]/10*111),'km',end='')
json.dump(L,open('/home/claude/plague/tr/L.json','w'));open('/home/claude/plague/tr/ports.txt','w').write(str(len(L))+'\n'+'\n'.join(f'{a[2]} {a[3]}' for a in L))
print();print(len(L))
