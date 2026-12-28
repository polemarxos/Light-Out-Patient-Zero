import os,sys,subprocess,re,io,base64,time;from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0,'/home/claude/plague/anim');from move import K
MODE=sys.argv[1];ONLY=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2]!='all' else None;STILL=len(sys.argv)>3 # still: a few frames to look at
VW,VH,DPR=(1280,720,1.5) if MODE=='h' else (1080,1920,1);FPS=60;EN=os.environ.get('L')=='en';OUT='/home/claude/film/'+MODE+('_en' if EN else '');os.makedirs(OUT,exist_ok=True)
INIT="""localStorage.setItem('omega.lang','LANG');localStorage.setItem('omega.season','"1.4.1"');localStorage.setItem('omega.guide','{"off":1}');
{let a=SEED;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const raf=window.requestAnimationFrame.bind(window),pn=performance.now.bind(performance);let q=[],hold=false,T=0;performance.now=()=>hold?T:pn();window.requestAnimationFrame=f=>hold?(q.push(f),q.length):raf(f);window.__hold=()=>{T=pn();hold=true};window.__free=()=>{hold=false;const a=q;q=[];a.forEach(f=>raf(f))};window.__step=ms=>{T+=ms;const a=q;q=[];a.forEach(f=>f(T))};window.__real=ms=>new Promise(r=>setTimeout(r,ms));
window.__wait=async()=>{const o=__omega;let last='',same=0;for(let k=0;k<160;k++){const v=o.HD.stat();if(!v.some(v=>v===1||v===2))break;const j=v.join();same=j===last?same+1:0;last=j;if(same>=3)break;await __real(50);__step(0)}};"""
CSS=""".fing{position:fixed;left:50%;top:56%;width:104px;height:104px;margin:-52px;border-radius:50%;background:#ffffff59;border:5px solid #fffffff2;box-shadow:0 4px 30px #000a;z-index:99998;opacity:0;pointer-events:none}#cap{position:fixed;left:0;right:0;z-index:99999;text-align:center;font-family:Com,sans-serif;font-weight:800;color:#fff;line-height:1.12;text-shadow:0 0 3px #000,0 2px 14px #000,0 0 46px #000c;pointer-events:none;letter-spacing:-.01em;text-wrap:balance}
#shade{position:fixed;inset:0;z-index:99998;pointer-events:none}#news,#p0.off{display:none!important}#p0.on{color:#fff!important}
.nohud #who,.nohud #spd,.nohud .hudx,.nohud #cityP,.nohud #pzB,.nohud #cityL{display:none!important}"""+("#cap{bottom:44px;font-size:50px;padding:0 90px}#p0{font-size:21px!important}" if MODE=='h' else "#cap{top:270px;font-size:92px;padding:0 70px}#p0{font-size:42px!important;padding-bottom:26px!important}#p0::after{border-width:11px!important;margin-left:-11px!important}")
BASE="""()=>{document.querySelector('#startB').click();document.querySelector('[data-zero]').click();const o=__omega,S=o.S;S.start=IX.GR;infect(S,IX.GR,1);S.mile=99;S.orbs=[];S.offer=null;o.hud();
const d=document.createElement('div');d.id='shade';document.body.append(d);const c=document.createElement('div');c.id='cap';document.body.append(c);
window.cap=(h,a,sh)=>{c.innerHTML=h||'';c.style.opacity=a;d.style.background=sh||''};window.keep=()=>{const S=o.S;S.offer=null;S.orbs=[];S.mile=99;S.ev&&(S.ev.length=0);S.over=null};
window.share=(k,i,d)=>{const j=IX[k];S.I[j]=C[j].p*i;S.D[j]=C[j].p*d;S.R[j]=0;S.hit[j]=1};window.sums=()=>{const f=a=>Object.values(a).reduce((x,y)=>x+y,0);S.tD=f(S.D);S.tI=f(S.I);S.nCountries=S.hit?Object.values(S.hit).filter(Boolean).length:0;o.hud()};
window.ci=c=>{for(let i=0;i<o.CITY.N;i++)if(o.CITY.code(i)===c)return i};window.sm=(a,b,v)=>{v=Math.min(1,Math.max(0,(v-a)/(b-a)));return v*v*(3-2*v)};window.lerpZ=(a,b,t)=>a*Math.pow(b/a,t);
window.city=async(i,d,x,y)=>{o.setLock(i);const p=o.CITY.at(i);o.V.x=p[0];o.V.y=p[1];o.V.z=o.CITY.zAt(i,d);if(x||y)o.CITY.put(i,x,y);for(let k=0;k<400&&!o.CITY.isReady(i);k++){o.CITY.prep(i);await __real(50)}}}"""
TR={'Όλα αρχίζουν από έναν άνθρωπο.':'It all starts with one person.','Στην Αθήνα. Σε έναν δρόμο.':'In Athens. On one street.','Αυτός είναι ο Patient Zero.':'This is Patient Zero.','Κολλάει όποιον περνάει δίπλα του.':'He infects everyone who walks past.','Εσύ είσαι η αρρώστια. Εξελίξου.':'You are the disease. Evolve.','Από μια πόλη σε όλο τον κόσμο.':'From one city to the whole world.','Ζούμαρε όπου θέλεις στη Γη.':'Zoom in anywhere on Earth.','Μέχρι να σβήσουν όλα τα φώτα.':'Until every light goes out.','Σε λίγους μήνες, όλος ο κόσμος.':'In a few months, the whole world.','Κάθε πόλη. Κάθε χωριό.':'Every city. Every village.','Εσύ σβήνεις τα φώτα.':'You turn off the lights.'}
def cap(t,n,txt,a=.35,b=None):
    if EN:txt=TR[txt]
    s=t*n/FPS;e=n/FPS if b is None else b;al=max(0,min(1,(s-a)/.35))*max(0,min(1,(e-.15-s)/.3));return txt,round(al,3)
