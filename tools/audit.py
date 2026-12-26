# opens every screen in both languages and many sizes; reports text that is cut, leaves its box, or lies on other text
import subprocess,sys,collections;from playwright.sync_api import sync_playwright
O='/home/claude/plague/shots/v2/'
CHK='''()=>{const app=document.querySelector('#app'),out=[],R=[];const rot=app.classList.contains('rot');
const vis=e=>{for(let x=e;x&&x!==document.body;x=x.parentElement){const s=getComputedStyle(x);if(s.display==='none'||s.visibility==='hidden'||+s.opacity<.05)return false}return true};
const w=document.createTreeWalker(app,NodeFilter.SHOW_TEXT);let n;const top=['tip','evo','sheet'].map(i=>document.getElementById(i)).find(e=>e&&!e.hidden);while(n=w.nextNode()){if(!n.data.trim())continue;const p=n.parentElement;if(top&&!top.contains(p))continue;if(!vis(p)||p.closest('option'))continue;const g=document.createRange();g.selectNodeContents(n);
 let clip={l:0,t:0,r:innerWidth,b:innerHeight},scr=false;for(let x=p;x&&x!==app;x=x.parentElement){const s=getComputedStyle(x);if(/auto|scroll|hidden/.test(s.overflow+s.overflowX+s.overflowY)){const q=x.getBoundingClientRect();clip={l:Math.max(clip.l,q.left),t:Math.max(clip.t,q.top),r:Math.min(clip.r,q.right),b:Math.min(clip.b,q.bottom)};if(/auto|scroll/.test(s.overflow+s.overflowY+s.overflowX))scr=true;else if((x.scrollWidth>x.clientWidth+1||x.scrollHeight>x.clientHeight+2)&&x.contains(p)&&x.textContent.length<200)out.push('CUT '+n.data.trim().slice(0,50))}}
 for(const q of g.getClientRects()){if(q.width<2||q.height<2)continue;if(!scr&&(q.left<-1||q.top<-1||q.right>innerWidth+1||q.bottom>innerHeight+1))out.push('OFF '+n.data.trim().slice(0,50));
  const b=p.closest('button,.pane,.soc,.ac,span.pane');if(b&&!b.classList.contains('nd')){const z=b.getBoundingClientRect(),low=!rot&&!scr&&q.bottom>z.bottom+2,side=!(rot&&scr)&&(q.left<z.left-1||q.right>z.right+1);if(low||side)out.push('BOX '+n.data.trim().slice(0,50)+' in '+(b.id||b.className))}
  const l=Math.max(q.left,clip.l),t=Math.max(q.top,clip.t),r=Math.min(q.right,clip.r),bt=Math.min(q.bottom,clip.b);if(r-l<3||bt-t<3)continue;const e=document.elementFromPoint((l+r)/2,(t+bt)/2);if(e&&!(p===e||p.contains(e)||e.contains(p)))if(getComputedStyle(p).pointerEvents!=='none'&&getComputedStyle(e).pointerEvents!=='none'){continue}
  R.push([l,t,r,bt,n,p])}}
for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++){const a=R[i],b=R[j];if(a[4]===b[4])continue;const x=Math.min(a[2],b[2])-Math.max(a[0],b[0]),y=Math.min(a[3],b[3])-Math.max(a[1],b[1]);const hh=Math.min(a[3]-a[1],b[3]-b[1]),ww=Math.min(a[2]-a[0],b[2]-b[0]);const X=rot?y:x,Y=rot?x:y,HH=rot?ww:hh;if(X>2.5&&Y>HH*.34)out.push('OVER '+a[4].data.trim().slice(0,34)+' <> '+b[4].data.trim().slice(0,34))}
return [...new Set(out)]}'''
SZ=[(915,412),(740,340),(640,360),(412,915),(1024,768),(1280,720),(1920,1080)]
if len(sys.argv)>1:SZ=[tuple(map(int,a.split('x'))) for a in sys.argv[1:]]
srv=subprocess.Popen(['python3','-m','http.server','8140','-d','web'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
tot=collections.Counter();where={}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for w,h in SZ:
        pg=b.new_page(viewport={'width':w,'height':h});er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.wait_for_timeout(400);pg.goto('http://127.0.0.1:8140/');pg.wait_for_selector('#load',state='detached',timeout=90000);pg.evaluate("window.__omega.closeSheet()")
        pg.evaluate("localStorage.setItem('omega.prog',JSON.stringify({s:{virus:1,bact:1,fung:1},h:{}}));localStorage.setItem('omega.guide','{\"off\":1}');window.requestAnimationFrame=()=>0")
        ck=lambda q:pg.evaluate("s=>{const e=document.querySelector(s);e&&e.click()}",q)
        def chk(name,shot=False):
            pg.wait_for_timeout(60)
            for o in pg.evaluate(CHK):
                tot[o]+=1;where.setdefault(o,[]).append(f'{w}x{h} {lang} {name}')
            if shot:pg.screenshot(path=O+f'au-{w}-{lang}-{name}.png')
        for li,lang in enumerate(('el','en')):
            ck(f'#lang [data-l="{li}"]')
            for t in('virus','bact','fung','para','prion','ice'):ck(f'[data-t={t}]');chk('title-'+t)
            for q,n in(('#howB','how'),('#bookB','book'),('#achB','ach'),('#scB','scen')):
                ck(q);chk(n)
                if n=='book':
                    for t in('virus','bact','fung','para','prion','ice'):ck(f'[data-bk={t}]');chk('book-'+t)
                pg.evaluate("window.__omega.closeSheet()")
            for sc in('h944','h1347','h1986','move'):
                ck('#scB');ck(f'[data-sc={sc}]');chk('title-'+sc)
            ck('#scB');ck('[data-sc=std]');ck('[data-t=virus]');ck('#startB');chk('zero');ck('[data-zero=doc]');pg.evaluate("window.__omega.hud()");chk('pick')
            pg.evaluate("window.__omega.sel(IX.CD)");chk('pickcard')
            pg.evaluate("""()=>{const S=window.__omega.S;infect(S,IX.IN,1e6);S.start=IX.IN;S.day=1412;S.seen=1;S.cure=88.8;S.dna=128;for(let i=0;i<NC;i++){S.hit[i]=1;S.D[i]=MAP.c[i].p*.41;S.I[i]=MAP.c[i].p*.38;S.col[i]=i%5;S.react[i]=1+i%4}S.nCountries=173;S.tI=WORLD*.38;S.tD=WORLD*.41;S.labs=[IX.US,IX.BA];S.cards=['over','rush','wave','smug'];window.__omega.sel(-1);window.__omega.hud()}""");chk('hud')
            for i in ('CD','BA','AE','CF','PG','VC','GB','US','TT','DO'):
                for col in(0,1,2,3,4):
                    pg.evaluate("([i,c])=>{if(!(i in IX))return;const S=window.__omega.S;S.col[IX[i]]=c;window.__omega.sel(IX[i])}",[i,col]);chk(f'card-{i}-{col}')
            pg.evaluate("window.__omega.sel(-1)")
            pg.evaluate("()=>{const S=window.__omega.S;S.seen=0;S.det=.886;S.why=[.4,.3,.186];S.rate=.0123;window.__omega.hud()}");chk('hud-det');ck('#worldB');chk('world-det');pg.evaluate("window.__omega.closeSheet();window.__omega.S.seen=99;window.__omega.S.alert=.88")
            for q,n in(('#menuB','menu'),('#worldB','world')):ck(q);chk(n);pg.evaluate("window.__omega.closeSheet()")
            for k in range(6):
                pg.evaluate("k=>{const S=window.__omega.S;S.offer=CARDS.slice(k*3,k*3+3).map(c=>c.id);if(S.offer.length)S.swap=1;window.__omega.open('draft')}",k);chk(f'draft{k}');pg.evaluate("()=>{window.__omega.S.offer=null;window.__omega.closeSheet()}")
            for t in('virus','bact','fung','para','prion','ice'):
                pg.evaluate("t=>{const S=newGame(t,1,tx0(STRAINS[t].def),'std','trav');S.start=5;S.I[5]=1000;S.dna=130;S.tI=1000;for(const n of Object.values(STRAINS[t].nodes).slice(0,9))S.has[n.id]=1;window.__omega.setS(S);window.__omega.open('evo')}".replace('tx0(','(x=>x[%d])('%li),t);chk('evo-'+t)
                for nid in pg.evaluate("t=>Object.values(STRAINS[t].nodes).sort((a,b)=>b.combos.length-a.combos.length||b.d[0].length-a.d[0].length).slice(0,4).map(n=>n.id)",t):
                    pg.evaluate("n=>{window.__omega.node(n);window.__omega.render()}",nid);chk(f'evo-{t}-{nid}')
                pg.evaluate("window.__omega.closeSheet()")
            for k in range(9):
                pg.evaluate("k=>{const T=document.querySelector('#tip');T.hidden=false;T.innerHTML='<p>'+GUIDE[k].s[%d]+'</p><div><button class=\"soft\">'+T0('skipall')+'</button><button class=\"red\">'+T0('gotit')+'</button></div>'}".replace("T0('skipall')","T.dataset.a").replace("T0('gotit')","T.dataset.b").replace("T.hidden=false;","T.hidden=false;const X=window.T||{};T.dataset.a='%s';T.dataset.b='%s';"%(('Χωρίς οδηγό','Εντάξει') if li==0 else ('Skip the guide','Got it')))%li,k);chk(f'tip{k}')
            pg.evaluate("document.querySelector('#tip').hidden=true")
            pg.evaluate("()=>{const ids=PERKS.map(p=>p.id);window.pk=ids}")
            for k in range(0,50):
                pg.evaluate("k=>{const a=window.pk,e=[0,1,2,3].map(i=>a[(k+i)%50]);localStorage.setItem('omega.prog',JSON.stringify({s:{virus:1,bact:1,fung:1},h:{},perks:a,eq:e}));window.__omega.S.gift=null;window.__omega.open('leg');document.querySelectorAll('.pk')[k].click()}",k)
                if k%3==0 or w<700:chk(f'leg{k}')
                pg.evaluate("k=>{window.__omega.S.gift=window.pk[k];window.__omega.open('gift')}",k)
                if k%3==0 or w<700:chk(f'gift{k}')
            pg.evaluate("window.__omega.S.gift=null;window.__omega.S.over='win';window.__omega.S.perks=window.pk.slice(0,4)")
            for how in('win','cure','burn'):
                pg.evaluate("h=>{const S=window.__omega.S;S.over=h;S.score=172380;S.rec=1;S.opened='bact';S.day=1444;S.nCountries=173;S.hist=[[1,1,1],[5e9,1e9,40]];window.__omega.open('end')}",how);chk('end-'+how)
            pg.evaluate("window.__omega.leave()")
            pg.evaluate("document.querySelectorAll('#sheet,#evo').forEach(e=>e.hidden=true)")
        if er:print(w,h,'ERR',er[:3])
        pg.close()
srv.kill()
for o,c in tot.most_common(70):print(c,o,'|',where[o][0],'..',where[o][-1])
print('kinds',len(tot))
