# the Evolve screen (every strain, tab and trait) and the end screen must fit without scrolling, with no text on other text
import re,sys,subprocess,collections;from playwright.sync_api import sync_playwright
src=open('audit.py').read();CHK=src.split("CHK='''")[1].split("'''")[0]
SZ=[(888,408,59),(915,412,0),(800,360,30),(740,340,0),(640,360,0),(412,915,0),(1024,768,0),(1280,720,0),(1920,1080,0)]
if len(sys.argv)>1:SZ=[tuple(map(int,a.split('x'))) for a in sys.argv[1:]]
srv=subprocess.Popen(['python3','-m','http.server','8143','-d','/home/claude/plague/web'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for w,h,ins in SZ:
      for lo in('el-GR','en-US'):
        c=b.new_context(viewport={'width':w,'height':h},locale=lo,device_scale_factor=2);pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
        pg.add_init_script("localStorage.setItem('omega.season','\"'+'1.1.1'+'\"');localStorage.setItem('omega.guide','{\"off\":1}');const raf=window.requestAnimationFrame;window.__raf=raf")
        pg.goto('http://127.0.0.1:8143/');pg.wait_for_selector('#load',state='detached',timeout=90000);pg.evaluate("localStorage.setItem('omega.season',JSON.stringify(document.title));__omega.closeSheet()")
        tot=collections.Counter()
        for t in('virus','bact','fung','para','prion','ice'):
            r=pg.evaluate('''([t,ins,CHK])=>{const o=__omega,chk=eval('('+CHK+')'),out=[];document.querySelector('#app').style.setProperty('--l',ins+'px');const S=newGame(t,1,'Coronavirus','std','trav',[]);o.setS(S);S.start=IX.GR;infect(S,IX.GR,1);S.dna=30;o.open('evo');const N=Object.values(STRAINS[t].nodes);let k=0,lv=[0,0,0,0];
              for(const n of N){const e=document.querySelector(`[data-n="${n.id}"]`);if(!e){const tb=[...document.querySelectorAll('[data-tab]')];for(const q of tb){document.querySelector(`[data-tab="${q.dataset.tab}"]`).click();if(document.querySelector(`#tree [data-n="${n.id}"]`))break}}document.querySelector(`#tree [data-n="${n.id}"]`).click();
               const T=document.querySelector('#tree'),tb=T.getBoundingClientRect(),rot=document.querySelector('#app').classList.contains('rot');for(const d of T.querySelectorAll('.nd,.rn,.chip')){const q=d.getBoundingClientRect();if(q.left<tb.left-1.5||q.right>tb.right+1.5||q.top<tb.top-1.5||q.bottom>tb.bottom+1.5)out.push('OUT '+d.textContent.trim().slice(0,30)+' '+[q.left-tb.left,q.top-tb.top,tb.right-q.right,tb.bottom-q.bottom].map(Math.round));if(d.className.startsWith('nd')&&d.scrollWidth>d.clientWidth+1)out.push('WIDE '+d.textContent.trim().slice(0,30)+' '+(d.scrollWidth-d.clientWidth))}
               const ip=document.querySelector('#info .s');lv[ip.classList.contains('t3')?3:ip.classList.contains('t2')?2:ip.classList.contains('t1')?1:0]++;if(ip.scrollHeight>ip.clientHeight+1)out.push('INFO '+n.id+' +'+(ip.scrollHeight-ip.clientHeight));if(k++%5===0)out.push(...chk().filter(x=>!x.startsWith('CUT')))}
              return [[...new Set(out)],lv]}''',[t,ins,CHK]);
            for x in r[0]:tot[x]+=1
            if t in('bact','virus'):pg.evaluate("document.querySelector('[data-tab=\"%s\"]').click()"%('1' if t=='bact' else '0'));pg.screenshot(path=f'/tmp/f_{w}_{lo[:2]}_{t}.png')
            print(w,h,lo,t,len(r[0]),r[1],r[0][:7],flush=True)
        r=pg.evaluate('''([CHK])=>{const o=__omega,chk=eval('('+CHK+')');o.closeSheet();const S=o.S;for(let i=0;i<300;i++)S.hist.push([Math.max(0,Math.sin(i/60)*4e9),i*2.5e7,i/10]);S.over='win';S.score=111042;S.rec=true;S.day=988;S.nCountries=173;S.tD=WORLD;S.tI=0;S.gift=null;S.opened='bact';o.open('end');const d=document.querySelector('#sheet>div');const out=chk();for(const e of d.querySelectorAll('*'))if(e.scrollHeight>e.clientHeight+2&&getComputedStyle(e).display!=='inline'&&e.clientHeight)out.push('SCROLL '+(e.id||e.className||e.tagName)+' '+(e.scrollHeight-e.clientHeight));return out}''',[CHK]);pg.wait_for_timeout(500);pg.screenshot(path=f'/tmp/f_{w}_{lo[:2]}_end.png');print(w,h,lo,'END',r,er,flush=True);c.close()
srv.kill()