GB='linear-gradient(to top,#000b,#0000 34%)' if MODE=='h' else 'linear-gradient(to bottom,#000c,#0008 26%,#0000 42%)'
SPREAD="""window.spread=t=>{const o=__omega,S=o.S,g=C[IX.GR];if(!window.DL){let m=0;window.DL=C.map((c,i)=>{let h=Math.sin(i*91.7)*1e4;h-=Math.floor(h);const d=Math.hypot(c.x-g.x,(c.y-g.y)*1.2);m=Math.max(m,d);return [d,h]}).map(([d,h],i)=>i===IX.GR?0:.06+d/m*.62*(.55+.9*h))}for(let i=0;i<C.length;i++){const u=Math.max(0,t*1.18-DL[i]),I=sm(0,.42,u),D=sm(.30,.95,u)*.55;S.I[i]=C[i].p*Math.max(0,I*.92-D);S.D[i]=C[i].p*D;S.R[i]=0;S.hit[i]=u>0?1:0;S.col[i]=D>.42?3:D>.25?2:D>.1?1:0}S.day=12+Math.round(t*190);{const f=a=>Object.values(a).reduce((x,y)=>x+y,0),q=(f(S.D)+f(S.I))/WORLD,P=[[0,0],[.0125,.03],[.125,.30],[.27,1]];let v=1;for(let k=1;k<P.length;k++)if(q<P[k][0]){const [a,b]=P[k-1],[c,d]=P[k];v=b+(d-b)*(q-a)/(c-a);break}S.det=Math.max(S.det||0,v);if(S.det>=1){S.seen=S.seen||S.day;const u=S.day-S.seen;S.alert=Math.min(.92,.18+u*.0062);S.cure=Math.min(60,u*.3)}else{S.seen=0;S.cure=0}}sums()}"""
END="""()=>{const e=document.createElement('div');e.id='endc_';e.style.cssText='position:fixed;inset:0;z-index:99997;background:#0a0406;overflow:hidden;display:grid;place-items:center;text-align:center;font-family:Com;color:#fff';e.innerHTML=`<img src="ICON" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0" id="ebg"><div style="position:relative;display:grid;gap:GAP;justify-items:center"><div id="e1" style="font-weight:850;font-size:F1px;line-height:1;letter-spacing:-.02em;text-shadow:0 0 60px #ff1a10a0,0 4px 30px #000">Lights Out</div><div id="e2" style="font-weight:700;font-size:F2px;color:#ff5a4e;text-shadow:0 2px 20px #000">Patient Zero</div><div id="e3" style="font-weight:700;font-size:F3px;margin-top:MGpx;text-shadow:0 2px 16px #000">Δωρεάν για Android και Windows</div><div id="e4" style="font-weight:600;font-size:F4px;text-shadow:0 2px 16px #000">polemarxos.github.io</div></div>`;document.body.append(e)}"""
# name: (frames, setup, per frame JS with t, caption function)
B=2.22
def walk(d0,d1,days):return ("async()=>{const o=__omega,S=o.S;for(let k=0;k<%d;k++){o.step(S);keep()}window.__sun=.3;window.__wx=[0,0,0,0,0,0];document.body.classList.add('nohud');await city(IX.GR,%g);o.setSpeed(1);await __real(5000);o.CITY.follow(true);await __real(4000)}"%(days,d0),
    "t=>{const o=__omega;keep();o.CITY.follow(true);o.V.z=o.CITY.zAt(IX.GR,lerpZ(%g,%g,sm(0,1,t)));const b=document.querySelector('#p0');if(b){b.classList.remove('on')}}"%(d0,d1))
