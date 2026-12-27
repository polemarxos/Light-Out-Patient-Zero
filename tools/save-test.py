# progress made with an old version must still be there, and playable, in the new one. python3 save-test.py <old web> <new web>
import sys,threading,functools,http.server as h;from playwright.sync_api import sync_playwright
root=[sys.argv[1]]
class H(h.SimpleHTTPRequestHandler):
    def translate_path(s,p):s.directory=root[0];return super().translate_path(p)
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
    def log_message(s,*a):pass
h.ThreadingHTTPServer.handle_error=lambda *a:None
sv=h.ThreadingHTTPServer(('127.0.0.1',8177),H);threading.Thread(target=sv.serve_forever,daemon=True).start()
ST="()=>{const g=k=>JSON.parse(localStorage.getItem('omega.'+k));const s=g('save4');return {prog:g('prog'),ach:g('ach'),best:g('best3'),day:s&&s.day,has:s&&Object.keys(s.has||{}).length,type:s&&s.type}}"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for ty in('virus','bact','fung','para','prion','ice'):
        root[0]=sys.argv[1];c=b.new_context(viewport={'width':888,'height':408},locale='en-US',device_scale_factor=1);pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
        go=lambda:(pg.goto('http://127.0.0.1:8177/index.html'),pg.wait_for_selector('#load',state='detached',timeout=90000))
        go();pg.evaluate("localStorage.setItem('omega.prog',JSON.stringify({s:{virus:1,bact:1,fung:1,para:1,prion:1},h:{},w:5,perks:PERKS.slice(0,5).map(p=>p.id),eq:[PERKS[0].id,PERKS[1].id,null,null]}));localStorage.setItem('omega.ach','{\"win\":1,\"brutal\":1}');localStorage.setItem('omega.best3','{\"virus1\":111}');localStorage.setItem('omega.guide','{\"off\":1}')");go()
        pg.evaluate('''t=>{const o=__omega;o.closeSheet();document.querySelector(`[data-t="${t}"]`).click();document.querySelector('#startB').click();document.querySelector('[data-zero]').click();const S=o.S;S.start=IX.GR;infect(S,IX.GR,1);S.dna=400;const N=Object.values(STRAINS[t].nodes);for(let k=0;k<4;k++)for(const n of N)if(canBuy(S,n)&&Object.keys(S.has).length<22)buy(S,n.id);for(let i=0;i<260&&!S.over;i++){o.step(S);if(S.offer)S.offer=null}window.dispatchEvent(new Event('pagehide'));document.dispatchEvent(new Event('visibilitychange'))}''',ty);pg.wait_for_timeout(300)
        pg.evaluate("()=>{if(!localStorage.getItem('omega.save4'))localStorage.setItem('omega.save4',JSON.stringify(__omega.S))}");a=pg.evaluate(ST)
        root[0]=sys.argv[2];go();x=pg.evaluate(ST);note=pg.evaluate("(document.querySelector('#sheet h2')||{}).textContent");pg.evaluate("__omega.closeSheet()")
        ok=all(a[k]==x[k] for k in('prog','ach','best','day','has','type'));pg.click('#contB');pg.wait_for_timeout(1200)
        r=pg.evaluate("()=>{const o=__omega,S=o.S,d=S.day;for(let i=0;i<400&&!S.over;i++){o.step(S);if(S.offer)S.offer=null}o.hud();o.open('evo');for(const i of [0,1,2])document.querySelector(`[data-tab=\"${i}\"]`).click();return [d,S.day,S.over||'',Object.keys(S.has).filter(k=>!STRAINS[S.type].nodes[k])]}")
        print(ty,'kept' if ok else ('LOST',a,x),'note:',note,'traits',x['has'],'day before, after',r,'errors',er[:2],flush=True);c.close()
