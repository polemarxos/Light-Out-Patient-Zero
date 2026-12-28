# two devices with one account: does everything reach the other side, and is nothing ever lost?
from playwright.sync_api import sync_playwright
import random
KEY=open('/tmp/ct/key.txt').read().strip();U='u'+str(random.randrange(10**8));bad=[]
def ok(n,c,x=''):
    print('OK ' if c else 'BAD',n,x if not c else '');c or bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    def dev(n,**kv):
        c=b.new_context(viewport={'width':888,'height':408},locale='el-GR');pg=c.new_page();pg.on('pageerror',lambda e:(print('ERR',n,e),bad.append('error')));pg.on('console',lambda m:m.type=='warning' and 'cloud' in m.text and print('  ',n,m.text));import json
        pg.add_init_script("window.__cloudUrl='ws://127.0.0.1:18841';if(!localStorage.getItem('omega.season')){localStorage.setItem('omega.guide','{\"off\":1}');localStorage.setItem('omega.season','\"1.5.0\"');const o=%s;for(const k in o)localStorage.setItem('omega.'+k,JSON.stringify(o[k]))}"%json.dumps(kv))
        pg.route('**/cloud.key',lambda r:r.fulfill(body=KEY,content_type='text/plain'));load(pg,'http://127.0.0.1:8161/index.html');return pg
    def load(pg,u=None):
        pg.goto(u) if u else pg.reload();ready(pg)
    def ready(pg):pg.wait_for_selector('#load',state='detached',timeout=90000);pg.wait_for_function("window.__omega&&__omega.CLOUD.on",timeout=20000);pg.wait_for_timeout(2500)
    get=lambda pg,k:pg.evaluate("k=>__omega.store.get(k)",k);put=lambda pg,k,v:pg.evaluate("([k,v])=>__omega.store.set(k,v)",[k,v]);me=lambda pg:pg.evaluate("__omega.CLOUD.me");up=lambda pg:(pg.evaluate("__omega.CLOUD.up().catch(e=>e.message)"),pg.wait_for_timeout(200))
    fill=lambda pg,**k:[pg.fill(f'[name={n}]',v) for n,v in k.items()];txt=lambda pg:pg.evaluate("document.querySelector('.cl0')?.innerText")
    def new(pg):pg.click('#cloudB');pg.click('[data-cl=new]');fill(pg,u=U,p='kodikos1',q='kodikos1');pg.click('.cf .red');pg.wait_for_selector('.rkey',timeout=30000);pg.click('[data-cl=wrote]');pg.evaluate("document.querySelector('#sheet [data-x]')?.click()")
    def login(pg):pg.click('#cloudB');pg.click('[data-cl=in]');fill(pg,u=U,p='kodikos1');pg.click('.cf .red');pg.wait_for_timeout(3500)
    def start(pg,name,days):pg.evaluate("""async([n,d])=>{document.querySelector('#nm').value=n;document.querySelector('#startB').click();document.querySelector('[data-zero]').click();const S=__omega.S;S.start=IX.GR;infect(S,IX.GR,1);for(let i=0;i<d;i++)step(S);S.ev=[];__omega.setSpeed(0)}""",[name,days])
    run=lambda pg,d:pg.evaluate("d=>{const S=__omega.S;for(let i=0;i<d;i++)step(S);S.ev=[];}",d)
    A=dev('A',prog={'w':2,'s':{'virus':1},'h':{},'perks':['chemo'],'eq':[None]*4},ach={'first':1,'win':1},best3={'virus1':500});new(A)
    B=dev('B');login(B);ok('new device gets everything, no question',get(B,'prog')['w']==2 and get(B,'best3')=={'virus1':500} and not me(B)['asking'],(get(B,'prog'),me(B)));ok('strain 2 open on B',B.evaluate("document.querySelectorAll('#types .shut').length")==4)
    B.evaluate("document.querySelector('#sheet [data-x]')?.click()")
    # win on both without meeting
    pa=get(A,'prog');pb=get(B,'prog');ids=A.evaluate("PERKS.map(p=>p.id)");pa['w']=3;pa['perks'].append(ids[0]);pa['s']['bact']=1;pb['w']=4;pb['perks']+=[ids[1],ids[2]];pb['b']={'virus':1};pb['g']={'virusf':1};pb['k']={'virus':'f'};pa['g']={'viruse':1}
    put(A,'prog',pa);put(A,'best3',{'virus1':900,'bact1':50});put(B,'prog',pb);put(B,'best3',{'virus1':700,'virus2':80});put(B,'ach',{'first':1,'win':1,'gl':1});A.wait_for_timeout(5500);up(A);up(B);up(A);up(B)
    a,c=get(A,'prog'),get(B,'prog');ok('wins of both sides join',a==c and a['w']==5 and set(a['perks'])=={'chemo',*ids[:3]} and a['s']=={'virus':1,'bact':1} and a.get('b')=={'virus':1} and a.get('g')=={'virusf':1,'viruse':1} and a.get('k')=={'virus':'f'},(a,c));ok('best of both',get(A,'best3')==get(B,'best3')=={'virus1':900,'virus2':80,'bact1':50},(get(A,'best3'),get(B,'best3')));ok('achievements',get(A,'ach')==get(B,'ach')=={'first':1,'win':1,'gl':1})
    r=me(A)['rev'];up(A);up(B);up(A);up(B);ok('quiet when nothing changes',me(A)['rev']==me(B)['rev']==r,(r,me(A),me(B)))
    # equipment moves over
    A.evaluate("()=>{const p=__omega.store.get('prog');p.eq=['chemo',null,null,null];__omega.store.set('prog',p)}");up(A);up(B);ok('equipped perks',get(B,'prog')['eq'][0]=='chemo')
    # a game from A goes on at B
    start(A,'Kori',60);up(A);up(B);ok('running game shows on B without reload',B.evaluate("document.querySelector('#contB').textContent").find('Kori')>=0,B.evaluate("document.querySelector('#contB').textContent"))
    B.click('#contB');B.evaluate("__omega.setSpeed(0)");d=B.evaluate("__omega.S.day");ok('same day on B',d==A.evaluate("__omega.S.day"));run(B,40);up(B)
    A.evaluate("__omega.CLOUD.up()");
    try:A.wait_for_event('load',timeout=15000)
    except Exception as e:ok('A reloads',False,e)
    ready(A);ok('open game on A follows B',get(A,'save4')['day']==d+40 and 'Kori' in (txt(A) or ''),(get(A,'save4')['day'],txt(A)));A.screenshot(path='/tmp/s_moved.png')
    A.click('[data-cl=cont]');A.evaluate("__omega.setSpeed(0)");A.wait_for_timeout(500);ok('goes on',A.evaluate("__omega.S?.day")==d+40)
    # both play the same game apart: asks, and progress is safe
    run(A,5);run(B,9);put(B,'ach',{**get(B,'ach'),'c50':1});up(A);up(B);B.wait_for_timeout(1500);ok('asks which game',me(B)['asking'] and 'Kori' in (txt(B) or ''),(me(B),txt(B)));B.screenshot(path='/tmp/s_pick.png')
    B.click('[data-cl=here]');B.wait_for_timeout(2500);ok('B keeps its game',B.evaluate("__omega.S?.day")==d+49 and not me(B)['asking'],me(B));A.evaluate("__omega.CLOUD.up()");A.wait_for_timeout(1000);ready(A);ok('A takes it',get(A,'save4')['day']==d+49 and get(A,'ach').get('c50')==1,get(A,'save4')['day']);A.evaluate("document.querySelector('[data-cl=close]')?.click()")
    # finished on A, B still has it open
    A.click('#contB');A.evaluate("()=>{const S=__omega.S;__omega.setSpeed(0);S.over='cure';__omega.store.set('save4',null)}");A.wait_for_timeout(4500);B.evaluate("__omega.CLOUD.up()");B.wait_for_timeout(1000);ready(B);ok('ended game ends on B',get(B,'save4') is None,get(B,'save4') and get(B,'save4')['day']);print('   ',txt(B));B.evaluate("document.querySelector('[data-cl=close]')?.click()")
    # no network, then back
    A.context.set_offline(True);A.reload() if False else None;pa=get(A,'prog');pa['w']+=1;put(A,'prog',pa);up(A);ok('offline: kept here',get(A,'prog')['w']==pa['w']);A.context.set_offline(False);A.wait_for_timeout(4000);up(A);up(B);ok('after the network: on B',get(B,'prog')['w']==pa['w'],(get(B,'prog')['w'],pa['w']))
    # a device with its own progress signs in
    C=dev('C',prog={'w':1,'s':{'virus':1},'h':{},'perks':[ids[5]],'eq':[None]*4},ach={'lose':1});login(C);ok('third device asks to join',me(C)['view']=='first',me(C));C.screenshot(path='/tmp/s_first.png');C.click('[data-cl=join]');C.wait_for_timeout(3000);up(B);ok('joined',ids[5] in get(B,'prog')['perks'] and get(C,'ach')==get(B,'ach') and get(C,'ach').get('lose')==1 and get(C,'prog')==get(B,'prog'),(get(B,'prog'),get(C,'prog'),me(C)))
    D=dev('D',prog={'w':9,'s':{},'h':{},'perks':[ids[9]],'eq':[None]*4});login(D);D.click('[data-cl=only]');D.wait_for_timeout(3000);ok('only the account',get(D,'prog')==get(B,'prog'),(get(D,'prog')));up(B);ok('B untouched by D',ids[9] not in get(B,'prog')['perks'])
    # many at once
    for k in range(4):
        for i,g in enumerate((A,B,C)):g.evaluate("k=>{const a=__omega.store.get('ach');a['t'+k]=1;__omega.store.set('ach',a);__omega.CLOUD.up().catch(()=>{})}",f'{k}{i}')
    for _ in range(3):
        for g in (A,B,C):up(g)
    x=[get(g,'ach') for g in (A,B,C)];ok('twelve writes at once, none lost',x[0]==x[1]==x[2] and sum(k[0]=='t' for k in x[0])==12,[len(q) for q in x])
    # deleted account
    C.evaluate("document.querySelector('#sheet [data-x]')?.click()");C.click('#cloudB');C.click('[data-cl=del]');C.click('[data-cl=del2]');C.wait_for_timeout(2500);w=get(A,'prog')['w'];up(A);A.evaluate("window.dispatchEvent(new Event('online'))");A.wait_for_timeout(2500);ok('account deleted elsewhere: signed out, progress stays',not me(A)['on'] and get(A,'prog')['w']==w,me(A))
    b.close()
print('ALL FINE' if not bad else bad)