def place(code,d0,d1,yaw0,yaw1,x,y,sun,share,tilt=0,live=None,extra=''):
    find="const i=ci('%s')"%code if not live else "await o.LIVE.start();const [X,Y]=o.LIVE.fwd(%g,%g);const i=o.CITY.add(X,Y,IX.%s)"%(live[1],live[0],code[:2])
    return ("async()=>{const o=__omega;window.__sun=%s;window.__wx=[0,0,0,0,0,0];document.body.classList.add('nohud');share('%s',%g,%g);%s;window.__i=i;o.CITY.setYaw(%g,%g);await o.LIVE.start();await city(i,%g,%g,%g);o.setSpeed(1);await __real(9000);%s}"%(sun,code[:2],share[0],share[1],find,yaw0,tilt,d0,x,y,extra),
        "t=>{const o=__omega;keep();o.S.I[IX.%s]=C[IX.%s].p*%g;o.CITY.setYaw(%g+(%g)*t,%g);o.V.z=o.CITY.zAt(__i,lerpZ(%g,%g,t));o.CITY.put(__i,%g,%g);%s}"%(code[:2],code[:2],share[0],yaw0,yaw1-yaw0,tilt,d0,d1,x,y,extra and 'xtra(t)'))
def pinch(code,d1,x,y,yaw,sun,share,live,k,z0=None,tilt=-.12):
    find="const i=ci('%s')"%code if not live else "await o.LIVE.start();const [X,Y]=o.LIVE.fwd(%g,%g);const i=o.CITY.add(X,Y,IX.%s)"%(live[1],live[0],code[:2])
    return ("async()=>{const o=__omega;window.__sun=%s;window.__wx=[0,0,0,0,0,0];document.body.classList.add('nohud');share('%s',%g,%g);%s;window.__i=i;o.CITY.setYaw(%g,%g);await o.LIVE.start();await city(i,%g,%g,%g);o.setSpeed(1);await __real(9000);const p=window.__p=[o.V.x,o.V.y];window.__z1=o.V.z;window.__z0=%s;for(let q=0;q<=1.001;q+=.07){o.V.z=__z0*Math.pow(__z1/__z0,q);o.V.x=p[0];o.V.y=p[1];await __real(1300)}for(const s of[-1,1]){const e=document.createElement('i');e.className='fing';e.dataset.s=s;document.body.append(e)}}"%(sun,code[:2],share[0],share[1],find,yaw,tilt,d1,x,y,z0 or '1.95'),
        "t=>{const o=__omega;keep();o.S.I[IX.%s]=C[IX.%s].p*%g;const K=%d,v=Math.min(K-.0001,t/.93*K),n=Math.floor(v),f=v-n,m=t>=.93?1:(n+sm(0,.78,f)*.86+.14*f)/K;o.CITY.setYaw(%g,%g);o.V.z=__z0*Math.pow(__z1/__z0,m);const w=__z0>3?1:sm(1.95,5,o.V.z);o.V.x=o.V.z>5||w===1?__p[0]:1000+(__p[0]-1000)*w;o.V.y=o.V.z>5||w===1?__p[1]:470+(__p[1]-470)*w;const a=t>=.93?0:sm(0,.12,f)*(1-sm(.74,.9,f)),r=85+230*sm(.02,.78,f);for(const e of document.querySelectorAll('.fing')){const s=+e.dataset.s;e.style.opacity=a;e.style.transform=`translate(${s*r*.62}px,${-s*r*.78}px)`}}"%(code[:2],code[:2],share[0],k,yaw,tilt))
