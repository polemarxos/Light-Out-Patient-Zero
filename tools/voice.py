# the children's song: once at 30% alive, once at 15%, never in a loop
from playwright.sync_api import sync_playwright
import subprocess
srv=subprocess.Popen(['python3','-m','http.server','8144','-d','/home/claude/plague/web'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']);pg=b.new_page(viewport={'width':700,'height':360});er=[];pg.on('pageerror',lambda e:er.append(str(e)))
    src=open('/home/claude/plague/web/game.js').read();i=src.index('window.__omega');pg.route('**/game.js*',lambda r:r.fulfill(body=src[:i]+'window.__t=c=>eval(c);'+src[i:],content_type='text/javascript'))
    pg.goto('http://127.0.0.1:8144/');pg.wait_for_selector('#load',state='detached',timeout=90000);pg.mouse.click(5,5);pg.wait_for_timeout(1500)
    print(pg.evaluate('''()=>__t(`(async()=>{const o=__omega,w=ms=>new Promise(r=>setTimeout(r,ms));o.closeSheet();audio();await load('finale');const len=buf.finale?.duration;const S=newGame('virus',1,'T','std','trav',[]);o.setS(S);S.start=IX.GR;infect(S,IX.GR,1);o.setSpeed(0);
      const sh=AC.createBuffer(1,AC.sampleRate*2,AC.sampleRate);buf.finale=sh;const log=[];let starts=0,loops=0;const st=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){if(this.buffer===sh){starts++;loops+=this.loop}return st.apply(this,a)};
      const go=async(d,ms,n)=>{S.tD=WORLD*d;const e=performance.now()+ms;while(performance.now()<e){hud();await w(200)}log.push([n,starts,S.sung||0,!!bus.c,+(bus.a.g||bus.a).gain.value.toFixed(3)])};
      await go(.5,600,'50% dead');await go(.71,900,'71% playing');await go(.72,9500,'72% ended, music back');await go(.86,900,'86% playing');await go(.99,12000,'99% ended');
      const S2=newGame('virus',1,'T','std','trav',[]);o.setS(S2);bus.ct=0;S2.tD=WORLD*.9;const z=starts;mood();await w(500);S2.over='cure';mood();log.push(['cure stops it',starts-z,!!bus.c]);
      return {len,ctx:AC.state,loops,log}})()`)'''),er);b.close()
srv.kill()
