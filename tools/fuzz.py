import subprocess,random;from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8142','-d','web'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
random.seed(7)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
    for w,h,l in((600,280,'el-GR'),(280,600,'en-US')):
        cx=b.new_context(viewport={'width':w,'height':h},locale=l,has_touch=True);pg=cx.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)+(e.stack or '')[:300]));pg.on('console',lambda m:m.type=='error' and 'GL' not in m.text and er.append(m.text));pg.wait_for_timeout(300)
        pg.goto('http://127.0.0.1:8142/');pg.wait_for_selector('#load',state='detached',timeout=90000);pg.evaluate("window.__omega.closeSheet()")
        pg.evaluate("localStorage.setItem('omega.prog',JSON.stringify({s:{virus:1,bact:1,fung:1,para:1,prion:1},h:{},perks:PERKS.map(p=>p.id).filter((x,i)=>i%2),eq:[]}))");pg.reload();pg.wait_for_selector('#load',state='detached',timeout=90000);pg.evaluate("window.__omega.closeSheet()")
        ov={};n=0
        for k in range(260):
            r=random.random()
            if r<.72:
                B=pg.evaluate("()=>{const v=[...document.querySelectorAll('button,a')].filter(e=>e.offsetParent&&!e.disabled&&e.tagName!=='A'&&!/fullB|quitB/.test(e.id)).map((e,i)=>{e.dataset.fz=i;return i});return v.length}")
                if B:pg.evaluate("i=>{const e=[...document.querySelectorAll('button')].filter(e=>e.offsetParent&&!e.disabled&&!/fullB|quitB/.test(e.id));e.length&&e[i%e.length].click()}",random.randrange(B))
            elif r<.9:pg.mouse.click(random.randrange(w),random.randrange(h))
            else:pg.evaluate("()=>{const O=window.__omega;if(O.S&&O.S.start>=0&&!O.S.over){for(let i=0;i<60&&!O.S.offer&&!O.S.over;i++){step(O.S)}O.events();O.S.dna+=6}}")
            n+=1
            if k%130==129:pg.reload();pg.wait_for_selector('#load',state='detached',timeout=90000);pg.evaluate("window.__omega.closeSheet()")
        print(w,h,l,'actions',n,'errors',len(er),er[:3])
        # whole games, every strain, with every event going through the screen code
        for t in('virus','bact','fung','para','prion','ice'):
            r=pg.evaluate("""t=>{const O=window.__omega;const S=newGame(t,1,'x','std',ZERO[Math.random()*5|0].id,[0,0,0,0].map(()=>drawPerk([])).filter((x,i,a)=>a.indexOf(x)===i));O.setS(S);S.start=IX.IN;infect(S,IX.IN,1);const N=Object.values(STRAINS[t].nodes);
             while(!S.over&&S.day<3500){step(S);O.events();if(S.offer){takeCard(S,S.offer[0]);O.events();O.closeSheet()}for(const o of S.orbs.slice())pop(S,o.id);if(S.day%7===0){const late=S.nCountries>150||S.cure>45;const n=N.filter(n=>canBuy(S,n)).sort((a,b)=>late?b.let/b.cost-a.let/a.cost:b.inf/b.cost-a.inf/a.cost)[0];n&&(late?n.let:n.inf)&&buy(S,n.id);if(S.day%40===0){O.sel(S.day%173);O.card();O.hud();O.open('evo');O.closeSheet();O.open('world');O.closeSheet()}}if(powerReady(S)&&(t!=='prion'||S.nCountries>150))power(S,Math.random()*173|0);const bad=[S.tI,S.tD,S.cure,S.dna].find(x=>!isFinite(x)||x<0);if(bad!==undefined)return 'BAD '+bad+' day '+S.day}
             const neg=S.I.findIndex((x,i)=>x<0||S.D[i]<0||S.I[i]+S.D[i]+S.R[i]>MAP.c[i].p+2);O.events();return [S.over,S.day,neg,S.nCountries,document.querySelector('#sheet').hidden]}""",t);print(t,r)
            pg.evaluate("window.__omega.leave()")
        print('errors',er[:4]);cx.close()
srv.kill()