NIGHT="window.xtra=t=>{const S=__omega.S,j=IX.US,d=sm(.22,.92,t);S.D[j]=C[j].p*(.12+.87*d);S.I[j]=C[j].p*Math.max(0,.55*(1-d));S.col[j]=d>.75?3:d>.35?2:1};xtra(0);"
sec=lambda s:round(s*FPS)
if MODE=='h':
    SC={
    '1':(sec(2*B),"async()=>{const o=__omega;window.__sun=.15;document.body.classList.add('nohud');o.cam(IX.GR,.72);await __real(3500)}","t=>{const o=__omega;keep();window.__sun=.15+.5*t;const [x,y]=[C[IX.GR].x,C[IX.GR].y];o.V.z=.95*Math.pow(1.35,sm(0,1,t));o.V.x=1000+(x-1000)*sm(.2,1,t)*.6;o.V.y=440+(y-440)*sm(.2,1,t)*.6}",lambda t,n:cap(t,n,'Όλα αρχίζουν από έναν άνθρωπο.',1.1)),
    '2':(sec(3*B),"async()=>{const o=__omega,S=o.S;for(let k=0;k<13;k++){o.step(S);keep()}window.__sun=.42;window.__wx=[0,0,0,0,0,0];document.body.classList.add('nohud');await city(IX.GR,60);o.setSpeed(1);await __real(6000);o.CITY.follow(true);await __real(3500);const a=o.CITY.here(IX.GR);window.__h=a;const zs=[1.3,3,6,12,24,48,110,260,600,1400,3000];const p=[o.V.x,o.V.y];for(const z of zs){o.V.z=z;o.V.x=p[0];o.V.y=p[1];await __real(900)}window.__p=p;window.__z1=o.CITY.zAt(IX.GR,60)}","t=>{const o=__omega;keep();const u=sm(0,1,Math.min(1,t/.86)),h=o.CITY.host;const e=u<1?u:1;o.V.z=1.28*Math.pow(__z1/1.28,Math.pow(e,.9));if(o.V.z<9000||!h){const k=sm(1.3,8,o.V.z);o.V.x=1000+(__p[0]-1000)*Math.max(.45,k);o.V.y=440+(__p[1]-440)*Math.max(.45,k);if(o.V.z>8){o.V.x=__p[0];o.V.y=__p[1]}}o.setLock(IX.GR);o.CITY.follow(o.V.z>9000)}",lambda t,n:cap(t,n,'Στην Αθήνα. Σε έναν δρόμο.',3.5)),
    '3':(sec(3*B),*walk(46,34,15),lambda t,n:cap(t,n,'Αυτός είναι ο Patient Zero.',.2,2.6) if t*n/FPS<2.7 else cap(t,n,'Κολλάει όποιον περνάει δίπλα του.',2.8)),
    '4':(sec(2*B),"EVO","EVO",lambda t,n:cap(t,n,'Εσύ είσαι η αρρώστια. Εξελίξου.',.3)),
    '5':(sec(4*B),"async()=>{const o=__omega;%s;window.__sun=.75;spread(0);o.cam(IX.GR,2.4);o.setSpeed(0);await __real(3500)}"%SPREAD,"t=>{const o=__omega;keep();spread(Math.pow(t,1.05));window.__sun=.75-.7*t;const u=sm(.02,.8,t);o.V.z=2.4*Math.pow(.80/2.4,u);o.V.x=C[IX.GR].x+(1000-C[IX.GR].x)*u;o.V.y=C[IX.GR].y+(455-C[IX.GR].y)*u}",lambda t,n:cap(t,n,'Από μια πόλη σε όλο τον κόσμο.',.5)),
    '6a':(sec(B),*place('FR',620,520,.35,.62,-483,80,'(2.3-15)*Math.PI/180',(.2,.02),-.12),lambda t,n:cap(t,n,'Ζούμαρε όπου θέλεις στη Γη.',.15,9)),
    '6b':(sec(B),*place('GR',760,580,2.05,2.35,0,0,'(25-15)*Math.PI/180',(.8,.03),-.14,(36.4615,25.3755)),lambda t,n:cap(t,n,'Ζούμαρε όπου θέλεις στη Γη.',-9,9)),
    '6c':(sec(B),*place('AT',820,620,2.2,2.5,0,0,'(13.6-20)*Math.PI/180',(.25,.03),-.2,(47.5615,13.6485)),lambda t,n:cap(t,n,'Ζούμαρε όπου θέλεις στη Γη.',-9)),
    '7':(sec(3*B),*place('US2',560,820,.3,.62,0,0,'(-74+172)*Math.PI/180',(.5,.12),-.16,None,NIGHT),lambda t,n:cap(t,n,'Μέχρι να σβήσουν όλα τα φώτα.',.6)),
    '8':(sec(3*B),"END","END",lambda t,n:('',0)),
    }
