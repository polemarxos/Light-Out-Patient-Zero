import subprocess,sys;from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8145','-d','web'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
SET="""n=>{const ids=PERKS.map(p=>p.id);const p={s:{virus:1},h:{},w:n,perks:ids.filter((x,i)=>i%Math.ceil(50/n)==0||n>=50).slice(0,n)};p.eq=[p.perks[0],p.perks[3],p.perks[7],null];localStorage.setItem('omega.prog',JSON.stringify(p))}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for w,h,lo in((915,412,'el-GR'),(640,360,'en-US'),(1280,720,'el-GR'),(412,915,'en-US')):
        c=b.new_context(viewport={'width':w,'height':h},locale=lo,device_scale_factor=2 if w<1000 else 1);er=[];pg=c.new_page();pg.on('pageerror',lambda e:er.append(str(e)));pg.on('console',lambda m:m.type=='error' and er.append(m.text))
        go=lambda:(pg.goto('http://127.0.0.1:8145/'),pg.wait_for_selector('#load',state='detached',timeout=90000))
        go();pg.click('#sheet .red');pg.click('#legB');pg.screenshot(path=f'/tmp/l{w}_0.png');pg.click('#sheet .xb')
        pg.evaluate(SET,17);pg.evaluate("localStorage.setItem('omega.guide','{\"off\":1}')");go();pg.screenshot(path=f'/tmp/l{w}_t.png');pg.click('#legB');pg.click('.pk >> nth=5');pg.click('#wearB');pg.wait_for_timeout(200);pg.screenshot(path=f'/tmp/l{w}_1.png')
        eq=pg.evaluate("JSON.parse(localStorage.getItem('omega.prog')).eq");pg.click('#wearB');pg.click('#wearB');pg.click('.pk >> nth=9');dis=pg.evaluate("document.querySelector('#wearB').disabled");pg.click('.sk >> nth=0');pg.click('#wearB');eq2=pg.evaluate("JSON.parse(localStorage.getItem('omega.prog')).eq");pg.click('#sheet .xb')
        pg.click('#startB');pg.click('[data-zero=doc]');pg.wait_for_timeout(500)
        r=pg.evaluate("""()=>{const o=window.__omega,S=o.S;const p=S.perks;S.start=IX.IN;infect(S,IX.IN,1);let q=null;while(!S.seen&&S.day<900){const a=S.det;step(S);S.ev=[];S.offer=null;if(S.det>.35){break}}o.hud();return [p,S.day,S.det]}""")
        pg.wait_for_timeout(200);pg.screenshot(path=f'/tmp/l{w}_2.png');lab=pg.evaluate("document.querySelector('#detL').textContent");pg.click('#worldB');pg.screenshot(path=f'/tmp/l{w}_3.png');pg.click('#sheet .xb')
        pg.evaluate("()=>{const S=window.__omega.S;while(!S.seen||S.day-S.seen<150){step(S);S.ev=[];S.offer=null}window.__omega.hud()}");pg.click('#worldB');pg.screenshot(path=f'/tmp/l{w}_4.png');pg.click('#sheet .xb')
        pg.evaluate("""()=>{const o=window.__omega,S=o.S;for(let i=0;i<NC;i++){S.D[i]=C[i].p;S.I[i]=S.R[i]=0;S.hit[i]=1}S.I[0]=1;S.D[0]-=1;S.has.x=0;delete S.has.x;for(const n of Object.values(STRAINS[S.type].nodes))if(n.let)S.has[n.id]=1;S.bought+=1;o.setSpeed(4)}""")
        pg.wait_for_function("document.querySelector('.rev')||document.querySelector('#againB')",timeout=30000);pg.wait_for_timeout(300);pg.screenshot(path=f'/tmp/l{w}_5.png');gift=pg.evaluate("!!document.querySelector('.rev')")
        pg.click('#giftYes');pg.wait_for_timeout(200);pg.screenshot(path=f'/tmp/l{w}_6.png');n=pg.evaluate("(p=>[p.perks.length,p.eq,p.w])(JSON.parse(localStorage.getItem('omega.prog')))")
        if not pg.evaluate("!!document.querySelector('#againB')"): pg.click('#sheet .xb')
        pg.click('#againB');pg.wait_for_timeout(200);print(w,h,'eq',eq,'full',dis,eq2,'game',r,lab,'gift',gift,n,pg.evaluate("document.querySelector('#legB').textContent"),er)
srv.kill()
