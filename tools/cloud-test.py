from playwright.sync_api import sync_playwright
import json,subprocess
KEY=open('/tmp/ct/key.txt').read()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def dev(key=KEY,w=888,h=408,init=''):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,locale='el-GR');pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:m.type=='warning' and 'cloud' in m.text and print('  ',m.text))
        pg.add_init_script("window.__cloudUrl='ws://127.0.0.1:18841';if(!localStorage.getItem('omega.season')){localStorage.setItem('omega.guide','{\"off\":1}');localStorage.setItem('omega.season','\"1.2.0\"');%s}"%init)
        if key is not None:pg.route('**/cloud.key',lambda r:r.fulfill(body=key,content_type='text/plain'))
        pg.goto('http://127.0.0.1:8161/index.html');pg.wait_for_selector('#load',state='detached',timeout=90000);pg.wait_for_timeout(500);return pg
    fill=lambda pg,**k:[pg.fill(f'[name={n}]',v) for n,v in k.items()]
    say=lambda pg:pg.evaluate("[document.querySelector('.cl0')?.dataset.v,document.querySelector('.cerr')?.textContent]")
    n=dev(None);print('no key: button hidden',n.evaluate("document.querySelector('#cloudB').hidden"));n.close()
    n=dev('LO1.'+KEY.split('.')[1]+'.'+'A'*43+'=');n.click('#cloudB');n.click('[data-cl=new]');fill(n,u='thief',p='12345678',q='12345678');n.click('.cf .red');n.wait_for_timeout(22000);print('wrong key:',say(n));n.close()
    a=dev(init="localStorage.setItem('omega.ach','{\"x\":1,\"y\":1}')");a.screenshot(path='/tmp/c0.png');a.click('#cloudB');a.screenshot(path='/tmp/c1.png');a.click('[data-cl=new]');fill(a,u='nikos',p='kodikos1',q='kodikos2');a.click('.cf .red');print('mismatch',say(a));fill(a,q='kodikos1');a.click('.cf .red');a.wait_for_selector('.rkey',timeout=30000);R=a.inner_text('.rkey');print('recovery',len(R));a.wait_for_timeout(1000);a.screenshot(path='/tmp/c2.png');a.click('[data-cl=wrote]');a.screenshot(path='/tmp/c3.png');print(say(a))
    B=dev();B.click('#cloudB');B.click('[data-cl=new]');fill(B,u='nikos',p='allos1234',q='allos1234');B.click('.cf .red');B.wait_for_timeout(2500);print('taken:',say(B))
    B.click('[data-cl=main]');B.click('[data-cl=in]');fill(B,u='nikos',p='lathos123');B.click('.cf .red');B.wait_for_timeout(2500);print('wrong:',say(B));B.screenshot(path='/tmp/c4.png');fill(B,p='kodikos1');B.click('.cf .red');B.wait_for_timeout(3000);print('in:',say(B));B.screenshot(path='/tmp/c5.png')
    with B.expect_navigation():B.click('[data-cl=cloud]')
    B.wait_for_selector('#load',state='detached',timeout=90000);print('B ach',B.evaluate("localStorage['omega.ach']"))
    B.evaluate("()=>{__omega.store.set('ach',{x:1,y:1,z:1});return __omega.CLOUD.up()}");a.evaluate("()=>{__omega.store.set('best3',{virus0:9})}");a.reload();a.wait_for_selector('#load',state='detached',timeout=90000);a.wait_for_timeout(2500);print('A asks:',say(a));a.click('[data-cl=here]');a.wait_for_timeout(2000);print('A keeps',say(a))
    c=dev();c.click('#cloudB');c.click('[data-cl=in]');c.click('[data-cl=rec]');fill(c,u='nikos',r=R.lower(),p='neoskodikos',q='neoskodikos');c.screenshot(path='/tmp/c6.png');c.click('.cf .red');c.wait_for_timeout(4000);print('recovered',say(c))
    d=dev();d.click('#cloudB');d.click('[data-cl=in]');fill(d,u='nikos',p='kodikos1');d.click('.cf .red');d.wait_for_timeout(3000);print('old password',say(d));fill(d,p='neoskodikos');d.click('.cf .red');d.wait_for_timeout(3000);print('new password',say(d))
    a.click('[data-cl=save]');a.wait_for_timeout(2500);print('A saves',say(a));a.click('[data-cl=del]');a.click('[data-cl=del2]');a.wait_for_timeout(2000);print('deleted',say(a))