else:
    SC={
    '1':(sec(2*B),*walk(26,34,15),lambda t,n:cap(t,n,'Αυτός είναι ο Patient Zero.',-.35)),
    '2':(sec(2*B),*walk(60,190,22),lambda t,n:cap(t,n,'Κολλάει όποιον περνάει δίπλα του.',.05)),
    '3':(sec(3*B),"async()=>{const o=__omega;%s;window.__sun=.75;document.body.classList.add('nohud');spread(0);o.cam(IX.GR,2.5);o.setSpeed(0);await __real(5000)}"%SPREAD,"t=>{const o=__omega;keep();spread(.05+t*.9);window.__sun=.75-.5*t;const u=sm(0,.9,t);o.V.z=2.5*Math.pow(1.07/2.5,u);o.V.x=C[IX.GR].x-20*u;o.V.y=C[IX.GR].y+(450-C[IX.GR].y)*u}",lambda t,n:cap(t,n,'Σε λίγους μήνες, όλος ο κόσμος.',.2)),
    '4':(sec(2*B),*pinch('FR',560,-483,80,.45,'(2.3-15)*Math.PI/180',(.015,.002),None,4),lambda t,n:cap(t,n,'Ζούμαρε όπου θέλεις στη Γη.',.05,9)),
    '4b':(sec(B),*pinch('AT',700,0,0,2.3,'(13.6-20)*Math.PI/180',(.25,.03),(47.5615,13.6485),2,'__z1/13',-.2),lambda t,n:cap(t,n,'Κάθε πόλη. Κάθε χωριό.',.05,9)),
    '4c':(sec(B),*pinch('BR',620,0,0,2.6,'(-43-20)*Math.PI/180',(.3,.03),(-22.9845,-43.1985),2,'__z1/26',-.2),lambda t,n:cap(t,n,'Κάθε πόλη. Κάθε χωριό.',-9,9)),
    '5':(sec(2*B),*place('US2',620,820,.3,.55,0,0,'(-74+172)*Math.PI/180',(.5,.12),-.12,None,NIGHT),lambda t,n:cap(t,n,'Εσύ σβήνεις τα φώτα.',.3)),
    '6':(sec(2*B),"END","END",lambda t,n:('',0)),
    }
