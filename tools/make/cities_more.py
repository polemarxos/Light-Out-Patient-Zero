# picks the other cities: the big ones of every large country, a few famous ones, at least 45 km apart
import json,math,subprocess
ids=json.loads(subprocess.check_output(['node','-e',"const s=require('fs').readFileSync('/home/claude/plague/web/map.js','utf8');const m=new Function(s+';return MAP')();console.log(JSON.stringify(m.c.map(c=>[c.i,c.en,c.p])))"]))
P=[f['properties'] for f in json.load(open('/home/claude/plague/geo/ne_10m_populated_places.geojson'))['features']];caps=json.load(open('caps.json'))
WANT='''GR:Thessaloniki,Patra,Iraklio,Larissa,Volos,Ioanina,Rhodes,Kavala,Hania,Kalamata,Mytilene,Komotini
CY:Limassol,Larnaka
US:New York,Los Angeles,Chicago,San Francisco,Las Vegas,Miami,Seattle,Boston,New Orleans,Philadelphia,Houston,Dallas,Denver,Detroit,Atlanta,Phoenix,San Diego,Honolulu,Anchorage,Portland
GB:Manchester,Liverpool,Edinburgh,Glasgow,Birmingham,Belfast,Cardiff,Leeds
FR:Marseille,Lyon,Nice,Toulouse,Bordeaux,Strasbourg,Lille,Nantes
IT:Milan,Naples,Venice,Florence,Turin,Palermo,Bologna,Genoa,Bari
ES:Barcelona,Seville,Valencia,Bilbao,Málaga,Zaragoza,Palma
PT:Porto
DE:Munich,Hamburg,Cologne,Frankfurt,Stuttgart,Dresden,Leipzig,Nuremberg
NL:Rotterdam
BE:Antwerpen
CH:Zürich,Geneva
AT:Salzburg,Graz
PL:Kraków,Gdańsk,Wrocław
SE:Göteborg,Malmö
NO:Bergen,Trondheim
DK:Århus
FI:Tampere
TR:Istanbul,Izmir,Antalya,Bursa
RU:St. Petersburg,Vladivostok,Novosibirsk,Yekaterinburg,Kazan,Sochi,Murmansk,Yakutsk
UA:Odessa,Lvov,Kharkiv
HR:Split,Dubrovnik
IL:Jerusalem,Haifa
EG:Alexandria,Luxor
MA:Casablanca,Marrakesh
ZA:Cape Town,Durban,Johannesburg
NG:Lagos,Kano
KE:Mombasa
IN:Mumbai,Kolkata,Bangalore,Chennai,Hyderabad,Jaipur,Varanasi
CN:Shanghai,Hong Kong,Guangzhou,Wuhan,Chengdu,Chongqing,Xian
JP:Osaka,Kyoto,Sapporo,Hiroshima,Nagoya,Fukuoka,Nagasaki
KR:Busan
VN:Ho Chi Minh City
AU:Sydney,Melbourne,Brisbane,Perth,Adelaide
NZ:Auckland,Christchurch
BR:Rio de Janeiro,São Paulo,Salvador,Manaus,Recife,Fortaleza,Porto Alegre
AR:Córdoba,Mendoza,Rosario,Ushuaia
CL:Valparaíso
PE:Cusco
EC:Guayaquil
CO:Medellín,Cartagena,Cali
MX:Guadalajara,Monterrey,Tijuana,Cancún,Acapulco
CA:Toronto,Montréal,Vancouver,Calgary,Québec,Winnipeg
AE:Dubai
SA:Jeddah,Mecca
IR:Isfahan,Mashhad,Shiraz
PK:Karachi,Lahore
ID:Surabaya,Denpasar
GB:Bristol
RO:Cluj-Napoca
BG:Plovdiv,Varna
IE:Cork
IS:Akureyri'''
km=lambda a,b:111.2*math.degrees(math.acos(min(1,math.sin(math.radians(a[0]))*math.sin(math.radians(b[0]))+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.cos(math.radians(a[1]-b[1])))))
def own(i,en):return [p for p in P if p['ISO_A2']==i or p['ADM0NAME']==en or {'XK':'KOS','NO':'NOR','FR':'FRA','SO':'SOM','CY':'CYP'}.get(i)==p['ADM0_A3'] or (i=='CN' and p['ISO_A2'] in('HK','MO'))]
SP=[(v[2],v[3]) for v in caps.values()];got={i:[] for i,_,_ in ids}
def add(i,p,d):
    q=(p['LATITUDE'],p['LONGITUDE'])
    if any(km(q,s)<d for s in SP) or not p.get('NAME_EL') and p['POP_MAX']<1:return False
    SP.append(q);got[i].append(p);return True
import unicodedata;nm=lambda s:unicodedata.normalize('NFD',s or '').encode('ascii','ignore').decode().lower()
OW={i:sorted(own(i,en),key=lambda p:-p['POP_MAX']) for i,en,_ in ids}
for l in WANT.split('\n'):
    i,c=l.split(':')
    for n in c.split(','):
        f=[p for p in OW[i] if nm(n) in(nm(p['NAME']),nm(p['NAMEASCII']),nm(p['NAME_EN']))] or [p for p in OW[i] if nm(p['NAME']).startswith(nm(n)[:6]) or nm(p['NAMEALT']).find(nm(n))>=0]
        if not f:print('NOT FOUND',i,n);continue
        if not add(i,f[0],20):print('near',i,n)
T=500-len(caps);pq=lambda i:next(p for k,_,p in ids if k==i)
used={i:0 for i in got}
while sum(map(len,got.values()))<T:
    best=None
    for i,en,p in ids:
        while used[i]<len(OW[i]):
            c=OW[i][used[i]]
            if c in got[i] or c['POP_MAX']<60000 or any(km((c['LATITUDE'],c['LONGITUDE']),s)<45 for s in SP):used[i]+=1;continue
            v=c['POP_MAX']**.55*1/(1.6+len(got[i]))
            if best is None or v>best[0]:best=(v,i,c)
            break
    add(best[1],best[2],45)
o={}
for i in got:
    for k,p in enumerate(sorted(got[i],key=lambda p:-p['POP_MAX'])):o[f'{i}{k+2}']=[p['NAME_EN'] or p['NAME'],p['NAME_EL'] or '',round(p['LATITUDE'],4),round(p['LONGITUDE'],4),int(p['POP_MAX'])]
json.dump(o,open('more.json','w'),ensure_ascii=False,indent=0);print(len(o),'no greek:',[(k,v[0]) for k,v in o.items() if not v[1]])
for i in got:
    l=[v for k,v in o.items() if k.startswith(i)]
    if l:print(i,len(l),', '.join(f'{v[0]}/{v[1]}' for v in l))
