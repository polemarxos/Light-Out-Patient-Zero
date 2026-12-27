from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for w,h in((888,408),(960,432),(640,360),(412,915),(1024,768),(1280,720),(1600,900),(1920,1080),(2560,1080)):
        pg=b.new_page(viewport={'width':w,'height':h});pg.on('pageerror',lambda e:print('ERR',e));pg.add_init_script("localStorage.setItem('omega.guide','{\"off\":1}');localStorage.setItem('omega.season','\"1.2.0\"')")
        pg.goto('http://127.0.0.1:8161/');pg.wait_for_selector('#load',state='detached',timeout=90000);pg.evaluate("()=>{document.querySelector('#startB').click();document.querySelector('[data-zero]').click();const S=__omega.S;S.start=IX.GR;infect(S,IX.GR,1);__omega.setSpeed(0)}")
        g=lambda:[round(v,2) for v in pg.evaluate("[__omega.V.x,__omega.V.y,__omega.V.z]")]
        def drag(dx,dy):pg.mouse.move(w/2,h/2);pg.mouse.down();pg.mouse.move(w/2+dx,h/2+dy,steps=6);pg.mouse.up()
        a=g();r=[]
        for d in((150,0),(-150,0),(0,90),(0,-90)):drag(*d);r.append(g()==a)
        pg.mouse.move(w/2,h/2);pg.mouse.wheel(0,-600);pg.wait_for_timeout(900);z=g();drag(-120,0);z2=g();pg.mouse.wheel(0,3000);pg.wait_for_timeout(1500);print(w,h,'stands still',r,'zoomed moves',z!=z2,'back',g()==a);pg.close()