SEEDS={x.split(':')[0]:int(x.split(':')[1]) for x in os.environ.get('SEEDS','').split(',') if x}
ICC={}
def icons(pg):
    ks=pg.evaluate("[...document.querySelectorAll('.nd s>img,#info .top img')].map(m=>m.src.split('/').pop().replace(/i_|\\.webp/g,''))");o={}
    for k in set(ks):
        f=f'/home/claude/plague/web/a/an/{k}.webp'
        if k in ICC or not os.path.exists(f) or k not in K:continue
        ICC[k]=1
        im=Image.open(f);l=[]
        for i in range(im.n_frames):
            im.seek(i);b=io.BytesIO();im.convert('RGBA').save(b,'WEBP',quality=90);l.append('data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode())
        o[k]=[l,K[k][1]]
    return o
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],proxy={'server':os.environ['HTTPS_PROXY'],'bypass':'127.0.0.1'})
    for nm,(n,setup,step,cf) in SC.items():
        if ONLY and nm not in ONLY:continue
        t0=time.time();Z=2 if MODE=='v' and nm=='3' else 1;pg=b.new_page(viewport={'width':VW//Z,'height':VH//Z},device_scale_factor=DPR*Z);js=open('/home/claude/film/web_game.js').read();assert js.count('(V.z > 3 ? 45 : 90)')==1;js=js.replace('(V.z > 3 ? 45 : 90)','-1');js=js.replace('w < 760','w < 0') if Z==2 else js;pg.route('**/game.js',lambda q:q.fulfill(body=js,content_type='text/javascript'));pg.set_default_timeout(120000);pg.on('pageerror',lambda e:print('ERR',nm,e));pg.add_init_script(INIT.replace('LANG','1' if EN else '0').replace('SEED',str(SEEDS.get(nm,1))));pg.goto('http://127.0.0.1:8161/index.html');pg.wait_for_function("!document.querySelector('#load')");pg.add_style_tag(content=CSS+('#cap{top:135px!important;font-size:46px!important;padding:0 35px!important}' if Z==2 else ''));pg.wait_for_timeout(1500);pg.evaluate("()=>{for(const e of document.querySelectorAll('#game>*')){if(!['map','fx','cityc'].includes(e.id))e.classList.add('hudx')}}");pg.evaluate(BASE);pg.evaluate("()=>{for(const e of document.querySelectorAll('#game>*'))if(!['map','fx','cityc'].includes(e.id)&&!e.querySelector('#map'))e.classList.add('hudx')}")
        evo=setup=='EVO';end=setup=='END'
        if evo:
            pg.evaluate("()=>{const o=__omega,S=o.S;for(const k of ['GR','IT','TR','BG'])share(k,.2,.01);sums();S.dna=88;STRAINS[S.type].b.forEach(r=>r.t.forEach((n,i)=>{if(i<2)S.has[n.id]=1}));o.setL(+localStorage.getItem('omega.lang'));o.open('evo');const a=document.querySelector('#app');a.style.transform='translate(83px,6px) scale(.87)';document.body.style.background='#0a0406'}");pg.wait_for_timeout(1500)
        elif end:
            h=MODE=='h';e=END.replace('ICON','a/icon.webp').replace('GAP','14px' if h else '26px')
            for a,v in (('F1',150 if h else 190),('F2',58 if h else 84),('F3',34 if h else 56),('F4',30 if h else 50),('MG',46 if h else 90)):e=e.replace(a+'px',f'{v}px')
            pg.evaluate(e.replace('Δωρεάν για Android και Windows','Free for Android and Windows') if EN else e);pg.wait_for_timeout(600)
        else:pg.evaluate(setup)
        pg.evaluate("()=>__hold()")
        if "follow(true);await" in setup and nm!="2" or (MODE=="v" and nm=="2"):
            for _ in range(260):pg.evaluate("()=>{keep();__omega.CITY.follow(true);__step(1000/60)}")
        ic=None;f_=f'{OUT}/{nm}.tmp.mp4';ff=None if STILL else subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-r',str(FPS),'-video_track_timescale','15360',f_],stdin=subprocess.PIPE)
        if not evo and not end:
            for _ in range(20):pg.evaluate('async()=>{(%s)(0);__step(1000/60);await __wait()}'%step)
        buys=[.24,.44,.64,.82]
        for f in (range(n) if not STILL else (range(0,n) if evo else sorted({int(n*float(q)) for q in os.environ.get('QS','.12,.5,.93').split(',')}))):
            t=f/n;s=f/FPS;tx,al=cf(t,n);nm=='5' and MODE=='h' and f==0 and pg.add_style_tag(content='#cap{bottom:128px}#spd{display:none!important}');sh=GB if tx or nm[0]=='6' else ''
            if evo:
                for bi,bt in enumerate(buys):
                    if (f==int(n*bt)-FPS//3):
                        pg.evaluate("()=>{const l=[...document.querySelectorAll('.nd.can')];if(l.length)__omega.node(l[0].dataset.n);__omega.render()}");ic=None if not ic else None
                    if f==int(n*bt):
                        pg.evaluate("()=>{const b=document.querySelector('#buyB');if(b&&!b.disabled)b.click()}")
                        ic=None
                if ic is None:pg.evaluate("w=>{window.__ic=window.__ic||{};Object.assign(__ic,w)}",icons(pg));ic=(9,)
                pg.evaluate("async s=>{__step(1000/60);const w=[];for(const m of document.querySelectorAll('.nd s>img,#info .top img')){const k=m.dataset.k||(m.dataset.k=m.src.split('/').pop().replace(/i_|\\.webp/g,'')),v=__ic[k];if(v){m.src=v[0][Math.floor(s/v[1]*v[0].length)%v[0].length];w.push(m.decode().catch(()=>0))}}await Promise.all(w)}",s)
            elif end:
                pg.evaluate("([s,D])=>{const f=(a,b)=>{const v=Math.min(1,Math.max(0,(s-a)/(b-a)));return v*v*(3-2*v)};ebg.style.opacity=.42*f(0,1);ebg.style.transform=`scale(${1.05+s*.018})`;const fl=s<1.1?(Math.sin(s*61)+Math.sin(s*23)>.2?1:.25):1;e1.style.opacity=f(.05,.3)*fl;e2.style.opacity=f(.9,1.3);e3.style.opacity=f(1.5,1.9);e4.style.opacity=f(1.9,2.3);const o=f(D-.55,D-.05);document.querySelector('#endc_').style.filter=`brightness(${1-o})`}",[s,n/FPS])
            else:
                pg.evaluate("async([t,c])=>{(%s)(t);__step(1000/60);await __wait()}"%step,[t,0])
            pg.evaluate("([h,a,s])=>cap(h,a,s)",[tx,al,'' if end or evo and MODE=='x' else sh])
            j=pg.screenshot(type='jpeg',quality=92)
            if STILL and evo and f not in(20,82,120,153):continue
            if STILL:open(f'{OUT}/{nm}_{f:03d}.jpg','wb').write(j)
            else:ff.stdin.write(j)
        if ff:
            ff.stdin.close()
            if ff.wait()==0:os.replace(f_,f'{OUT}/{nm}.mp4')
        pg.close();print(nm,n,round(time.time()-t0),flush=True)
    b.close()
